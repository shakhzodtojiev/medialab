"""System health and format presets."""

from __future__ import annotations




def cmd_status(args):
    """Audits system setup, models, voice profiles, jobs, and outputs."""
    from src.core.status_reporter import StatusReporter

    StatusReporter.report()


def cmd_formats(args):
    """Displays canonical YouTube and Instagram format, resolution, bitrate, and audio specifications."""
    from src.core.platforms import PLATFORM_SPECS

    print("\n" + "=" * 82)
    print("📐 YOUTUBE & INSTAGRAM FORMAT SOZLAMALARI (CANONICAL SPECS)")
    print("=" * 82)
    for spec in PLATFORM_SPECS.values():
        res_4k = f" / 4K {spec.width*2}x{spec.height*2}" if spec.allow_4k else ""
        print(f"• [{spec.id:<10s}] {spec.label}")
        print(f"  O'lcham:    {spec.width}x{spec.height}{res_4k} ({spec.aspect_ratio}) @ {spec.default_fps}fps")
        print(
            f"  Bitrate:    {spec.video_bitrate_1080p} (1080p) / {spec.video_bitrate_4k} (4K)"
            f" | Audio: AAC {spec.audio_bitrate}, {spec.audio_sample_rate}Hz, {spec.audio_lufs:.0f} LUFS"
        )
        print("-" * 82)
    print("Namuna buyruqlar:")
    print("  • YouTube video yoki Short: uv run python -m src.films.docfilm render <job> --final   (4K, `format` in shots.json)")
    print("  • Barcha uslublar:          ./medialab styles")
    print("  • Dublyaj:                  ./medialab init video.mp4 --project <loyiha> --title \"<nomi>\" && ./medialab run data/jobs/<job>/manifest.json\n")


def cmd_styles(args):
    """Lists every video style by its unique name, or shows one style and how to render it."""
    from src.remotion.styles import FORMATS, StyleError, get_style, load_styles, render_commands

    if getattr(args, "name", None):
        try:
            st = get_style(args.name)
        except StyleError as exc:
            print(f"❌ {exc}")
            raise SystemExit(1)
        print(f"\n🎨 {st['name']}  ({st['label']})")
        print(f"  Use:        {st['use']}")
        print(f"  Look:       {st['look']}")
        print("  Best for:   " + ", ".join(st["bestFor"]))
        print("  Samples:    " + ", ".join(f"templates/{kind}/{st['name']}/ ({f['what']})" for kind, f in FORMATS.items()))
        print("  Use it (from the project root):")
        for line in render_commands(st):
            print(f"    {line}")
        print()
        return
    styles = load_styles()
    print("\n" + "=" * 82)
    print(f"🎨 medialab styles ({len(styles)}, each makes long YouTube videos and Shorts)")
    print("=" * 82)
    for st in styles:
        print(f"• {st['name']:<10s} {st['label']:<22s} {st['use']}")
    print("-" * 82)
    print("Details of one style: ./medialab styles <name>   (e.g. ./medialab styles neon)\n")
