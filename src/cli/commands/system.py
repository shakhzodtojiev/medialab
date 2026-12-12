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
    print("  • Viral reel (9:16, 4K):    cd studio && npx remotion render src/index.ts V01-savol-reel out.mp4 --scale 2")
    print("  • Dublyaj:                  ./medialab init video.mp4 && ./medialab run data/jobs/<job>/manifest.json\n")
