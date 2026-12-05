"""
Medialab - Professional AI Video Dubbing & Media Processing Super App for Uzbek.
"""

from __future__ import annotations

import sys
from pathlib import Path

# Add project root to sys.path
_ROOT = Path(__file__).resolve().parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from src.animation import (
    DESIGN_TEMPLATES,
    SEMANTIC_OBJECTS,
    SFX_TEMPLATES,
    AnimationEngine,
    AnimationProject,
    AnimationScene,
    OverlayProject,
    OverlayScene,
    RemotionStudioBridge,
    StoryboardBuilder,
    VideoOverlayPipeline,
    detect_semantic_object,
    init_project_from_design,
    list_designs,
    list_semantic_objects,
    list_sfx_templates,
    render_design_preview,
    render_sfx_demo,
    scaffold_sfx_templates,
)
from src.audio_engine import AudioEngine
from src.image_engine import ImageEngine
from src.linguistics_engine import LinguisticsEngine
from src.pipeline import run_pipeline
from src.platforms import FORMAT_CHOICES, PLATFORM_SPECS, resolve_platform
from src.speaker_manager import SpeakerManager
from src.status_reporter import StatusReporter
from src.video_editor import COLOR_PRESETS, XFADE_TRANSITIONS, VideoEditor
from src.video_engine import VideoEngine
from src.tts import registry as models  # ml.models.create_tts_engine(), set_active_engine(), list_engines()

# Super App Core Engines
video = VideoEngine
editor = VideoEditor
audio = AudioEngine
image = ImageEngine
linguistics = LinguisticsEngine
voices = SpeakerManager
animation = AnimationEngine
studio = RemotionStudioBridge
overlay = VideoOverlayPipeline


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
    """One-line video dubbing and localization entrypoint (any TTS engine: navoiy | elevenlabs | voicelab)."""
    return run_pipeline(
        input_video=video_path,
        manifest_path=manifest_path,
        speaker=speaker,
        output_path=output_path,
        burn_subtitles=burn_subtitles,
        resolution=resolution,
        clean_watermark=clean_watermark,
        qc_check=qc_check,
        tts_engine=tts_engine,
        tts_voice=tts_voice,
    )


def status() -> None:
    """Audits system setup, pretrained models, voice profiles, and output media."""
    StatusReporter.report()


__version__ = "2.0.0"
__all__ = [
    "COLOR_PRESETS",
    "XFADE_TRANSITIONS",
    "video",
    "editor",
    "audio",
    "image",
    "linguistics",
    "voices",
    "animation",
    "studio",
    "AnimationProject",
    "AnimationScene",
    "DESIGN_TEMPLATES",
    "FORMAT_CHOICES",
    "OverlayProject",
    "OverlayScene",
    "PLATFORM_SPECS",
    "SEMANTIC_OBJECTS",
    "SFX_TEMPLATES",
    "StoryboardBuilder",
    "detect_semantic_object",
    "dub",
    "init_project_from_design",
    "list_designs",
    "list_semantic_objects",
    "list_sfx_templates",
    "overlay",
    "render_design_preview",
    "render_sfx_demo",
    "resolve_platform",
    "scaffold_sfx_templates",
    "status",
]
