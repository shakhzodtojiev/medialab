#!/usr/bin/env python3
"""
AI Video Dubbing & Localization Pipeline.
Powered by Navoiy-TTS CosyVoice2 native Uzbek voice cloning, Big-LaMa neural inpainting,
automated Whisper QC, and dynamic multi-video job manifest orchestration.
"""

from __future__ import annotations

import gc
import sys
from pathlib import Path
from typing import Optional

# Add project root to path
ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from src.ai_inpaint import AIWatermarkRemover
from src.animation.word_aligner import WordAligner
from src.audio_mixer import AudioMixer
from src.config import (
    DEFAULT_CLEAN_VIDEO,
    DEFAULT_INPUT_VIDEO,
    DEFAULT_SPEAKER,
    MIXED_DIR,
    NAVOIY_DIR,
    OUTPUT_DIR,
    SCRIPT_SEGMENTS,
    STEMS_DIR,
    SUBTITLE_CARDS_DATA,
    SUBTITLES_DIR,
)
from src.manifest import JobManifest
from src.media_utils import release_torch_memory
from src.speaker_manager import SpeakerManager
from src.subtitle_cards import SubtitleCardRenderer
from src.tts import create_tts_engine, engine_label, takes_dirname
from src.video_analyzer import VideoAnalyzer
from src.video_builder import VideoBuilder
from src.vocal_separator import VocalSeparator


def _resolve_thumbnail_params(
    manifest: JobManifest,
    *,
    is_default_short: bool,
    visual_video: Path,
) -> tuple[Path, str, str, str, int, int, int]:
    """Select thumbnail source and 3-line headline dynamically per job manifest."""
    from src.thumbnail_generator import PRESET_VARIANTS, ThumbnailGenerator

    thumb_cfg = manifest.thumbnail or {}
    base_override = thumb_cfg.get("base_image")
    if base_override:
        cand = Path(base_override)
        thumb_src = cand if cand.is_absolute() else (ROOT_DIR / cand)
    elif is_default_short or "algoritm" in manifest.name.lower():
        cand = ROOT_DIR / "data" / "input" / "thumbnail_maxres.jpg"
        thumb_src = cand if cand.exists() else visual_video
    else:
        thumb_src = visual_video

    var_key = str(thumb_cfg.get("variant", "1"))
    var_conf = PRESET_VARIANTS.get(var_key, PRESET_VARIANTS["1"])

    if all(k in thumb_cfg for k in ("text1", "text2", "text3")):
        t1, t2, t3 = str(thumb_cfg["text1"]), str(thumb_cfg["text2"]), str(thumb_cfg["text3"])
    else:
        if thumb_cfg.get("title"):
            base_t1, base_t2, base_t3 = ThumbnailGenerator.derive_headline_lines(str(thumb_cfg["title"]))
        elif is_default_short or "algoritm" in manifest.name.lower():
            base_t1, base_t2, base_t3 = var_conf["t1"], var_conf["t2"], var_conf["t3"]
        else:
            base_t1, base_t2, base_t3 = ThumbnailGenerator.derive_headline_lines(manifest.name)
        t1 = str(thumb_cfg.get("text1", base_t1))
        t2 = str(thumb_cfg.get("text2", base_t2))
        t3 = str(thumb_cfg.get("text3", base_t3))

    return (
        thumb_src,
        t1,
        t2,
        t3,
        int(thumb_cfg.get("f1_size", var_conf["f1_size"])),
        int(thumb_cfg.get("f2_size", var_conf["f2_size"])),
        int(thumb_cfg.get("f3_size", var_conf["f3_size"])),
    )


