#!/usr/bin/env python3
"""
Medialab CLI - Unified AI Video Translation & Dubbing Software.
Supports downloading, automated Whisper transcription, manifest editing,
Navoiy-TTS voice cloning, broadcast audio mastering, and localized thumbnail generation.
"""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

# Add project root to sys.path
ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from src.config import DEFAULT_INPUT_VIDEO, DEFAULT_SPEAKER
from src.manifest import JobManifest
from src.speaker_manager import SpeakerManager
from src.transcriber import AudioTranscriber
from src.video_analyzer import VideoAnalyzer


def cmd_download(args):
    """Downloads a YouTube video in 4K, 1440p, 1080p, or best available quality via yt-dlp."""
    from yt_dlp import YoutubeDL

    url = args.url
    quality = args.quality.lower()
    height_filter = "2160" if quality in ["4k", "2160", "2160p"] else (
        "1440" if quality in ["2k", "1440", "1440p"] else (
            "1080" if quality in ["1080", "1080p", "fhd"] else "best"
        )
    )
    format_opt = f"bestvideo[height<={height_filter}]+bestaudio/best" if height_filter != "best" else "bestvideo+bestaudio/best"

    out_dir = Path(args.output_dir) if args.output_dir else (ROOT_DIR / "data" / "input")
    out_dir.mkdir(parents=True, exist_ok=True)
    out_template = str(out_dir / "%(title).100s.%(ext)s")

    print("\n" + "=" * 65)
    print(f"📥 Downloading YouTube Video ({quality.upper()})")
    print(f"URL: {url}")
    print(f"Destination: {out_dir}")
    print("=" * 65)

    ydl_opts = {
        "format": format_opt,
        "merge_output_format": "mp4",
        "outtmpl": out_template,
        "quiet": False,
        "no_warnings": False,
    }

    with YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        downloaded_file = Path(ydl.prepare_filename(info)).with_suffix(".mp4")

    print("\n" + "=" * 65)
    print("✅ Download Complete!")
    print(f"📁 Video Path: {downloaded_file}")
    if args.init:
        print(f"\n🚀 Initializing Translation Job for: {downloaded_file.name}")
        c_args = argparse.Namespace(
            video=str(downloaded_file),
            speaker=args.speaker,
            model="tiny",
            lang=None,
            clean_watermark=False,
            no_transcribe=False,
        )
        cmd_init(c_args)
    else:
        print(f"To initialize translation: medialab init \"{downloaded_file}\"")
    print("=" * 65)


def cmd_probe(args):
    """Probes video resolution, aspect ratio, audio stream and layout."""
    meta = VideoAnalyzer.probe(args.video)
    layout = VideoAnalyzer.calculate_layout(meta)

    print("\n" + "=" * 65)
    print(f"📹 Video Inspection: {Path(args.video).name}")
    print("=" * 65)
    print(f"• Resolution:    {meta.width}x{meta.height} ({meta.aspect_ratio})")
    print(f"• Orientation:   {'Vertical (9:16 Shorts/Reels)' if meta.is_vertical else 'Horizontal (16:9 / Widescreen)'}")
    print(f"• Duration:      {meta.duration:.2f} seconds")
    print(f"• Frame Rate:    {meta.fps} fps")
    print(f"• Audio Stream:  {meta.sample_rate} Hz, {meta.channels} channels")
    print("\n📐 Recommended Subtitle Layout:")
    print(f"• Dimensions:    {layout.card_width}x{layout.card_height} px (border: {layout.border_thickness}px)")
    print(f"• Position:      X={layout.overlay_x}, Y={layout.overlay_y}")
    print(f"• Base Font Size: {layout.base_font_size} pt")
    print("=" * 65)


def cmd_transcribe(args):
    """Transcribes speech from audio/video via Whisper."""
    transcriber = AudioTranscriber(model_size=args.model)
    segments = transcriber.transcribe(args.media, language=args.lang)

    print("\n" + "=" * 65)
    print(f"📝 Transcription Output ({len(segments)} segments):")
    print("=" * 65)
    for i, s in enumerate(segments):
        print(f"[{s.start:5.2f}s - {s.end:5.2f}s] Seg {i:2d}: {s.source_text}")
    print("=" * 65)


