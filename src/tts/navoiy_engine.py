#!/usr/bin/env python3
"""
Navoiy-TTS Engine with CosyVoice2 Runtime.
Specialized for authentic Uzbek speech synthesis and voice cloning.
Supports emotion modulation and aggressive text normalization.
"""

from __future__ import annotations

import json
import logging
import math
import os
import random
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

os.environ["TOKENIZERS_PARALLELISM"] = "false"

import soundfile as sf
import torch
import torchaudio

# Fix torchaudio 2.11+ torchcodec requirement by routing through soundfile
def _patched_torchaudio_load(filepath, **kwargs):
    data, samplerate = sf.read(filepath)
    tensor = torch.from_numpy(data).float()
    if tensor.ndim == 1:
        tensor = tensor.unsqueeze(0)
    else:
        tensor = tensor.transpose(0, 1)
    return tensor, samplerate
torchaudio.load = _patched_torchaudio_load

def _patched_torchaudio_save(filepath, src, sample_rate, **kwargs):
    if isinstance(src, torch.Tensor):
        src_np = src.detach().cpu().squeeze().numpy()
        if src_np.ndim > 1:
            src_np = src_np.T
    else:
        src_np = src
    sf.write(str(filepath), src_np, sample_rate)
torchaudio.save = _patched_torchaudio_save

# Configure paths
ROOT_DIR = Path(__file__).resolve().parent.parent.parent
COSYVOICE_DIR = ROOT_DIR / "CosyVoice"
NAVOIY_DIR = ROOT_DIR / "navoiy-tts"
PRETRAINED_DIR = ROOT_DIR / "pretrained_models"

# Add submodules to Python path
if str(COSYVOICE_DIR) not in sys.path:
    sys.path.insert(0, str(COSYVOICE_DIR))
if str(COSYVOICE_DIR / "third_party" / "Matcha-TTS") not in sys.path:
    sys.path.insert(0, str(COSYVOICE_DIR / "third_party" / "Matcha-TTS"))
if str(NAVOIY_DIR) not in sys.path:
    sys.path.insert(0, str(NAVOIY_DIR))

from hyperpyyaml import load_hyperpyyaml
try:
    from cosyvoice.cli.cosyvoice import CosyVoice2
    from cosyvoice.cli.frontend import CosyVoiceFrontEnd
    from cosyvoice.cli.model import CosyVoice2Model
    _COSYVOICE_IMPORT_ERROR: Optional[Exception] = None
except ImportError as _exc:  # Allows non-TTS tools & lightweight CI to import medialab cleanly
    CosyVoice2 = object  # type: ignore[assignment,misc]
    CosyVoiceFrontEnd = None  # type: ignore[assignment]
    CosyVoice2Model = None  # type: ignore[assignment]
    _COSYVOICE_IMPORT_ERROR = _exc
from src.uzbek_normalizer import UzbekNormalizer, normalize


_EMOTION_ALIASES: Dict[str, str] = {
    "neutral": "calm",
    "serious": "calm",
    "authoritative": "calm",
    "focused": "calm",
    "documentary": "calm",
    "curious": "surprised",
    "hook": "surprised",
    "wonder": "surprised",
    "energetic": "happy",
    "dynamic": "happy",
    "enthusiastic": "happy",
    "inspiring": "warm",
    "storytelling": "warm",
    "narrative": "warm",
    "friendly": "warm",
}

_ZERO_SHOT_MODES = {"zero_shot", "natural", "clone"}


def sampling_for_stability(stability: float) -> Tuple[float, int]:
    """Map emotion stability (0.25..0.55) to razor-sharp Uzbek nucleus sampling (top_p, top_k)."""
    s = max(0.20, min(0.60, float(stability)))
    # Higher stability tightens diction on calm/warm delivery; slightly wider nucleus keeps
    # curious/excited pitch lively while staying strictly within clean Uzbek phoneme mass.
    t = (0.55 - s) / 0.30
    t = max(0.0, min(1.0, t))
    top_p = round(0.68 + t * 0.07, 3)   # 0.68 (calm) -> 0.75 (excited/surprised)
    top_k = int(round(16 + t * 4))      # 16 (calm)   -> 20 (excited/surprised)
    return top_p, top_k


