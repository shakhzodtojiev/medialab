#!/usr/bin/env python3
"""
Uzbek-native speech recognition & TTS intelligibility scoring.

Vanilla OpenAI Whisper (tiny/base/medium) cannot read Uzbek reliably: on a perfectly clean
Navoiy-TTS clip "Va barcha qon tomirlari yopiladi." Whisper-medium returns
"va barche kontomr lari o ple de". A QC loop built on it can neither prove a take is good
nor catch a mispronounced or dropped word.

This module uses an Uzbek fine-tuned Whisper (navai-uz/whisper-small-uzbek, Apache-2.0,
WER 9.6% Common Voice / 11.8% USC) to:
  * transcribe Uzbek speech (`UzbekASR.transcribe`)
  * score a synthesized take against the text it should say (`UzbekASR.score`: CER/WER,
    missing / extra words)
  * flag unnatural mid-phrase pauses that make TTS sound robotic (`find_unnatural_pauses`)
"""

from __future__ import annotations

import os
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional, Sequence, Tuple

import numpy as np

ROOT_DIR = Path(__file__).resolve().parents[2]
DEFAULT_LOCAL_MODEL = ROOT_DIR / "pretrained_models" / "whisper-small-uzbek"
DEFAULT_HF_MODEL = "navai-uz/whisper-small-uzbek"

_APOS_RE = re.compile(r"[ʻʼ‘’`´′‵՚＇ʽ]")


def normalize_for_scoring(text: str) -> str:
    """Canonical lowercase Latin Uzbek for ASR comparison.

    Apostrophes are dropped: ASR models write oʻ/o'/o inconsistently, so keeping them would
    count spelling noise as pronunciation errors. Numbers are expanded to words the same way
    the TTS front-end reads them.
    """
    from src.voice.uzbek_normalizer import cyrillic_to_latin, normalize

    t = _APOS_RE.sub("'", text or "")
    if re.search(r"[Ѐ-ӿ]", t):
        t = cyrillic_to_latin(t)
    try:
        t = normalize(t, mode="infer")
    except Exception:
        pass
    t = t.lower().replace("'", "")
    t = re.sub(r"[^a-z0-9 ]+", " ", t)
    return re.sub(r"\s+", " ", t).strip()


def _levenshtein(a: Sequence, b: Sequence) -> int:
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i] + [0] * len(b)
        for j, cb in enumerate(b, 1):
            cur[j] = min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb))
        prev = cur
    return prev[-1]


def error_rates(reference: str, hypothesis: str) -> Tuple[float, float]:
    """(CER, WER) of hypothesis vs reference after Uzbek scoring normalization."""
    ref = normalize_for_scoring(reference)
    hyp = normalize_for_scoring(hypothesis)
    if not ref:
        return (0.0 if not hyp else 1.0), (0.0 if not hyp else 1.0)
    cer = _levenshtein(ref.replace(" ", ""), hyp.replace(" ", "")) / max(1, len(ref.replace(" ", "")))
    wer = _levenshtein(ref.split(), hyp.split()) / max(1, len(ref.split()))
    return round(cer, 4), round(wer, 4)


def word_diff(reference: str, hypothesis: str) -> Tuple[List[str], List[str]]:
    """Words of the reference not heard, and words heard that were not in the reference."""
    ref = normalize_for_scoring(reference).split()
    hyp = normalize_for_scoring(hypothesis).split()
    # ASR sometimes splits one long word ("rezekto skop") or joins two: compare against
    # concatenations of up to 3 adjacent words on the other side before calling it missing.
    def joins(words: List[str]) -> set:
        return {"".join(words[i : i + n]) for n in (1, 2, 3) for i in range(len(words) - n + 1)}

    hyp_j, ref_j = joins(hyp), joins(ref)
    run_together = {k for n in (2, 3) for i in range(len(ref) - n + 1) if "".join(ref[i : i + n]) in hyp
                    for k in range(i, i + n)}  # "Nyu-York" heard as "nyuyork"
    missing = [w for k, w in enumerate(ref) if w not in hyp_j and k not in run_together]
    extra = [w for w in hyp if w not in ref_j and not any(w in r for r in ref)]
    return missing, extra


