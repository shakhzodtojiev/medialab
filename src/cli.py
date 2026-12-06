#!/usr/bin/env python3
"""
Medialab CLI - Unified AI Video Translation & Dubbing Software.
Supports downloading, automated Whisper transcription, manifest editing,
Navoiy-TTS voice cloning, broadcast audio mastering, and localized thumbnail generation.
"""

from __future__ import annotations

import argparse
import shutil
import os
import sys
from pathlib import Path

# Add project root to sys.path
ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from src.config import DEFAULT_SPEAKER
from src.manifest import JobManifest
from src.speaker_manager import SpeakerManager
from src.transcriber import AudioTranscriber
from src.video_analyzer import VideoAnalyzer


def _build_ytdlp_format(quality: str) -> str:
    """Build an orientation-aware yt-dlp format selector supporting both 16:9 and 9:16 up to 4K."""
    q = quality.lower().strip()
    bounds_map = {
        "4k": (3840, 2160),
        "2160": (3840, 2160),
        "2160p": (3840, 2160),
        "2k": (2560, 1440),
        "1440": (2560, 1440),
        "1440p": (2560, 1440),
        "1080": (1920, 1080),
        "1080p": (1920, 1080),
        "fhd": (1920, 1080),
    }
    bounds = bounds_map.get(q)
    if not bounds:
        return "bestvideo+bestaudio/best"
    long_edge, short_edge = bounds
    return (
        f"(bestvideo[aspect_ratio<1][width<={short_edge}][height<={long_edge}]/"
        f"bestvideo[height<={short_edge}][width<={long_edge}]/"
        f"bestvideo[height<={short_edge}])+bestaudio/best"
    )