def cmd_init(args):
    """Initializes a new job folder, probes video, separates stems, and generates manifest."""
    v_path = Path(args.video).resolve()
    if not v_path.exists():
        print(f"Error: Video file not found at: {v_path}")
        sys.exit(1)

    stem = v_path.stem
    job_dir = ROOT_DIR / "data" / "jobs" / stem
    job_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = job_dir / "manifest.json"

    print("\n" + "=" * 65)
    print(f"🚀 Initializing Translation Job: '{stem}'")
    print(f"📁 Workspace: {job_dir}")
    print("=" * 65)

    # 1. Probe & Layout
    meta = VideoAnalyzer.probe(v_path)
    layout = VideoAnalyzer.calculate_layout(meta)
    print(f"• Video: {meta.width}x{meta.height} ({meta.aspect_ratio}), {meta.duration:.2f}s")
    print(f"• Subtitle Placement: X={layout.overlay_x}, Y={layout.overlay_y}")

    # 2. Transcribe dialogue
    transcribe = not args.no_transcribe
    active_speaker = args.speaker or SpeakerManager.get_speaker(None).id
    manifest = AudioTranscriber.create_manifest_from_video(
        video_path=v_path,
        manifest_output_path=manifest_path,
        speaker=active_speaker,
        transcribe=transcribe,
        whisper_model=args.model,
        language=getattr(args, "lang", None),
        clean_watermark=bool(getattr(args, "clean_watermark", False)),
    )

    print("\n" + "=" * 65)
    print("✅ Project Initialized Successfully!")
    print(f"📄 Translation Manifest: {manifest_path}")
    print("Next Steps:")
    print(f"1. Open '{manifest_path}' and insert Uzbek translations in 'text' fields.")
    print(f"2. Run dubbing: medialab run {manifest_path} --speaker {active_speaker}")
    print("=" * 65)


def cmd_auto_subtitles(args):
    """Regenerates subtitle cards automatically from the manifest's speech segments."""
    manifest_path = Path(args.manifest).resolve()
    manifest = JobManifest.load(manifest_path)

    cards = manifest.auto_generate_subtitle_cards(max_chars_per_line=args.max_chars)
    manifest.save(manifest_path)

    print("\n" + "=" * 65)
    print(f"✅ Generated {len(cards)} Subtitle Cards for '{manifest.name}':")
    print("=" * 65)
    for i, c in enumerate(cards):
        lines_str = " | ".join(c.lines)
        print(f"[{c.start:5.2f}s - {c.end:5.2f}s] Card {i:2d}: {lines_str}")
    print("=" * 65)


def cmd_run(args):
    """Executes the dubbing and localization pipeline for a manifest or video."""
    from src.pipeline import run_pipeline

    target = Path(args.target).resolve()
    if not target.exists():
        print(f"Error: Target path not found: {target}")
        sys.exit(1)

    if target.suffix.lower() == ".json":
        manifest_path = target
        input_video = None
    else:
        manifest_path = None
        input_video = target

    run_pipeline(
        input_video=input_video,
        manifest_path=manifest_path,
        burn_subtitles=args.burn_subtitles,
        speaker=args.speaker,
        emotion=args.emotion,
        speed=args.speed,
        clean_watermark=args.clean_watermark,
        force_tts=args.force_tts,
        output_path=args.output,
        resolution=args.resolution,
        qc_check=not args.no_qc,
    )


