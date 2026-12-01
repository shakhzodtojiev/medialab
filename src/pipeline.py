#!/usr/bin/env python3
"""
AI Video Dubbing & Localization Pipeline.
Powered by Navoiy-TTS CosyVoice2 native Uzbek voice cloning, Big-LaMa neural inpainting,
and dynamic multi-video job manifest orchestration.
"""

from __future__ import annotations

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
    burn_subtitles: bool = False,
    speaker: str = DEFAULT_SPEAKER,
    emotion: str = "calm",
    speed: float = 1.0,
    ref_wav: Optional[Path | str] = None,
    clean_watermark: Optional[bool] = None,
    force_tts: bool = False,
    output_path: Optional[Path | str] = None,
    job_dir: Optional[Path | str] = None,
) -> Path:
    """
    Executes the end-to-end video localization pipeline:
    1. Resolve manifest and working directories
    2. Optional Big-LaMa watermark/title removal (zero blur, zero flicker)
    3. Demucs neural vocal isolation and clean instrumental score preservation
    4. Navoiy-TTS native Uzbek speech synthesis with automated Whisper QC loop
    5. Frame-locked audio timeline assembly and broadcast EBU R128 mastering
    6. Video rendering (Pure Dubbing by default per PROJECT_RULES.md)
    7. Single output cleanup guarantee
    """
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
        clean_target = DEFAULT_CLEAN_VIDEO
    else:
        j_dir = Path(job_dir) if job_dir else (ROOT_DIR / "data" / "jobs" / input_video.stem)
        work_stems_dir = j_dir / "audio" / "stems"
        work_navoiy_dir = j_dir / "audio" / "navoiy"
        work_mixed_dir = j_dir / "audio" / "mixed"
        work_subtitles_dir = j_dir / "subtitle_cards"
        out_master = Path(output_path) if output_path else (OUTPUT_DIR / "video_uzbek_full.mp4")
        clean_target = j_dir / f"{input_video.stem}_clean.mp4"

    for d in [work_stems_dir, work_navoiy_dir, work_mixed_dir, work_subtitles_dir, out_master.parent]:
        d.mkdir(parents=True, exist_ok=True)

    print("=" * 65)
    print(f"🎬 AI Video Localization Pipeline: {input_video.name}")
    print(f"Job: {manifest.name} | Speaker: {speaker} | Emotion: {emotion} | CleanWatermark: {clean_watermark}")
    print(f"Subtitles: {'Burned-in' if burn_subtitles else 'Zero Burned-in (Pure Dubbing)'}")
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
        return no_vocals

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

    # Step 3: Render Subtitle Cards (if needed)
    cards_data = manifest.subtitle_cards if manifest.subtitle_cards else SUBTITLE_CARDS_DATA
    if burn_subtitles:
        if manifest.layout:
            renderer = SubtitleCardRenderer.from_layout(manifest.layout)
        else:
            renderer = SubtitleCardRenderer()
        print(f"\n[Step 3/5] Rendering {len(cards_data)} subtitle cards...")
        renderer.render_all(cards_data, work_subtitles_dir)
    else:
        print("\n[Step 3/5] Skipping subtitle cards render (Pure Dubbing mode).")

    # Step 4: Audio Mixing & Broadcast Mastering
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

    # Step 5: Render Final Video (Rule 4: Zero burned-in subtitles by default)
    print("\n[Step 5/5] Building localized video...")
    layout_d = manifest.layout or {}
    overlay_x = layout_d.get("overlay_x")
    overlay_y = layout_d.get("overlay_y")

    should_burn = burn_subtitles or (mode == "subtitles")
    if not should_burn:
        print("[Pipeline] Rendering pure dubbed video (Visuals + Master Uzbek Audio)...")
        VideoBuilder.build_dubbed(visual_video, final_audio, out_master)
    else:
        print("[Pipeline] Rendering full video with subtitle cards overlay...")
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

    # Step 6: Automated Thumbnail Generation (Rule 8 in PROJECT_RULES.md)
    print("\n[Step 6/6] Generating automated master thumbnail...")
    from src.thumbnail_generator import ThumbnailGenerator, PRESET_VARIANTS
    master_thumb = OUTPUT_DIR / "thumbnail.jpg"
    candidate_img = ROOT_DIR / "data" / "input" / "thumbnail_maxres.jpg"
    thumb_src = candidate_img if candidate_img.exists() else visual_video

    try:
        var_conf = PRESET_VARIANTS.get("1")
        ThumbnailGenerator.render_uzbek_thumbnail(
            base_image_path=thumb_src,
            output_path=master_thumb,
            text1=var_conf["t1"],
            text2=var_conf["t2"],
            text3=var_conf["t3"],
            f1_size=var_conf["f1_size"],
            f2_size=var_conf["f2_size"],
            f3_size=var_conf["f3_size"],
        )
        print(f"🖼️ Master Localized Thumbnail: {master_thumb}")
        # Embed thumbnail into MP4 as official cover art
        VideoBuilder.embed_cover_art(out_master, master_thumb)
    except Exception as e:
        print(f"[Warning] Automated thumbnail generation notice: {e}")

    # Step 7: Single Output Guarantee (Rule 5 in PROJECT_RULES.md)
    extra_thumb_dir = OUTPUT_DIR / "thumbnails"
    if extra_thumb_dir.exists():
        import shutil
        shutil.rmtree(extra_thumb_dir, ignore_errors=True)

    for old_file in OUTPUT_DIR.glob("*.mp4"):
        if old_file.resolve() != out_master.resolve():
            try:
                old_file.unlink()
                print(f"[Cleanup] Removed obsolete video: {old_file.name}")
            except OSError:
                pass

    print("\n" + "=" * 65)
    print("✅ Localization Pipeline Completed Successfully!")
    print(f"📁 Master Output Video:     {out_master}")
    print(f"🖼️ Master Output Thumbnail: {master_thumb}")
    print("=" * 65)
    return out_master


def main():
    """Delegates execution to unified Medialab CLI."""
    from src.cli import main as cli_main
    cli_main()


if __name__ == "__main__":
    main()
