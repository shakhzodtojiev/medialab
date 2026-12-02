#!/usr/bin/env python3
"""
Linguistics & Subtitles Engine for Medialab Super App.
Provides comprehensive text normalization, phonetic subword tuning for Qwen2,
and SRT/VTT subtitle serialization and card plate layout calculation.
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

ROOT_DIR = Path(__file__).resolve().parent.parent

from src.manifest import SpeechSegment, SubtitleCard
from src.subtitle_cards import SubtitleCardRenderer
from src.uzbek_normalizer import UzbekNormalizer


def _format_timestamp(seconds: float, separator: str = ",") -> str:
    """Formats seconds into HH:MM:SS,mmm or HH:MM:SS.mmm without ms overflow."""
    total_ms = max(0, int(round(seconds * 1000)))
    hrs, rem_ms = divmod(total_ms, 3_600_000)
    mins, rem_ms = divmod(rem_ms, 60_000)
    secs, millis = divmod(rem_ms, 1000)
    return f"{hrs:02d}:{mins:02d}:{secs:02d}{separator}{millis:03d}"


class LinguisticsEngine:
    """Comprehensive Uzbek language, orthoepy, and subtitle engine."""

    @staticmethod
    def normalize(text: str) -> str:
        """
        Normalizes Uzbek text: expands numbers, ordinals, percentages, dates,
        fixes Cyrillic/Latin apostrophes, and tunes specialized phonetic subwords.
        """
        return UzbekNormalizer.normalize(text)

    @staticmethod
    def apply_orthoepy(text: str) -> str:
        """Applies specialized phonetic subword tuning for Navoiy-TTS / CosyVoice2."""
        return UzbekNormalizer.apply_orthoepy(text)

    @staticmethod
    def export_srt(
        segments: List[SpeechSegment] | List[SubtitleCard] | List[Dict[str, Any]],
        output_path: str | Path,
    ) -> Path:
        """Exports speech segments or cards into standard SubRip (.srt) file."""
        out = Path(output_path).resolve()
        out.parent.mkdir(parents=True, exist_ok=True)

        lines: List[str] = []
        for i, seg in enumerate(segments, start=1):
            if isinstance(seg, SpeechSegment):
                start = seg.start
                end = seg.end
                text = seg.text.strip() or seg.source_text.strip()
            elif isinstance(seg, SubtitleCard):
                start = seg.start
                end = seg.end
                text = "\n".join(seg.lines)
            else:
                start = float(seg.get("start", 0.0))
                end = float(seg.get("end", 0.0))
                text = seg.get("text", "")

            lines.append(str(i))
            lines.append(f"{_format_timestamp(start, ',')} --> {_format_timestamp(end, ',')}")
            lines.append(text.strip())
            lines.append("")

        out.write_text("\n".join(lines), encoding="utf-8")
        print(f"[LinguisticsEngine] Exported SRT subtitles to: {out}")
        return out

    @staticmethod
    def export_vtt(
        segments: List[SpeechSegment] | List[SubtitleCard] | List[Dict[str, Any]],
        output_path: str | Path,
    ) -> Path:
        """Exports speech segments or cards into standard WebVTT (.vtt) file."""
        out = Path(output_path).resolve()
        out.parent.mkdir(parents=True, exist_ok=True)

        lines: List[str] = ["WEBVTT", ""]
        for i, seg in enumerate(segments, start=1):
            if isinstance(seg, SpeechSegment):
                start = seg.start
                end = seg.end
                text = seg.text.strip() or seg.source_text.strip()
            elif isinstance(seg, SubtitleCard):
                start = seg.start
                end = seg.end
                text = "\n".join(seg.lines)
            else:
                start = float(seg.get("start", 0.0))
                end = float(seg.get("end", 0.0))
                text = seg.get("text", "")

            lines.append(f"{_format_timestamp(start, '.')} --> {_format_timestamp(end, '.')}")
            lines.append(text.strip())
            lines.append("")

        out.write_text("\n".join(lines), encoding="utf-8")
        print(f"[LinguisticsEngine] Exported WebVTT subtitles to: {out}")
        return out
