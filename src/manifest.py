"""
Job & Translation Manifest System for Video Dubbing & Localization.
Provides structured data models for serializing, editing, and executing
translation projects for arbitrary video inputs.
"""

from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

ROOT_DIR = Path(__file__).resolve().parent.parent


@dataclass
class SpeechSegment:
    start: float
    end: float
    text: str
    speed: float = 1.0
    seed: int = 1986
    emotion: str = "calm"
    source_text: str = ""

    def to_dict(self) -> dict:
        d = {
            "start": round(self.start, 2),
            "end": round(self.end, 2),
            "text": self.text,
            "speed": self.speed,
            "seed": self.seed,
            "emotion": self.emotion,
        }
        if self.source_text:
            d["source_text"] = self.source_text
        return d

    @classmethod
    def from_dict(cls, data: dict) -> SpeechSegment:
        return cls(
            start=float(data["start"]),
            end=float(data["end"]),
            text=data.get("text", "").strip(),
            speed=float(data.get("speed", 1.0)),
            seed=int(data.get("seed", 1986)),
            emotion=data.get("emotion", "calm"),
            source_text=data.get("source_text", "").strip(),
        )


@dataclass
class SubtitleCard:
    start: float
    end: float
    lines: list[str]

    def to_dict(self) -> dict:
        return {
            "start": round(self.start, 2),
            "end": round(self.end, 2),
            "lines": self.lines,
        }

    @classmethod
    def from_dict(cls, data: dict | list | tuple) -> SubtitleCard:
        if isinstance(data, (list, tuple)):
            start = float(data[0])
            end = float(data[1])
            lines = data[2] if len(data) > 2 else []
            return cls(start=start, end=end, lines=lines)
        return cls(
            start=float(data["start"]),
            end=float(data["end"]),
            lines=data.get("lines", []),
        )


