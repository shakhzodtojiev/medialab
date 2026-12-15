"""YouTube downloads through yt-dlp, up to 4K, for dubbing (./medialab download) and style references
(./medialab refs youtube). Vertical Shorts and wide videos alike; a part of a long video with start/end."""
from __future__ import annotations

from pathlib import Path
from typing import Any, Optional

BOUNDS = {"4k": (3840, 2160), "2160": (3840, 2160), "2160p": (3840, 2160), "2k": (2560, 1440), "1440": (2560, 1440),
          "1440p": (2560, 1440), "1080": (1920, 1080), "1080p": (1920, 1080), "fhd": (1920, 1080)}


def ytdlp_format(quality: str) -> str:
    """orientation-aware yt-dlp format selector: the best video up to `quality` (16:9 or 9:16) + the best audio"""
    bounds = BOUNDS.get(quality.lower().strip())
    if not bounds:
        return "bestvideo+bestaudio/best"
    long_edge, short_edge = bounds
    sizes = [f"bestvideo[aspect_ratio<1][width<={short_edge}][height<={long_edge}]",
             f"bestvideo[height<={short_edge}][width<={long_edge}]", f"bestvideo[height<={short_edge}]"]
    # SDR first: an HDR stream would lose its colours when it is made playable (8-bit HEVC); HDR only if no SDR
    return "(" + "/".join([f"{v}[dynamic_range=SDR]" for v in sizes] + sizes) + ")+bestaudio/best"


def seconds(stamp: str | float | None) -> Optional[float]:
    """"75", "1:15", "0:01:15", 75.0 -> 75.0"""
    if stamp is None or stamp == "":
        return None
    if isinstance(stamp, (int, float)):
        return float(stamp)
    t = 0.0
    for part in str(stamp).strip().split(":"):
        t = t * 60 + float(part)
    return t


def download(url: str, out_dir: Path, quality: str = "4k", *, start: Optional[float] = None, end: Optional[float] = None,
             playlist: bool = False, cookies_browser: Optional[str] = None, name_template: str = "%(title).100s.%(ext)s",
             ydl_cls: Any = None) -> list[tuple[Path, dict]]:
    """Download a video (or every video of a playlist with playlist=True) as MP4 into out_dir.
    Returns (file, yt-dlp info) for each downloaded video."""
    if ydl_cls is None:
        from yt_dlp import YoutubeDL as ydl_cls
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    opts: dict[str, Any] = {
        "format": ytdlp_format(quality),
        "merge_output_format": "mp4",
        "outtmpl": str(out_dir / name_template),
        "noplaylist": not playlist,
        # the highest resolution first; at the same size H.264 + AAC (plays everywhere) before VP9/AV1 + Opus
        "format_sort": ["res", "fps", "vcodec:h264", "acodec:aac"],
        "quiet": False,
        "no_warnings": False,
    }
    if cookies_browser:
        opts["cookiesfrombrowser"] = (cookies_browser,)
    if start is not None or end is not None:
        from yt_dlp.utils import download_range_func

        opts["download_ranges"] = download_range_func(None, [(start or 0.0, end if end is not None else float("inf"))])
    with ydl_cls(opts) as ydl:
        info = ydl.extract_info(url, download=True)
        entries = [e for e in (info.get("entries") or [info]) if e]
        out = []
        for e in entries:
            reqs = e.get("requested_downloads") or []
            fp = reqs[0].get("filepath") if reqs and isinstance(reqs[0], dict) else None
            f = Path(fp) if fp else Path(ydl.prepare_filename(e)).with_suffix(".mp4")
            if f.suffix.lower() != ".mp4" and f.with_suffix(".mp4").exists():
                f = f.with_suffix(".mp4")
            out.append((f, e))
    return out
