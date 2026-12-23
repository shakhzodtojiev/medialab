"""
Automated Audio & Video Transcriber via OpenAI Whisper.
Extracts speech segments and timestamps from foreign video/audio files
to build automated translation manifests.
"""

from __future__ import annotations

from pathlib import Path
from typing import List, Optional

import torch

from src.core.manifest import JobManifest, SpeechSegment
from src.core.media_utils import release_torch_memory

ROOT_DIR = Path(__file__).resolve().parents[2]


class AudioTranscriber:
    """Automates foreign speech transcription and initial manifest generation."""

    def __init__(self, model_size: Optional[str] = None, device: Optional[str] = None):
        import whisper

        from src.core.model_settings import model_for

        model_size = model_for("transcriber", model_size)  # slot "transcriber" (default: small)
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
            beam_size=5,
            best_of=5,
            # Never feed earlier (possibly wrong) text back in: stops repetition/hallucination loops
            condition_on_previous_text=False,
            temperature=(0.0, 0.2, 0.4, 0.6),
            compression_ratio_threshold=2.2,
            no_speech_threshold=0.6,
        )

        segments: List[SpeechSegment] = []
        raw_segs = result.get("segments", [])
        prev_text = ""

        for s in raw_segs:
            text = s["text"].strip()
            if not text:
                continue
            # Drop music/silence hallucinations and verbatim repeats of the previous segment
            if float(s.get("no_speech_prob", 0.0)) > 0.6 and float(s.get("avg_logprob", 0.0)) < -1.0:
                continue
            if float(s.get("compression_ratio", 0.0)) > 2.4:
                continue
            if text.lower() == prev_text.lower():
                continue
            prev_text = text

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
        whisper_model: Optional[str] = None,
        language: Optional[str] = None,
        clean_watermark: bool = False,
        project: str = "",
        title: str = "",
    ) -> JobManifest:
        """
        One-stop helper: probes video, transcribes dialogue, and writes a complete,
        editable job manifest with responsive layout metrics.
        """
        from src.media.video_analyzer import VideoAnalyzer

        v_path = Path(video_path)
        if not v_path.is_absolute():
            v_path = ROOT_DIR / v_path

        meta = VideoAnalyzer.probe(v_path)
        layout = VideoAnalyzer.calculate_layout(meta)

        rel_vid = str(v_path.relative_to(ROOT_DIR)) if v_path.is_relative_to(ROOT_DIR) else str(v_path)

        manifest = JobManifest(
            name=v_path.stem,
            input_video=rel_vid,
            project=project,
            title=title,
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