def run_pipeline(
    input_video: Optional[Path | str] = None,
    manifest_path: Optional[Path | str] = None,
    mode: str = "all",
    burn_subtitles: bool = False,
    speaker: Optional[str] = None,
    emotion: Optional[str] = None,
    speed: float = 1.0,
    ref_wav: Optional[Path | str] = None,
    clean_watermark: Optional[bool] = None,
    force_tts: bool = False,
    output_path: Optional[Path | str] = None,
    job_dir: Optional[Path | str] = None,
    resolution: Optional[str] = None,
    qc_check: bool = True,
    tts_engine: Optional[str] = None,
    tts_voice: Optional[str] = None,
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
        if not speaker:
            speaker = manifest.speaker or DEFAULT_SPEAKER
        if not emotion:
            emotion = manifest.default_emotion or "calm"
    elif input_video is None:
        input_video = DEFAULT_INPUT_VIDEO

    input_video = Path(input_video)
    if not input_video.is_absolute():
        input_video = ROOT_DIR / input_video

    if not input_video.exists():
        raise FileNotFoundError(f"Input video not found at {input_video}")

    is_default_short = (input_video.resolve() == DEFAULT_INPUT_VIDEO.resolve()) and (manifest_path is None)

    if is_default_short and not manifest:
        manifest = JobManifest.from_default_config()
        if clean_watermark is None:
            clean_watermark = True
        speaker = speaker or manifest.speaker or DEFAULT_SPEAKER
        emotion = emotion or manifest.default_emotion or "calm"
    elif not manifest:
        candidate_manifest = ROOT_DIR / "data" / "jobs" / input_video.stem / "manifest.json"
        if candidate_manifest.exists():
            print(f"[Pipeline] Found existing job manifest at: {candidate_manifest}")
            manifest = JobManifest.load(candidate_manifest)
        else:
            meta = VideoAnalyzer.probe(input_video)
            layout = VideoAnalyzer.calculate_layout(meta)
            manifest = JobManifest(
                name=input_video.stem,
                input_video=str(input_video),
                speaker=speaker or DEFAULT_SPEAKER,
                default_emotion=emotion or "calm",
                clean_watermark=False,
                layout=layout.to_dict(),
                speech_segments=[],
                subtitle_cards=[],
            )
        if clean_watermark is None:
            clean_watermark = manifest.clean_watermark
        speaker = speaker or manifest.speaker or DEFAULT_SPEAKER
        emotion = emotion or manifest.default_emotion or "calm"

    assert manifest is not None
    speaker = speaker or DEFAULT_SPEAKER
    emotion = emotion or "calm"

    if not is_default_short and mode != "separate":
        if not manifest.speech_segments:
            raise ValueError(
                f"Manifest '{manifest.name}' contains no speech_segments. "
                "Populate 'text' translations in manifest.json before running localization."
            )
        if all(not s.text.strip() for s in manifest.speech_segments):
            raise ValueError(
                f"Manifest '{manifest.name}' has {len(manifest.speech_segments)} speech_segments, "
                "but all 'text' fields are empty. Fill in Uzbek translations before running localization."
            )

    # 2. Determine Working Directories (Job Isolation)
    if is_default_short:
        work_stems_dir = STEMS_DIR
        work_navoiy_dir = NAVOIY_DIR
        work_mixed_dir = MIXED_DIR
        work_subtitles_dir = SUBTITLES_DIR
        out_master = Path(output_path) if output_path else (OUTPUT_DIR / "video.mp4")
        clean_target = DEFAULT_CLEAN_VIDEO
    else:
        j_dir = Path(job_dir) if job_dir else (ROOT_DIR / "data" / "jobs" / input_video.stem)
        work_stems_dir = j_dir / "audio" / "stems"
        work_navoiy_dir = j_dir / "audio" / "navoiy"
        work_mixed_dir = j_dir / "audio" / "mixed"
        work_subtitles_dir = j_dir / "subtitle_cards"
        out_master = Path(output_path) if output_path else (OUTPUT_DIR / "video.mp4")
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
            print("\n[Step 0/6] Removing hardcoded watermark via AI Inpainting (Big-LaMa)...")
            if not is_default_short and not manifest.watermark_bbox and not manifest.watermark_mask:
                print(
                    "[Warning] Custom job enabled clean_watermark=True without watermark_bbox/watermark_mask; "
                    "falling back to default reference mask."
                )
            mask_arg = (
                (ROOT_DIR / manifest.watermark_mask)
                if manifest.watermark_mask and not Path(manifest.watermark_mask).is_absolute()
                else manifest.watermark_mask
            )
            remover = AIWatermarkRemover(
                mask_path=mask_arg,
                bbox=manifest.watermark_bbox,
            )
            visual_video = remover.inpaint_video(input_video, clean_target, preserve_audio=False)
            del remover
            release_torch_memory()
        else:
            print(f"\n[Step 0/6] Using existing AI-inpainted clean video: {clean_target.name}")
            visual_video = clean_target

    # Step 1: Vocal Separation (Demucs)
    no_vocals = work_stems_dir / "no_vocals.wav"
    vocals = work_stems_dir / "vocals.wav"
    extracted_ref = work_stems_dir / "ref_speaker.wav"

    if not no_vocals.exists() or mode == "separate":
        print("\n[Step 1/6] Isolating background score & vocal stems via Demucs...")
        no_vocals, vocals = VocalSeparator.separate(input_video, work_stems_dir)
        VocalSeparator.extract_reference_clip(vocals, 12.5, 6.0, extracted_ref)
    else:
        print("\n[Step 1/6] Using cached background score & vocal stems.")

    if mode == "separate":
        print(f"Separation complete! Stems saved in: {work_stems_dir}")
        return no_vocals

    # Determine reference prompt audio for voice cloning
    active_prompt_text = None
    if ref_wav and Path(ref_wav).exists():
        active_ref = Path(ref_wav)
        print(f"[Voice] Using explicit reference audio: {active_ref.name}")
    else:
        speaker_profile = SpeakerManager.get_speaker(speaker)
        active_ref = speaker_profile.resolved_audio_path
        active_prompt_text = speaker_profile.prompt_text
        print(f"[Voice] Active Voice Profile: '{speaker_profile.name}' (ID: {speaker_profile.id})")
        print(f"[Voice] Reference Audio: {active_ref} ({speaker_profile.duration:.2f}s)")
        if emotion == "default" and speaker_profile.default_emotion != "default":
            emotion = speaker_profile.default_emotion

    vocal_track = work_mixed_dir / "uzbek_vocals.wav"
    final_audio = work_mixed_dir / "uzbek_final_audio.wav"

    # Step 2: Speech Generation (segment by segment with Navoiy-TTS + Whisper QC)
    if manifest.speech_segments:
        segments_to_synthesize = [s.to_dict() for s in manifest.speech_segments]
    elif is_default_short:
        segments_to_synthesize = SCRIPT_SEGMENTS
    else:
        raise ValueError(f"Manifest '{manifest.name}' contains no speech_segments.")
    cloner = create_tts_engine(
        tts_engine, voice=tts_voice, speaker=speaker or manifest.speaker,
        project_engine=manifest.tts_engine, project_voice=manifest.tts_voice,
    )
    if takes_dirname(cloner) != "navoiy":
        # Each engine/voice (or Navoiy checkpoint) keeps its own takes folder: models never mix takes.
        work_navoiy_dir = work_navoiy_dir.parent / takes_dirname(cloner)
        work_navoiy_dir.mkdir(parents=True, exist_ok=True)
    print(f"\n[Step 2/6] Synthesizing {len(segments_to_synthesize)} speech segments with TTS engine "
          f"'{engine_label(cloner)}' ({active_ref.name if cloner.name == 'navoiy' else 'catalogue voice'})...")
    try:
        timed_segments = cloner.generate_all_segments(
            segments_to_synthesize,
            active_ref,
            work_navoiy_dir,
            emotion=emotion,
            speed=speed,
            overwrite=force_tts,
            prompt_text=active_prompt_text,
            qc_check=qc_check,
            use_whisper=qc_check,
        )
    finally:
        del cloner
        WordAligner.unload()
        release_torch_memory()

    # Step 3: Render Subtitle Cards (if needed)
    cards_data = manifest.subtitle_cards if manifest.subtitle_cards else (
        SUBTITLE_CARDS_DATA if is_default_short else manifest.auto_generate_subtitle_cards()
    )
    if burn_subtitles:
        renderer = (
            SubtitleCardRenderer.from_layout(manifest.layout)
            if manifest.layout
            else SubtitleCardRenderer()
        )
        print(f"\n[Step 3/6] Rendering {len(cards_data)} subtitle cards...")
        renderer.render_all(cards_data, work_subtitles_dir)
    else:
        print("\n[Step 3/6] Skipping subtitle cards render (Pure Dubbing mode).")

    # Step 4: Audio Mixing & Broadcast Mastering
    print("\n[Step 4/6] Assembling synchronized audio track & broadcast mastering...")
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
    print("\n[Step 5/6] Building localized video...")
    layout_d = manifest.layout or {}
    overlay_x = layout_d.get("overlay_x")
    overlay_y = layout_d.get("overlay_y")

    should_burn = burn_subtitles or (mode == "subtitles")
    if not should_burn:
        print("[Pipeline] Rendering pure dubbed video (Visuals + Master Uzbek Audio)...")
        VideoBuilder.build_dubbed(visual_video, final_audio, out_master, resolution=resolution)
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
            resolution=resolution,
        )

    # Step 6: Automated Thumbnail Generation (Rule 8 in PROJECT_RULES.md)
    print("\n[Step 6/6] Generating automated master thumbnail...")
    from src.platforms import detect_platform_from_dimensions
    from src.thumbnail_generator import ThumbnailGenerator

    is_default_output = out_master.parent.resolve() == OUTPUT_DIR.resolve()
    master_thumb = (OUTPUT_DIR / "thumbnail.jpg") if is_default_output else out_master.with_suffix(".jpg")
    thumb_src, t1, t2, t3, f1, f2, f3 = _resolve_thumbnail_params(
        manifest,
        is_default_short=is_default_short,
        visual_video=visual_video,
    )
    vw, vh = VideoBuilder._probe_dimensions(visual_video)
    target_plat = detect_platform_from_dimensions(vw, vh).thumbnail_platform

    try:
        ThumbnailGenerator.render_social_thumbnail(
            base_image_path=thumb_src,
            output_path=master_thumb,
            platform=target_plat,
            text1=t1,
            text2=t2,
            text3=t3,
            f1_size=f1,
            f2_size=f2,
            f3_size=f3,
        )
        print(f"🖼️ Master Localized Thumbnail: {master_thumb}")
        VideoBuilder.embed_cover_art(out_master, master_thumb)
    except Exception as e:
        print(f"[Warning] Automated thumbnail generation notice: {e}")

    # Step 7: Single Output Guarantee (Rule 5 in PROJECT_RULES.md)
    VideoBuilder.enforce_single_output_dir(OUTPUT_DIR, out_master, master_thumb)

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
