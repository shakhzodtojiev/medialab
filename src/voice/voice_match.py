"""
Make a local (Navoiy) clone sound like its real speaker: tone balance, speaker match, optional pace.

Measured on donolik_sari (2026-12-13): the clone has the reference's pitch and formants, but lacks
the reference's chest resonance and presence (and speaks ~35% faster, 5.9 vs 4.4 syllables/s),
which listeners hear as a thin, young voice. In the owner's A/B test the matching EQ alone at the
model's own pace sounded best; slowing the clone to the real pace sounded worse, so pace matching
is opt-in. Per voice, `data/voices/<id>/match.json` (built once with `build()` from the real
recording and a few raw clone takes) stores:

* `eq`: a smoothed gain curve (dB per band) that gives clone takes the reference's long-term
  spectrum (matching EQ), applied to every take;
* `syl_rate`: the real speaker's articulation rate (for reference);
* `match_pace` (default false) with `render_speed`: when true, the model renders at `render_speed`
  (CosyVoice stretches the mel before the vocoder, so pitch and timbre stay; 0.78 -> 4.3 syl/s vs
  5.5 at 1.0) and `syl_rate` becomes the QC tempo target;
* `max_pause_sec` (optional, default 0.55): longer silences inside a take are shortened to it;
* `similarity_floor`: the CAM++ speaker similarity of the build takes, for reporting.

`SpeakerEmbedder.similarity()` (the CAM++ model CosyVoice itself conditions on) ranks takes so
the one that sounds most like the speaker wins among equally intelligible takes.

    uv run python -m src.voice.voice_match build donolik_sari <raw take.wav> [<raw take.wav> ...]
    # pace matching too:  --match-pace --text "<what the takes say>" --take-speed 1.0

Build from raw takes (rendered without a profile), never from already matched ones.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

import numpy as np

ROOT_DIR = Path(__file__).resolve().parents[2]
CAMPPLUS = ROOT_DIR / "pretrained_models" / "CosyVoice2-0.5B" / "campplus.onnx"
SR = 24000
N_FFT = 4096
# 1/6-octave band centres, 50 Hz .. 11 kHz
BANDS = np.round(50.0 * 2.0 ** (np.arange(0, 47) / 6.0), 1)
MAX_GAIN_DB = 12.0
# Pauses inside a line are capped at this length (a slower render stretches silences too)
MAX_PAUSE_SEC = 0.55


def profile_path(speaker_wav: str | Path) -> Path:
    """`match.json` lives beside the voice's reference recording."""
    return Path(speaker_wav).with_name("match.json")


def enabled() -> bool:
    import os

    return os.environ.get("MEDIALAB_VOICE_MATCH", "1") != "0"


def load(speaker_wav: Optional[str | Path]) -> Optional[Dict[str, Any]]:
    """The voice's match profile, or None (no profile, or MEDIALAB_VOICE_MATCH=0)."""
    if not speaker_wav or not enabled():
        return None
    p = profile_path(speaker_wav)
    if not p.exists():
        return None
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def _mono(y: np.ndarray) -> np.ndarray:
    return y if y.ndim == 1 else y.mean(axis=1)


def _read(path: str | Path) -> np.ndarray:
    import librosa

    y, _ = librosa.load(str(path), sr=SR, mono=True)
    return y.astype(np.float32)