def apply_stutter_guard(
    weighted_scores: torch.Tensor,
    decoded_tokens: List[int],
    max_consec: int = 10,
    win_size: int = 20,
    max_win_repeats: int = 14,
) -> torch.Tensor:
    """Prevent infinite frozen/oscillating speech-token loops without breaking sustained vowels.

    Natural sustained vowels/sonorants repeat 2-5 frames at 25 Hz (80-200 ms). Penalizing
    short repeats forces glottal drops inside words; this guard only blocks true stuck loops.
    """
    n = len(decoded_tokens)
    if n == 0:
        return weighted_scores

    if n >= max_consec:
        last_tok = decoded_tokens[-1]
        if all(tok == last_tok for tok in decoded_tokens[-max_consec:]):
            weighted_scores[last_tok] = -float("inf")

    if n >= max_win_repeats:
        recent = decoded_tokens[-win_size:]
        counts: Dict[int, int] = {}
        for tok in recent:
            counts[tok] = counts.get(tok, 0) + 1
        for tok, count in counts.items():
            if count >= max_win_repeats:
                weighted_scores[tok] = -float("inf")
    return weighted_scores


def prepare_prosody_text(text: str) -> str:
    """Normalize Uzbek text while preserving expressive punctuation for prosody."""
    normalized = normalize(text, mode="infer")
    # Convert literary em-dash/en-dash pauses into comma phrasing CosyVoice respects cleanly
    normalized = re.sub(r"\s+[—–]\s+", ", ", normalized)
    normalized = re.sub(r"\s+([,.!?])", r"\1", normalized)
    normalized = re.sub(r"\s{2,}", " ", normalized).strip()
    return normalized


def split_prosody_chunks(text: str, max_chars: int = 85) -> List[str]:
    """Split Uzbek narration on natural sentence boundaries and balanced comma clauses."""
    cleaned = text.strip()
    if not cleaned:
        return []

    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", cleaned) if s.strip()]
    chunks: List[str] = []
    for sent in sentences:
        if len(sent) <= max_chars:
            chunks.append(sent)
            continue

        # Break long multi-clause sentences at commas while keeping >= 3-word phrases intact
        parts = [p.strip() for p in re.split(r"(?<=,)\s+", sent) if p.strip()]
        buf = ""
        for part in parts:
            candidate = f"{buf} {part}".strip() if buf else part
            if len(candidate) <= max_chars or len(buf.split()) < 3:
                buf = candidate
            else:
                chunks.append(buf)
                buf = part
        if buf:
            # Avoid leaving an orphaned 1-2 word tail chunk when possible
            if chunks and len(buf.split()) < 3 and (len(chunks[-1]) + len(buf) + 1) <= int(max_chars * 1.25):
                chunks[-1] = f"{chunks[-1]} {buf}".strip()
            else:
                chunks.append(buf)
    return chunks or [cleaned]


def _trim_chunk_silence(wav: torch.Tensor, sample_rate: int, rms_threshold: float) -> torch.Tensor:
    """Trim leading/trailing dead air & stray breath clicks via 20ms sliding RMS."""
    mono = wav.abs().mean(dim=0) if wav.shape[0] > 1 else wav[0]
    win = max(1, int(sample_rate * 0.02))
    step = max(1, int(sample_rate * 0.01))
    if mono.numel() <= win * 3:
        return wav

    peak = float(mono.max().item())
    if peak <= 1e-4:
        return wav
    eff_thr = min(rms_threshold, peak * 0.08)
    frames = mono.unfold(0, win, step)
    rms = torch.sqrt((frames ** 2).mean(dim=1) + 1e-12)
    active = rms > eff_thr

    # Require >= 2 adjacent active windows (~30 ms) so isolated boundary clicks still trim cleanly
    n_frames = int(active.numel())
    runs = [i for i in range(max(0, n_frames - 1)) if bool(active[i]) and bool(active[i + 1])]
    if not runs:
        runs = [i for i in range(n_frames) if bool(active[i])]
    if not runs:
        return wav

    pad_head = int(sample_rate * 0.018)
    pad_tail = int(sample_rate * 0.025)
    start = max(0, runs[0] * step - pad_head)
    end = min(wav.shape[-1], (runs[-1] + 2) * step + win + pad_tail)
    if end - start < int(sample_rate * 0.04):
        return wav
    return wav[:, start:end]


