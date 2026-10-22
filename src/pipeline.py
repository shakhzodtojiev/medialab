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
    OUTPUT_DIR, SCRIPT_SEGMENTS, XTTS_SCRIPT_SEGMENTS, SUBTITLE_CARDS_DATA
)
from src.vocal_separator import VocalSeparator
from src.tts_engine import TTSEngine
from src.subtitle_cards import SubtitleCardRenderer
from src.audio_mixer import AudioMixer
from src.video_builder import VideoBuilder

def run_pipeline(
    input_video: Path = DEFAULT_INPUT_VIDEO,
    mode: str = "all",
    engine: str = "edge",
    voice: str = "uz-UZ-SardorNeural",
    emotion: str = "calm",
    speed: float = 1.0,
):
    print("=" * 65)
    print(f"🎬 AI Video Dubbing Pipeline: {input_video.name}")
    print(f"Mode: {mode.upper()} | Engine: {engine.upper()} | Voice: {voice} | Emotion: {emotion}")
    print("=" * 65)

    if not input_video.exists():
        print(f"Error: Input video not found at {input_video}")
        sys.exit(1)

    # Step 1: Vocal Separation (Demucs)
    no_vocals = STEMS_DIR / "no_vocals.wav"
    vocals = STEMS_DIR / "vocals.wav"
    ref_clip = STEMS_DIR / "ref_speaker.wav"

    if not no_vocals.exists() or mode in ["separate", "all"]:
        print("\n[Step 1/5] Isolating background score & vocal stems via Demucs...")
        no_vocals, vocals = VocalSeparator.separate(input_video, STEMS_DIR)
        VocalSeparator.extract_reference_clip(vocals, 12.5, 6.0, ref_clip)
    else:
        print("\n[Step 1/5] Background music stem already cached.")

    # Step 2: Speech Generation (Edge TTS, XTTS-v2, or Navoiy-TTS)
    print(f"\n[Step 2/5] Generating speech segments using {engine.upper()} engine...")
    if engine == "navoiy":
        from src.navoiy_engine import NavoiyTTSEngine
        cloner = NavoiyTTSEngine()
        timed_segments = cloner.generate_all_segments(
            SCRIPT_SEGMENTS, ref_clip, NAVOIY_DIR, emotion=emotion, speed=speed
        )
        suffix = "_navoiy"
    elif engine == "xtts":
        from src.voice_cloner import XTTSVoiceCloner
        cloner = XTTSVoiceCloner(device="cpu")
        timed_segments = cloner.generate_all_segments(
            XTTS_SCRIPT_SEGMENTS, ref_clip, CLONED_DIR, language="tr"
        )
        suffix = "_cloned"
    else:
        tts = TTSEngine(voice=voice)
        timed_segments = tts.generate_all_segments(SCRIPT_SEGMENTS, TTS_SEGMENTS_DIR)
        suffix = ""

    # Step 3: Render Subtitle Cards
    renderer = SubtitleCardRenderer()
    print("\n[Step 3/5] Rendering subtitle cards...")
    renderer.render_all(SUBTITLE_CARDS_DATA, SUBTITLES_DIR)

    # Step 4: Audio Mixing
    print("\n[Step 4/5] Assembling synchronized audio track...")
    vocal_track = MIXED_DIR / f"uzbek_vocals{suffix}.wav"
    final_audio = MIXED_DIR / f"uzbek_final_audio{suffix}.wav"
    AudioMixer.assemble_vocal_track(timed_segments, total_duration=30.255, output_path=vocal_track)
    AudioMixer.mix(no_vocals, vocal_track, final_audio, bg_volume=0.85, vocal_volume=1.35)

    # Step 5: Render Final Videos
    print("\n[Step 5/5] Building final video output...")
    out_dubbed = OUTPUT_DIR / f"video_uzbek_dubbed{suffix}.mp4"
    out_full = OUTPUT_DIR / f"video_uzbek_full{suffix}.mp4"

    # 5.1 Dubbed Only
    VideoBuilder.build_dubbed(input_video, final_audio, out_dubbed)
    # 5.2 Full Video with Subtitles
    VideoBuilder.build_full(
        input_video, final_audio, SUBTITLES_DIR, out_full, SUBTITLE_CARDS_DATA
    )

    print("\n" + "=" * 65)
    print("✅ Pipeline Completed Successfully!")
    print(f"📁 Full Video:   {out_full}")
    print(f"📁 Dubbed Video: {out_dubbed}")
    print("=" * 65)

def main():
    parser = argparse.ArgumentParser(description="AI Video Dubbing & Localization")
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT_VIDEO, help="Path to input MP4 video")
    parser.add_argument("--mode", choices=["all", "separate", "subtitles", "dubbed"], default="all")
    parser.add_argument("--engine", choices=["edge", "xtts", "navoiy"], default="edge", help="TTS Engine (edge, xtts, or navoiy)")
    parser.add_argument("--voice", default="uz-UZ-SardorNeural", help="TTS voice name for edge engine")
    parser.add_argument("--emotion", default="calm", help="Emotion preset for Navoiy-TTS (calm, warm, happy, etc.)")
    parser.add_argument("--speed", type=float, default=1.0, help="Speech speed multiplier")
    args = parser.parse_args()

    run_pipeline(
        input_video=args.input,
        mode=args.mode,
        engine=args.engine,
        voice=args.voice,
        emotion=args.emotion,
        speed=args.speed,
    )

if __name__ == "__main__":
    main()
