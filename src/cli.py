#!/usr/bin/env python3
"""
Medialab CLI - General-Purpose Video Translation & Localization Software.
Supports initializing translation jobs, automated Whisper transcription,
manifest editing, voice cloning management, and high-bitrate video dubbing.
"""

from __future__ import annotations

import argparse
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
            speaker=args.speaker or DEFAULT_SPEAKER,
            model="tiny",
            no_transcribe=False,
        )
        cmd_init(c_args)
    else:
        print(f"To initialize translation: python -m src.cli init \"{downloaded_file}\" --transcribe")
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
    manifest = AudioTranscriber.create_manifest_from_video(
        video_path=v_path,
        manifest_output_path=manifest_path,
        speaker=args.speaker,
        transcribe=transcribe,
        whisper_model=args.model,
    )

    print("\n" + "=" * 65)
    print("✅ Project Initialized Successfully!")
    print(f"📄 Translation Manifest: {manifest_path}")
    print("Next Steps:")
    print(f"1. Open '{manifest_path}' and insert Uzbek translations in 'text' fields.")
    print(f"2. Run dubbing: python -m src.cli run {manifest_path} --speaker {args.speaker}")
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
        speaker=args.speaker,
        emotion=args.emotion,
        speed=args.speed,
        force_tts=args.force_tts,
    )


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
            default_emotion=args.emotion or "calm",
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
            default_emotion=args.emotion or "calm",
        )
        print(f"✅ Voice profile '{args.name}' extracted and registered from video!")
    elif sub == "test":
        profile = SpeakerManager.get_speaker(args.speaker)
        out_wav = ROOT_DIR / "data" / "audio" / f"test_{profile.id}.wav"
        from src.tts import NavoiyTTSEngine
        engine = NavoiyTTSEngine()
        text = args.text or "Jimlik orzularni asraydi."
        engine.synthesize(text, profile.resolved_audio_path, out_wav, emotion=profile.default_emotion)
        print(f"✅ Test audio generated at: {out_wav}")


def main():
    parser = argparse.ArgumentParser(
        prog="medialab",
        description="Medialab - Professional AI Video Translation & Dubbing Software",
    )
    subparsers = parser.add_subparsers(dest="subcommand", help="Available Commands")

    # Command: download
    p_dl = subparsers.add_parser("download", help="Download YouTube video in 4K or best quality")
    p_dl.add_argument("url", help="YouTube video URL")
    p_dl.add_argument("--quality", default="4k", choices=["4k", "2k", "1080", "best"], help="Maximum video quality")
    p_dl.add_argument("--output-dir", default=None, help="Output directory (default: data/input/)")
    p_dl.add_argument("--init", action="store_true", help="Automatically initialize translation job after download")
    p_dl.add_argument("--speaker", default=DEFAULT_SPEAKER, help=f"Default voice profile if initializing (default: {DEFAULT_SPEAKER})")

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
    p_init.add_argument("--speaker", default=DEFAULT_SPEAKER, help=f"Default voice profile (default: {DEFAULT_SPEAKER})")
    p_init.add_argument("--model", default="tiny", help="Whisper model size for transcription")
    p_init.add_argument("--no-transcribe", action="store_true", help="Skip automatic Whisper speech transcription")

    # Command: auto-subtitles
    p_subs = subparsers.add_parser("auto-subtitles", help="Regenerate subtitle cards from manifest segments")
    p_subs.add_argument("manifest", help="Path to job manifest JSON")
    p_subs.add_argument("--max-chars", type=int, default=26, help="Max characters per line before splitting")

    # Command: run
    p_run = subparsers.add_parser("run", help="Run full dubbing & localization pipeline")
    p_run.add_argument("target", help="Path to job manifest JSON or input video MP4")
    p_run.add_argument("--speaker", default=DEFAULT_SPEAKER, help=f"Voice profile (default: {DEFAULT_SPEAKER})")
    p_run.add_argument("--emotion", default="calm", help="Emotion preset (calm, warm, happy, etc.)")
    p_run.add_argument("--speed", type=float, default=1.0, help="Speech tempo multiplier")
    p_run.add_argument("--force-tts", action="store_true", help="Force re-synthesis of speech segments")

    # Command: voices
    p_v = subparsers.add_parser("voices", help="Manage multi-speaker voice profiles")
    v_subs = p_v.add_subparsers(dest="voice_cmd")

    v_subs.add_parser("list", help="List registered voices")
    v_add = v_subs.add_parser("add", help="Add speaker from audio file")
    v_add.add_argument("--name", required=True, help="Speaker display name")
    v_add.add_argument("--audio", required=True, help="Path to reference WAV/MP3")
    v_add.add_argument("--id", default=None, help="Unique slug ID")
    v_add.add_argument("--description", default="", help="Profile description")
    v_add.add_argument("--emotion", default="calm", help="Default emotion")

    v_vid = v_subs.add_parser("from-video", help="Extract voice from video clip")
    v_vid.add_argument("--video", required=True, help="Path to video")
    v_vid.add_argument("--name", required=True, help="Speaker display name")
    v_vid.add_argument("--start", type=float, default=0.0, help="Start offset in seconds")
    v_vid.add_argument("--duration", type=float, default=6.0, help="Duration in seconds")
    v_vid.add_argument("--id", default=None, help="Unique slug ID")
    v_vid.add_argument("--description", default="", help="Profile description")
    v_vid.add_argument("--emotion", default="calm", help="Default emotion")

    v_test = v_subs.add_parser("test", help="Synthesize test speech for speaker")
    v_test.add_argument("speaker", help="Speaker name or ID")
    v_test.add_argument("--text", default="Jimlik orzularni asraydi.", help="Test text to speak")

    args = parser.parse_args()

    if not args.subcommand:
        parser.print_help()
        sys.exit(0)

    dispatch = {
        "download": cmd_download,
        "probe": cmd_probe,
        "transcribe": cmd_transcribe,
        "init": cmd_init,
        "auto-subtitles": cmd_auto_subtitles,
        "run": cmd_run,
        "voices": cmd_voices,
    }

    handler = dispatch.get(args.subcommand)
    if handler:
        handler(args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