def polish_speech_chunk(
    audio: torch.Tensor,
    sample_rate: int = 24000,
    fade_ms: float = 10.0,
    trim_silence: bool = True,
    rms_threshold: float = 0.010,
) -> torch.Tensor:
    """Trim edge silence, remove DC offset, apply cosine fades, and guard against clipping."""
    wav = audio.detach().cpu().float()
    if wav.ndim == 1:
        wav = wav.unsqueeze(0)

    wav = wav - wav.mean(dim=-1, keepdim=True)
    if trim_silence and wav.shape[-1] > 0:
        wav = _trim_chunk_silence(wav, sample_rate=sample_rate, rms_threshold=rms_threshold)

    peak = float(wav.abs().max().item())
    if peak > 0.92:
        wav = wav * (0.92 / peak)

    fade_samples = min(int(sample_rate * (fade_ms / 1000.0)), wav.shape[-1] // 6)
    if fade_samples > 1:
        t = torch.linspace(0.0, math.pi / 2.0, fade_samples, dtype=wav.dtype)
        fade_in = torch.sin(t) ** 2
        fade_out = torch.cos(t) ** 2
        wav[:, :fade_samples] = wav[:, :fade_samples] * fade_in
        wav[:, -fade_samples:] = wav[:, -fade_samples:] * fade_out
    return wav


def _chunk_pause_seconds(chunk_text: str, base_pause: float) -> float:
    """Vary inter-chunk breath timing naturally by punctuation cue."""
    stripped = chunk_text.strip()
    if stripped.endswith(("?", "!")):
        return base_pause + 0.05
    if stripped.endswith(","):
        return max(0.06, base_pause * 0.55)
    return base_pause


def stitch_speech_chunks(
    chunks: List[torch.Tensor],
    sample_rate: int = 24000,
    pause_sec: float = 0.16,
    chunk_texts: Optional[List[str]] = None,
) -> torch.Tensor:
    """Concatenate polished sentence chunks with punctuation-aware breath pauses."""
    valid_pairs: List[Tuple[torch.Tensor, str]] = []
    for i, chunk in enumerate(chunks):
        if chunk.numel() > 0:
            c_text = chunk_texts[i] if (chunk_texts and i < len(chunk_texts)) else ""
            valid_pairs.append((polish_speech_chunk(chunk, sample_rate=sample_rate), c_text))

    if not valid_pairs:
        raise RuntimeError("No non-empty speech chunks to stitch.")
    if len(valid_pairs) == 1:
        return valid_pairs[0][0]

    joined: List[torch.Tensor] = []
    for idx, (chunk, _) in enumerate(valid_pairs):
        if idx > 0:
            prev_text = valid_pairs[idx - 1][1]
            p_sec = _chunk_pause_seconds(prev_text, pause_sec) if prev_text else pause_sec
            pause_samples = max(0, int(round(sample_rate * p_sec)))
            if pause_samples > 0:
                joined.append(torch.zeros((chunk.shape[0], pause_samples), dtype=chunk.dtype))
        joined.append(chunk)
    return torch.cat(joined, dim=1)


def unwrap_state_dict(value: Any) -> Any:
    """Recursively extracts the inner state dict from checkpoint containers."""
    if not isinstance(value, dict):
        return value
    for key in ("state_dict", "model", "llm"):
        nested = value.get(key)
        if isinstance(nested, dict):
            return unwrap_state_dict(nested)
    return value


class NavoiyVoice2(CosyVoice2):
    """
    Subclass of CosyVoice2 customized for Navoiy-TTS.
    Directly attaches Navoiy-TTS weights into the LLM without requiring
    the original Chinese/English llm.pt file.
    Runs seamlessly on CPU and Apple Silicon MPS.
    """

    def __init__(
        self,
        base_model_dir: str | Path,
        checkpoint_path: str | Path,
        device: Optional[str] = None,
    ):
        if _COSYVOICE_IMPORT_ERROR is not None:
            raise RuntimeError(
                "CosyVoice2 runtime is not installed/available under CosyVoice/. "
                f"Original import error: {_COSYVOICE_IMPORT_ERROR}"
            ) from _COSYVOICE_IMPORT_ERROR
        base_dir = Path(base_model_dir).resolve()
        ckpt_path = Path(checkpoint_path).resolve()
        self.model_dir = str(base_dir)
        self.fp16 = False

        hyper_yaml_path = base_dir / "cosyvoice2.yaml"
        if not hyper_yaml_path.exists():
            raise FileNotFoundError(f"{hyper_yaml_path} not found!")

        with open(hyper_yaml_path, "r", encoding="utf-8") as f:
            configs = load_hyperpyyaml(
                f,
                overrides={"qwen_pretrain_path": str(base_dir / "CosyVoice-BlankEN")},
            )

        spk2info_path = base_dir / "spk2info.pt"
        self.frontend = CosyVoiceFrontEnd(
            configs["get_tokenizer"],
            configs["feat_extractor"],
            str(base_dir / "campplus.onnx"),
            str(base_dir / "speech_tokenizer_v2.onnx"),
            str(spk2info_path) if spk2info_path.exists() else "",
            configs["allowed_special"],
        )
        self.sample_rate = configs["sample_rate"]

        # Optimize CPU threading for Apple Silicon M2
        if hasattr(torch, "set_num_threads"):
            torch.set_num_threads(8)

        # Determine compute device
        if device is None:
            self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        else:
            self.device = torch.device(device)

        logging.info(f"[NavoiyVoice2] Initializing model on {self.device}...")
        self.model = CosyVoice2Model(
            configs["llm"], configs["flow"], configs["hift"], fp16=False
        )

        # 1. Load Flow model
        flow_path = base_dir / "flow.pt"
        self.model.flow.load_state_dict(
            torch.load(flow_path, map_location=self.device, weights_only=False, mmap=True),
            strict=True,
        )
        self.model.flow.to(self.device).eval()

        # 2. Load HiFT vocoder
        hift_path = base_dir / "hift.pt"
        hift_dict = {
            k.replace("generator.", ""): v
            for k, v in torch.load(
                hift_path, map_location=self.device, weights_only=False, mmap=True
            ).items()
        }
        self.model.hift.load_state_dict(hift_dict, strict=True)
        self.model.hift.to(self.device).eval()

        # 3. Load Navoiy LLM checkpoint
        print(f"[NavoiyVoice2] Loading Navoiy-TTS weights: {ckpt_path.name}")
        state = torch.load(ckpt_path, map_location="cpu", weights_only=False, mmap=True)
        state = unwrap_state_dict(state)
        incompatible = self.model.llm.load_state_dict(state, strict=False)
        if incompatible.missing_keys:
            logging.warning(
                f"[NavoiyVoice2] {len(incompatible.missing_keys)} missing checkpoint keys"
            )
        if incompatible.unexpected_keys:
            logging.warning(
                f"[NavoiyVoice2] {len(incompatible.unexpected_keys)} unexpected checkpoint keys"
            )
        self.model.llm.to(self.device).eval()
        self.active_top_p: float = 0.71
        self.active_top_k: int = 18
        # Guard against frozen/oscillating stutter loops while letting natural sustained vowels flow seamlessly
        from cosyvoice.utils.common import nucleus_sampling

        engine_ref = self

        def robust_sampling(weighted_scores, decoded_tokens, sampling):
            apply_stutter_guard(weighted_scores, decoded_tokens)
            return nucleus_sampling(
                weighted_scores,
                top_p=engine_ref.active_top_p,
                top_k=engine_ref.active_top_k,
            )

        self.model.llm.sampling = robust_sampling
        self._install_speaker_feature_cache()
        print("[NavoiyVoice2] Model ready with stability-calibrated sampling & speaker cache.")

    def _install_speaker_feature_cache(self, max_entries: int = 8) -> None:
        """Cache extracted ONNX/Mel speaker features per (wav_path, mtime) to save ~1s/chunk."""
        fe = getattr(self, "frontend", None)
        if fe is None:
            return

        cache: Dict[Tuple[str, str, float], Any] = {}

        def _clone_cached(val: Any) -> Any:
            if isinstance(val, tuple):
                return tuple(t.clone() if isinstance(t, torch.Tensor) else t for t in val)
            return val.clone() if isinstance(val, torch.Tensor) else val

        def _make_cached(kind: str, orig_fn):
            def _wrapped(prompt_wav: str, *args, **kwargs):
                p = Path(prompt_wav).resolve()
                try:
                    mtime = p.stat().st_mtime
                except OSError:
                    mtime = 0.0
                key = (kind, str(p), mtime)
                val = cache.get(key)
                if val is None:
                    if len(cache) >= max_entries * 3:
                        cache.clear()
                    val = orig_fn(prompt_wav, *args, **kwargs)
                    cache[key] = _clone_cached(val)
                return _clone_cached(val)

            return _wrapped

        fe._extract_speech_token = _make_cached("token", fe._extract_speech_token)
        fe._extract_speech_feat = _make_cached("feat", fe._extract_speech_feat)
        fe._extract_spk_embedding = _make_cached("emb", fe._extract_spk_embedding)
        self._speaker_feature_cache = cache


class NavoiyTTSEngine:
    """High-level wrapper for Navoiy-TTS voice synthesis and cloning."""

    QC_SEEDS = [1986, 2024, 42, 100, 777, 314, 555]

    def __init__(
        self,
        base_model_dir: Optional[str | Path] = None,
        checkpoint_path: Optional[str | Path] = None,
        emotions_file: Optional[str | Path] = None,
        seed: int = 2026,
    ):
        base_dir = (
            Path(base_model_dir)
            if base_model_dir
            else PRETRAINED_DIR / "CosyVoice2-0.5B"
        )
        ckpt_path = (
            Path(checkpoint_path)
            if checkpoint_path
            else PRETRAINED_DIR / "navoiy-tts" / "emotion_600h_joint.pt"
        )
        emo_path = (
            Path(emotions_file)
            if emotions_file
            else NAVOIY_DIR / "emotions_40h.json"
        )

        self.emotions, self.emotion_lookup = self._load_emotions(emo_path)
        self.seed = seed
        self._set_seed(seed)

        self.model = NavoiyVoice2(
            base_model_dir=base_dir,
            checkpoint_path=ckpt_path,
        )

    def _set_seed(self, seed: int):
        random.seed(seed)
        torch.manual_seed(seed)
        if torch.cuda.is_available():
            torch.cuda.manual_seed_all(seed)

    @staticmethod
    def _load_emotions(path: Path) -> Tuple[List[dict], Dict[str, dict]]:
        if not path.exists():
            return [], {}
        entries = json.loads(path.read_text(encoding="utf-8"))
        lookup: Dict[str, dict] = {}
        for entry in entries:
            lookup[entry["uz"].lower()] = entry
            for tag in entry["tag"].replace("[", " ").replace("]", " ").split():
                lookup[tag.lower()] = entry
        return entries, lookup

    def get_emotion_spec(self, emotion: str) -> Tuple[str, float, str]:
        """Resolve an emotion preset or alias into (instruct_with_eop, stability, canonical_key)."""
        raw = (emotion or "calm").strip()
        key = raw.lower().strip("[]")
        if "<|endofprompt|>" in raw or len(key.split()) > 3:
            instruct = raw if raw.endswith("<|endofprompt|>") else f"{raw}<|endofprompt|>"
            return instruct, 0.42, "custom"

        canonical = _EMOTION_ALIASES.get(key, key)
        entry = self.emotion_lookup.get(canonical) or self.emotion_lookup.get(key)
        if entry:
            stability = float(entry.get("stability", 0.45))
            # Slightly soften stability for curious hooks so pitch remains controlled yet inquiring
            if key in ("curious", "hook", "wonder"):
                stability = 0.34
            return entry["instruct"].strip() + "<|endofprompt|>", stability, canonical

        return (
            "Speak in a calm, steady, neutral voice with even pacing and relaxed intonation.<|endofprompt|>",
            0.55,
            "calm",
        )

    def get_instruction(self, emotion: str) -> str:
        instruct, _, _ = self.get_emotion_spec(emotion)
        return instruct

    def synthesize(
        self,
        text: str,
        speaker_wav: str | Path,
        output_path: str | Path,
        emotion: str = "calm",
        speed: float = 1.0,
        seed: Optional[int] = None,
        prompt_text: Optional[str] = None,
        mode: str = "auto",
        inter_sentence_pause: float = 0.16,
    ) -> Path:
        out_file = Path(output_path)
        out_file.parent.mkdir(parents=True, exist_ok=True)

        eff_seed = seed if seed is not None else self.seed
        self._set_seed(eff_seed)

        norm_text = prepare_prosody_text(text)
        text_chunks = split_prosody_chunks(norm_text)
        resolved_wav = str(Path(speaker_wav).resolve())

        emo_key = (emotion or "calm").lower().strip("[]")
        use_zero_shot = bool(
            prompt_text
            and prompt_text.strip()
            and (mode == "zero_shot" or emo_key in _ZERO_SHOT_MODES)
        )

        if use_zero_shot:
            norm_prompt = prepare_prosody_text(prompt_text)
            top_p, top_k = sampling_for_stability(0.45)
            label = "zero_shot"
        else:
            instruction, stability, canonical = self.get_emotion_spec(emotion)
            top_p, top_k = sampling_for_stability(stability)
            label = f"{emotion}->{canonical}, top_p={top_p}, top_k={top_k}"

        if hasattr(self.model, "active_top_p"):
            self.model.active_top_p = top_p
            self.model.active_top_k = top_k

        sentence_audios: List[torch.Tensor] = []
        with torch.inference_mode():
            print(f"[NavoiyTTS] Synthesizing ({label}, chunks={len(text_chunks)}): '{norm_text}'")
            for chunk_text in text_chunks:
                sub_chunks: List[torch.Tensor] = []
                if use_zero_shot:
                    iterator = self.model.inference_zero_shot(
                        tts_text=chunk_text,
                        prompt_text=norm_prompt,
                        prompt_wav=resolved_wav,
                        stream=False,
                        speed=speed,
                        text_frontend=False,
                    )
                else:
                    iterator = self.model.inference_instruct2(
                        tts_text=chunk_text,
                        instruct_text=instruction,
                        prompt_wav=resolved_wav,
                        stream=False,
                        speed=speed,
                        text_frontend=False,
                    )
                for result in iterator:
                    sub_chunks.append(result["tts_speech"].detach().cpu())
                if sub_chunks:
                    sentence_audios.append(torch.cat(sub_chunks, dim=1))

        if not sentence_audios:
            raise RuntimeError("Navoiy model produced no audio.")

        audio = stitch_speech_chunks(
            sentence_audios,
            sample_rate=self.model.sample_rate,
            pause_sec=inter_sentence_pause,
            chunk_texts=text_chunks,
        )
        torchaudio.save(str(out_file), audio, self.model.sample_rate)
        duration = audio.shape[-1] / self.model.sample_rate
        print(f"[NavoiyTTS] Output: {out_file.name} ({duration:.2f}s)")
        return out_file

    def synthesize_with_qc(
        self,
        text: str,
        speaker_wav: str | Path,
        output_path: str | Path,
        *,
        caption_text: Optional[str] = None,
        segment_start: float = 0.0,
        emotion: str = "calm",
        speed: float = 1.0,
        seed: Optional[int] = None,
        prompt_text: Optional[str] = None,
        overwrite: bool = False,
        use_whisper: bool = True,
        min_gap_sec: float = 0.45,
        seeds: Optional[List[int]] = None,
    ) -> Tuple[Path, List[Any], str, float]:
        """Synthesize Uzbek speech with multi-seed Whisper & internal-silence QC retries."""
        from src.animation.word_aligner import WordAligner
        from src.audio_mixer import AudioMixer

        out_file = Path(output_path)
        pool = list(seeds or self.QC_SEEDS)
        candidate_seeds = ([int(seed)] if seed is not None else []) + [
            s for s in pool if s != seed
        ]
        if not candidate_seeds:
            candidate_seeds = [self.seed]

        need_synth = overwrite or not out_file.exists()
        cap_text = caption_text if caption_text is not None else text
        norm_text = prepare_prosody_text(text)
        words: List[Any] = []
        transcript = ""
        speech_dur = 0.0

        best_score = -1
        best_result: Optional[Tuple[List[Any], str, float]] = None
        best_backup: Optional[Path] = None

        try:
            for attempt_idx, try_seed in enumerate(candidate_seeds):
                if need_synth or attempt_idx > 0:
                    self.synthesize(
                        text=text,
                        speaker_wav=speaker_wav,
                        output_path=out_file,
                        emotion=emotion,
                        speed=speed,
                        seed=try_seed,
                        prompt_text=prompt_text,
                    )

                raw_data, sr = sf.read(str(out_file))
                trimmed = AudioMixer.trim_silence(raw_data, sr)
                speech_dur = len(trimmed) / float(sr)
                internal_gaps = AudioMixer.find_internal_gaps(
                    trimmed, sr, min_gap_sec=min_gap_sec
                )

                t0 = round(segment_start, 3)
                words, transcript = WordAligner.align_segment(
                    out_file,
                    canonical_text=cap_text,
                    segment_start=t0,
                    segment_end=t0 + speech_dur,
                    use_whisper=use_whisper,
                )

                if internal_gaps:
                    if best_score < 0:
                        best_score = 0
                        best_result = (words, transcript, speech_dur)
                    print(
                        f"[NavoiyTTS] QC retry ({out_file.name}, seed={try_seed}): "
                        f"Abnormal internal silence gap detected: {internal_gaps}"
                    )
                    need_synth = True
                    continue
                if not use_whisper or not transcript:
                    best_score = 2
                    best_result = (words, transcript, speech_dur)
                    break
                ok, msg = WordAligner.check_uzbek_qc(transcript, expected_text=norm_text)
                if ok:
                    print(
                        f"[NavoiyTTS] Whisper QC OK ({out_file.name}, seed={try_seed}): {transcript}"
                    )
                    best_score = 2
                    best_result = (words, transcript, speech_dur)
                    break

                # No internal silence gap; preserve cleanest fallback in case later seeds have gaps
                if best_score < 1:
                    best_score = 1
                    best_result = (words, transcript, speech_dur)
                    if len(candidate_seeds) > attempt_idx + 1 and out_file.exists():
                        import shutil

                        best_backup = out_file.with_suffix(".qc_best.wav")
                        shutil.copy2(out_file, best_backup)
                print(f"[NavoiyTTS] QC retry ({out_file.name}, seed={try_seed}): {msg}")
                need_synth = True
            else:
                print(
                    f"[NavoiyTTS] QC warning ({out_file.name}): exhausted {len(candidate_seeds)} seeds; "
                    "retaining cleanest attempt."
                )
                if best_score == 1 and best_backup and best_backup.exists() and best_result is not None:
                    import shutil

                    shutil.copy2(best_backup, out_file)
                    words, transcript, speech_dur = best_result
        finally:
            if best_backup is not None:
                best_backup.unlink(missing_ok=True)

        return out_file, words, transcript, speech_dur

    def generate_all_segments(
        self,
        segments_data: list,
        speaker_wav: str | Path,
        out_dir: str | Path,
        emotion: str = "calm",
        speed: float = 1.0,
        overwrite: bool = False,
        prompt_text: Optional[str] = None,
        qc_check: bool = True,
        use_whisper: bool = True,
    ) -> List[Tuple[float, float, Path]]:
        target_dir = Path(out_dir)
        target_dir.mkdir(parents=True, exist_ok=True)
        results = []
        for i, item in enumerate(segments_data):
            seg_text = str(item.get("text", "")).strip()
            if not seg_text:
                print(f"[NavoiyTTS] Warning: Skipping empty segment {i}.")
                continue
            out_file = target_dir / f"navoiy_seg_{i}.wav"
            seg_speed = float(item.get("speed", speed))
            seg_seed = item.get("seed", None)
            seg_emotion = item.get("emotion", emotion)

            if qc_check:
                self.synthesize_with_qc(
                    text=seg_text,
                    speaker_wav=speaker_wav,
                    output_path=out_file,
                    segment_start=float(item.get("start", 0.0)),
                    emotion=seg_emotion,
                    speed=seg_speed,
                    seed=seg_seed,
                    prompt_text=prompt_text,
                    overwrite=overwrite,
                    use_whisper=use_whisper,
                )
            elif not out_file.exists() or overwrite:
                self.synthesize(
                    text=seg_text,
                    speaker_wav=speaker_wav,
                    output_path=out_file,
                    emotion=seg_emotion,
                    speed=seg_speed,
                    seed=seg_seed,
                    prompt_text=prompt_text,
                )
            else:
                print(f"[NavoiyTTS] Using existing clean segment: {out_file.name}")
            results.append((item["start"], item["end"], out_file))
        return results