@dataclass
class PauseFinding:
    at_sec: float
    dur_sec: float


def _frame_rms(audio: np.ndarray, sr: int, win_s: float = 0.02, hop_s: float = 0.01) -> np.ndarray:
    win, hop = max(1, int(sr * win_s)), max(1, int(sr * hop_s))
    if len(audio) < win:
        return np.zeros(0)
    n = 1 + (len(audio) - win) // hop
    idx = np.arange(win)[None, :] + hop * np.arange(n)[:, None]
    return np.sqrt(np.mean(audio[idx] ** 2, axis=1))


def find_internal_pauses(audio: np.ndarray, sr: int, min_pause_sec: float = 0.30) -> List[PauseFinding]:
    """Silences >= min_pause_sec strictly inside the spoken region.

    0.30 s is above the longest stop-consonant closure / geminate (~0.15-0.25 s) in
    natural Uzbek, so what remains is a real phrasing pause.
    """
    x = audio if audio.ndim == 1 else audio.mean(axis=1)
    rms = _frame_rms(x.astype(np.float64), sr)
    if rms.size == 0 or rms.max() <= 1e-5:
        return []
    active = rms > max(0.006, 0.04 * rms.max())
    idx = np.where(active)[0]
    if idx.size == 0:
        return []
    out: List[PauseFinding] = []
    run_start: Optional[int] = None
    for k in range(int(idx[0]), int(idx[-1]) + 1):
        if not active[k]:
            run_start = k if run_start is None else run_start
        elif run_start is not None:
            dur = (k - run_start) * 0.01
            if dur >= min_pause_sec:
                out.append(PauseFinding(round(run_start * 0.01, 2), round(dur, 2)))
            run_start = None
    return out


def allowed_pause_count(text: str) -> int:
    """Phrasing pauses the punctuation licenses (commas, dashes, colons, inner sentence ends)."""
    t = (text or "").strip()
    inner = re.sub(r"[.!?…]+\s*$", "", t)
    return len(re.findall(r"[,;:—–]|[.!?…](?=\s)", inner))


def find_unnatural_pauses(audio: np.ndarray, sr: int, text: str, min_pause_sec: float = 0.30) -> List[PauseFinding]:
    """Pauses beyond what the punctuation licenses (longest licensed ones are forgiven)."""
    pauses = find_internal_pauses(audio, sr, min_pause_sec=min_pause_sec)
    allowed = allowed_pause_count(text)
    if len(pauses) <= allowed:
        return []
    # Licensed pauses are the longest ones (comma breaths); the shorter extras are the defects
    ranked = sorted(pauses, key=lambda p: p.dur_sec, reverse=True)
    return sorted(ranked[allowed:], key=lambda p: p.at_sec)


def count_syllables(text: str) -> int:
    """Uzbek syllables = vowels (a e i o u o'), after the same normalization as scoring."""
    return len(re.findall(r"[aeiou]", normalize_for_scoring(text)))


def articulation_rate(audio: np.ndarray, sr: int, text: str, max_gap_sec: float = 0.12) -> float:
    """Syllables per second of actual speech (pauses >= max_gap_sec excluded).

    This is the tempo a listener perceives, independent of how long the commas/full stops
    breathe, so segments of different length and punctuation can be matched to one pace.
    """
    x = audio if audio.ndim == 1 else audio.mean(axis=1)
    rms = _frame_rms(x.astype(np.float64), sr)
    if rms.size == 0 or rms.max() <= 1e-5:
        return 0.0
    active = rms > max(0.006, 0.04 * rms.max())
    idx = np.where(active)[0]
    if idx.size == 0:
        return 0.0
    active = active[idx[0] : idx[-1] + 1]
    limit = int(round(max_gap_sec / 0.01))
    voiced, run = 0, 0
    for a in active:
        if a:
            voiced += 1 + (run if run < limit else 0)
            run = 0
        else:
            run += 1
    dur = voiced * 0.01
    return count_syllables(text) / dur if dur > 0 else 0.0