def cmd_thumbnail(args):
    """
    Generates localized Uzbek YouTube and social media thumbnails.
    Supports automatic keyframe extraction directly from video without needing an external image,
    and formats for YouTube (16:9), Instagram Post (1:1), Reels/Shorts (9:16), and Feed (4:5).
    """
    from src.thumbnail_generator import PRESET_VARIANTS, ThumbnailGenerator, VIDEO_EXTENSIONS

    target = args.target
    master_file = ROOT_DIR / "data" / "output" / "thumbnail.jpg"
    master_file.parent.mkdir(parents=True, exist_ok=True)

    base_thumb = None
    is_video = False

    if target:
        t_path = Path(target)
        if t_path.exists():
            if t_path.suffix.lower() in [".jpg", ".jpeg", ".png", ".webp"]:
                base_thumb = t_path
            elif t_path.suffix.lower() in VIDEO_EXTENSIONS:
                base_thumb = t_path
                is_video = True
        elif str(target).startswith("http"):
            dl_path = ROOT_DIR / "data" / "input" / "downloaded_thumbnail.jpg"
            base_thumb = ThumbnailGenerator.download_thumbnail(target, dl_path)

    # If no target specified or not found, look for video or image in data/input/
    if not base_thumb or not base_thumb.exists():
        for cand in [
            ROOT_DIR / "data" / "input" / "thumbnail_maxres.jpg",
            ROOT_DIR / "data" / "input" / "why_algorithms.mp4",
        ]:
            if cand.exists():
                base_thumb = cand
                if cand.suffix.lower() in VIDEO_EXTENSIONS:
                    is_video = True
                break

    if not base_thumb or not base_thumb.exists():
        print("Error: No base image or video found. Provide video path, image path, or YouTube URL.")
        sys.exit(1)

    # Check if user requested candidate frames extraction
    if getattr(args, "candidates", False) and is_video:
        cand_dir = ROOT_DIR / "data" / "input" / "candidates"
        print(f"\n[ThumbnailGenerator] Extracting candidate frames from video: {base_thumb.name}...")
        cands = ThumbnailGenerator.extract_candidates(base_thumb, cand_dir, count=6)
        print("✅ Candidate frames extracted:")
        for ts, p in cands:
            print(f"   • t = {ts:5.1f}s -> {p}")
        return

    # If video, extract keyframe
    if is_video:
        ts = getattr(args, "timestamp", None)
        print(f"\n[ThumbnailGenerator] Extracting optimal keyframe from video ({base_thumb.name})...")
        base_thumb = ThumbnailGenerator.extract_best_frame(base_thumb, timestamp_sec=ts)

    print("\n" + "=" * 65)
    print("🎨 Generating Localized Uzbek Thumbnails")
    print(f"Base Source: {base_thumb}")
    platform = getattr(args, "platform", "youtube")
    print(f"Target Platform: {platform.upper()}")
    print("=" * 65)

    var_conf = PRESET_VARIANTS.get(args.variant, PRESET_VARIANTS["1"])
    t1 = args.text1 or var_conf["t1"]
    t2 = args.text2 or var_conf["t2"]
    t3 = args.text3 or var_conf["t3"]

    if platform == "all":
        staging_dir = ROOT_DIR / "data" / "input" / ".social_thumbnails"
        results = ThumbnailGenerator.generate_multiplatform_pack(
            base_image_or_video=base_thumb,
            output_dir=staging_dir,
            variant=args.variant,
            text1=t1,
            text2=t2,
            text3=t3,
        )
        print("✅ Multi-platform thumbnail pack generated:")
        for plat, p in results.items():
            print(f"   • {plat:10s}: {p}")
        print(f"⭐ Master output thumbnail updated: {master_file}")
    elif platform in ["instagram", "reels", "feed"]:
        ThumbnailGenerator.render_social_thumbnail(
            base_image_path=base_thumb,
            output_path=master_file,
            platform=platform,
            text1=t1,
            text2=t2,
            text3=t3,
        )
        print(f"✅ Master {platform.upper()} thumbnail created: {master_file}")
    elif args.all:
        variants_dir = ROOT_DIR / "data" / "input" / ".variants"
        results = ThumbnailGenerator.generate_variants(base_thumb, variants_dir, primary_variant=args.variant)
        print(f"✅ Generated {len(results)} thumbnail variants in: {variants_dir}")
        print(f"⭐ Master thumbnail set from variant {args.variant}: {master_file}")
    else:
        ThumbnailGenerator.render_uzbek_thumbnail(
            base_image_path=base_thumb,
            output_path=master_file,
            text1=t1,
            text2=t2,
            text3=t3,
            f1_size=var_conf["f1_size"],
            f2_size=var_conf["f2_size"],
            f3_size=var_conf["f3_size"],
        )
        print(f"✅ Master thumbnail variant {args.variant} created: {master_file}")

    # Enforce Rule 5 & Rule 8: Strictly clean any extra thumbnails folder in data/output/
    extra_dir = ROOT_DIR / "data" / "output" / "thumbnails"
    if extra_dir.exists():
        shutil.rmtree(extra_dir, ignore_errors=True)

    # Automatically embed cover art if master video exists
    master_video = ROOT_DIR / "data" / "output" / "video_uzbek_full.mp4"
    if master_video.exists() and master_file.exists():
        from src.video_builder import VideoBuilder
        try:
            VideoBuilder.embed_cover_art(master_video, master_file)
            print(f"🎬 Synced and embedded cover art directly into: {master_video}")
        except Exception as e:
            print(f"[Warning] Could not re-embed cover art: {e}")


def cmd_status(args):
    """Audits system setup, models, voice profiles, jobs, and outputs."""
    from src.status_reporter import StatusReporter

    StatusReporter.report()


def cmd_voices(args):
    """Voice profile management subcommands."""
    sub = args.voice_cmd
    if sub == "list" or not sub:
        SpeakerManager.print_speakers()
    elif sub == "add":
        SpeakerManager.register_speaker(
            name=args.name,
            audio_path=args.audio,
            speaker_id=args.id,
            description=args.description or "",
            prompt_text=getattr(args, "prompt_text", "") or "",
            default_emotion=args.emotion or "calm",
            auto_transcribe=bool(getattr(args, "transcribe", False)),
        )
        print(f"✅ Voice profile '{args.name}' registered successfully!")
    elif sub == "from-video":
        SpeakerManager.register_from_video(
            video_path=args.video,
            name=args.name,
            speaker_id=args.id,
            start_sec=args.start,
            duration_sec=args.duration,
            description=args.description or "",
            prompt_text=getattr(args, "prompt_text", "") or "",
            default_emotion=args.emotion or "calm",
            auto_transcribe=bool(getattr(args, "transcribe", False)),
        )
        print(f"✅ Voice profile '{args.name}' extracted and registered from video!")
    elif sub == "default":
        profile = SpeakerManager.set_default_speaker(args.speaker)
        print(f"✅ Default speaker set to: {profile.name} ({profile.id})")
    elif sub == "test":
        profile = SpeakerManager.get_speaker(args.speaker)
        out_wav = ROOT_DIR / "data" / "audio" / f"test_{profile.id}.wav"
        from src.tts import NavoiyTTSEngine

        engine = NavoiyTTSEngine()
        text = args.text or "Jimlik orzularni asraydi."
        engine.synthesize(
            text,
            profile.resolved_audio_path,
            out_wav,
            emotion=profile.default_emotion,
            prompt_text=profile.prompt_text,
        )
        print(f"✅ Test audio generated at: {out_wav}")


