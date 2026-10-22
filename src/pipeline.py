#!/usr/bin/env python3
"""
AI Video Dubbing & Localization Pipeline
Supports both Microsoft Neural TTS engine and XTTS-v2 Voice Cloning engine.
"""

import argparse
import sys
from pathlib import Path

# Add project root to path
ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from src.config import (
    DEFAULT_INPUT_VIDEO, DEFAULT_OUTPUT_FULL, DEFAULT_OUTPUT_DUBBED,
    STEMS_DIR, TTS_SEGMENTS_DIR, CLONED_DIR, NAVOIY_DIR, SUBTITLES_DIR, MIXED_DIR,
    OUTPUT_DIR, SCRIPT_SEGMENTS, SUBTITLE_CARDS_DATA
)
from src.vocal_separator import VocalSeparator
from src.tts_engine import TTSEngine
from src.subtitle_cards import SubtitleCardRenderer
from src.audio_mixer import AudioMixer
from src.video_builder import VideoBuilder

def run_pipeline(
    input_video: Path = DEFAULT_INPUT_VIDEO,
    mode: str = "all",
    engine: str = "navoiy",
    voice: str = "uz-UZ-SardorNeural",
    emotion: str = "calm",
    speed: float = 1.0,
    ref_wav: Path | None = None,
):
    print("=" * 65)
    print(f"🎬 AI Video Dubbing Pipeline: {input_video.name}")
    print(f"Mode: {mode.upper()} | Engine: {engine.upper()} | Emotion: {emotion}")
    print("=" * 65)

    if not input_video.exists():
        print(f"Error: Input video not found at {input_video}")
        sys.exit(1)

    # Step 1: Vocal Separation (Demucs)
    no_vocals = STEMS_DIR / "no_vocals.wav"
    vocals = STEMS_DIR / "vocals.wav"
    extracted_ref = STEMS_DIR / "ref_speaker.wav"

    if not no_vocals.exists() or mode in ["separate", "all"]:
        print("\n[Step 1/5] Isolating background score & vocal stems via Demucs...")
        no_vocals, vocals = VocalSeparator.separate(input_video, STEMS_DIR)
        VocalSeparator.extract_reference_clip(vocals, 12.5, 6.0, extracted_ref)
    else:
        print("\n[Step 1/5] Background music stem already cached.")

    # Determine reference prompt audio for voice cloning
    # Default to high-fidelity zero_shot_prompt for maximum articulation, or user ref
    default_prompt = ROOT_DIR / "CosyVoice" / "asset" / "zero_shot_prompt.wav"
    active_ref = ref_wav if (ref_wav and ref_wav.exists()) else (default_prompt if default_prompt.exists() else extracted_ref)

    # Step 2: Speech Generation (Navoiy-TTS, Edge TTS, or XTTS-v2)
    print(f"\n[Step 2/5] Generating speech segments using {engine.upper()} engine...")
    if engine == "navoiy":
        from src.navoiy_engine import NavoiyTTSEngine
        cloner = NavoiyTTSEngine()
        timed_segments = cloner.generate_all_segments(
            SCRIPT_SEGMENTS, active_ref, NAVOIY_DIR, emotion=emotion, speed=speed
        )
    elif engine == "xtts":
        from src.voice_cloner import XTTSVoiceCloner
        cloner = XTTSVoiceCloner(device="cpu")
        timed_segments = cloner.generate_all_segments(
            SCRIPT_SEGMENTS, extracted_ref, CLONED_DIR, language="tr"
        )
    else:
        tts = TTSEngine(voice=voice)
        timed_segments = tts.generate_all_segments(SCRIPT_SEGMENTS, TTS_SEGMENTS_DIR)

    # Step 3: Render Subtitle Cards
    renderer = SubtitleCardRenderer()
    print("\n[Step 3/5] Rendering subtitle cards...")
    renderer.render_all(SUBTITLE_CARDS_DATA, SUBTITLES_DIR)

    # Step 4: Audio Mixing
    print("\n[Step 4/5] Assembling synchronized audio track...")
    vocal_track = MIXED_DIR / "uzbek_vocals.wav"
    final_audio = MIXED_DIR / "uzbek_final_audio.wav"
    AudioMixer.assemble_vocal_track(timed_segments, total_duration=30.255, output_path=vocal_track)
    AudioMixer.mix(no_vocals, vocal_track, final_audio, bg_volume=0.85, vocal_volume=1.35)

    # Step 5: Render Single Definitive Video (Dubbed + Subtitles)
    print("\n[Step 5/5] Building single definitive localized video...")
    out_master = OUTPUT_DIR / "video_uzbek_full.mp4"

    # Clean up any obsolete/intermediate video files in data/output/
    for old_file in OUTPUT_DIR.glob("*.mp4"):
        if old_file.resolve() != out_master.resolve():
            try:
                old_file.unlink()
                print(f"[Cleanup] Removed old video: {old_file.name}")
            except OSError:
                pass

    VideoBuilder.build_full(
        input_video, final_audio, SUBTITLES_DIR, out_master, SUBTITLE_CARDS_DATA
    )

    print("\n" + "=" * 65)
    print("✅ Pipeline Completed Successfully!")
    print(f"📁 Master Localized Video: {out_master}")
    print("=" * 65)

def main():
    parser = argparse.ArgumentParser(description="AI Video Dubbing & Localization")
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT_VIDEO, help="Path to input MP4 video")
    parser.add_argument("--mode", choices=["all", "separate", "subtitles", "dubbed"], default="all")
    parser.add_argument("--engine", choices=["navoiy", "edge", "xtts"], default="navoiy", help="TTS Engine (navoiy, edge, or xtts)")
    parser.add_argument("--voice", default="uz-UZ-SardorNeural", help="TTS voice name for edge engine")
    parser.add_argument("--emotion", default="calm", help="Emotion preset for Navoiy-TTS (calm, warm, happy, etc.)")
    parser.add_argument("--speed", type=float, default=1.0, help="Speech speed multiplier")
    parser.add_argument("--ref-wav", type=Path, default=None, help="Custom reference speaker prompt audio WAV")
    args = parser.parse_args()

    run_pipeline(
        input_video=args.input,
        mode=args.mode,
        engine=args.engine,
        voice=args.voice,
        emotion=args.emotion,
        speed=args.speed,
        ref_wav=args.ref_wav,
    )

if __name__ == "__main__":
    main()
