#!/usr/bin/env python3
"""
AI Video Dubbing & Localization Pipeline
Processes video from separation to TTS/Cloning, Subtitle Cards, and Final Video Render.
"""

import argparse
import sys
from pathlib import Path

# Add project root to path
ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from src.config import (
    DEFAULT_INPUT_VIDEO, DEFAULT_OUTPUT_FULL, DEFAULT_OUTPUT_DUBBED,
    STEMS_DIR, TTS_SEGMENTS_DIR, SUBTITLES_DIR, MIXED_DIR,
    SCRIPT_SEGMENTS, SUBTITLE_CARDS_DATA
)
from src.vocal_separator import VocalSeparator
from src.tts_engine import TTSEngine
from src.subtitle_cards import SubtitleCardRenderer
from src.audio_mixer import AudioMixer
from src.video_builder import VideoBuilder

def run_pipeline(
    input_video: Path = DEFAULT_INPUT_VIDEO,
    mode: str = "all",
    voice: str = "uz-UZ-SardorNeural"
):
    print("=" * 60)
    print(f"🎬 AI Video Dubbing Pipeline: {input_video.name}")
    print(f"Mode: {mode.upper()} | Voice: {voice}")
    print("=" * 60)

    if not input_video.exists():
        print(f"Error: Input video not found at {input_video}")
        sys.exit(1)

    # Step 1: Vocal Separation (Demucs)
    no_vocals = STEMS_DIR / "no_vocals.wav"
    vocals = STEMS_DIR / "vocals.wav"
    if not no_vocals.exists() or mode in ["separate", "all"]:
        print("\n[Step 1/5] Isolating background score & vocal stems via Demucs...")
        no_vocals, vocals = VocalSeparator.separate(input_video, STEMS_DIR)
        # Extract reference clip for cloning
        ref_clip = STEMS_DIR / "ref_speaker.wav"
        VocalSeparator.extract_reference_clip(vocals, 12.5, 6.0, ref_clip)
    else:
        print("\n[Step 1/5] Background music stem already cached.")

    # Step 2: Generate TTS Segments
    tts = TTSEngine(voice=voice)
    print("\n[Step 2/5] Generating Uzbek speech segments...")
    timed_segments = tts.generate_all_segments(SCRIPT_SEGMENTS, TTS_SEGMENTS_DIR)

    # Step 3: Render Subtitle Cards
    renderer = SubtitleCardRenderer()
    print("\n[Step 3/5] Rendering subtitle cards...")
    renderer.render_all(SUBTITLE_CARDS_DATA, SUBTITLES_DIR)

    # Step 4: Audio Mixing
    print("\n[Step 4/5] Assembling synchronized audio track...")
    vocal_track = MIXED_DIR / "uzbek_vocals_only.wav"
    final_audio = MIXED_DIR / "uzbek_final_audio.wav"
    AudioMixer.assemble_vocal_track(timed_segments, total_duration=30.255, output_path=vocal_track)
    AudioMixer.mix(no_vocals, vocal_track, final_audio, bg_volume=0.85, vocal_volume=1.35)

    # Step 5: Render Final Videos
    print("\n[Step 5/5] Building final video output...")
    # 5.1 Dubbed Only
    VideoBuilder.build_dubbed(input_video, final_audio, DEFAULT_OUTPUT_DUBBED)
    # 5.2 Full Video with Subtitles
    VideoBuilder.build_full(
        input_video, final_audio, SUBTITLES_DIR, DEFAULT_OUTPUT_FULL, SUBTITLE_CARDS_DATA
    )

    print("\n" + "=" * 60)
    print("✅ Pipeline Completed Successfully!")
    print(f"📁 Full Video:   {DEFAULT_OUTPUT_FULL}")
    print(f"📁 Dubbed Video: {DEFAULT_OUTPUT_DUBBED}")
    print("=" * 60)

def main():
    parser = argparse.ArgumentParser(description="AI Video Dubbing & Localization")
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT_VIDEO, help="Path to input MP4 video")
    parser.add_argument("--mode", choices=["all", "separate", "subtitles", "dubbed", "clone"], default="all")
    parser.add_argument("--voice", default="uz-UZ-SardorNeural", help="TTS voice name")
    args = parser.parse_args()

    run_pipeline(input_video=args.input, mode=args.mode, voice=args.voice)

if __name__ == "__main__":
    main()
