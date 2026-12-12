"""
TTS Models and Voice Synthesis Engines Package.
Model-agnostic: Navoiy-TTS (local CosyVoice2 cloning), ElevenLabs and VoiceLab (cloud) behind
one contract; pick the engine with create_tts_engine() / data/config/models.json / MEDIALAB_TTS_ENGINE.
"""

from src.voice.tts.navoiy_engine import (
    NavoiyTTSEngine,
    NavoiyVoice2,
    apply_stutter_guard,
    polish_speech_chunk,
    prepare_prosody_text,
    sampling_for_stability,
    split_prosody_chunks,
    stitch_speech_chunks,
    unwrap_state_dict,
)

from src.voice.tts.base import CloudTTSEngine, CreditBudgetExceeded, TTSBackend, take_matches
from src.voice.tts.registry import (
    EngineSpec,
    add_voice_alias,
    create_tts_engine,
    describe_active,
    engine_label,
    list_engines,
    register_engine,
    resolve_engine_name,
    resolve_voice,
    set_active_engine,
    takes_dirname,
)

# Backwards-compatible alias. New code should call create_tts_engine(), which returns whichever
# engine is selected (navoiy | elevenlabs | voicelab | any registered one).
TTSEngine = NavoiyTTSEngine

__all__ = [
    "TTSEngine",
    "TTSBackend",
    "CloudTTSEngine",
    "CreditBudgetExceeded",
    "EngineSpec",
    "add_voice_alias",
    "create_tts_engine",
    "describe_active",
    "engine_label",
    "list_engines",
    "register_engine",
    "resolve_engine_name",
    "resolve_voice",
    "set_active_engine",
    "take_matches",
    "takes_dirname",
    "NavoiyTTSEngine",
    "NavoiyVoice2",
    "apply_stutter_guard",
    "polish_speech_chunk",
    "prepare_prosody_text",
    "sampling_for_stability",
    "split_prosody_chunks",
    "stitch_speech_chunks",
    "unwrap_state_dict",
]