@dataclass
class JobManifest:
    name: str
    input_video: str
    speaker: str = "donolik_sari"
    default_emotion: str = "calm"
    clean_watermark: bool = False
    watermark_bbox: Optional[list[int]] = None
    watermark_mask: Optional[str] = None
    layout: Optional[Dict[str, Any]] = None
    thumbnail: Optional[Dict[str, Any]] = None
    speech_segments: List[SpeechSegment] = field(default_factory=list)
    subtitle_cards: List[SubtitleCard] = field(default_factory=list)
    # Optional per-job model choice (None = active engine from env / data/config/models.json)
    tts_engine: Optional[str] = None
    tts_voice: Optional[str] = None

    @property
    def resolved_input_video(self) -> Path:
        p = Path(self.input_video)
        if not p.is_absolute():
            return ROOT_DIR / p
        return p

    def to_dict(self) -> dict:
        res: Dict[str, Any] = {
            "name": self.name,
            "input_video": self.input_video,
            "speaker": self.speaker,
            "default_emotion": self.default_emotion,
            "clean_watermark": self.clean_watermark,
        }
        if self.watermark_bbox:
            res["watermark_bbox"] = self.watermark_bbox
        if self.watermark_mask:
            res["watermark_mask"] = self.watermark_mask
        if self.layout:
            res["layout"] = self.layout
        if self.thumbnail:
            res["thumbnail"] = self.thumbnail
        if self.tts_engine:
            res["tts_engine"] = self.tts_engine
        if self.tts_voice:
            res["tts_voice"] = self.tts_voice
        res["speech_segments"] = [s.to_dict() for s in self.speech_segments]
        res["subtitle_cards"] = [c.to_dict() for c in self.subtitle_cards]
        return res

    def save(self, output_path: str | Path) -> Path:
        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(self.to_dict(), f, indent=2, ensure_ascii=False)
        return path

    @classmethod
    def load(cls, manifest_path: str | Path) -> JobManifest:
        path = Path(manifest_path)
        if not path.is_absolute():
            path = ROOT_DIR / path
        if not path.exists():
            raise FileNotFoundError(f"Job manifest not found at: {path}")

        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)

        speech_segments = [SpeechSegment.from_dict(s) for s in data.get("speech_segments", [])]
        subtitle_cards = [SubtitleCard.from_dict(c) for c in data.get("subtitle_cards", [])]

        return cls(
            name=data.get("name", path.stem),
            input_video=data.get("input_video", "data/input/why_algorithms.mp4"),
            speaker=data.get("speaker", "donolik_sari"),
            default_emotion=data.get("default_emotion", "calm"),
            clean_watermark=bool(data.get("clean_watermark", False)),
            watermark_bbox=data.get("watermark_bbox"),
            watermark_mask=data.get("watermark_mask"),
            layout=data.get("layout"),
            thumbnail=data.get("thumbnail"),
            speech_segments=speech_segments,
            subtitle_cards=subtitle_cards,
            tts_engine=data.get("tts_engine"),
            tts_voice=data.get("tts_voice"),
        )

    @classmethod
    def from_default_config(cls) -> JobManifest:
        """Loads default script and subtitles from src.config for 100% backward compatibility."""
        from src.config import (
            DEFAULT_INPUT_VIDEO,
            DEFAULT_SPEAKER,
            SCRIPT_SEGMENTS,
            SUBTITLE_CARDS_DATA,
            WATERMARK_INPAINT_BBOX,
        )

        segments = [
            SpeechSegment(
                start=s["start"],
                end=s["end"],
                text=s["text"],
                speed=s.get("speed", 1.0),
                seed=s.get("seed", 1986),
                emotion=s.get("emotion", "calm"),
            )
            for s in SCRIPT_SEGMENTS
        ]

        cards = [
            SubtitleCard(start=c[0], end=c[1], lines=c[2])
            for c in SUBTITLE_CARDS_DATA
        ]

        rel_vid = str(DEFAULT_INPUT_VIDEO.relative_to(ROOT_DIR))

        return cls(
            name="default_short",
            input_video=rel_vid,
            speaker=DEFAULT_SPEAKER,
            default_emotion="calm",
            clean_watermark=True,
            watermark_bbox=list(WATERMARK_INPAINT_BBOX),
            speech_segments=segments,
            subtitle_cards=cards,
        )

    def auto_generate_subtitle_cards(self, max_chars_per_line: int = 26) -> List[SubtitleCard]:
        """
        Automatically generates synchronized, balanced subtitle cards from speech segments.
        Splits long segments across natural clause boundaries (commas, conjunctions, periods)
        with proportional timing to ensure readable, non-cluttered cards.
        """
        cards: List[SubtitleCard] = []

        for seg_idx, seg in enumerate(self.speech_segments):
            text = seg.text.strip()
            if not text:
                continue

            dur = max(0.5, seg.end - seg.start)

            # If segment fits comfortably in 1 or 2 lines, keep as a single unified card
            if len(text) <= max_chars_per_line * 2:
                chunks = [text]
            else:
                # Split on major clause punctuation
                clauses = re.split(r"([,\.\?!;])\s*", text)
                raw_chunks = []
                cur = ""
                for token in clauses:
                    if not token:
                        continue
                    if token in ",.?!;":
                        cur += token
                        raw_chunks.append(cur.strip())
                        cur = ""
                    else:
                        if cur:
                            raw_chunks.append(cur.strip())
                        cur = token
                if cur.strip():
                    raw_chunks.append(cur.strip())

                # Filter empty
                raw_chunks = [c for c in raw_chunks if c.strip()]
                
                # Merge tiny chunks (< 24 chars) to prevent rapid flickering
                merged_chunks = []
                accum = ""
                for c in raw_chunks:
                    if not accum:
                        accum = c
                    elif len(accum) < 24:
                        accum += " " + c
                    else:
                        merged_chunks.append(accum)
                        accum = c
                if accum:
                    merged_chunks.append(accum)
                chunks = merged_chunks if merged_chunks else [text]

            # Distribute time proportionally to character lengths
            total_chars = sum(len(c) for c in chunks)
            cur_time = seg.start

            for i, chunk in enumerate(chunks):
                chunk_chars = len(chunk)
                fraction = chunk_chars / total_chars if total_chars > 0 else 1.0 / len(chunks)
                chunk_dur = dur * fraction

                # If last segment in whole speech, keep it up to 999.0s to avoid early disappearance
                is_last_chunk_of_all = (seg_idx == len(self.speech_segments) - 1) and (i == len(chunks) - 1)
                chunk_end = 999.0 if is_last_chunk_of_all else cur_time + chunk_dur

                # Capitalize first letter of card for broadcast aesthetic
                display_chunk = chunk[0].upper() + chunk[1:] if len(chunk) > 1 else chunk.upper()

                # Break into 1 or 2 lines if longer than max_chars_per_line
                words = display_chunk.split()
                if len(display_chunk) > max_chars_per_line and len(words) >= 2:
                    mid = len(words) // 2
                    line1 = " ".join(words[:mid])
                    line2 = " ".join(words[mid:])
                    lines = [line1, line2]
                else:
                    lines = [display_chunk]

                cards.append(SubtitleCard(start=round(cur_time, 2), end=round(chunk_end, 2), lines=lines))
                cur_time += chunk_dur

        # Ensure Card 0 starts strictly at 0.00 if first speech begins within first second
        if cards and self.speech_segments and self.speech_segments[0].start <= 1.0:
            cards[0].start = 0.00

        self.subtitle_cards = cards
        return cards
