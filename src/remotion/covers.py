"""
Covers of dubbed videos, designed and rendered in Remotion (Still "DubCover", studio/src/dubbing/).

A real frame of the video (best keyframe or a chosen second) plus three headline plates, in the
video's own orientation: youtube 16:9, instagram 1:1, reels 9:16, feed 4:5.
Films made in Remotion have their own covers (DocCover, MedThumbnail, viral -cover).
"""

from __future__ import annotations

import shutil
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

from src.media.frames import VIDEO_EXTENSIONS, Frames
from src.remotion import bridge

ROOT_DIR = Path(__file__).resolve().parents[2]
OUTPUT_DIR = ROOT_DIR / "data" / "output"
COMPOSITION = "DubCover"
PLATFORMS = ("youtube", "instagram", "reels", "feed")
ALIASES = {
    "youtube": "youtube", "16:9": "youtube", "yt": "youtube", "landscape": "youtube",
    "instagram": "instagram", "1:1": "instagram", "square": "instagram", "instagram_post": "instagram", "ig_post": "instagram",
    "reels": "reels", "shorts": "reels", "tiktok": "reels", "9:16": "reels", "vertical": "reels", "ig_reels": "reels",
    "feed": "feed", "portrait": "feed", "4:5": "feed", "instagram_feed": "feed", "ig_feed": "feed",
}
MAX_BYTES = 2_000_000  # YouTube thumbnail upload limit

# Headline presets of the first dubbing job (`./medialab thumbnail --variant N`).
PRESET_VARIANTS: Dict[str, Dict] = {
    "1": {"id": "founder", "description": "Most balanced and firm (Al-Khwarizmi, the founder of the algorithm)",
          "t1": "ALGORITM", "t2": "ASOSCHISI BO'LGAN", "t3": "AL-XORAZMIY", "f1_size": 92, "f2_size": 68, "f3_size": 76},
    "2": {"id": "discoverer", "description": "Closest to the original English title (the man who discovered algorithms)",
          "t1": "ALGORITMLARNI", "t2": "KASHF ETGAN INSON", "t3": "AL-XORAZMIY", "f1_size": 68, "f2_size": 70, "f3_size": 76},
    "3": {"id": "great_genius", "description": "Large, short words (the great genius who discovered the algorithm)",
          "t1": "ALGORITMNI", "t2": "KASHF ETGAN", "t3": "BUYUK DAHO", "f1_size": 88, "f2_size": 82, "f3_size": 84},
    "4": {"id": "who_discovered", "description": "Intrigue / question style (who discovered the algorithm?)",
          "t1": "ALGORITMNI", "t2": "KIM KASHF ETGAN?", "t3": "AL-XORAZMIY", "f1_size": 88, "f2_size": 70, "f3_size": 76},
}


def platform_key(platform: str) -> str:
    key = ALIASES.get(platform.strip().lower())
    if key is None:
        raise ValueError(f"Unknown platform '{platform}'. Choose from: {', '.join(PLATFORMS)}.")
    return key


def derive_headline_lines(title: str) -> Tuple[str, str, str]:
    """Split a job title or slug into 3 punchy uppercase headline lines."""
    words = [w for w in title.replace("_", " ").replace("-", " ").strip().upper().split() if w]
    if not words:
        return ("O'ZBEKCHA", "MAXSUS", "SON")
    if len(words) == 1:
        return (words[0], "O'ZBEK TILIDA", "TO'LIQ TAHLIL")
    if len(words) == 2:
        return (words[0], words[1], "O'ZBEK TILIDA")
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


def render_cover(background: str | Path, output: str | Path, platform: str = "youtube",
                 lines: Sequence[str] = ("ALGORITM", "ASOSCHISI BO'LGAN", "AL-XORAZMIY"),
                 sizes: Optional[Sequence[int]] = None, timestamp_sec: Optional[float] = None) -> Path:
    """One cover (JPEG, < 2 MB) from a video or image for one platform."""
    key = platform_key(platform)
    out = Path(output).resolve()
    frame = _frame(background, timestamp_sec)
    try:
        png = out.with_suffix(".render.png")
        bridge.stills([_job(bridge.stage(frame, "covers"), key, lines, sizes, png)])
        bridge.to_jpeg(png, out, max_bytes=MAX_BYTES)
    finally:
        bridge.unstage("covers")
    print(f"[Covers] {key} cover -> {out}")
    return out


def render_pack(background: str | Path, output_dir: Optional[str | Path] = None, variant: str = "1",
                timestamp_sec: Optional[float] = None, lines: Optional[Sequence[Optional[str]]] = None,
                master: Optional[Path] = OUTPUT_DIR / "thumbnail.jpg") -> Dict[str, Path]:
    """Covers for all four platforms in one Remotion bundle; the YouTube one also becomes `master`."""
    out_d = Path(output_dir) if output_dir else ROOT_DIR / "data" / "input" / ".social_thumbnails"
    out_d.mkdir(parents=True, exist_ok=True)
    frame = _frame(background, timestamp_sec, cache=out_d / f"{Path(background).stem}_frame.jpg")
    conf = PRESET_VARIANTS.get(variant, PRESET_VARIANTS["1"])
    given = list(lines or [None, None, None]) + [None] * 3
    text = [given[0] or conf["t1"], given[1] or conf["t2"], given[2] or conf["t3"]]
    results: Dict[str, Path] = {}
    try:
        rel = bridge.stage(frame, "covers")
        jobs = [_job(rel, p, text, None, out_d / f"thumbnail_{p}.render.png") for p in PLATFORMS]
        for p, png in zip(PLATFORMS, bridge.stills(jobs)):
            results[p] = bridge.to_jpeg(png, out_d / f"thumbnail_{p}.jpg", max_bytes=MAX_BYTES)
    finally:
        bridge.unstage("covers")
    if master is not None:
        master.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(results["youtube"], master)
        results["master"] = master
    print(f"[Covers] {len(PLATFORMS)} covers in {out_d}")
    return results


def render_variants(background: str | Path, output_dir: str | Path, primary_variant: str = "1",
                    master: Optional[Path] = OUTPUT_DIR / "thumbnail.jpg") -> List[Path]:
    """All headline presets as YouTube covers; the chosen one also becomes `master`."""
    out_d = Path(output_dir)
    out_d.mkdir(parents=True, exist_ok=True)
    frame = _frame(background)
    names = {k: out_d / f"thumbnail_uzbek_v{k}_{c['id']}.jpg" for k, c in PRESET_VARIANTS.items()}
    try:
        rel = bridge.stage(frame, "covers")
        jobs = [_job(rel, "youtube", (c["t1"], c["t2"], c["t3"]), (c["f1_size"], c["f2_size"], c["f3_size"]),
                     names[k].with_suffix(".render.png")) for k, c in PRESET_VARIANTS.items()]
        pngs = bridge.stills(jobs)
        results = [bridge.to_jpeg(png, names[k], max_bytes=MAX_BYTES) for k, png in zip(PRESET_VARIANTS, pngs)]
    finally:
        bridge.unstage("covers")
    chosen = names.get(primary_variant)
    if master is not None and chosen and chosen.exists():
        master.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(chosen, master)
    return results
