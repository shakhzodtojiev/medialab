"""
medialab Python SDK: one import for scripts and notebooks.

    from src import sdk as ml
    ml.video.probe("clip.mp4"); ml.linguistics.normalize("15-may"); ml.dub("data/jobs/clip/manifest.json")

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


def dub(manifest: str | Path, **options) -> Path:
    """Dub the job of a manifest into Uzbek; the options are run_pipeline's (project, title, output_path, speaker, …)."""
    return run_pipeline(manifest_path=manifest, **options)


def status() -> None:
    StatusReporter.report()


__version__ = "3.0.0"
__all__ = [
    "AudioEngine", "COLOR_PRESETS", "FORMAT_CHOICES", "ImageEngine", "LinguisticsEngine", "PLATFORM_SPECS",
    "SpeakerManager", "VideoEditor", "VideoEngine", "audio", "dub", "editor", "image",
    "linguistics", "models", "resolve_platform", "status", "video", "voices", "__version__",
]
