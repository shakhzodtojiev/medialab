"""
Word-level timestamp aligner & Whisper QC auditor for Uzbek narration.
Extracts millisecond-accurate word timing via OpenAI Whisper (when enabled)
and aligns canonical Uzbek script words for kinetic Reels/Shorts captions.
"""

from __future__ import annotations

import math
import re
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


@dataclass
class WordTiming:
    """Single spoken word anchored on the master video timeline."""

    word: str
    start: float
    end: float

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


# Foreign script leak detector (Rule 6: zero Chinese, Arabic, Cyrillic, Hebrew, Hangul, Indic, Georgian, Greek, replacement glyphs, etc.)
_FOREIGN_SCRIPT_RE = re.compile(
    r"["
    r"\u0300-\u036F"  # Combining Diacritical Marks
    r"\u0370-\u03FF"  # Greek & Coptic
    r"\u0400-\u04FF"  # Cyrillic
    r"\u0590-\u05FF"  # Hebrew
    r"\u0600-\u06FF"  # Arabic
    r"\u0900-\u0DFF"  # Indic scripts
    r"\u0E00-\u0FFF"  # Thai, Lao, Tibetan
    r"\u1000-\u10FF"  # Myanmar & Georgian
    r"\u1200-\u167F"  # Ethiopic, Cherokee, Canadian Aboriginal
    r"\u1D00-\u1DBF"  # Phonetic Extensions
    r"\u1E00-\u1FFF"  # Latin Extended Additional (e.g. Ḱ, ṁ) & Greek Extended
    r"\u3040-\u30FF"  # Hiragana & Katakana
    r"\u4E00-\u9FFF"  # CJK Unified Ideographs
    r"\uAC00-\uD7AF"  # Hangul
    r"\uFFFD"         # Unicode replacement character
    r"]"
)


_ALGEBRA_CORRUPTION_RE = re.compile(
    r"\b(?:alg|elg|olg)[a-z'ʻ’]*?(?:bl|pl|vl)[a-z'ʻ’]*|\bal[jg]e[pb]l[a-z'ʻ’]*|\bal[jz]ebr?[a-z'ʻ’]*",
    re.IGNORECASE,
)


class WordAligner:
    """Aligns canonical Uzbek text tokens to audio segment durations."""

    _cached_model: Any = None
    _cached_size: Optional[str] = None

    @classmethod
    def _get_whisper(cls, model_size: Optional[str] = None) -> Any:
        import whisper

        from src.model_settings import model_for

        model_size = model_for("aligner", model_size)  # slot "aligner" (default: base)
        if cls._cached_model is None or cls._cached_size != model_size:
            # CPU avoids MPS float64 DTW limitations during word_timestamps=True
            cls._cached_model = whisper.load_model(model_size, device="cpu")
            cls._cached_size = model_size
        return cls._cached_model

    @classmethod
    def unload(cls) -> None:
        """Release cached Whisper weights to free RAM before Remotion rendering."""
        cls._cached_model = None
        cls._cached_size = None

    @staticmethod
    def check_uzbek_qc(transcript: str, expected_text: Optional[str] = None) -> Tuple[bool, str]:
        """Verifies Whisper transcription is intelligible Latin speech with zero foreign/phonetic leaks."""
        if _FOREIGN_SCRIPT_RE.search(transcript):
            return False, f"Foreign script leak detected in transcript: {transcript!r}"
        ascii_words = re.findall(r"[A-Za-z0-9]+", transcript)
        if transcript.strip() and not ascii_words:
            return False, f"Unintelligible non-Latin transcript: {transcript!r}"
        if expected_text and re.search(r"\balgebra", expected_text, re.IGNORECASE):
            if _ALGEBRA_CORRUPTION_RE.search(transcript):
                return False, f"Phonetic /l/ or /j/ substitution in 'algebra': {transcript!r}"
        return True, "OK"

    @staticmethod
    def proportional_align(
        text: str,
        segment_start: float,
        segment_end: float,
    ) -> List[WordTiming]:
        """Distributes words proportionally by syllable/character weight across [start, end]."""
        tokens = [w for w in text.strip().split() if w]
        if not tokens:
            return []
        dur = max(0.2, segment_end - segment_start)
        weights = [max(2.0, float(len(re.sub(r"[^\w]", "", w))) + 1.0) for w in tokens]
        total_w = sum(weights)

        out: List[WordTiming] = []
        cursor = segment_start
        for w, wt in zip(tokens, weights):
            w_dur = dur * (wt / total_w)
            out.append(
                WordTiming(
                    word=w,
                    start=round(cursor, 3),
                    end=round(cursor + w_dur, 3),
                )
            )
            cursor += w_dur
        return out

    @classmethod
    def align_segment(
        cls,
        audio_path: str | Path,
        canonical_text: str,
        segment_start: float,
        segment_end: float,
        use_whisper: bool = True,
        whisper_model: Optional[str] = None,
        language: Optional[str] = "uz",
    ) -> Tuple[List[WordTiming], str]:
        """
        Extracts word timestamps via Whisper and projects them onto canonical Uzbek words.
        Returns (word_timings, whisper_transcript).
        """
        if not use_whisper:
            return cls.proportional_align(canonical_text, segment_start, segment_end), ""

        model = cls._get_whisper(whisper_model)
        result = model.transcribe(
            str(Path(audio_path).resolve()),
            language=language,
            fp16=False,
            temperature=0.0,
            condition_on_previous_text=False,
            word_timestamps=True,
            verbose=False,
        )
        transcript = (result.get("text") or "").strip()

        whisper_words: List[Tuple[float, float]] = []
        for seg in result.get("segments", []):
            for wd in seg.get("words", []) or []:
                ws = float(wd.get("start", 0.0))
                we = float(wd.get("end", ws + 0.15))
                if we > ws:
                    whisper_words.append((ws, we))

        tokens = [w for w in canonical_text.strip().split() if w]
        if not tokens:
            return [], transcript

        # If Whisper detected roughly matching word count, interpolate timings smoothly
        if len(whisper_words) >= max(2, len(tokens) // 2):
            dur = max(0.2, segment_end - segment_start)
            raw_end = max(whisper_words[-1][1], 0.2)
            scale = dur / raw_end

            aligned: List[WordTiming] = []
            for idx, tok in enumerate(tokens):
                # Map canonical word index onto Whisper word index space
                pos = (idx / max(1, len(tokens))) * len(whisper_words)
                lo = min(len(whisper_words) - 1, int(pos))
                hi = max(
                    lo,
                    min(
                        len(whisper_words) - 1,
                        math.ceil(((idx + 1) / max(1, len(tokens))) * len(whisper_words)) - 1,
                    ),
                )
                t0 = segment_start + whisper_words[lo][0] * scale
                t1 = segment_start + whisper_words[hi][1] * scale
                if t1 <= t0:
                    t1 = t0 + (dur / len(tokens))
                aligned.append(WordTiming(word=tok, start=round(t0, 3), end=round(t1, 3)))
            return aligned, transcript

        return cls.proportional_align(canonical_text, segment_start, segment_end), transcript
