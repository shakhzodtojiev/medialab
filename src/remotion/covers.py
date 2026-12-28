"""
Covers of dubbed videos, designed and rendered in Remotion (Still "DubCover", studio/src/dubbing/).

A real frame of the video (best keyframe or a chosen second) plus three headline plates, in the
video's own orientation: youtube 16:9, instagram 1:1, reels 9:16, feed 4:5. With `words` it is the original's own cover
(16:9), its words redrawn in Uzbek instead of the three plates.
Films made in Remotion have their own covers (DocCover, DocShortCover, MedThumbnail).
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Dict, Optional, Sequence, Tuple

from src.media.frames import VIDEO_EXTENSIONS, Frames
from src.remotion import bridge

COMPOSITION = "DubCover"
PLATFORMS = ("youtube", "instagram", "reels", "feed")
ALIASES = {
    "youtube": "youtube", "16:9": "youtube", "yt": "youtube", "landscape": "youtube",
    "instagram": "instagram", "1:1": "instagram", "square": "instagram", "instagram_post": "instagram", "ig_post": "instagram",
    "reels": "reels", "shorts": "reels", "tiktok": "reels", "9:16": "reels", "vertical": "reels", "ig_reels": "reels",
    "feed": "feed", "portrait": "feed", "4:5": "feed", "instagram_feed": "feed", "ig_feed": "feed",
}
MAX_BYTES = 2_000_000  # YouTube thumbnail upload limit


def platform_key(platform: str) -> str:
    key = ALIASES.get(platform.strip().lower())
    if key is None:
        raise ValueError(f"Unknown platform '{platform}'. Choose from: {', '.join(PLATFORMS)}.")
    return key


def derive_headline_lines(title: str) -> Tuple[str, str, str]:
    """Split a title into 3 punchy uppercase headline lines; a short one is filled up in its own script."""
    words = [w for w in title.replace("_", " ").replace("-", " ").strip().upper().split() if w]
    in_uzbek, in_full = ("ЎЗБЕК ТИЛИДА", "ТЎЛИҚ ТАҲЛИЛ") if re.search(r"[\u0400-\u04FF]", title) else ("O'ZBEK TILIDA", "TO'LIQ TAHLIL")
    if not words:
        return ("O'ZBEKCHA", "MAXSUS", "SON")
    if len(words) == 1:
        return (words[0], in_uzbek, in_full)
    if len(words) == 2:
        return (words[0], words[1], in_uzbek)
    third = max(1, len(words) // 3)
    two_thirds = max(third + 1, (2 * len(words)) // 3)
    return (" ".join(words[:third]), " ".join(words[third:two_thirds]), " ".join(words[two_thirds:]))


def _frame(background: str | Path, timestamp_sec: Optional[float] = None, cache: Optional[Path] = None) -> Path:
    src = Path(background).resolve()
    if src.suffix.lower() in VIDEO_EXTENSIONS:
        return Frames.extract_best_frame(src, output_path=cache, timestamp_sec=timestamp_sec)
    return src


def _job(frame_rel: str, platform: str, lines: Sequence[str], sizes: Optional[Sequence[int]], png: Path) -> Dict:
    props: Dict = {"background": frame_rel, "platform": platform, "lines": list(lines)}
    if sizes and all(sizes):
        props["sizes"] = [int(s) for s in sizes]
    return {"composition": COMPOSITION, "props": props, "output": str(png)}


def render_cover(background: str | Path, output: str | Path, platform: str = "youtube", *, lines: Sequence[str],
                 sizes: Optional[Sequence[int]] = None, timestamp_sec: Optional[float] = None,
                 words: Sequence[Dict] = (), pictures: Sequence[Dict] = ()) -> Path:
    """One cover (JPEG, < 2 MB) from a video or image for one platform. `words`: `background` is the original's cover and these
    are drawn over its own words, `pictures` are clean frames under them (measures in its 1280x720, docs/DUBBING.md)."""
    key = platform_key(platform)
    out = Path(output).resolve()
    frame = _frame(background, timestamp_sec)
    try:
        png = out.with_suffix(".render.png")
        job = _job(bridge.stage(frame, "covers"), key, lines, sizes, png)
        if words:
            job["props"] |= {"words": list(words), "pictures": [{**p, "image": bridge.stage(p["image"], "covers")} for p in pictures]}
        bridge.stills([job])
        bridge.to_jpeg(png, out, max_bytes=MAX_BYTES)
    finally:
        bridge.unstage("covers")
    print(f"[Covers] {key} cover -> {out}")
    return out


def render_pack(background: str | Path, output_dir: str | Path, lines: Sequence[str],
                timestamp_sec: Optional[float] = None) -> Dict[str, Path]:
    """The same cover for all four platforms in one Remotion bundle: <output_dir>/thumbnail_<platform>.jpg."""
    out_d = Path(output_dir)
    out_d.mkdir(parents=True, exist_ok=True)
    frame = _frame(background, timestamp_sec, cache=out_d / f"{Path(background).stem}_frame.jpg")
    try:
        rel = bridge.stage(frame, "covers")
        jobs = [_job(rel, p, lines, None, out_d / f"thumbnail_{p}.render.png") for p in PLATFORMS]
        results = {p: bridge.to_jpeg(png, out_d / f"thumbnail_{p}.jpg", max_bytes=MAX_BYTES)
                   for p, png in zip(PLATFORMS, bridge.stills(jobs))}
    finally:
        bridge.unstage("covers")
    print(f"[Covers] {len(PLATFORMS)} covers in {out_d}")
    return results
