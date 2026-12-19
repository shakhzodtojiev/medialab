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
    print("  • DocFilm (16:9, 4K):       uv run python -m src.films.docfilm render --final <job>")
    print("  • Viral reel (9:16, 4K):    cd studio && npx remotion render src/index.ts neon-reel out.mp4 --scale 2")
    print("  • Barcha uslublar:          ./medialab styles\n")
    print("  • Dublyaj:                  ./medialab init video.mp4 && ./medialab run data/jobs/<job>/manifest.json\n")


def cmd_styles(args):
    """Lists every video style by its unique name, or shows one style and how to render it."""
    from src.remotion.styles import StyleError, get_style, load_styles, render_commands

    if getattr(args, "name", None):
        try:
            st = get_style(args.name)
        except StyleError as exc:
            print(f"❌ {exc}")
            raise SystemExit(1)
        print(f"\n🎨 {st['name']}  ({st['label']}, {st['system']})")
        print(f"  Use:        {st['use']}")
        print(f"  Look:       {st['look']}")
        print("  Studio id:  " + ", ".join(f"{k} = {v}" for k, v in st["compositions"].items()))
        print(f'  Spec:       "style": "{st["name"]}"' + ("   (viral spec)" if st["system"] == "viral" else "   (shots.json)"))
        if st.get("bestFor"):
            print("  Best for:   " + ", ".join(st["bestFor"]))
        print(f"  Sample:     templates/{'shorts' if st['system'] == 'viral' else 'youtube'}/{st['name']}/")
        print("  Render (from studio/):" if st["system"] == "viral" else "  Render (from the project root):")
        for line in render_commands(st):
            print(f"    {line}")
        print()
        return
    styles = load_styles()
    print("\n" + "=" * 82)
    print(f"🎨 medialab styles ({len(styles)}, each with its own unique name)")
    print("=" * 82)
    for st in styles:
        print(f"• {st['name']:<10s} {st['system']:<8s} {st['label']:<22s} {st['use']}")
    print("-" * 82)
    print("Details of one style: ./medialab styles <name>   (e.g. ./medialab styles neon)\n")
