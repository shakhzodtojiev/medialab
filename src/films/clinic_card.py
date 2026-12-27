"""
Clinic contact end card: voice, timing and audio.

The picture is Remotion only (`studio/src/medkit/ClinicCard.tsx`). Python's part:

* `voice()`      : every text on the card, read by the films' own ElevenLabs voice (Farruh) with the
                   Uzbek-ASR best-of-N QC. Voiced once, reused by every film (takes are never regenerated).
* `export()`     : `studio/public/jobs/clinic_card/timing.json` (when each line is spoken -> when each row
                   appears and is highlighted, and the card length = lead + voice + a quiet HOLD for reading).
* `extend_vocals()`: the film's own vocal track + the card voice placed after the film -> one vocal track,
                   so the film's music bed simply keeps playing under the card until the very end.

    uv run python -m src.films.clinic_card voice export
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from typing import Dict, List

import numpy as np
import soundfile as sf

ROOT_DIR = Path(__file__).resolve().parents[2]
JOB_DIR = ROOT_DIR / "data" / "jobs" / "clinic_card"
TAKES_DIR = JOB_DIR / "audio" / "elevenlabs_farruh"
PUBLIC_DIR = ROOT_DIR / "studio" / "public" / "jobs" / "clinic_card"
VOICE_ID = "9TwIsobDB8LwfbmaVTlt"  # ElevenLabs "Farruh", the voice of the films

# Latin narration of every text on the card (the clinic's own words). Numbers and the site
# are written as spoken so the TTS cannot misread them; the screen shows the digits, and so does the subtitle file
# (`read`; the phone is the one of studio/src/medkit/brand.ts).
LINES: List[Dict[str, str]] = [
    {"id": "name", "text": "Yangi Zamon urologiya tibbiyot markazi."},
    {"id": "call", "text": "Qo'ng'iroq qiling va konsultatsiyaga yoziling."},
    # +998 is on screen; spoken: the local part, grouped as people say it
    # "to'qson to'qqiz" slurs into "to'pqiz" in every take: the operator code is read digit by digit
    {"id": "phone", "text": "Telefon raqamimiz: to'qqiz, to'qqiz, besh yuz to'rt, nol uch, nol uch.",
     "read": "Telefon raqamimiz: +998 99 504-03-03."},
    # the URL itself fails TTS/ASR ("yangizamonuz", 6 takes): the voice points to the site, the screen + QR show it
    {"id": "site", "text": "Batafsil ma'lumot veb sahifamizda."},
    {"id": "address", "text": "Manzil: Navoiy viloyati, Karmana tumani, Islom Karimov prospekti, Beshtut ko'chasi, yetti A.",
     "read": "Manzil: Navoiy viloyati, Karmana tumani, Islom Karimov prospekti, Beshtut ko'chasi, 7A."},
    {"id": "wish", "text": "Kuningiz xayrli o'tsin!"},
]

LEAD_SEC = 0.8      # card is on screen before the first word
GAP_SEC = 0.35      # pause between lines
HOLD_SEC = 6.0      # quiet reading time after the last word (film music keeps playing)
OVERLAP_SEC = 0.5   # card fades in over the film's last half second (= CLINIC_OVERLAP_SEC in TS)


def take_path(i: int) -> Path:
    return TAKES_DIR / f"{i:02d}_{LINES[i]['id']}.wav"


def voice(voice_id: str = VOICE_ID, char_budget: int = 2400) -> int:
    """Voice every card line once (reuses QC'd takes). Returns ElevenLabs characters used."""
    from src.voice.tts.registry import create_tts_engine

    os.environ.setdefault("MEDIALAB_TARGET_SYL_RATE", "5.75")  # the films' even tempo
    eng = create_tts_engine("elevenlabs", voice=voice_id, max_takes=3, char_budget=char_budget)
    TAKES_DIR.mkdir(parents=True, exist_ok=True)
    texts = [ln["text"] for ln in LINES]
    for i, text in enumerate(texts):
        out = take_path(i)
        if out.exists() and out.with_suffix(".qc.json").exists():
            print(f"[clinic] {out.name}: reused")
            continue
        eng.reserve = sum(len(t) for k, t in enumerate(texts[i + 1:], i + 1) if not take_path(k).with_suffix(".qc.json").exists())
        eng.synthesize_with_qc(text, None, out, previous_text=texts[i - 1] if i else None,
                               next_text=texts[i + 1] if i + 1 < len(texts) else None)
    print(f"[clinic] ElevenLabs characters used this run: {eng.chars_used}")
    return int(eng.chars_used)


def _spoken_len(path: Path) -> float:
    """Length after the same silence trim the vocal assembler applies."""
    from src.audio.audio_mixer import AudioMixer

    data, sr = sf.read(str(path), dtype="float32")
    if data.ndim > 1:
        data = data.mean(axis=1)
    return len(AudioMixer.trim_silence(data, sr)) / sr


def timeline() -> Dict:
    """Card-relative timing: each line's start/end, and the card length."""
    t = LEAD_SEC
    segs = []
    for i, ln in enumerate(LINES):
        d = _spoken_len(take_path(i))
        segs.append({"id": ln["id"], "start": round(t, 3), "end": round(t + d, 3), "text": ln["text"]})
        t += d + GAP_SEC
    end = segs[-1]["end"]
    return {"leadSec": LEAD_SEC, "holdSec": HOLD_SEC, "overlapSec": OVERLAP_SEC,
            "segments": segs, "durationSec": round(end + HOLD_SEC, 3)}


def export() -> Path:
    PUBLIC_DIR.mkdir(parents=True, exist_ok=True)
    out = PUBLIC_DIR / "timing.json"
    out.write_text(json.dumps(timeline(), ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[clinic] {out}")
    return out


def card_start(film_sec: float) -> float:
    return film_sec - OVERLAP_SEC


def total_sec(film_sec: float) -> float:
    """Film + card length (as filmFrames() in ClinicCard.tsx)."""
    return round(card_start(film_sec) + timeline()["durationSec"], 3)


def extend_vocals(film_vocals: Path | None, film_sec: float, out: Path,
                  film_segments: list | None = None) -> float:
    """One vocal track = the film's narration + the card voice after the film. Returns the total length.

    Pass either `film_vocals` (an already assembled vocal track, used as is) or `film_segments`
    ([(start, end, wav), ...] assembled here) for the film part."""
    from src.audio.audio_mixer import AudioMixer

    total = total_sec(film_sec)
    c0 = card_start(film_sec)
    timed = [(c0 + s["start"], c0 + s["end"] + 0.4, take_path(i)) for i, s in enumerate(timeline()["segments"])]
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    if film_segments is not None:
        AudioMixer.assemble_vocal_track(list(film_segments) + timed, total_duration=total, output_path=out,
                                        min_gap=0.22, sequential=False)
        return total
    card = out.with_name(out.stem + ".card.wav")
    AudioMixer.assemble_vocal_track(timed, total_duration=total, output_path=card, min_gap=0.22, sequential=False)
    a, sr = sf.read(str(film_vocals), dtype="float32", always_2d=True)
    b, sr2 = sf.read(str(card), dtype="float32", always_2d=True)
    if sr2 != sr:
        raise ValueError(f"sample rates differ: {sr} vs {sr2}")
    n = int(round(total * sr))
    mix = np.zeros((n, max(a.shape[1], b.shape[1])), dtype=np.float32)
    mix[: min(n, len(a)), : a.shape[1]] += a[:n]
    mix[: min(n, len(b)), : b.shape[1]] += b[:n]
    if a.shape[1] < mix.shape[1]:
        mix[: min(n, len(a)), 1:] += a[:n, :1]
    sf.write(str(out), np.clip(mix, -1, 1), sr, subtype="PCM_16")
    card.unlink(missing_ok=True)
    return total


def extend_music(src: Path, total: float, out: Path, cut_at: float, loop_from: float = 20.0,
                 xfade: float = 3.0) -> Path:
    """Make a music bed last `total` seconds: the original up to `cut_at`, then the same music again from
    `loop_from` with equal-power crossfades (for stems/tracks that are shorter than film + card)."""
    data, sr = sf.read(str(src), dtype="float32", always_2d=True)
    need = int(round(total * sr))
    if len(data) >= need:
        sf.write(str(out), data[:need], sr, subtype="PCM_16")
        return Path(out)
    xf = int(xfade * sr)
    cut = min(int(cut_at * sr), len(data))
    body = data[int(loop_from * sr):cut]
    if len(body) <= 2 * xf:
        raise ValueError("loop section too short for the crossfade")
    k = np.linspace(0, np.pi / 2, xf, dtype=np.float32)[:, None]
    fade_out, fade_in = np.cos(k), np.sin(k)
    bed = data[:cut].copy()
    while len(bed) < need:
        head = bed[:-xf]
        joint = bed[-xf:] * fade_out + body[:xf] * fade_in
        bed = np.concatenate([head, joint, body[xf:]])
    sf.write(str(out), bed[:need], sr, subtype="PCM_16")
    return Path(out)


if __name__ == "__main__":
    for step in sys.argv[1:] or ["voice", "export"]:
        {"voice": voice, "export": export}[step]()
