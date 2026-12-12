"""Dubbing jobs: transcribe, init, subtitle cards, run, cover (Remotion DubCover)."""

from __future__ import annotations

import sys
from pathlib import Path

from src.core.manifest import JobManifest
from src.voice.speaker_manager import SpeakerManager
from src.dubbing.transcriber import AudioTranscriber
from src.media.video_analyzer import VideoAnalyzer
from src.core.config import ROOT_DIR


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
    from src.dubbing.pipeline import run_pipeline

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


def cmd_cover(args):
    """Cover of a dubbed video, designed and rendered in Remotion (Still "DubCover").

    Source: a video (best keyframe or --timestamp), an image, or a YouTube URL (its own thumbnail).
    Platforms: youtube 16:9, instagram 1:1, reels/shorts 9:16, feed 4:5, or all four."""
    from src.media.frames import VIDEO_EXTENSIONS, Frames
    from src.remotion import covers

    master_file = ROOT_DIR / "data" / "output" / "thumbnail.jpg"
    source: Path | None = None
    if args.target:
        t_path = Path(args.target)
        if t_path.exists():
            source = t_path
        elif str(args.target).startswith("http"):
            source = Frames.download_thumbnail(args.target, ROOT_DIR / "data" / "input" / "downloaded_thumbnail.jpg")
    if source is None:
        for cand in (ROOT_DIR / "data" / "input" / "thumbnail_maxres.jpg", ROOT_DIR / "data" / "input" / "why_algorithms.mp4"):
            if cand.exists():
                source = cand
                break
    if source is None or not source.exists():
        print("Error: No base image or video found. Provide a video path, image path, or YouTube URL.")
        sys.exit(1)
    is_video = source.suffix.lower() in VIDEO_EXTENSIONS

    if args.candidates and is_video:
        cand_dir = ROOT_DIR / "data" / "input" / "candidates"
        for ts, path in Frames.extract_candidates(source, cand_dir, count=6):
            print(f"   • t = {ts:5.1f}s -> {path}")
        return

    conf = covers.PRESET_VARIANTS.get(args.variant, covers.PRESET_VARIANTS["1"])
    lines = (args.text1 or conf["t1"], args.text2 or conf["t2"], args.text3 or conf["t3"])
    sizes = (conf["f1_size"], conf["f2_size"], conf["f3_size"])
    platform = args.platform
    print(f"\n🎨 Cover (Remotion DubCover) · source {source.name} · {platform}")

    if platform == "all":
        results = covers.render_pack(source, None, args.variant, args.timestamp, lines, master=master_file)
        for plat, path in results.items():
            print(f"   • {plat:10s}: {path}")
    elif args.all:
        variants_dir = ROOT_DIR / "data" / "input" / ".variants"
        results = covers.render_variants(source, variants_dir, primary_variant=args.variant, master=master_file)
        print(f"✅ {len(results)} variants in {variants_dir}; master = variant {args.variant}: {master_file}")
    else:
        covers.render_cover(source, master_file, platform, lines, sizes=sizes if platform == "youtube" else None,
                            timestamp_sec=args.timestamp)
        print(f"✅ Cover: {master_file}")