def band_spectrum(y: np.ndarray) -> np.ndarray:
    """Long-term average spectrum of the loud (speech) frames, in dB per BANDS band."""
    import librosa

    S = np.abs(librosa.stft(_mono(y), n_fft=N_FFT, hop_length=N_FFT // 4)) ** 2
    energy = S.sum(axis=0)
    if energy.size == 0 or energy.max() <= 0:
        return np.zeros(len(BANDS))
    keep = energy > np.percentile(energy, 40)
    ltas = S[:, keep].mean(axis=1)
    freqs = librosa.fft_frequencies(sr=SR, n_fft=N_FFT)
    edges_lo, edges_hi = BANDS * 2 ** (-1 / 12), BANDS * 2 ** (1 / 12)
    out = []
    for lo, hi in zip(edges_lo, edges_hi):
        sel = (freqs >= lo) & (freqs < hi)
        out.append(ltas[sel].mean() if sel.any() else 1e-12)
    return 10.0 * np.log10(np.maximum(np.array(out), 1e-12))


def eq_curve(reference_db: np.ndarray, take_dbs: Sequence[np.ndarray]) -> np.ndarray:
    """Gain (dB per band) that moves the average take spectrum onto the reference's."""
    g = reference_db - np.mean(np.stack(take_dbs), axis=0)
    g = np.convolve(np.pad(g, 1, mode="edge"), np.ones(3) / 3, mode="valid")  # light smoothing
    mid = (BANDS >= 300) & (BANDS <= 3000)
    g = g - np.median(g[mid])  # level-neutral: loudness is the mixer's job
    g[BANDS < 60] = 0.0
    g = np.clip(g, -MAX_GAIN_DB, MAX_GAIN_DB)
    return g


def apply_eq(y: np.ndarray, gains_db: Sequence[float]) -> np.ndarray:
    """Apply a band gain curve (interpolated over frequency) with the speech's RMS kept."""
    import librosa

    x = _mono(np.asarray(y, dtype=np.float32))
    if x.size < N_FFT:
        return x
    freqs = librosa.fft_frequencies(sr=SR, n_fft=N_FFT)
    g = np.interp(np.log2(np.maximum(freqs, 1.0)), np.log2(BANDS), np.asarray(gains_db, dtype=np.float64))
    g[freqs < BANDS[0]] = gains_db[0]
    X = librosa.stft(x, n_fft=N_FFT, hop_length=N_FFT // 4)
    out = librosa.istft(X * (10.0 ** (g / 20.0))[:, None], hop_length=N_FFT // 4, length=len(x))
    rms_in, rms_out = float(np.sqrt(np.mean(x**2))), float(np.sqrt(np.mean(out**2)))
    if rms_out > 0:
        out *= rms_in / rms_out
    peak = float(np.abs(out).max())
    if peak > 0.98:
        out *= 0.98 / peak
    return out.astype(np.float32)


def limit_pauses(y: np.ndarray, sr: int = SR, max_sec: float = MAX_PAUSE_SEC, thresh: float = 0.008) -> np.ndarray:
    """Shorten every silence between speech blocks that is longer than `max_sec` to `max_sec`
    (the middle of the silence is removed with a short crossfade; leading/trailing silence kept)."""
    from src.audio.audio_mixer import AudioMixer

    x = _mono(np.asarray(y, dtype=np.float32))
    blocks, _ = AudioMixer._rms_active_blocks(x, sr, thresh=thresh)
    if len(blocks) < 2:
        return x
    fade = int(0.01 * sr)
    keep_half = int(max_sec * sr / 2)
    out, pos = [], 0
    for (_, end, *_), (start, *_) in zip(blocks[:-1], blocks[1:]):
        a, b = int(end * sr), int(start * sr)
        if b - a <= int(max_sec * sr):
            continue
        cut_from, cut_to = a + keep_half, b - keep_half
        head, tail = x[pos:cut_from].copy(), x[cut_to:cut_to + fade].copy()
        n = min(fade, len(head), len(tail))
        if n:
            ramp = np.linspace(0.0, 1.0, n, dtype=np.float32)
            head[-n:] = head[-n:] * (1 - ramp) + tail[:n] * ramp
        out.append(head)
        pos = cut_to + n
    out.append(x[pos:])
    return np.concatenate(out)


def apply_to_file(path: str | Path, profile: Dict[str, Any]) -> bool:
    """Pause limit + matching EQ in place on a take (24 kHz mono WAV). Returns True if applied."""
    import soundfile as sf

    y, sr = sf.read(str(path), dtype="float32")
    if sr != SR:
        return False
    y = limit_pauses(y, sr, float(profile.get("max_pause_sec", MAX_PAUSE_SEC)))
    if profile.get("eq"):
        y = apply_eq(y, profile["eq"])
    sf.write(str(path), y, SR, subtype="PCM_16")
    return True


class SpeakerEmbedder:
    """CAM++ speaker embedding (the one CosyVoice conditions on); cosine similarity of voices."""

    _session = None
    _cache: Dict[str, np.ndarray] = {}

    @classmethod
    def available(cls) -> bool:
        return CAMPPLUS.exists()

    @classmethod
    def embed(cls, audio: str | Path | np.ndarray, sr: int = SR) -> np.ndarray:
        import librosa
        import onnxruntime as ort
        import torch
        import torchaudio.compliance.kaldi as kaldi

        key = str(audio) if not isinstance(audio, np.ndarray) else None
        if key and key in cls._cache:
            return cls._cache[key]
        if cls._session is None:
            opts = ort.SessionOptions()
            opts.intra_op_num_threads = 1
            cls._session = ort.InferenceSession(str(CAMPPLUS), sess_options=opts, providers=["CPUExecutionProvider"])
        if isinstance(audio, np.ndarray):
            y = librosa.resample(_mono(audio).astype(np.float32), orig_sr=sr, target_sr=16000)
        else:
            y, _ = librosa.load(str(audio), sr=16000, mono=True)
        feat = kaldi.fbank(torch.from_numpy(y.astype(np.float32))[None], num_mel_bins=80, dither=0, sample_frequency=16000)
        feat = feat - feat.mean(dim=0, keepdim=True)
        e = cls._session.run(None, {cls._session.get_inputs()[0].name: feat[None].numpy()})[0].flatten()
        e = e / (np.linalg.norm(e) + 1e-9)
        if key:
            cls._cache[key] = e
        return e

    @classmethod
    def similarity(cls, audio: str | Path | np.ndarray, reference: str | Path, sr: int = SR) -> float:
        return float(cls.embed(audio, sr) @ cls.embed(reference))


def build(speaker_wav: str | Path, prompt_text: str, takes: Sequence[str | Path],
          text: Optional[str] = None, take_speed: float = 1.0, match_pace: bool = False) -> Dict[str, Any]:
    """Measure the real speaker against a few raw clone takes and write `match.json`. With
    `match_pace`, the takes must all say `text` and be rendered at model speed `take_speed`."""
    from src.voice.uzbek_asr import articulation_rate

    ref = _read(speaker_wav)
    take_audio = [_read(t) for t in takes]
    if not take_audio:
        raise ValueError("build() needs at least one clone take")
    syl_rate = articulation_rate(ref, SR, prompt_text)
    profile: Dict[str, Any] = {
        "syl_rate": round(syl_rate, 3),
        "match_pace": bool(match_pace),
        "render_speed": 1.0,
        "bands_hz": BANDS.tolist(),
        "eq": [round(float(v), 2) for v in eq_curve(band_spectrum(ref), [band_spectrum(t) for t in take_audio])],
        "built_from": [Path(t).name for t in takes],
    }
    if match_pace:
        if not text:
            raise ValueError("match_pace needs the takes' text")
        rates = [articulation_rate(a, SR, text) for a in take_audio]
        profile["render_speed"] = round(float(take_speed) * syl_rate / float(np.mean(rates)), 3)
    if SpeakerEmbedder.available():
        sims = [SpeakerEmbedder.similarity(t, speaker_wav) for t in takes]
        profile["similarity_floor"] = round(float(min(sims)), 3)
    p = profile_path(speaker_wav)
    p.write_text(json.dumps(profile, indent=2) + "\n", encoding="utf-8")
    return profile


def _cli(argv: List[str]) -> int:
    import argparse

    from src.voice.speaker_manager import SpeakerManager

    ap = argparse.ArgumentParser(prog="python -m src.voice.voice_match")
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build", help="Measure a voice against raw clone takes -> data/voices/<id>/match.json")
    b.add_argument("speaker")
    b.add_argument("takes", nargs="+", help="Raw clone takes (rendered without a profile)")
    b.add_argument("--match-pace", action="store_true", help="Also render at the real speaker's pace (off by default)")
    b.add_argument("--text", help="What every take says (needed with --match-pace)")
    b.add_argument("--take-speed", type=float, default=1.0, help="Model speed the takes were rendered at")
    args = ap.parse_args(argv)
    sp = SpeakerManager.get_speaker(args.speaker)
    prof = build(sp.resolved_audio_path, sp.prompt_text, args.takes, text=args.text, take_speed=args.take_speed,
                 match_pace=args.match_pace)
    print(f"[voice_match] {profile_path(sp.resolved_audio_path)}: syl_rate={prof['syl_rate']} "
          f"render_speed={prof['render_speed']} similarity_floor={prof.get('similarity_floor')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(_cli(sys.argv[1:]))
