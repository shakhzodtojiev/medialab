"""
Medialab Pure-Python Motion Graphics & Explainer Animation Engine.
Generates 2D vector-style educational animations synced to Navoiy-TTS Uzbek narration.
"""

from src.animation.audio_score import AmbientScoreGenerator
from src.animation.designs import (
    ALL_DESIGN_NAMES,
    DESIGN_TEMPLATES,
    DesignTemplate,
    build_starter_project,
    get_design,
    init_project_from_design,
    list_designs,
    render_design_preview,
    resolve_theme_name,
    scaffold_design_files,
)
from src.animation.engine import AnimationEngine, AnimationProject, AnimationScene
from src.animation.remotion_bridge import RemotionStudioBridge
from src.animation.semantic_objects import (
    SEMANTIC_OBJECTS,
    SemanticObjectSpec,
    detect_semantic_object,
    get_semantic_object,
    list_semantic_objects,
)
from src.animation.sfx import SFXCue, SFXGenerator
from src.animation.sfx_choreography import choreograph_scene_sfx, choreograph_timeline_sfx
from src.animation.sfx_templates import (
    DEFAULT_SFX_BY_DESIGN,
    SFX_DESCRIPTIONS,
    SFX_TEMPLATES,
    SFXTemplate,
    get_sfx_template,
    list_sfx_templates,
    render_sfx_demo,
    resolve_sfx_template,
    scaffold_sfx_templates,
)
from src.animation.toolkit import StoryboardBuilder, SUPPORTED_THEMES, STUDIO_SCENE_TYPES, validate_storyboard
from src.animation.video_overlay import (
    OverlayProject,
    OverlayScene,
    TranscriptMotionAnalyzer,
    VideoOverlayPipeline,
)
from src.animation.word_aligner import WordAligner, WordTiming

__all__ = [
    "ALL_DESIGN_NAMES",
    "AmbientScoreGenerator",
    "AnimationEngine",
    "AnimationProject",
    "AnimationScene",
    "DEFAULT_SFX_BY_DESIGN",
    "DESIGN_TEMPLATES",
    "DesignTemplate",
    "OverlayProject",
    "OverlayScene",
    "RemotionStudioBridge",
    "SEMANTIC_OBJECTS",
    "SFXCue",
    "SFXGenerator",
    "SFXTemplate",
    "SFX_DESCRIPTIONS",
    "SFX_TEMPLATES",
    "STUDIO_SCENE_TYPES",
    "SUPPORTED_THEMES",
    "SemanticObjectSpec",
    "StoryboardBuilder",
    "TranscriptMotionAnalyzer",
    "VideoOverlayPipeline",
    "WordAligner",
    "WordTiming",
    "build_starter_project",
    "choreograph_scene_sfx",
    "choreograph_timeline_sfx",
    "detect_semantic_object",
    "get_design",
    "get_semantic_object",
    "get_sfx_template",
    "init_project_from_design",
    "list_designs",
    "list_semantic_objects",
    "list_sfx_templates",
    "render_design_preview",
    "render_sfx_demo",
    "resolve_sfx_template",
    "resolve_theme_name",
    "scaffold_design_files",
    "scaffold_sfx_templates",
    "validate_storyboard",
]