def cmd_video(args):
    """Video engine subcommands: probe, trim, extract-audio, extract-frame, extract-candidates, compress, upscale-ai."""
    from src.video_engine import VideoEngine

    sub = args.video_cmd
    if not sub:
        print("Usage: medialab video {probe,trim,extract-audio,extract-frame,extract-candidates,compress,upscale-ai} ...")
        return

    if sub == "probe":
        cmd_probe(args)
    elif sub == "trim":
        out = args.output or Path(args.video).with_stem(f"{Path(args.video).stem}_trimmed")
        VideoEngine.trim(args.video, output_path=out, start_sec=args.start, duration_sec=args.duration)
        print(f"✅ Video trimmed successfully to: {out}")
    elif sub == "extract-audio":
        out = args.output or Path(args.video).with_suffix(".wav")
        VideoEngine.extract_audio(args.video, output_path=out, sample_rate=args.sample_rate)
        print(f"✅ Extracted pristine audio to: {out}")
    elif sub == "extract-frame":
        out = args.output or Path(args.video).with_stem(f"{Path(args.video).stem}_frame").with_suffix(".jpg")
        VideoEngine.extract_best_frame(args.video, output_path=out, timestamp_sec=args.timestamp)
        print(f"✅ Extracted video frame to: {out}")
    elif sub == "extract-candidates":
        out_d = args.output_dir or (Path(args.video).parent / f"{Path(args.video).stem}_candidates")
        cands = VideoEngine.extract_candidates(args.video, output_dir=out_d, count=args.count)
        print(f"✅ Extracted {len(cands)} candidate frames in: {out_d}")
        for ts, p in cands:
            print(f"   • t = {ts:5.1f}s -> {p.name}")
    elif sub == "compress":
        out = args.output or Path(args.video).with_stem(f"{Path(args.video).stem}_compressed")
        VideoEngine.compress(args.video, output_path=out, quality=args.quality, target_resolution=args.resolution)
        print(f"✅ Compressed video saved to: {out}")
    elif sub == "upscale-ai":
        out = args.output or Path(args.video).with_stem(f"{Path(args.video).stem}_4k_ai")
        VideoEngine.upscale_ai(
            args.video,
            output_path=out,
            scale=args.scale,
            model_name=args.model,
            audio_path=args.audio,
            bitrate=args.bitrate,
            start_sec=args.start,
            duration_sec=args.duration,
        )
        print(f"✅ AI-upscaled 4K video saved to: {out}")


def cmd_audio(args):
    """Audio engine subcommands: separate, transcribe, synthesize, master."""
    from src.audio_engine import AudioEngine

    sub = args.audio_cmd
    if not sub:
        print("Usage: medialab audio {separate,transcribe,synthesize,master} ...")
        return

    if sub == "separate":
        no_vox, vox = AudioEngine.separate(args.media, output_dir=args.output_dir)
        print("✅ Separated stems:")
        print(f"   • Instrumental: {no_vox}")
        print(f"   • Vocals:       {vox}")
    elif sub == "transcribe":
        cmd_transcribe(args)
    elif sub == "synthesize":
        out = AudioEngine.synthesize(
            text=args.text,
            speaker=args.speaker,
            output_path=args.output,
            emotion=args.emotion,
            speed=args.speed,
        )
        print(f"✅ Synthesized Uzbek speech audio saved to: {out}")
    elif sub == "master":
        out = AudioEngine.master(
            background_path=args.background,
            vocals_path=args.vocals,
            output_path=args.output,
            bg_volume=args.bg_volume,
            vocal_volume=args.vocal_volume,
        )
        print(f"✅ Mastered EBU R128 (-14 LUFS) broadcast audio saved to: {out}")


def cmd_image(args):
    """Image engine subcommands: thumbnail, optimize, crop, upscale-ai."""
    from src.image_engine import ImageEngine

    sub = args.image_cmd
    if not sub:
        print("Usage: medialab image {thumbnail,optimize,crop,upscale-ai} ...")
        return

    if sub == "thumbnail":
        cmd_thumbnail(args)
    elif sub == "optimize":
        out = args.output or Path(args.image).with_stem(f"{Path(args.image).stem}_optimized")
        ImageEngine.optimize(args.image, output_path=out, max_width=args.max_width, quality=args.quality)
        print(f"✅ Optimized image saved to: {out}")
    elif sub == "crop":
        out = args.output or Path(args.image).with_stem(f"{Path(args.image).stem}_{args.ratio.replace(':', '_')}")
        ImageEngine.crop_social(args.image, output_path=out, aspect_ratio=args.ratio)
        print(f"✅ Cropped image ({args.ratio}) saved to: {out}")
    elif sub == "upscale-ai":
        out = args.output or Path(args.image).with_stem(f"{Path(args.image).stem}_4k_ai")
        ImageEngine.upscale_ai(
            args.image,
            output_path=out,
            scale=args.scale,
            model_name=args.model,
        )
        print(f"✅ AI-upscaled image saved to: {out}")