@dataclass
class AsrScore:
    transcript: str
    cer: float
    wer: float
    missing_words: List[str] = field(default_factory=list)
    extra_words: List[str] = field(default_factory=list)

    @property
    def intelligible(self) -> bool:
        return self.cer <= 0.12 and not self.missing_words


def judge_device() -> str:
    """Where the recognisers run: MEDIALAB_ASR_DEVICE (cpu|mps|cuda) or the GPU when there is one. On an M2 the GPU wrote
    the same text in two thirds of the time (2026-12-28)."""
    import torch

    want = os.environ.get("MEDIALAB_ASR_DEVICE", "auto").strip().lower()
    if want in ("cpu", "mps", "cuda"):
        return want
    return "cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu"


class UzbekASR:
    """Lazy, process-wide cached Uzbek Whisper (transformers), on the GPU when there is one."""

    _model = None
    _processor = None
    _model_id: Optional[str] = None

    def __init__(self, model: Optional[str | Path] = None):
        from src.core.model_settings import model_for

        chosen = model_for("uzbek_asr", str(model) if model else None)  # slot "uzbek_asr"
        if chosen == "auto":
            chosen = str(DEFAULT_LOCAL_MODEL) if (DEFAULT_LOCAL_MODEL / "model.safetensors").exists() else DEFAULT_HF_MODEL
        elif not Path(chosen).is_absolute() and (ROOT_DIR / chosen).exists():
            chosen = str(ROOT_DIR / chosen)
        self.model_ref = chosen

    def _load(self):
        cls = type(self)
        if cls._model is None or cls._model_id != self.model_ref:
            from transformers import WhisperForConditionalGeneration, WhisperProcessor

            cls._processor = WhisperProcessor.from_pretrained(self.model_ref)
            cls._model = WhisperForConditionalGeneration.from_pretrained(self.model_ref).eval()
            cls._model.to(judge_device())
            cls._model_id = self.model_ref
        return cls._processor, cls._model

    @classmethod
    def unload(cls) -> None:
        cls._model = None
        cls._processor = None
        cls._model_id = None

    @staticmethod
    def _load_audio_16k(audio: str | Path | np.ndarray, sr: Optional[int] = None) -> np.ndarray:
        import scipy.signal
        import soundfile as sf

        if isinstance(audio, (str, Path)):
            data, sr = sf.read(str(audio))
        else:
            data = np.asarray(audio)
            if sr is None:
                raise ValueError("sr is required when passing a raw array")
        if data.ndim > 1:
            data = data.mean(axis=1)
        if sr != 16000:
            from math import gcd

            g = gcd(16000, int(sr))
            data = scipy.signal.resample_poly(data, 16000 // g, int(sr) // g)
        return data.astype(np.float32)

    def transcribe(self, audio: str | Path | np.ndarray, sr: Optional[int] = None, num_beams: int = 1) -> str:
        import torch

        processor, model = self._load()
        wav = self._load_audio_16k(audio, sr)
        pieces: List[str] = []
        step = 16000 * 28  # Whisper context is 30 s
        for off in range(0, max(1, len(wav)), step):
            chunk = wav[off : off + step]
            if len(chunk) < 1600:
                continue
            # without silence around it Whisper may drop the first words of a take that starts at once
            chunk = np.pad(chunk, int(16000 * 0.3))
            feats = processor(chunk, sampling_rate=16000, return_tensors="pt").input_features
            with torch.inference_mode():
                ids = model.generate(
                    feats.to(model.device), language="uz", task="transcribe", num_beams=num_beams, max_new_tokens=220
                )
            pieces.append(processor.batch_decode(ids, skip_special_tokens=True)[0].strip())
        return " ".join(p for p in pieces if p).strip()

    def score(self, audio: str | Path | np.ndarray, expected_text: str, sr: Optional[int] = None) -> AsrScore:
        transcript = self.transcribe(audio, sr=sr)
        cer, wer = error_rates(expected_text, transcript)
        missing, extra = word_diff(expected_text, transcript)
        return AsrScore(transcript, cer, wer, missing, extra)
