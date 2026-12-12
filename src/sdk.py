"""
Medialab Python SDK: one import for scripts and notebooks.

    from src import sdk as ml
    ml.video.probe("clip.mp4"); ml.linguistics.normalize("15-may"); ml.dub("video.mp4")

Picture work (films, reels, covers) is Remotion (studio/); this SDK covers media tools, voice and dubbing.
"""

from __future__ import annotations

from pathlib import Path

from src.audio.audio_engine import AudioEngine
from src.core.platforms import FORMAT_CHOICES, PLATFORM_SPECS, resolve_platform
from src.core.status_reporter import StatusReporter
from src.dubbing.pipeline import run_pipeline
from src.media.image_engine import ImageEngine
from src.media.video_editor import COLOR_PRESETS, VideoEditor
from src.media.video_engine import VideoEngine
from src.voice.linguistics_engine import LinguisticsEngine
from src.voice.speaker_manager import SpeakerManager
from src.voice.tts import registry as models  # models.create_tts_engine(), set_active_engine(), list_engines()

video = VideoEngine
editor = VideoEditor
audio = AudioEngine
image = ImageEngine
linguistics = LinguisticsEngine
voices = SpeakerManager


def dub(
    video_path: str | Path,
    manifest_path: str | Path | None = None,
    speaker: str | None = None,
    output_path: str | Path | None = None,
    burn_subtitles: bool = False,
    resolution: str | None = None,
    clean_watermark: bool | None = None,
    qc_check: bool = True,
    tts_engine: str | None = None,
    tts_voice: str | None = None,
) -> Path:
    """Translate + dub a video into Uzbek (see docs/WORKFLOWS.md)."""
    return run_pipeline(
        input_video=video_path, manifest_path=manifest_path, speaker=speaker, output_path=output_path,
        burn_subtitles=burn_subtitles, resolution=resolution, clean_watermark=clean_watermark,
        qc_check=qc_check, tts_engine=tts_engine, tts_voice=tts_voice,
    )


def status() -> None:
    StatusReporter.report()


__version__ = "3.0.0"
__all__ = [
    "AudioEngine", "COLOR_PRESETS", "FORMAT_CHOICES", "ImageEngine", "LinguisticsEngine", "PLATFORM_SPECS",
    "SpeakerManager", "VideoEditor", "VideoEngine", "audio", "dub", "editor", "image",
    "linguistics", "models", "resolve_platform", "status", "video", "voices", "__version__",
]
