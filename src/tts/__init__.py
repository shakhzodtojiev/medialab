"""
TTS Models and Voice Synthesis Engines Package.
Contains CosyVoice2 / Navoiy-TTS Engine with Uzbek voice cloning.
"""

from src.tts.navoiy_engine import (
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

# Default TTS Engine is NavoiyTTSEngine (cloning Najot Nur voice)
TTSEngine = NavoiyTTSEngine

__all__ = [
    "TTSEngine",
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