def cmd_download(args):
    """Downloads a YouTube video in 4K, 1440p, 1080p, or best available quality via yt-dlp."""
    from yt_dlp import YoutubeDL

    url = args.url
    quality = args.quality.lower()
    format_opt = _build_ytdlp_format(quality)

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
    cookies_browser = getattr(args, "cookies_from_browser", None)
    if cookies_browser:
        ydl_opts["cookiesfrombrowser"] = (cookies_browser,)

    with YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        req_downloads = info.get("requested_downloads") or []
        raw_fp = req_downloads[0].get("filepath") if req_downloads and isinstance(req_downloads[0], dict) else None
        downloaded_file = Path(raw_fp) if raw_fp else Path(ydl.prepare_filename(info)).with_suffix(".mp4")
        if downloaded_file.suffix.lower() != ".mp4" and downloaded_file.with_suffix(".mp4").exists():
            downloaded_file = downloaded_file.with_suffix(".mp4")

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
    AudioTranscriber.create_manifest_from_video(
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
    elif platform in ["instagram", "reels", "shorts", "feed", "square"]:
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
    master_video = ROOT_DIR / "data" / "output" / "video.mp4"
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
        from src.tts import create_tts_engine

        engine = create_tts_engine(speaker=profile.id)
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
        out = args.output or Path(args.video).with_stem(f"{Path(args.video).stem}_compressed").with_suffix(".mp4")
        VideoEngine.compress(args.video, output_path=out, quality=args.quality, target_resolution=args.resolution)
        print(f"✅ Compressed video saved to: {out}")
    elif sub == "upscale-ai":
        out = args.output or Path(args.video).with_stem(f"{Path(args.video).stem}_4k_ai").with_suffix(".mp4")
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
    elif sub == "broll":
        out = args.output or Path(args.a_roll).with_stem(f"{Path(args.a_roll).stem}_broll").with_suffix(".mp4")
        VideoEngine.insert_broll(
            args.a_roll,
            args.b_roll,
            output_path=out,
            start_sec=args.start,
            duration_sec=args.duration,
            mode=args.mode,
            pip_position=args.pip_pos,
        )
        print(f"✅ Inserted B-Roll overlay to: {out}")
    elif sub == "jumpcut":
        out = args.output or Path(args.video).with_stem(f"{Path(args.video).stem}_jumpcut").with_suffix(".mp4")
        VideoEngine.remove_silences(
            args.video,
            output_path=out,
            noise_db=args.threshold,
            min_silence_sec=args.min_silence,
        )
        print(f"✅ Auto Jump-Cut video saved to: {out}")
    elif sub == "concat":
        out = args.output or Path(args.clips[0]).with_stem(f"{Path(args.clips[0]).stem}_merged").with_suffix(".mp4")
        VideoEngine.concat_clips(
            args.clips,
            output_path=out,
            transition=args.transition,
            transition_sec=args.fade_sec,
        )
        print(f"✅ Concatenated clips to: {out}")
    elif sub == "grade":
        out = args.output or Path(args.video).with_stem(f"{Path(args.video).stem}_{args.preset}").with_suffix(".mp4")
        VideoEngine.color_grade(args.video, output_path=out, preset=args.preset)
        print(f"✅ Color-graded video ({args.preset}) saved to: {out}")
    elif sub == "speed":
        out = args.output or Path(args.video).with_stem(f"{Path(args.video).stem}_x{args.factor}").with_suffix(".mp4")
        VideoEngine.change_speed(args.video, output_path=out, factor=args.factor)
        print(f"✅ Speed-adjusted video saved to: {out}")
    elif sub == "reframe":
        out = args.output or Path(args.video).with_stem(f"{Path(args.video).stem}_{args.platform}").with_suffix(".mp4")
        VideoEngine.reframe(
            args.video,
            output_path=out,
            platform=args.platform,
            blur_bg=not args.crop,
            smart_track=getattr(args, "smart_track", False),
        )
        print(f"✅ Reframed video for {args.platform} saved to: {out}")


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
    elif sub == "enhance":
        out = args.output or Path(args.media).with_stem(f"{Path(args.media).stem}_enhanced")
        AudioEngine.enhance_voice(args.media, output_path=out)
        print(f"✅ Enhanced vocal clarity (-14 LUFS) saved to: {out}")
    elif sub == "fade":
        out = args.output or Path(args.media).with_stem(f"{Path(args.media).stem}_faded")
        AudioEngine.fade_audio(args.media, output_path=out, fade_in=args.fade_in, fade_out=args.fade_out)
        print(f"✅ Applied audio fades to: {out}")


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


def cmd_formats(args):
    """Displays canonical YouTube and Instagram format, resolution, bitrate, and audio specifications."""
    from src.platforms import PLATFORM_SPECS

    print("\n" + "=" * 82)
    print("📐 YOUTUBE & INSTAGRAM FORMAT SOZLAMALARI (CANONICAL SPECS)")
    print("=" * 82)
    for spec in PLATFORM_SPECS.values():
        res_4k = f" / 4K {spec.width*2}x{spec.height*2}" if spec.allow_4k else ""
        print(f"• [{spec.id:<10s}] {spec.label}")
        print(f"  O'lcham:    {spec.width}x{spec.height}{res_4k} ({spec.aspect_ratio}) @ {spec.default_fps}fps")
        print(f"  Remotion:   {spec.composition_id} | Cover: {spec.thumbnail_composition_id}")
        print(
            f"  Bitrate:    {spec.video_bitrate_1080p} (1080p) / {spec.video_bitrate_4k} (4K)"
            f" | Audio: AAC {spec.audio_bitrate}, {spec.audio_sample_rate}Hz, {spec.audio_lufs:.0f} LUFS"
        )
        print("-" * 82)
    print("Namuna buyruqlar:")
    print("  • YouTube 16:9 (1080p/4K): ./medialab studio storyboard.json --format youtube --resolution 4k")
    print("  • Instagram Reels / Shorts: ./medialab studio storyboard.json --format instagram")
    print("  • Instagram Feed (4:5):     ./medialab overlay auto video.mp4 --format feed")
    print("  • Dizayndan boshlash:       ./medialab designs init brand_story --format instagram\n")


def cmd_animate(args):
    """Renders an informational animated video from a storyboard JSON with the active TTS engine."""
    from src.animation import AnimationEngine
    from src.platforms import resolve_platform

    eff_res = args.resolution
    if getattr(args, "format", None) and not eff_res:
        eff_res = resolve_platform(args.format).resolution_preset
    out_vid = AnimationEngine.build(
        project=args.storyboard,
        output_path=args.output,
        resolution=eff_res,
        use_tts=not args.no_tts,
        force_resynth=args.force_resynth,
        design=getattr(args, "design", None),
    )
    print(f"✅ Animated video rendered to: {out_vid}")


def cmd_studio(args):
    """Renders a viral React/Remotion 2D documentary motion-graphics video synced to Navoiy-TTS & Whisper."""
    from src.animation import RemotionStudioBridge

    sfx_preset = "silent" if getattr(args, "no_sfx", False) else getattr(args, "sfx", None)
    out_vid = RemotionStudioBridge.build(
        project=args.storyboard,
        video_format=args.format,
        resolution=args.resolution,
        output_path=args.output,
        use_tts=not args.no_tts,
        use_whisper=not args.no_whisper,
        force_resynth=args.force_resynth,
        design=getattr(args, "design", None),
        sfx_preset=sfx_preset,
        sfx_custom_dir=getattr(args, "sfx_pack", None),
        music_path=getattr(args, "music", None),
        show_captions=bool(getattr(args, "captions", False)),
    )
    print(f"✅ Viral Remotion Studio video rendered to: {out_vid}")


def cmd_designs(args):
    """Manage UI/UX motion animation design templates: list, init, preview, scaffold."""
    from src.animation.designs import (
        DESIGNS_DIR,
        PREVIEWS_DIR,
        init_project_from_design,
        list_designs,
        render_design_preview,
        scaffold_design_files,
    )

    sub = getattr(args, "design_cmd", None) or "list"
    if sub == "list":
        designs = list_designs()
        print("\n" + "=" * 78)
        print("🎨 MOTION ANIMATION UI/UX DESIGN TEMPLATES")
        print("=" * 78)
        for d in designs:
            preview_16x9 = PREVIEWS_DIR / f"{d.id}.mp4"
            preview_9x16 = PREVIEWS_DIR / f"{d.id}_9x16.mp4"
            starter_json = DESIGNS_DIR / f"{d.id}.json"
            status_bits = []
            if starter_json.exists():
                status_bits.append("template:✅")
            if preview_16x9.exists():
                status_bits.append("youtube:✅")
            if preview_9x16.exists():
                status_bits.append("instagram:✅")
            if not (preview_16x9.exists() or preview_9x16.exists()):
                status_bits.append("preview:⏳")
            print(f"• [{d.id}] {d.label} ({d.category})")
            print(f"  Usul:   fon={d.backdrop_pattern}, karta={d.card_style}, shrift={d.heading_font}")
            print(f"  Mos:    {d.best_for}")
            print(f"  Holat:  {' | '.join(status_bits)}")
            print("-" * 78)
        print("Tanlash: ./medialab designs init <design_id> --name <loyiha_nomi>")
        print("Render:  ./medialab studio <storyboard.json> --design <design_id>\n")
    elif sub == "scaffold":
        written = scaffold_design_files()
        print(f"✅ Generated {len(written)} starter storyboard templates in: {DESIGNS_DIR}")
        for did, path in written.items():
            print(f"   • {did:<18s} -> {path}")
    elif sub == "init":
        out = init_project_from_design(
            design_name=args.design_name,
            output_path=args.output,
            project_name=args.name,
            title=args.title,
            speaker=args.speaker or DEFAULT_SPEAKER,
            resolution=args.resolution,
            video_format=getattr(args, "format", None),
        )
        fmt_hint = f" --format {args.format}" if getattr(args, "format", None) else ""
        print(f"✅ Initialized '{args.design_name}' storyboard at: {out}")
        print(f"Keyingi qadam: ./medialab studio \"{out}\"{fmt_hint}")
    elif sub == "preview":
        from src.animation.designs import precache_design_tts

        targets = [d.id for d in list_designs()] if args.all or not args.design_name else [args.design_name]
        if args.tts:
            added = precache_design_tts(targets)
            print(f"🎙️  Pre-cached {added} new Navoiy-TTS voice segment(s) in shared cache.")
        for did in targets:
            res = render_design_preview(
                did,
                video_format=args.format,
                use_tts=args.tts,
            )
            print(f"✅ Preview ready [{did}]: {res['video']} (thumb: {res['thumbnail']})")


def cmd_overlay(args):
    """Video-to-motion overlay subcommands: init, render, auto."""
    from src.animation.video_overlay import VideoOverlayPipeline

    sub = getattr(args, "overlay_cmd", None)
    if not sub:
        print("Usage: medialab overlay {init,render,auto} ...")
        return

    if sub == "init":
        sfx_preset = "silent" if getattr(args, "no_sfx", False) else getattr(args, "sfx", None)
        out = VideoOverlayPipeline.init_from_video(
            video_path=args.video,
            design=args.design,
            audio_mode="dub" if args.dub else "original",
            speaker=args.speaker or DEFAULT_SPEAKER,
            whisper_model=args.model,
            language=args.lang,
            transcribe=not args.no_transcribe,
            output_path=args.output,
            project_name=args.name,
            video_format=getattr(args, "format", None),
            sfx_preset=sfx_preset,
            broll_dir=getattr(args, "broll_dir", None),
        )
        print(f"✅ Overlay storyboard ready: {out}")
        print(f"Keyingi qadam (tahrirlab yoki darhol render): ./medialab overlay render \"{out}\"")
    elif sub == "render":
        sfx_preset = "silent" if getattr(args, "no_sfx", False) else getattr(args, "sfx", None)
        out_vid = VideoOverlayPipeline.render(
            project=args.storyboard,
            design=args.design,
            audio_mode="dub" if args.dub else ("original" if args.keep_audio else None),
            speaker=args.speaker,
            video_format=args.format,
            resolution=args.resolution,
            output_path=args.output,
            use_whisper_qc=not args.no_qc,
            force_resynth=args.force_resynth,
            sfx_preset=sfx_preset,
            sfx_custom_dir=getattr(args, "sfx_pack", None),
            music_path=getattr(args, "music", None),
            show_captions=bool(getattr(args, "captions", False)),
        )
        print(f"✅ Animated video overlay rendered to: {out_vid}")
    elif sub == "auto":
        sfx_preset = "silent" if getattr(args, "no_sfx", False) else getattr(args, "sfx", None)
        out_vid = VideoOverlayPipeline.auto(
            video_path=args.video,
            design=args.design,
            audio_mode="dub" if args.dub else "original",
            speaker=args.speaker or DEFAULT_SPEAKER,
            whisper_model=args.model,
            language=args.lang,
            video_format=args.format,
            resolution=args.resolution,
            output_path=args.output,
            sfx_preset=sfx_preset,
            sfx_custom_dir=getattr(args, "sfx_pack", None),
            music_path=getattr(args, "music", None),
            show_captions=bool(getattr(args, "captions", False)),
            broll_dir=getattr(args, "broll_dir", None),
        )
        print(f"✅ Auto-animated video rendered to: {out_vid}")


def cmd_sfx(args):
    """Manage SFX effect templates, WAV sound packs, and demo mixes."""
    from src.animation.sfx_templates import (
        CORE_SFX_PACK_DIR,
        SFX_DESCRIPTIONS,
        SFX_TEMPLATES_DIR,
        list_sfx_templates,
        render_sfx_demo,
        scaffold_sfx_templates,
    )

    sub = getattr(args, "sfx_cmd", None) or "list"
    if sub == "list":
        print("\n" + "=" * 82)
        print("🔊 TAYYOR SFX EFFEKT SHABLONLARI VA TOVUSHLAR")
        print("=" * 82)
        for tpl in list_sfx_templates():
            demo_wav = SFX_TEMPLATES_DIR / tpl.id / "demo_mix.wav"
            status = "✅ demo tayyor" if demo_wav.exists() else ("🔇 ovozsiz" if tpl.id == "silent" else "⏳ scaffold kutilmoqda")
            print(f"• [{tpl.id:<18s}] {tpl.label} ({tpl.category}) — {status}")
            print(f"  Tavsif: {tpl.description}")
            print(f"  Mos:    {tpl.best_for}")
        print("\n" + "-" * 82)
        print("14 ta alohida tovush effekti (48kHz Stereo WAV):")
        for kind, desc in SFX_DESCRIPTIONS.items():
            wav_p = CORE_SFX_PACK_DIR / f"{kind}.wav"
            mark = "✅" if wav_p.exists() else "⏳"
            print(f"  {mark} {kind:<16s} — {desc}")
        print("\nBuyruqlar:")
        print("  • Barcha WAV packlarni yaratish: .venv/bin/python -m src.cli sfx scaffold")
        print("  • Effekt bilan render:          .venv/bin/python -m src.cli studio storyboard.json --sfx collage_studio\n")
    elif sub == "scaffold":
        res = scaffold_sfx_templates()
        print(f"✅ Generated SFX catalog: {res['catalog']}")
        print(f"   • {len(res['core_pack'])} isolated WAVs -> {CORE_SFX_PACK_DIR}")
        print(f"   • {len(res['templates'])} SFX templates -> {SFX_TEMPLATES_DIR}")
    elif sub == "test":
        out = Path(args.output) if args.output else (SFX_TEMPLATES_DIR / f"_test_{args.target}.wav")
        rendered = render_sfx_demo(args.target, out, custom_dir=getattr(args, "sfx_pack", None))
        print(f"✅ Rendered SFX preview WAV: {rendered}")


def cmd_concepts(args):
    """List semantic visual objects & animations triggered by spoken topics."""
    from src.animation.semantic_objects import list_semantic_objects

    print("\n" + "=" * 82)
    print("🧠 SEMANTIK VISUAL OBYEKTLAR VA ANIMATSIYALAR (GAPLARGA MOS KONSEPTLAR)")
    print("=" * 82)
    for spec in list_semantic_objects():
        kw_str = ", ".join(spec.keywords[:6])
        print(f"• [{spec.id:<14s}] {spec.label}")
        print(f"  Obyekt:    {spec.description}")
        print(f"  Harakat:   {spec.animation_style}")
        print(f"  So'zlar:   {kw_str}")
        print("-" * 82)
    print("Overlay da gap aytilsa avtomatik chiqadi, yoki storyboard da `scene_type='concept'` (`visual.object`) bilan ishlating.\n")



def _apply_model_flags(argv: list) -> list:
    """Global model selection usable with ANY subcommand (and before or after it):

        --tts-engine NAME   navoiy | elevenlabs | voicelab | any registered engine
        --tts-voice VOICE   voice alias from data/config/models.json or a raw provider voice id
        --tts-model MODEL   model id inside the engine (eleven_v4, lison, lison-v2, ...)

    They only set MEDIALAB_TTS_ENGINE / MEDIALAB_TTS_VOICE / MEDIALAB_TTS_MODEL for this run, which
    every pipeline resolves through src.tts.registry; nothing is persisted (use `models use` for that).
    """
    flags = {"--tts-engine": "MEDIALAB_TTS_ENGINE", "--tts-voice": "MEDIALAB_TTS_VOICE", "--tts-model": "MEDIALAB_TTS_MODEL"}
    rest, i = [], 0
    while i < len(argv):
        arg = argv[i]
        key, _, val = arg.partition("=")
        if key == "--use-model":  # --use-model slot=model (repeatable), e.g. --use-model transcriber=medium
            spec = arg[len("--use-model="):] if "=" in arg and arg.startswith("--use-model=") else (argv[i + 1] if i + 1 < len(argv) else "")
            if not arg.startswith("--use-model="):
                i += 1
            slot, _, model = spec.partition("=")
            from src.model_settings import MODEL_SLOTS

            if slot not in MODEL_SLOTS or not model:
                print(f"Error: --use-model needs slot=model; slots: {', '.join(MODEL_SLOTS)}")
                sys.exit(2)
            os.environ[f"MEDIALAB_MODEL_{slot.upper()}"] = model
        elif key in flags:
            if not val:
                if i + 1 >= len(argv):
                    print(f"Error: {key} needs a value")
                    sys.exit(2)
                val = argv[i + 1]
                i += 1
            os.environ[flags[key]] = val
        else:
            rest.append(arg)
        i += 1
    if os.environ.get("MEDIALAB_TTS_ENGINE"):
        from src.tts.registry import get_spec

        try:
            get_spec(os.environ["MEDIALAB_TTS_ENGINE"])
        except ValueError as e:
            print(f"Error: {e}")
            sys.exit(2)
    return rest


def _print_slots() -> None:
    from src.model_settings import MODEL_SLOTS, model_for

    print("\nOther model slots (change: `medialab models set <slot> <model>`, one run: --use-model slot=model):\n")
    for slot, meta in MODEL_SLOTS.items():
        cur = model_for(slot)
        tag = "" if cur == str(meta["default"]) else f"  (default {meta['default']})"
        print(f"   {slot:<20} {cur:<46}{tag}")
        print(f"   {'':<20} {meta['description']}; e.g. {', '.join(meta['examples'])}")


def cmd_models(args):
    """Model selection: list engines, switch the active one, manage voice aliases, test a voice."""
    from src.model_settings import engine_settings, settings_path
    from src.tts.registry import (
        add_voice_alias,
        create_tts_engine,
        describe_active,
        engine_label,
        list_engines,
        resolve_engine_name,
        set_active_engine,
    )

    sub = getattr(args, "models_cmd", None) or "list"
    if sub == "list":
        active = resolve_engine_name()
        print("TTS engines (select with `medialab models use <engine>` or --tts-engine for one run):\n")
        for spec in list_engines():
            mark = "●" if spec.name == active else " "
            cfg = engine_settings(spec.name)
            extra = f"  model={cfg.get('model')}  voice={cfg.get('voice')}" if spec.kind == "cloud" else ""
            print(f" {mark} {spec.name:<11} [{spec.kind}] {spec.description}{extra}")
            for req in spec.requires:
                print(f"     needs: {req}")
        info = describe_active()
        print(f"\nActive: {info['engine']}" + (f" / voice {info.get('voice')} / model {info.get('model')}" if info["kind"] == "cloud" else ""))
        _print_slots()
        print(f"\nSettings: {settings_path()}")
    elif sub == "slots":
        _print_slots()
    elif sub == "set":
        from src.model_settings import model_for, set_model

        set_model(args.slot, args.model)
        print(f"✅ Model slot '{args.slot}' -> {model_for(args.slot)}")
    elif sub == "reset":
        from src.model_settings import model_for, set_model

        set_model(args.slot, None)
        print(f"✅ Model slot '{args.slot}' reset to default: {model_for(args.slot)}")
    elif sub == "use":
        name = set_active_engine(args.engine, voice=args.voice, model=args.model)
        info = describe_active()
        print(f"✅ Active TTS engine: {name}" + (f" (voice {info.get('voice')}, model {info.get('model')})" if info["kind"] == "cloud" else ""))
        if os.environ.get("MEDIALAB_TTS_ENGINE") and os.environ["MEDIALAB_TTS_ENGINE"] != name:
            print(f"⚠️  MEDIALAB_TTS_ENGINE={os.environ['MEDIALAB_TTS_ENGINE']} in this shell still overrides it.")
    elif sub == "voices":
        engine = resolve_engine_name(args.engine)
        cfg = engine_settings(engine)
        aliases = cfg.get("voices") or {}
        if not aliases:
            print(f"{engine}: clones the speaker's reference audio - see `medialab voices list`.")
        for alias, vid in aliases.items():
            mark = "●" if alias == cfg.get("voice") else " "
            print(f" {mark} {alias:<12} {vid}")
        if getattr(args, "remote", False) and engine == "voicelab":
            from src.tts.voicelab_engine import VoiceLabTTSEngine

            print("\nVoiceLab catalogue (uz):")
            for v in VoiceLabTTSEngine.list_voices("uz"):
                print(f"   {v.get('display_name', '')[:28]:<28} {v.get('gender', ''):<7} {v['id']}")
    elif sub == "add-voice":
        add_voice_alias(args.engine, args.alias, args.voice_id)
        print(f"✅ {args.engine}: voice alias '{args.alias}' -> {args.voice_id}")
    elif sub == "test":
        eng = create_tts_engine(args.engine, voice=args.voice)
        label = engine_label(eng).replace(":", "_")
        out = Path(args.output) if args.output else ROOT_DIR / "data" / "audio" / f"test_{label}.wav"
        out.parent.mkdir(parents=True, exist_ok=True)
        if eng.name == "navoiy":
            from src.speaker_manager import SpeakerManager

            prof = SpeakerManager.get_speaker(args.speaker)
            eng.synthesize(args.text, prof.resolved_audio_path, out, emotion=prof.default_emotion,
                           prompt_text=prof.prompt_text)
        else:
            eng.synthesize(args.text, None, out)
        print(f"✅ {engine_label(eng)} test speech: {out}")

def cmd_remotion(args):
    """Remotion MedKit: render a Python storyboard with the React templates (studio/src/medkit)."""
    from src.animation import remotion_medkit as mk

    sub = getattr(args, "remotion_cmd", None)
    if sub == "icons":
        paths = mk.export_icon_library(args.theme)
        print(f"[MedKit] {len(paths)} icon PNGs in {mk.ICON_LIB_DIR}")
    elif sub == "export":
        mk.export_job(args.storyboard, args.audio, args.name)
    elif sub == "render":
        work = mk.work_dir(args.name)
        if args.draft or args.frames:
            # previews are never finished media: they stay in data/jobs/remotion/<name>/
            out = Path(args.output) if args.output else work / ("draft.mp4" if args.draft else f"frames_{args.frames}.mp4")
            if out.resolve().parent == mk.OUTPUT_DIR.resolve():
                out = work / out.name
            mk.render_job(args.name, out, draft=args.draft, frames=args.frames, concurrency=args.concurrency,
                          composition=args.composition)
            return
        final = Path(args.output) if args.output else mk.default_video_output(args.name, args.title)
        pending = work / (final.stem + ".qa_pending.mp4")
        cover = args.cover or next((c for c in (mk.cover_path(final), mk.OUTPUT_DIR / "thumbnail.jpg") if c.exists()), None)
        if args.use_lambda:
            mk.render_job_lambda(args.name, pending, scale=args.scale, frames_per_lambda=args.frames_per_lambda,
                                 max_lambdas=args.max_lambdas)
        else:
            mk.render_job(args.name, pending, scale=args.scale, concurrency=args.concurrency, composition=args.composition)
        report = mk.publish(pending, final, audio_source=args.audio_source, cover=cover)
        mk.clean_output_dir()
        if not report["passed"]:
            sys.exit(1)
    elif sub == "lambda-deploy":
        mk.deploy_lambda_site()
    elif sub == "thumbnail":
        # one cover per film, named after it (<film>.jpg) when the film is given
        default = mk.cover_path(args.video[0]) if args.video and len(args.video) == 1 else mk.OUTPUT_DIR / "thumbnail.jpg"
        cover = mk.render_thumbnail(args.output or default, variant=args.variant, brand_name=args.brand_name, tag=args.tag)
        if cover.parent.resolve() == mk.OUTPUT_DIR.resolve() and not args.no_embed:
            mk.embed_cover(cover, args.video)
    elif sub == "publish":
        report = mk.publish(args.pending, args.output, audio_source=args.audio_source, cover=args.cover)
        if not report["passed"]:
            sys.exit(1)
    else:
        print("Usage: medialab remotion {icons|export|render|lambda-deploy|publish|thumbnail} ... (see docs/CLI_AND_WORKFLOWS.md, Recipe 22)")


def main():
    from src.platforms import FORMAT_CHOICES

    parser = argparse.ArgumentParser(
        prog="medialab",
        description="Medialab - Professional AI Video Translation & Dubbing Software for Uzbek",
    )
    subparsers = parser.add_subparsers(dest="subcommand", help="Available Commands")

    # Command: status
    subparsers.add_parser("status", help="Inspect system health, neural models, voices, and active jobs")

    # Command: formats
    subparsers.add_parser("formats", help="Show supported YouTube & Instagram video/thumbnail presets")

    # Command: download
    p_dl = subparsers.add_parser("download", help="Download YouTube video in 4K or best quality")
    p_dl.add_argument("url", help="YouTube video URL")
    p_dl.add_argument("--quality", default="4k", choices=["4k", "2k", "1080", "best"], help="Maximum video quality")
    p_dl.add_argument("--output-dir", default=None, help="Output directory (default: data/input/)")
    p_dl.add_argument("--init", action="store_true", help="Automatically initialize translation job after download")
    p_dl.add_argument("--speaker", default=None, help=f"Default voice profile if initializing (default: active or {DEFAULT_SPEAKER})")
    p_dl.add_argument("--cookies-from-browser", default=None, help="Optional browser name (e.g. chrome, safari) for age-restricted/auth videos")

    # Command: probe
    p_probe = subparsers.add_parser("probe", help="Inspect video resolution, aspect ratio and layout")
    p_probe.add_argument("video", help="Path to video file")

    # Command: transcribe
    p_trans = subparsers.add_parser("transcribe", help="Transcribe foreign speech via Whisper")
    p_trans.add_argument("media", help="Path to video or audio file")
    p_trans.add_argument("--model", default=None, choices=["tiny", "base", "small", "medium"], help="Whisper model size (small+ recommended; tiny/base mis-hear technical terms)")
    p_trans.add_argument("--lang", default=None, help="Language code (e.g. en, ru, tr)")

    # Command: init
    p_init = subparsers.add_parser("init", help="Initialize a translation job for a new video")
    p_init.add_argument("video", help="Path to input video to translate")
    p_init.add_argument("--speaker", default=None, help=f"Default voice profile (default: active or {DEFAULT_SPEAKER})")
    p_init.add_argument("--model", default=None, help="Whisper model for transcription (default: models slot 'transcriber')")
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
    p_run.add_argument("--output", default=None, help="Custom output MP4 path (default: data/output/video.mp4)")
    p_run.add_argument("--clean-watermark", action="store_true", default=None, help="Enable Big-LaMa watermark removal")
    p_run.add_argument("--force-tts", action="store_true", help="Force re-synthesis of speech segments")
    p_run.add_argument("--no-qc", action="store_true", help="Skip automated Whisper QC loop (not recommended)")
    p_run.add_argument("--burn-subtitles", action="store_true", default=False, help="Burn subtitle cards onto video (default: False, pure dubbing)")

    # Command: thumbnail
    p_thumb = subparsers.add_parser("thumbnail", help="Generate localized Uzbek YouTube & social thumbnails")
    p_thumb.add_argument("target", nargs="?", default=None, help="Base image, video, or YouTube URL")
    p_thumb.add_argument(
        "--platform",
        default="youtube",
        choices=["youtube", "instagram", "reels", "shorts", "feed", "square", "all"],
        help="Target platform (youtube, instagram, reels, shorts, feed, square, all)",
    )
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
    p_vg_up.add_argument("--model", default=None, choices=["realesr-animevideov3", "realesrgan-x4plus-anime", "realesrgan-x4plus"], help="Real-ESRGAN model architecture")
    p_vg_up.add_argument("--bitrate", default="35000k", help="Video bitrate (default: 35000k for broadcast 4K)")
    p_vg_up.add_argument("--audio", default=None, help="Optional external audio track to multiplex")
    p_vg_up.add_argument("--start", type=float, default=None, help="Start offset in seconds (for clipping/preview)")
    p_vg_up.add_argument("--duration", type=float, default=None, help="Duration in seconds (for clipping/preview)")

    p_vg_br = video_subs.add_parser("broll", help="Insert B-Roll footage over A-Roll video (fullscreen or PiP)")
    p_vg_br.add_argument("a_roll", help="Main speaker / A-Roll video")
    p_vg_br.add_argument("b_roll", help="B-Roll cutaway clip")
    p_vg_br.add_argument("--start", type=float, default=0.0, help="Insert timestamp on A-Roll (seconds)")
    p_vg_br.add_argument("--duration", type=float, default=None, help="B-Roll duration in seconds")
    p_vg_br.add_argument("--mode", choices=["fullscreen", "pip"], default="fullscreen", help="B-Roll layout mode")
    p_vg_br.add_argument("--pip-pos", choices=["top-right", "top-left", "bottom-right", "bottom-left"], default="top-right", help="PiP corner")
    p_vg_br.add_argument("--output", default=None, help="Output MP4 path")

    p_vg_jc = video_subs.add_parser("jumpcut", help="Remove dead-air silences (Auto Jump-Cut)")
    p_vg_jc.add_argument("video", help="Path to input video")
    p_vg_jc.add_argument("--threshold", default="-34dB", help="Silence dB threshold (default: -34dB)")
    p_vg_jc.add_argument("--min-silence", type=float, default=0.45, help="Minimum pause length in seconds")
    p_vg_jc.add_argument("--output", default=None, help="Output MP4 path")

    p_vg_cat = video_subs.add_parser("concat", help="Join multiple clips with smooth xfade transitions")
    p_vg_cat.add_argument("clips", nargs="+", help="2 or more video clips in order")
    p_vg_cat.add_argument("--transition", default="fade", help="Transition name (cut, fade, wipeleft, slideleft, smoothleft, dissolve)")
    p_vg_cat.add_argument("--fade-sec", type=float, default=0.4, help="Crossfade duration in seconds")
    p_vg_cat.add_argument("--output", default=None, help="Output merged MP4 path")

    p_vg_gr = video_subs.add_parser("grade", help="Apply cinematic color grading LUT preset")
    p_vg_gr.add_argument("video", help="Path to input video")
    p_vg_gr.add_argument("--preset", choices=["cinematic", "noir", "warm_editorial", "vibrant_reels", "clean_studio"], default="cinematic", help="Color look")
    p_vg_gr.add_argument("--output", default=None, help="Output MP4 path")

    p_vg_sp = video_subs.add_parser("speed", help="Change video & pitch-safe audio speed (0.25x..4.0x)")
    p_vg_sp.add_argument("video", help="Path to input video")
    p_vg_sp.add_argument("--factor", type=float, default=1.25, help="Speed multiplier (e.g. 0.5 or 1.5)")
    p_vg_sp.add_argument("--output", default=None, help="Output MP4 path")

    p_vg_rf = video_subs.add_parser("reframe", help="Smart reframe video for YouTube (16:9) or Instagram (9:16/4:5/1:1)")
    p_vg_rf.add_argument("video", help="Path to input video")
    p_vg_rf.add_argument("--platform", choices=FORMAT_CHOICES, default="instagram", help="Target platform")
    p_vg_rf.add_argument("--crop", action="store_true", help="Tight center crop instead of blurred ambient background fill")
    p_vg_rf.add_argument("--smart-track", action="store_true", help="Auto-track active speaker/subject across frames for full-bleed crop")
    p_vg_rf.add_argument("--output", default=None, help="Output MP4 path")

    # Domain Group: audio
    p_audio_group = subparsers.add_parser("audio", help="Audio engine: separate, transcribe, synthesize, master")
    audio_subs = p_audio_group.add_subparsers(dest="audio_cmd")

    p_ag_sep = audio_subs.add_parser("separate", help="Separate stems via Meta Demucs")
    p_ag_sep.add_argument("media", help="Path to audio or video")
    p_ag_sep.add_argument("--output-dir", default=None, help="Output stems directory")

    p_ag_tra = audio_subs.add_parser("transcribe", help="Transcribe speech via Whisper")
    p_ag_tra.add_argument("media", help="Path to audio or video")
    p_ag_tra.add_argument("--model", default=None, choices=["tiny", "base", "small", "medium"], help="Whisper model")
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

    p_ag_enh = audio_subs.add_parser("enhance", help="Apply broadcast EQ + -14 LUFS loudness polish to audio/video")
    p_ag_enh.add_argument("media", help="Path to input WAV/MP3/MP4")
    p_ag_enh.add_argument("--output", default=None, help="Output enhanced file path")

    p_ag_fd = audio_subs.add_parser("fade", help="Apply smooth fade-in / fade-out curves")
    p_ag_fd.add_argument("media", help="Path to input audio/video")
    p_ag_fd.add_argument("--fade-in", type=float, default=0.35, help="Fade-in seconds")
    p_ag_fd.add_argument("--fade-out", type=float, default=0.60, help="Fade-out seconds")
    p_ag_fd.add_argument("--output", default=None, help="Output file path")

    # Domain Group: image
    p_img_group = subparsers.add_parser("image", help="Image engine: thumbnail, optimize, crop, upscale-ai")
    img_subs = p_img_group.add_subparsers(dest="image_cmd")

    p_ig_th = img_subs.add_parser("thumbnail", help="Generate localized YouTube & social thumbnails")
    p_ig_th.add_argument("target", nargs="?", default=None, help="Base image or video")
    p_ig_th.add_argument(
        "--platform",
        default="youtube",
        choices=["youtube", "instagram", "reels", "shorts", "feed", "square", "all"],
        help="Target platform (youtube, instagram, reels, shorts, feed, square, all)",
    )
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
    p_ig_up.add_argument("--model", default=None, choices=["realesr-animevideov3", "realesrgan-x4plus-anime", "realesrgan-x4plus"], help="Real-ESRGAN model architecture")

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
    p_anim.add_argument("--format", default=None, choices=FORMAT_CHOICES, help="Platform format (youtube, instagram, reels, shorts, feed, square)")
    p_anim.add_argument(
        "--resolution",
        default=None,
        choices=["720p", "1080p", "4k", "youtube", "instagram", "reels", "shorts", "feed", "square"],
        help="Target resolution or platform preset",
    )
    p_anim.add_argument("--output", default=None, help="Output MP4 path (default: data/output/video.mp4)")
    p_anim.add_argument("--no-tts", action="store_true", help="Skip TTS and render visual preview with ambient score")
    p_anim.add_argument("--force-resynth", action="store_true", help="Re-synthesize all scene narrations")
    p_anim.add_argument("--design", default=None, help="Override UI/UX design template (e.g. tech_neon, corporate_clean)")

    # Command: studio (Remotion viral 2D documentary motion graphics)
    p_studio = subparsers.add_parser("studio", help="Render viral React/Remotion 2D documentary motion graphics with Navoiy-TTS & Whisper")
    p_studio.add_argument("storyboard", help="Path to storyboard.json")
    p_studio.add_argument("--format", default="youtube", choices=FORMAT_CHOICES, help="Platform format: youtube (16:9), instagram/reels/shorts (9:16), feed (4:5), square (1:1)")
    p_studio.add_argument("--resolution", default="1080p", choices=["1080p", "4k"], help="Output quality tier (1080p or 4k)")
    p_studio.add_argument("--output", default=None, help="Output MP4 path (default: data/output/video.mp4)")
    p_studio.add_argument("--no-tts", action="store_true", help="Skip TTS and render visual preview with SFX + ambient score")
    p_studio.add_argument("--no-whisper", action="store_true", help="Use proportional word alignment instead of Whisper")
    p_studio.add_argument("--force-resynth", action="store_true", help="Re-synthesize all scene narrations")
    p_studio.add_argument("--design", default=None, help="Override UI/UX design template (e.g. tech_neon, editorial_gold, corporate_clean)")
    p_studio.add_argument("--sfx", default=None, help="SFX effect template ID (e.g. collage_studio, brand_cinema, cyber_hud)")
    p_studio.add_argument("--sfx-pack", default=None, help="Optional folder containing custom <kind>.wav sound effects")
    p_studio.add_argument("--no-sfx", action="store_true", help="Disable animated sound effects")
    p_studio.add_argument("--music", default=None, help="Optional custom background music (.mp3/.wav) looped & sidechain-ducked under voice")
    p_studio.add_argument("--captions", action="store_true", help="Opt-in: enable design-matched animated karaoke captions (default: off)")

    # Command: designs
    p_des = subparsers.add_parser("designs", help="List, preview, and initialize UI/UX motion animation templates")
    des_subs = p_des.add_subparsers(dest="design_cmd")
    des_subs.add_parser("list", help="List available UI/UX design templates and preview status")
    des_subs.add_parser("scaffold", help="Generate starter storyboard JSON files in templates/designs/")

    p_des_init = des_subs.add_parser("init", help="Create a new storyboard.json from a named design template")
    p_des_init.add_argument("design_name", help="Design ID (e.g. tech_neon, editorial_gold, corporate_clean, viral_kinetic, apple_keynote, emerald_heritage)")
    p_des_init.add_argument("--name", default=None, help="Project slug name (creates data/jobs/<name>/storyboard.json)")
    p_des_init.add_argument("--title", default=None, help="Custom project title")
    p_des_init.add_argument("--speaker", default=None, help=f"Speaker profile ID (default: {DEFAULT_SPEAKER})")
    p_des_init.add_argument("--format", default=None, choices=FORMAT_CHOICES, help="Target platform (youtube, instagram, reels, shorts, feed, square)")
    p_des_init.add_argument(
        "--resolution",
        default="1080p",
        choices=["720p", "1080p", "4k", "youtube", "instagram", "reels", "shorts", "feed", "square"],
        help="Target resolution",
    )
    p_des_init.add_argument("--output", default=None, help="Optional explicit storyboard output path")

    p_des_prev = des_subs.add_parser("preview", help="Render short preview MP4 clip(s) for UI/UX design templates")
    p_des_prev.add_argument("design_name", nargs="?", default=None, help="Design ID to preview (or omit with --all)")
    p_des_prev.add_argument("--all", action="store_true", help="Render previews for all design templates")
    p_des_prev.add_argument("--format", default="youtube", choices=FORMAT_CHOICES, help="Preview platform format")
    p_des_prev.add_argument("--tts", action="store_true", help="Include Navoiy-TTS voice narration in preview (slower)")

    # Command: overlay (study video speech -> overlay UI/UX motion graphics)
    p_ov = subparsers.add_parser("overlay", help="Analyze existing video speech and render smart motion graphics over it")
    ov_subs = p_ov.add_subparsers(dest="overlay_cmd")

    p_ov_init = ov_subs.add_parser("init", help="Transcribe video via Whisper and generate editable overlay_storyboard.json")
    p_ov_init.add_argument("video", help="Path to existing video (.mp4, .mov, etc.)")
    p_ov_init.add_argument("--design", default="tech_neon", help="UI/UX design template ID (default: tech_neon)")
    p_ov_init.add_argument("--model", default=None, choices=["tiny", "base", "small", "medium"], help="Whisper model size")
    p_ov_init.add_argument("--lang", default=None, help="Source language code (e.g. uz, en, ru)")
    p_ov_init.add_argument("--dub", action="store_true", help="Prepare for Uzbek Navoiy-TTS dubbing instead of keeping original audio")
    p_ov_init.add_argument("--speaker", default=None, help=f"Speaker profile for dub mode (default: {DEFAULT_SPEAKER})")
    p_ov_init.add_argument("--format", default=None, choices=FORMAT_CHOICES, help="Force platform format instead of auto-detect")
    p_ov_init.add_argument("--name", default=None, help="Custom project slug name")
    p_ov_init.add_argument("--output", default=None, help="Custom output overlay_storyboard.json path")
    p_ov_init.add_argument("--no-transcribe", action="store_true", help="Create single-beat template without Whisper")
    p_ov_init.add_argument("--sfx", default=None, help="Default SFX effect template ID")
    p_ov_init.add_argument("--no-sfx", action="store_true", help="Disable animated sound effects")
    p_ov_init.add_argument("--broll-dir", default=None, help="Optional directory of B-Roll clips matched automatically to scenes")

    p_ov_ren = ov_subs.add_parser("render", help="Render edited overlay_storyboard.json onto background video via Remotion")
    p_ov_ren.add_argument("storyboard", help="Path to overlay_storyboard.json")
    p_ov_ren.add_argument("--design", default=None, help="Override UI/UX design template")
    p_ov_ren.add_argument("--dub", action="store_true", help="Use Navoiy-TTS Uzbek dubbing instead of original video audio")
    p_ov_ren.add_argument("--keep-audio", action="store_true", help="Force keeping original video audio + SFX")
    p_ov_ren.add_argument("--speaker", default=None, help="Override speaker profile in dub mode")
    p_ov_ren.add_argument("--format", default=None, choices=FORMAT_CHOICES, help="Override output platform format")
    p_ov_ren.add_argument("--resolution", default="1080p", choices=["1080p", "4k"], help="Target resolution")
    p_ov_ren.add_argument("--output", default=None, help="Output MP4 path (default: data/output/video.mp4)")
    p_ov_ren.add_argument("--no-qc", action="store_true", help="Skip Whisper QC in dub mode")
    p_ov_ren.add_argument("--force-resynth", action="store_true", help="Re-synthesize TTS segments in dub mode")
    p_ov_ren.add_argument("--sfx", default=None, help="Override SFX effect template ID")
    p_ov_ren.add_argument("--sfx-pack", default=None, help="Optional folder containing custom <kind>.wav sound effects")
    p_ov_ren.add_argument("--no-sfx", action="store_true", help="Disable animated sound effects")
    p_ov_ren.add_argument("--music", default=None, help="Optional custom background music (.mp3/.wav) ducked under speech")
    p_ov_ren.add_argument("--captions", action="store_true", help="Opt-in: enable design-matched animated karaoke captions (default: off)")

    p_ov_auto = ov_subs.add_parser("auto", help="One-shot: transcribe video -> analyze speech -> render animated video")
    p_ov_auto.add_argument("video", help="Path to existing video")
    p_ov_auto.add_argument("--design", default="tech_neon", help="UI/UX design template ID")
    p_ov_auto.add_argument("--model", default=None, choices=["tiny", "base", "small", "medium"], help="Whisper model size")
    p_ov_auto.add_argument("--lang", default=None, help="Source language code")
    p_ov_auto.add_argument("--dub", action="store_true", help="Dub into Uzbek via Navoiy-TTS instead of keeping original audio")
    p_ov_auto.add_argument("--speaker", default=None, help=f"Speaker profile for dub mode (default: {DEFAULT_SPEAKER})")
    p_ov_auto.add_argument("--format", default=None, choices=FORMAT_CHOICES, help="Override output platform format")
    p_ov_auto.add_argument("--resolution", default="1080p", choices=["1080p", "4k"], help="Target resolution")
    p_ov_auto.add_argument("--output", default=None, help="Output MP4 path")
    p_ov_auto.add_argument("--sfx", default=None, help="SFX effect template ID")
    p_ov_auto.add_argument("--sfx-pack", default=None, help="Optional folder containing custom <kind>.wav sound effects")
    p_ov_auto.add_argument("--no-sfx", action="store_true", help="Disable animated sound effects")
    p_ov_auto.add_argument("--music", default=None, help="Optional custom background music (.mp3/.wav) ducked under speech")
    p_ov_auto.add_argument("--captions", action="store_true", help="Opt-in: enable design-matched animated karaoke captions (default: off)")
    p_ov_auto.add_argument("--broll-dir", default=None, help="Optional directory of B-Roll clips matched automatically to scenes")

    # Command: sfx (manage SFX effect templates & WAV packs)
    p_sfx = subparsers.add_parser("sfx", help="List, scaffold, and audition SFX effect templates & WAV packs")
    sfx_subs = p_sfx.add_subparsers(dest="sfx_cmd")
    sfx_subs.add_parser("list", help="List available SFX effect templates and individual sound types")
    sfx_subs.add_parser("scaffold", help="Generate all 14 WAV assets + template demo mixes in templates/sfx/")
    p_sfx_test = sfx_subs.add_parser("test", help="Render an audition WAV for any SFX template or sound effect")
    p_sfx_test.add_argument("target", help="SFX template ID (e.g. collage_studio) or sound kind (e.g. camera_shutter)")
    p_sfx_test.add_argument("--output", default=None, help="Custom output WAV path")
    p_sfx_test.add_argument("--sfx-pack", default=None, help="Optional folder with custom WAV overrides")

    # Command: concepts (inspect spoken topic -> visual object animations)
    subparsers.add_parser("concepts", help="List animated 2D vector objects mapped to spoken concepts (mind, idea, money, etc.)")

    # Command: remotion (MedKit: Python storyboard -> Remotion templates -> 4K, original audio kept)
    p_rm = subparsers.add_parser("remotion", help="Render a storyboard with the Remotion MedKit templates (reuses existing narration)")
    rm_subs = p_rm.add_subparsers(dest="remotion_cmd")
    rm_icons = rm_subs.add_parser("icons", help="Export the Python pictogram library as PNGs for Remotion")
    rm_icons.add_argument("--theme", default="corporate_clean")
    rm_exp = rm_subs.add_parser("export", help="Write studio/public/jobs/<name>/props.json (+ copy narration audio)")
    rm_exp.add_argument("storyboard", help="Resolved storyboard.json (scenes with start/end)")
    rm_exp.add_argument("--audio", default=None, help="Narration: a WAV/M4A, or a finished video whose audio is stream-copied")
    rm_exp.add_argument("--name", default=None, help="Job name (default: storyboard folder name)")
    rm_ren = rm_subs.add_parser("render", help="Render an exported job; master = 4K, QA-gated, original audio muxed bit-exact")
    rm_ren.add_argument("name", help="Job name used at export")
    rm_ren.add_argument("--output", default=None, help="Final MP4 path (default: data/output/<title>.mp4, ' (yangi)' if taken)")
    rm_ren.add_argument("--composition", default="MedExplainer",
                        help="MedExplainer (storyboard film) or FootageExplainer (dubbed footage + motion overlays)")
    rm_ren.add_argument("--title", default=None, help="Publish title = file name in data/output (default: job name)")
    rm_ren.add_argument("--scale", type=float, default=2.0, help="2 = 3840x2160 (default), 1 = 1080p")
    rm_ren.add_argument("--concurrency", type=int, default=None)
    rm_ren.add_argument("--draft", action="store_true", help="Fast 1080p preview, no QA gate")
    rm_ren.add_argument("--frames", default=None, help="Frame range preview, e.g. 3440-3475")
    rm_ren.add_argument("--audio-source", default=None, help="Video whose audio must match bit-for-bit")
    rm_ren.add_argument("--cover", default=None, help="Cover art JPG to embed (default: data/output/thumbnail.jpg if present)")
    rm_ren.add_argument("--lambda", dest="use_lambda", action="store_true",
                        help="Render on Remotion Lambda (AWS); audio stays local and is muxed after")
    rm_ren.add_argument("--frames-per-lambda", type=int, default=None)
    rm_ren.add_argument("--max-lambdas", type=int, default=9, help="Stay under the AWS concurrency limit (new accounts: 10)")
    rm_subs.add_parser("lambda-deploy", help="Upload the studio bundle to S3 (run after any template change); job audio is never uploaded")
    rm_th = rm_subs.add_parser("thumbnail", help="Render the film's one cover in Remotion: 3840x2160 JPG under 2 MB")
    rm_th.add_argument("--output", default=None, help="Default: data/output/<film>.jpg with one --video, else data/output/thumbnail.jpg")
    rm_th.add_argument("--video", nargs="*", default=None, help="Film(s) to embed the cover into (default: the one film in data/output)")
    rm_th.add_argument("--no-embed", action="store_true", help="Only write the JPG")
    rm_th.add_argument("--variant", default="savol", choices=["savol", "yechim", "tiklanish", "jarayon"],
                       help="Layout: savol = symptom question (default), yechim = before/after, tiklanish = recovery numbers, "
                            "jarayon = how the operation goes (step-by-step film)")
    rm_th.add_argument("--brand-name", default=None, help="Channel name pill (default: ПРОСТАТА БЕЗИ АДЕНОМАСИ)")
    rm_th.add_argument("--tag", default=None, help="Ribbon text: the operation name (default: HoLEP АМАЛИЁТИ)")
    rm_pub = rm_subs.add_parser("publish", help="QA-gate a *.qa_pending.mp4 and move it to its final path")
    rm_pub.add_argument("pending")
    rm_pub.add_argument("--output", required=True)
    rm_pub.add_argument("--audio-source", default=None)
    rm_pub.add_argument("--cover", default=None)

    # Command: models (pick any TTS model at any time)
    p_models = subparsers.add_parser("models", help="Choose the TTS model/engine and voice (navoiy, elevenlabs, voicelab, ...)")
    m_subs = p_models.add_subparsers(dest="models_cmd")
    m_subs.add_parser("list", help="List engines and show the active one")
    m_use = m_subs.add_parser("use", help="Set the default TTS engine (persisted in data/config/models.json)")
    m_use.add_argument("engine", help="Engine name (navoiy, elevenlabs, voicelab)")
    m_use.add_argument("--voice", default=None, help="Default voice alias or voice id for this engine")
    m_use.add_argument("--model", default=None, help="Default model id for this engine (e.g. eleven_v4, lison-v2)")
    m_voi = m_subs.add_parser("voices", help="List voice aliases of an engine")
    m_voi.add_argument("engine", nargs="?", default=None, help="Engine name (default: active)")
    m_voi.add_argument("--remote", action="store_true", help="Also fetch the provider's Uzbek catalogue (VoiceLab)")
    m_add = m_subs.add_parser("add-voice", help="Register a voice alias for an engine")
    m_add.add_argument("engine")
    m_add.add_argument("alias")
    m_add.add_argument("voice_id")
    m_subs.add_parser("slots", help="Show every non-TTS model slot (STT, aligner, Uzbek ASR, separator, upscaler, inpaint)")
    m_set = m_subs.add_parser("set", help="Choose the model of a slot (persisted in data/config/models.json)")
    m_set.add_argument("slot", help="transcriber | speaker_transcriber | aligner | uzbek_asr | separator | upscaler | inpaint")
    m_set.add_argument("model", help="Model name, HF id or local path")
    m_reset = m_subs.add_parser("reset", help="Reset a model slot to its built-in default")
    m_reset.add_argument("slot")
    m_test = m_subs.add_parser("test", help="Speak a short test sentence with an engine/voice")
    m_test.add_argument("--engine", default=None, help="Engine name (default: active)")
    m_test.add_argument("--voice", default=None, help="Voice alias or id (cloud engines)")
    m_test.add_argument("--speaker", default=None, help="Speaker profile (navoiy)")
    m_test.add_argument("--text", default="Jimlik orzularni asraydi.", help="Text to speak")
    m_test.add_argument("--output", default=None, help="Output WAV path")

    parser.epilog = ("Model selection for any command: --tts-engine NAME --tts-voice VOICE --tts-model MODEL, "
                     "--use-model SLOT=MODEL (or `medialab models use NAME` / `models set SLOT MODEL` to persist).")
    args = parser.parse_args(_apply_model_flags(sys.argv[1:]))

    if not args.subcommand:
        parser.print_help()
        sys.exit(0)

    dispatch = {
        "status": cmd_status,
        "formats": cmd_formats,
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
        "designs": cmd_designs,
        "overlay": cmd_overlay,
        "sfx": cmd_sfx,
        "concepts": cmd_concepts,
        "models": cmd_models,
        "remotion": cmd_remotion,
    }

    handler = dispatch.get(args.subcommand)
    if handler:
        handler(args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
