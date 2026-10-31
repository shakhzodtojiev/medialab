#!/usr/bin/env python3
"""
AI Video Dubbing & Localization Pipeline.
Powered by Navoiy-TTS CosyVoice2 native Uzbek voice cloning, Big-LaMa neural inpainting,
and dynamic multi-video job manifest orchestration.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

# Add project root to path
ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from src.ai_inpaint import AIWatermarkRemover
from src.audio_mixer import AudioMixer
from src.config import (
    DEFAULT_CLEAN_VIDEO,
    DEFAULT_INPUT_VIDEO,
    DEFAULT_OUTPUT_DUBBED,
    DEFAULT_OUTPUT_FULL,
    DEFAULT_SPEAKER,
    MIXED_DIR,
    NAVOIY_DIR,
    OUTPUT_DIR,
    SCRIPT_SEGMENTS,
    STEMS_DIR,
    SUBTITLE_CARDS_DATA,
    SUBTITLES_DIR,
)
from src.manifest import JobManifest, SpeechSegment, SubtitleCard
from src.speaker_manager import SpeakerManager
from src.subtitle_cards import SubtitleCardRenderer
from src.tts import NavoiyTTSEngine
from src.video_analyzer import VideoAnalyzer
from src.video_builder import VideoBuilder
from src.vocal_separator import VocalSeparator


def run_pipeline(
    input_video: Optional[Path | str] = None,
    manifest_path: Optional[Path | str] = None,
    mode: str = "all",
    speaker: str = DEFAULT_SPEAKER,
    emotion: str = "calm",
    speed: float = 1.0,
    ref_wav: Optional[Path | str] = None,
    clean_watermark: Optional[bool] = None,
    force_tts: bool = False,
    output_path: Optional[Path | str] = None,
    job_dir: Optional[Path | str] = None,
):
    # 1. Resolve Manifest and Job Configuration
    manifest: Optional[JobManifest] = None
    if manifest_path:
        m_file = Path(manifest_path)
        if not m_file.is_absolute():
            m_file = ROOT_DIR / m_file
        manifest = JobManifest.load(m_file)
        if not input_video:
            input_video = manifest.resolved_input_video
        if clean_watermark is None:
            clean_watermark = manifest.clean_watermark
        if speaker == DEFAULT_SPEAKER and manifest.speaker:
            speaker = manifest.speaker
        if emotion == "calm" and manifest.default_emotion:
            emotion = manifest.default_emotion
    elif input_video is None:
        input_video = DEFAULT_INPUT_VIDEO

    input_video = Path(input_video)
    if not input_video.is_absolute():
        input_video = ROOT_DIR / input_video

    if not input_video.exists():
        print(f"Error: Input video not found at {input_video}")
        sys.exit(1)

    is_default_short = (input_video.resolve() == DEFAULT_INPUT_VIDEO.resolve()) and (manifest_path is None)

    if is_default_short and not manifest:
        manifest = JobManifest.from_default_config()
        if clean_watermark is None:
            clean_watermark = True
    elif not manifest:
        # Check if a manifest exists in data/jobs/<stem>/manifest.json
        candidate_manifest = ROOT_DIR / "data" / "jobs" / input_video.stem / "manifest.json"
        if candidate_manifest.exists():
            print(f"[Pipeline] Found existing job manifest at: {candidate_manifest}")
            manifest = JobManifest.load(candidate_manifest)
        else:
            # Create in-memory manifest for this video
            meta = VideoAnalyzer.probe(input_video)
            layout = VideoAnalyzer.calculate_layout(meta)
            manifest = JobManifest(
                name=input_video.stem,
                input_video=str(input_video),
                speaker=speaker,
                default_emotion=emotion,
                clean_watermark=False,
                layout=layout.to_dict(),
                speech_segments=[],
                subtitle_cards=[],
            )
        if clean_watermark is None:
            clean_watermark = manifest.clean_watermark

    # 2. Determine Working Directories (Job Isolation)
    if is_default_short:
        work_stems_dir = STEMS_DIR
        work_navoiy_dir = NAVOIY_DIR
        work_mixed_dir = MIXED_DIR
        work_subtitles_dir = SUBTITLES_DIR
        out_master = Path(output_path) if output_path else (OUTPUT_DIR / "video_uzbek_full.mp4")
        out_dubbed = Path(output_path) if output_path else (OUTPUT_DIR / "video_uzbek_dubbed.mp4")
        clean_target = DEFAULT_CLEAN_VIDEO
    else:
        j_dir = Path(job_dir) if job_dir else (ROOT_DIR / "data" / "jobs" / input_video.stem)
        work_stems_dir = j_dir / "audio" / "stems"
        work_navoiy_dir = j_dir / "audio" / "navoiy"
        work_mixed_dir = j_dir / "audio" / "mixed"
        work_subtitles_dir = j_dir / "subtitle_cards"
        out_dir = j_dir / "output"
        out_master = Path(output_path) if output_path else (out_dir / f"{input_video.stem}_uzbek_full.mp4")
        out_dubbed = Path(output_path) if output_path else (out_dir / f"{input_video.stem}_uzbek_dubbed.mp4")
        clean_target = j_dir / f"{input_video.stem}_clean.mp4"

    for d in [work_stems_dir, work_navoiy_dir, work_mixed_dir, work_subtitles_dir, out_master.parent]:
        d.mkdir(parents=True, exist_ok=True)

    print("=" * 65)
    print(f"🎬 AI Video Localization Pipeline: {input_video.name}")
    print(f"Job: {manifest.name} | Speaker: {speaker} | Emotion: {emotion} | CleanWatermark: {clean_watermark}")
    print("=" * 65)

    # Step 0: Clean Watermark / Hardcoded text using AI Inpainting
    visual_video = input_video
    if clean_watermark:
        if not clean_target.exists():
            print("\n[Step 0/5] Removing hardcoded watermark via AI Inpainting (Big-LaMa)...")
            remover = AIWatermarkRemover()
            visual_video = remover.inpaint_video(input_video, clean_target)
        else:
            print(f"\n[Step 0/5] Using existing AI-inpainted clean video: {clean_target.name}")
            visual_video = clean_target

    # Step 1: Vocal Separation (Demucs)
    no_vocals = work_stems_dir / "no_vocals.wav"
    vocals = work_stems_dir / "vocals.wav"
    extracted_ref = work_stems_dir / "ref_speaker.wav"

    if not no_vocals.exists() or mode == "separate":
        print("\n[Step 1/5] Isolating background score & vocal stems via Demucs...")
        no_vocals, vocals = VocalSeparator.separate(input_video, work_stems_dir)
        VocalSeparator.extract_reference_clip(vocals, 12.5, 6.0, extracted_ref)
    else:
        print("\n[Step 1/5] Using cached background score & vocal stems.")

    if mode == "separate":
        print(f"Separation complete! Stems saved in: {work_stems_dir}")
        return

    # Determine reference prompt audio for voice cloning
    if ref_wav and Path(ref_wav).exists():
        active_ref = Path(ref_wav)
        print(f"[Voice] Using explicit reference audio: {active_ref.name}")
    else:
        speaker_profile = SpeakerManager.get_speaker(speaker)
        active_ref = speaker_profile.resolved_audio_path
        print(f"[Voice] Active Voice Profile: '{speaker_profile.name}' (ID: {speaker_profile.id})")
        print(f"[Voice] Reference Audio: {active_ref} ({speaker_profile.duration:.2f}s)")
        if emotion == "default" and speaker_profile.default_emotion != "default":
            emotion = speaker_profile.default_emotion

    vocal_track = work_mixed_dir / "uzbek_vocals.wav"
    final_audio = work_mixed_dir / "uzbek_final_audio.wav"

    # Step 2: Speech Generation (segment by segment with Navoiy-TTS)
    segments_to_synthesize = [s.to_dict() for s in manifest.speech_segments] if manifest.speech_segments else SCRIPT_SEGMENTS
    print(f"\n[Step 2/5] Synthesizing {len(segments_to_synthesize)} speech segments using Navoiy-TTS ({active_ref.name})...")
    cloner = NavoiyTTSEngine()
    timed_segments = cloner.generate_all_segments(
        segments_to_synthesize,
        active_ref,
        work_navoiy_dir,
        emotion=emotion,
        speed=speed,
        overwrite=force_tts,
    )

    # Step 3: Render Subtitle Cards
    cards_data = manifest.subtitle_cards if manifest.subtitle_cards else SUBTITLE_CARDS_DATA
    if manifest.layout:
        renderer = SubtitleCardRenderer.from_layout(manifest.layout)
    else:
        renderer = SubtitleCardRenderer()

    print(f"\n[Step 3/5] Rendering {len(cards_data)} subtitle cards...")
    renderer.render_all(cards_data, work_subtitles_dir)

    # Step 4: Audio Mixing
    print("\n[Step 4/5] Assembling synchronized audio track & broadcast mastering...")
    v_dur = VideoBuilder._get_video_duration(input_video)
    AudioMixer.assemble_vocal_track(
        timed_segments,
        total_duration=v_dur,
        output_path=vocal_track,
        min_gap=0.22,
        sequential=is_default_short,
    )
    AudioMixer.mix(no_vocals, vocal_track, final_audio, bg_volume=0.35, vocal_volume=1.55)

    # Step 5: Render Localized Video
    print("\n[Step 5/5] Building localized video...")
    layout_d = manifest.layout or {}
    overlay_x = layout_d.get("overlay_x")
    overlay_y = layout_d.get("overlay_y")

    if mode == "dubbed":
        VideoBuilder.build_dubbed(visual_video, final_audio, out_dubbed)
        active_target = out_dubbed
        print(f"🎬 Dubbed Video (Visuals + Audio): {out_dubbed}")
    else:
        VideoBuilder.build_full(
            video_path=visual_video,
            audio_path=final_audio,
            cards_dir=work_subtitles_dir,
            output_path=out_master,
            cards_timing=cards_data,
            overlay_x=overlay_x,
            overlay_y=overlay_y,
            mask_underlying=clean_watermark,
        )
        active_target = out_master
        print(f"🎬 Master Localized Video (Dubbed + Subtitles): {out_master}")

    # For default video, enforce single output file rule in data/output/
    if is_default_short:
        for old_file in OUTPUT_DIR.glob("*.mp4"):
            if old_file.resolve() != active_target.resolve():
                try:
                    old_file.unlink()
                    print(f"[Cleanup] Removed extra video: {old_file.name}")
                except OSError:
                    pass

    print("\n" + "=" * 65)
    print("✅ Localization Pipeline Completed Successfully!")
    print(f"📁 Master Output Video: {active_target}")
    print("=" * 65)
    return active_target


def main():
    parser = argparse.ArgumentParser(
        description="AI Video Dubbing & Localization Software (Medialab)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("subcommand", nargs="?", choices=["init", "run"], help="Optional command: 'init' to setup new video, 'run' to execute manifest")
    parser.add_argument("target", nargs="?", help="Path to video (for 'init') or manifest JSON (for 'run')")
    parser.add_argument("--input", type=Path, default=None, help=f"Path to input MP4 video (default: {DEFAULT_INPUT_VIDEO})")
    parser.add_argument("--manifest", type=Path, default=None, help="Path to custom JobManifest JSON file")
    parser.add_argument("--output", type=Path, default=None, help="Custom output video MP4 file path")
    parser.add_argument("--mode", choices=["all", "separate", "subtitles", "dubbed"], default="all")
    parser.add_argument("--speaker", default=DEFAULT_SPEAKER, help=f"Cloned speaker voice name or ID (default: {DEFAULT_SPEAKER})")
    parser.add_argument("--list-speakers", action="store_true", help="List all registered speaker voice profiles and exit")
    parser.add_argument("--emotion", default="calm", help="Emotion preset for Navoiy-TTS (calm, warm, happy, etc.)")
    parser.add_argument("--speed", type=float, default=1.0, help="Speech speed multiplier")
    parser.add_argument("--ref-wav", type=Path, default=None, help="Custom reference speaker prompt audio WAV (overrides --speaker)")
    parser.add_argument("--clean-watermark", action="store_true", default=None, help="Remove hardcoded top watermark via AI inpainting")
    parser.add_argument("--no-clean-watermark", dest="clean_watermark", action="store_false", help="Skip watermark removal")
    parser.add_argument("--force-tts", action="store_true", default=False, help="Force re-generation of TTS audio segments even if existing")
    args = parser.parse_args()

    if args.list_speakers:
        SpeakerManager.print_speakers()
        sys.exit(0)

    # Subcommand routing
    if args.subcommand == "init":
        v_target = args.target or args.input or DEFAULT_INPUT_VIDEO
        from src.cli import cmd_init
        c_args = argparse.Namespace(
            video=str(v_target),
            speaker=args.speaker,
            model="tiny",
            no_transcribe=False,
        )
        cmd_init(c_args)
        sys.exit(0)

    if args.subcommand == "run":
        m_target = args.target or args.manifest
        if not m_target:
            print("Error: Please provide manifest JSON path: python src/pipeline.py run <path/to/manifest.json>")
            sys.exit(1)
        run_pipeline(
            manifest_path=Path(m_target),
            speaker=args.speaker,
            emotion=args.emotion,
            speed=args.speed,
            force_tts=args.force_tts,
            output_path=args.output,
        )
        sys.exit(0)

    # Standard / Default execution
    run_pipeline(
        input_video=args.input,
        manifest_path=args.manifest,
        mode=args.mode,
        speaker=args.speaker,
        emotion=args.emotion,
        speed=args.speed,
        ref_wav=args.ref_wav,
        clean_watermark=args.clean_watermark,
        force_tts=args.force_tts,
        output_path=args.output,
    )


if __name__ == "__main__":
    main()