def cmd_subtitles(args):
    """Subtitles engine subcommands: export-srt, export-vtt."""
    from src.linguistics_engine import LinguisticsEngine
    from src.manifest import JobManifest

    sub = args.subtitles_cmd
    if not sub:
        print("Usage: medialab subtitles {export-srt,export-vtt} ...")
        return

    manifest = JobManifest.load(args.manifest)
    target_segments = manifest.subtitle_cards if manifest.subtitle_cards else manifest.speech_segments

    if sub == "export-srt":
        out = args.output or Path(args.manifest).with_suffix(".srt")
        LinguisticsEngine.export_srt(target_segments, out)
        print(f"✅ Exported SRT subtitles to: {out}")
    elif sub == "export-vtt":
        out = args.output or Path(args.manifest).with_suffix(".vtt")
        LinguisticsEngine.export_vtt(target_segments, out)
        print(f"✅ Exported VTT subtitles to: {out}")


def cmd_animate(args):
    """Renders an informational animated video from a storyboard JSON with Navoiy-TTS."""
    from src.animation import AnimationEngine

    out_vid = AnimationEngine.build(
        project=args.storyboard,
        output_path=args.output,
        resolution=args.resolution,
        use_tts=not args.no_tts,
        force_resynth=args.force_resynth,
    )
    print(f"✅ Animated video rendered to: {out_vid}")


def cmd_studio(args):
    """Renders a viral React/Remotion 2D documentary motion-graphics video synced to Navoiy-TTS & Whisper."""
    from src.animation import RemotionStudioBridge

    out_vid = RemotionStudioBridge.build(
        project=args.storyboard,
        video_format=args.format,
        resolution=args.resolution,
        output_path=args.output,
        use_tts=not args.no_tts,
        use_whisper=not args.no_whisper,
        force_resynth=args.force_resynth,
    )
    print(f"✅ Viral Remotion Studio video rendered to: {out_vid}")


