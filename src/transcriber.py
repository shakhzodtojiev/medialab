"""
Automated Audio & Video Transcriber via OpenAI Whisper.
Extracts speech segments and timestamps from foreign video/audio files
to build automated translation manifests.
"""

from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path
from typing import List, Optional

import torch

from src.manifest import JobManifest, SpeechSegment
from src.media_utils import release_torch_memory

ROOT_DIR = Path(__file__).resolve().parent.parent


class AudioTranscriber:
    """Automates foreign speech transcription and initial manifest generation."""

    def __init__(self, model_size: str = "tiny", device: Optional[str] = None):
        import whisper

        self.model_size = model_size
        if device:
            self.device = device
        elif torch.cuda.is_available():
            self.device = "cuda"
        elif torch.backends.mps.is_available():
            self.device = "mps"
        else:
            self.device = "cpu"

        print(f"[AudioTranscriber] Loading Whisper ({model_size}) on {self.device}...")
        self.model = whisper.load_model(model_size, device=self.device)

    def transcribe(
        self,
        media_path: str | Path,
        language: Optional[str] = None,
    ) -> List[SpeechSegment]:
        """
        Transcribes speech from an audio or video file.
        Returns a list of timestamped SpeechSegments ready for translation.
        """
        path = Path(media_path)
        if not path.is_absolute():
            path = ROOT_DIR / path
        if not path.exists():
            raise FileNotFoundError(f"Media file not found at: {path}")

        print(f"[AudioTranscriber] Transcribing {path.name}...")

        # Run whisper transcribe
        fp16 = self.device not in ["cpu"]
        result = self.model.transcribe(
            str(path),
            language=language,
            fp16=fp16,
            verbose=False,
        )

        segments: List[SpeechSegment] = []
        raw_segs = result.get("segments", [])

        for s in raw_segs:
            text = s["text"].strip()
            if not text:
                continue

            start = round(float(s["start"]), 2)
            end = round(float(s["end"]), 2)

            # Prevent zero or inverted duration
            if end <= start:
                end = start + 1.0

            # Create segment with source_text preserved
            seg = SpeechSegment(
                start=start,
                end=end,
                text="",  # To be filled by translator or human
                source_text=text,
                speed=1.0,
                seed=1986,
                emotion="calm",
            )
            segments.append(seg)

        print(f"[AudioTranscriber] Extracted {len(segments)} speech segments from {path.name}.")
        return segments

    @classmethod
    def create_manifest_from_video(
        cls,
        video_path: str | Path,
        manifest_output_path: str | Path,
        speaker: str = "donolik_sari",
        transcribe: bool = True,
        whisper_model: str = "tiny",
        language: Optional[str] = None,
        clean_watermark: bool = False,
    ) -> JobManifest:
        """
        One-stop helper: probes video, transcribes dialogue, and writes a complete,
        editable job manifest with responsive layout metrics.
        """
        from src.video_analyzer import VideoAnalyzer

        v_path = Path(video_path)
        if not v_path.is_absolute():
            v_path = ROOT_DIR / v_path

        meta = VideoAnalyzer.probe(v_path)
        layout = VideoAnalyzer.calculate_layout(meta)

        rel_vid = str(v_path.relative_to(ROOT_DIR)) if v_path.is_relative_to(ROOT_DIR) else str(v_path)

        manifest = JobManifest(
            name=v_path.stem,
            input_video=rel_vid,
            speaker=speaker,
            default_emotion="calm",
            clean_watermark=clean_watermark,
            layout=layout.to_dict(),
            speech_segments=[],
            subtitle_cards=[],
        )

        if transcribe:
            transcriber = cls(model_size=whisper_model)
            try:
                manifest.speech_segments = transcriber.transcribe(v_path, language=language)
                # Pre-generate subtitle cards with source text placeholders
                manifest.auto_generate_subtitle_cards()
            finally:
                del transcriber
                release_torch_memory()

        manifest.save(manifest_output_path)
        print(f"[AudioTranscriber] Job manifest template successfully created at: {manifest_output_path}")
        return manifest
