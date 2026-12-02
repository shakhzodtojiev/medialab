"""
Medialab Pure-Python Motion Graphics & Explainer Animation Engine.
Generates 2D vector-style educational animations synced to Navoiy-TTS Uzbek narration.
"""

from src.animation.audio_score import AmbientScoreGenerator
from src.animation.engine import AnimationEngine, AnimationProject, AnimationScene
from src.animation.remotion_bridge import RemotionStudioBridge
from src.animation.sfx import SFXCue, SFXGenerator
from src.animation.sfx_choreography import choreograph_scene_sfx, choreograph_timeline_sfx
from src.animation.toolkit import StoryboardBuilder, SUPPORTED_THEMES, STUDIO_SCENE_TYPES, validate_storyboard
from src.animation.word_aligner import WordAligner, WordTiming

__all__ = [
    "AmbientScoreGenerator",
    "AnimationEngine",
    "AnimationProject",
    "AnimationScene",
    "RemotionStudioBridge",
    "SFXCue",
    "SFXGenerator",
    "STUDIO_SCENE_TYPES",
    "SUPPORTED_THEMES",
    "StoryboardBuilder",
    "WordAligner",
    "WordTiming",
    "choreograph_scene_sfx",
    "choreograph_timeline_sfx",
    "validate_storyboard",
]