def main():
    parser = argparse.ArgumentParser(
        prog="medialab",
        description="Medialab - Professional AI Video Translation & Dubbing Software for Uzbek",
    )
    subparsers = parser.add_subparsers(dest="subcommand", help="Available Commands")

    # Command: status
    subparsers.add_parser("status", help="Inspect system health, neural models, voices, and active jobs")

    # Command: download
    p_dl = subparsers.add_parser("download", help="Download YouTube video in 4K or best quality")
    p_dl.add_argument("url", help="YouTube video URL")
    p_dl.add_argument("--quality", default="4k", choices=["4k", "2k", "1080", "best"], help="Maximum video quality")
    p_dl.add_argument("--output-dir", default=None, help="Output directory (default: data/input/)")
    p_dl.add_argument("--init", action="store_true", help="Automatically initialize translation job after download")
    p_dl.add_argument("--speaker", default=None, help=f"Default voice profile if initializing (default: active or {DEFAULT_SPEAKER})")

    # Command: probe
    p_probe = subparsers.add_parser("probe", help="Inspect video resolution, aspect ratio and layout")
    p_probe.add_argument("video", help="Path to video file")

    # Command: transcribe
    p_trans = subparsers.add_parser("transcribe", help="Transcribe foreign speech via Whisper")
    p_trans.add_argument("media", help="Path to video or audio file")
    p_trans.add_argument("--model", default="tiny", choices=["tiny", "base", "small"], help="Whisper model size")
    p_trans.add_argument("--lang", default=None, help="Language code (e.g. en, ru, tr)")

    # Command: init
    p_init = subparsers.add_parser("init", help="Initialize a translation job for a new video")
    p_init.add_argument("video", help="Path to input video to translate")
    p_init.add_argument("--speaker", default=None, help=f"Default voice profile (default: active or {DEFAULT_SPEAKER})")
    p_init.add_argument("--model", default="tiny", help="Whisper model size for transcription")
    p_init.add_argument("--lang", default=None, help="Source audio language code (e.g. en, ru, tr)")
    p_init.add_argument("--clean-watermark", action="store_true", help="Enable Big-LaMa watermark removal in manifest")
    p_init.add_argument("--no-transcribe", action="store_true", help="Skip automatic Whisper speech transcription")

    # Command: auto-subtitles
    p_subs = subparsers.add_parser("auto-subtitles", help="Regenerate subtitle cards from manifest segments")
    p_subs.add_argument("manifest", help="Path to job manifest JSON")
    p_subs.add_argument("--max-chars", type=int, default=26, help="Max characters per line before splitting")

    # Command: run
    p_run = subparsers.add_parser("run", help="Run full dubbing & localization pipeline")
    p_run.add_argument("target", help="Path to job manifest JSON or input video MP4")
    p_run.add_argument("--speaker", default=None, help=f"Override voice profile (default: manifest or {DEFAULT_SPEAKER})")
    p_run.add_argument("--emotion", default=None, help="Override emotion preset (calm, warm, happy, etc.)")
    p_run.add_argument("--speed", type=float, default=1.0, help="Speech tempo multiplier")
    p_run.add_argument("--resolution", default=None, choices=["1080p", "4k", "2160p"], help="Target video output resolution")
    p_run.add_argument("--output", default=None, help="Custom output MP4 path (default: data/output/video_uzbek_full.mp4)")
    p_run.add_argument("--clean-watermark", action="store_true", default=None, help="Enable Big-LaMa watermark removal")
    p_run.add_argument("--force-tts", action="store_true", help="Force re-synthesis of speech segments")
    p_run.add_argument("--no-qc", action="store_true", help="Skip automated Whisper QC loop (not recommended)")
    p_run.add_argument("--burn-subtitles", action="store_true", default=False, help="Burn subtitle cards onto video (default: False, pure dubbing)")

    # Command: thumbnail
    p_thumb = subparsers.add_parser("thumbnail", help="Generate localized Uzbek YouTube & social thumbnails")
    p_thumb.add_argument("target", nargs="?", default=None, help="Base image, video, or YouTube URL")
    p_thumb.add_argument("--platform", default="youtube", choices=["youtube", "instagram", "reels", "feed", "all"], help="Target platform (youtube, instagram, reels, feed, all)")
    p_thumb.add_argument("--timestamp", type=float, default=None, help="Extract frame at specific timestamp from video")
    p_thumb.add_argument("--candidates", action="store_true", help="Extract candidate frames across video duration")
    p_thumb.add_argument("--variant", default="1", choices=["1", "2", "3", "4"], help="Preset layout variant (1-4, default: 1)")
    p_thumb.add_argument("--all", action="store_true", help="Generate all 4 preset variants")
    p_thumb.add_argument("--text1", default=None, help="Custom text for Box 1 (Orange)")
    p_thumb.add_argument("--text2", default=None, help="Custom text for Box 2 (White)")
    p_thumb.add_argument("--text3", default=None, help="Custom text for Box 3 (Orange)")

    # Command: voices
    p_v = subparsers.add_parser("voices", help="Manage multi-speaker voice profiles")
    v_subs = p_v.add_subparsers(dest="voice_cmd")

    v_subs.add_parser("list", help="List registered voices")
    v_add = v_subs.add_parser("add", help="Add speaker from audio file")
    v_add.add_argument("--name", required=True, help="Speaker display name")
    v_add.add_argument("--audio", required=True, help="Path to reference WAV/MP3")
    v_add.add_argument("--id", default=None, help="Unique slug ID")
    v_add.add_argument("--description", default="", help="Profile description")
    v_add.add_argument("--prompt-text", default="", help="Transcript of reference audio for zero-shot cloning")
    v_add.add_argument("--transcribe", action="store_true", help="Auto-transcribe prompt_text via Whisper if omitted")
    v_add.add_argument("--emotion", default="calm", help="Default emotion")

    v_vid = v_subs.add_parser("from-video", help="Extract voice from video clip")
    v_vid.add_argument("--video", required=True, help="Path to video")
    v_vid.add_argument("--name", required=True, help="Speaker display name")
    v_vid.add_argument("--start", type=float, default=0.0, help="Start offset in seconds")
    v_vid.add_argument("--duration", type=float, default=6.0, help="Duration in seconds")
    v_vid.add_argument("--id", default=None, help="Unique slug ID")
    v_vid.add_argument("--description", default="", help="Profile description")
    v_vid.add_argument("--prompt-text", default="", help="Transcript of extracted clip for zero-shot cloning")
    v_vid.add_argument("--transcribe", action="store_true", help="Auto-transcribe prompt_text via Whisper if omitted")
    v_vid.add_argument("--emotion", default="calm", help="Default emotion")

    v_def = v_subs.add_parser("default", help="Set default speaker profile")
    v_def.add_argument("speaker", help="Speaker name or ID")

    v_test = v_subs.add_parser("test", help="Synthesize test speech for speaker")
    v_test.add_argument("speaker", help="Speaker name or ID")
    v_test.add_argument("--text", default="Jimlik orzularni asraydi.", help="Test text to speak")

    # Domain Group: video
    p_video_group = subparsers.add_parser("video", help="Video engine: probe, trim, extract-audio, compress, upscale-ai")
    video_subs = p_video_group.add_subparsers(dest="video_cmd")
    p_vg_probe = video_subs.add_parser("probe", help="Inspect video metadata and layout")
    p_vg_probe.add_argument("video", help="Path to video file")

    p_vg_trim = video_subs.add_parser("trim", help="Zero-loss stream trimming")
    p_vg_trim.add_argument("video", help="Path to input video")
    p_vg_trim.add_argument("--start", type=float, default=0.0, help="Start time in seconds")
    p_vg_trim.add_argument("--duration", type=float, default=None, help="Duration in seconds")
    p_vg_trim.add_argument("--output", default=None, help="Output trimmed video path")

    p_vg_ext = video_subs.add_parser("extract-audio", help="Extract pristine audio stream")
    p_vg_ext.add_argument("video", help="Path to input video")
    p_vg_ext.add_argument("--output", default=None, help="Output audio path (.wav or .mp3)")
    p_vg_ext.add_argument("--sample-rate", type=int, default=48000, help="Audio sample rate (default 48000)")

    p_vg_frame = video_subs.add_parser("extract-frame", help="Extract video frame at timestamp or auto-pick best")
    p_vg_frame.add_argument("video", help="Path to input video")
    p_vg_frame.add_argument("--timestamp", type=float, default=None, help="Timestamp in seconds (default: auto best)")
    p_vg_frame.add_argument("--output", default=None, help="Output image path (.jpg)")

    p_vg_cands = video_subs.add_parser("extract-candidates", help="Extract preview candidate frames across video")
    p_vg_cands.add_argument("video", help="Path to input video")
    p_vg_cands.add_argument("--count", type=int, default=6, help="Number of candidate frames")
    p_vg_cands.add_argument("--output-dir", default=None, help="Output directory for candidate frames")

    p_vg_comp = video_subs.add_parser("compress", help="Compress video for web/social")
    p_vg_comp.add_argument("video", help="Path to input video")
    p_vg_comp.add_argument("--output", default=None, help="Output compressed video path")
    p_vg_comp.add_argument("--quality", choices=["high", "medium", "low"], default="medium", help="Compression quality")
    p_vg_comp.add_argument("--resolution", choices=["1080p", "720p", "480p"], default=None, help="Target resolution")

    p_vg_up = video_subs.add_parser("upscale-ai", help="AI Super-Resolution 4K upscaler via Real-ESRGAN")
    p_vg_up.add_argument("video", help="Path to input video")
    p_vg_up.add_argument("--output", default=None, help="Output 4K video path")
    p_vg_up.add_argument("--scale", type=int, default=2, choices=[2, 3, 4], help="Upscaling factor (default: 2 for 1080p->4K)")
    p_vg_up.add_argument("--model", default="realesr-animevideov3", choices=["realesr-animevideov3", "realesrgan-x4plus-anime", "realesrgan-x4plus"], help="Real-ESRGAN model architecture")
    p_vg_up.add_argument("--bitrate", default="35000k", help="Video bitrate (default: 35000k for broadcast 4K)")
    p_vg_up.add_argument("--audio", default=None, help="Optional external audio track to multiplex")
    p_vg_up.add_argument("--start", type=float, default=None, help="Start offset in seconds (for clipping/preview)")
    p_vg_up.add_argument("--duration", type=float, default=None, help="Duration in seconds (for clipping/preview)")

    # Domain Group: audio
    p_audio_group = subparsers.add_parser("audio", help="Audio engine: separate, transcribe, synthesize, master")
    audio_subs = p_audio_group.add_subparsers(dest="audio_cmd")

    p_ag_sep = audio_subs.add_parser("separate", help="Separate stems via Meta Demucs")
    p_ag_sep.add_argument("media", help="Path to audio or video")
    p_ag_sep.add_argument("--output-dir", default=None, help="Output stems directory")

    p_ag_tra = audio_subs.add_parser("transcribe", help="Transcribe speech via Whisper")
    p_ag_tra.add_argument("media", help="Path to audio or video")
    p_ag_tra.add_argument("--model", default="tiny", choices=["tiny", "base", "small"], help="Whisper model")
    p_ag_tra.add_argument("--lang", default=None, help="Language code")

    p_ag_syn = audio_subs.add_parser("synthesize", help="Synthesize authentic Uzbek speech")
    p_ag_syn.add_argument("text", help="Text to speak")
    p_ag_syn.add_argument("--speaker", default=None, help=f"Voice profile (default: active or {DEFAULT_SPEAKER})")
    p_ag_syn.add_argument("--output", default=None, help="Output WAV path")
    p_ag_syn.add_argument("--emotion", default="calm", help="Emotion preset")
    p_ag_syn.add_argument("--speed", type=float, default=1.0, help="Speech tempo")

    p_ag_mas = audio_subs.add_parser("master", help="Broadcast mastering (EBU R128 -14 LUFS)")
    p_ag_mas.add_argument("--background", required=True, help="Background music WAV/MP3")
    p_ag_mas.add_argument("--vocals", required=True, help="Dubbed vocal WAV")
    p_ag_mas.add_argument("--output", required=True, help="Output mastered audio WAV")
    p_ag_mas.add_argument("--bg-volume", type=float, default=0.35, help="Background music gain")
    p_ag_mas.add_argument("--vocal-volume", type=float, default=1.55, help="Vocal gain")

    # Domain Group: image
    p_img_group = subparsers.add_parser("image", help="Image engine: thumbnail, optimize, crop, upscale-ai")
    img_subs = p_img_group.add_subparsers(dest="image_cmd")

    p_ig_th = img_subs.add_parser("thumbnail", help="Generate localized YouTube & social thumbnails")
    p_ig_th.add_argument("target", nargs="?", default=None, help="Base image or video")
    p_ig_th.add_argument("--platform", default="youtube", choices=["youtube", "instagram", "reels", "feed", "all"], help="Target platform (youtube, instagram, reels, feed, all)")
    p_ig_th.add_argument("--timestamp", type=float, default=None, help="Extract frame at specific timestamp from video")
    p_ig_th.add_argument("--candidates", action="store_true", help="Extract candidate frames across video duration")
    p_ig_th.add_argument("--variant", default="1", choices=["1", "2", "3", "4"], help="Preset variant")
    p_ig_th.add_argument("--all", action="store_true", help="Generate all 4 variants")
    p_ig_th.add_argument("--text1", default=None, help="Box 1 text")
    p_ig_th.add_argument("--text2", default=None, help="Box 2 text")
    p_ig_th.add_argument("--text3", default=None, help="Box 3 text")

    p_ig_opt = img_subs.add_parser("optimize", help="Compress and optimize image")
    p_ig_opt.add_argument("image", help="Path to input image")
    p_ig_opt.add_argument("--output", default=None, help="Output image path")
    p_ig_opt.add_argument("--max-width", type=int, default=1920, help="Max image width")
    p_ig_opt.add_argument("--quality", type=int, default=90, help="Image quality (1-100)")

    p_ig_crop = img_subs.add_parser("crop", help="Crop image to social aspect ratio")
    p_ig_crop.add_argument("image", help="Path to input image")
    p_ig_crop.add_argument("--ratio", choices=["1:1", "16:9", "9:16", "4:5"], default="1:1", help="Aspect ratio")
    p_ig_crop.add_argument("--output", default=None, help="Output cropped image path")

    p_ig_up = img_subs.add_parser("upscale-ai", help="AI Super-Resolution upscaler via Real-ESRGAN")
    p_ig_up.add_argument("image", help="Path to input image")
    p_ig_up.add_argument("--output", default=None, help="Output upscaled image path")
    p_ig_up.add_argument("--scale", type=int, default=2, choices=[2, 3, 4], help="Upscaling factor (default: 2)")
    p_ig_up.add_argument("--model", default="realesr-animevideov3", choices=["realesr-animevideov3", "realesrgan-x4plus-anime", "realesrgan-x4plus"], help="Real-ESRGAN model architecture")

    # Domain Group: subtitles
    p_sub_group = subparsers.add_parser("subtitles", help="Subtitles engine: export-srt, export-vtt")
    sub_subs = p_sub_group.add_subparsers(dest="subtitles_cmd")

    p_sg_srt = sub_subs.add_parser("export-srt", help="Export manifest to standard SRT")
    p_sg_srt.add_argument("manifest", help="Path to job manifest JSON")
    p_sg_srt.add_argument("--output", default=None, help="Output .srt path")

    p_sg_vtt = sub_subs.add_parser("export-vtt", help="Export manifest to standard WebVTT")
    p_sg_vtt.add_argument("manifest", help="Path to job manifest JSON")
    p_sg_vtt.add_argument("--output", default=None, help="Output .vtt path")

    # Command: animate
    p_anim = subparsers.add_parser("animate", help="Render 2D animated explainer video from storyboard JSON")
    p_anim.add_argument("storyboard", help="Path to storyboard.json")
    p_anim.add_argument("--resolution", default=None, choices=["720p", "1080p", "4k", "reels"], help="Target resolution")
    p_anim.add_argument("--output", default=None, help="Output MP4 path (default: data/output/video_uzbek_full.mp4)")
    p_anim.add_argument("--no-tts", action="store_true", help="Skip TTS and render visual preview with ambient score")
    p_anim.add_argument("--force-resynth", action="store_true", help="Re-synthesize all scene narrations")

    # Command: studio (Remotion viral 2D documentary motion graphics)
    p_studio = subparsers.add_parser("studio", help="Render viral React/Remotion 2D documentary motion graphics with Navoiy-TTS & Whisper")
    p_studio.add_argument("storyboard", help="Path to storyboard.json")
    p_studio.add_argument("--format", default="youtube", choices=["youtube", "reels"], help="Canvas format: youtube (16:9) or reels (9:16)")
    p_studio.add_argument("--resolution", default="1080p", choices=["1080p", "4k"], help="Resolution for youtube format (default: 1080p)")
    p_studio.add_argument("--output", default=None, help="Output MP4 path (default: data/output/video_uzbek_full.mp4)")
    p_studio.add_argument("--no-tts", action="store_true", help="Skip TTS and render visual preview with SFX + ambient score")
    p_studio.add_argument("--no-whisper", action="store_true", help="Use proportional word alignment instead of Whisper")
    p_studio.add_argument("--force-resynth", action="store_true", help="Re-synthesize all scene narrations")

    args = parser.parse_args()

    if not args.subcommand:
        parser.print_help()
        sys.exit(0)

    dispatch = {
        "status": cmd_status,
        "download": cmd_download,
        "probe": cmd_probe,
        "transcribe": cmd_transcribe,
        "init": cmd_init,
        "auto-subtitles": cmd_auto_subtitles,
        "run": cmd_run,
        "thumbnail": cmd_thumbnail,
        "voices": cmd_voices,
        "video": cmd_video,
        "audio": cmd_audio,
        "image": cmd_image,
        "subtitles": cmd_subtitles,
        "animate": cmd_animate,
        "studio": cmd_studio,
    }

    handler = dispatch.get(args.subcommand)
    if handler:
        handler(args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
