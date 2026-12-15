"""Media tools: download, probe, video / audio / image engines, subtitle export."""

from __future__ import annotations

import argparse
from pathlib import Path

from src.core.manifest import JobManifest
from src.media.video_analyzer import VideoAnalyzer
from src.core.config import ROOT_DIR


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
        from src.cli.commands.dubbing import cmd_init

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


def cmd_video(args):
    """Video engine subcommands: probe, trim, extract-audio, extract-frame, extract-candidates, compress, upscale-ai."""
    from src.media.video_engine import VideoEngine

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
        VideoEngine.concat_clips(args.clips, output_path=out)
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
    from src.audio.audio_engine import AudioEngine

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
        from src.cli.commands.dubbing import cmd_transcribe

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
    """Image engine subcommands: thumbnail (Remotion cover), optimize, crop, upscale-ai."""
    from src.media.image_engine import ImageEngine

    sub = args.image_cmd
    if not sub:
        print("Usage: medialab image {thumbnail,optimize,crop,upscale-ai} ...")
        return

    if sub == "thumbnail":
        from src.cli.commands.dubbing import cmd_cover

        cmd_cover(args)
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
    from src.voice.linguistics_engine import LinguisticsEngine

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


def cmd_refs(args):
    """Style references (references/): list, stills of a clip, Pinterest boards via the official API."""
    from src.core.config import shown
    from src.media import references as refs

    sub = args.refs_cmd or "list"
    if sub == "frames":
        stills = refs.frames(Path(args.clip), n=args.n)
        print(f"[refs] {len(stills)} stills -> {shown(stills[0].parent)}")
    elif sub == "pinterest":
        new = refs.pinterest(args.board)
        print(f"[refs] {len(new)} new file(s) from Pinterest")
    else:
        found = refs.sets()
        if not found:
            print(f"[refs] no references yet: put pictures or clips in {shown(refs.REFS)}/<name>/ "
                  "or run `./medialab refs pinterest`")
        for name, kinds in found.items():
            print(f"  {name}: {len(kinds['images'])} picture(s), {len(kinds['clips'])} clip(s)")
