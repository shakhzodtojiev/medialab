"""
Canonical YouTube & Instagram Format Specifications for Medialab.
Single source of truth for resolutions, aspect ratios, Remotion compositions,
cover-art thumbnails, bitrates, and mobile safe-zone defaults.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple


@dataclass(frozen=True)
class PlatformSpec:
    id: str
    label: str
    platform_group: str          # "YouTube" | "Instagram" | "YouTube Shorts / Instagram Reels"
    aspect_ratio: str            # "16:9" | "9:16" | "4:5" | "1:1"
    width: int
    height: int
    composition_id: str          # Remotion video composition ID
    thumbnail_composition_id: str  # Remotion cover-art still ID
    thumbnail_platform: str      # Key accepted by ThumbnailGenerator.render_social_thumbnail
    resolution_preset: str       # Key accepted by AnimationEngine.resolve_dimensions
    preview_suffix: str          # Filename suffix inside templates/designs/previews/
    default_fps: int = 30
    video_bitrate_1080p: str = "20000k"
    video_bitrate_4k: str = "40000k"
    audio_bitrate: str = "320k"
    audio_sample_rate: int = 48000
    audio_lufs: float = -14.0
    allow_4k: bool = True

    def scaled_dimensions(self, resolution: Optional[str] = None) -> Tuple[int, int]:
        scale = self.remotion_scale(resolution)
        return (int(round(self.width * scale)), int(round(self.height * scale)))

    def remotion_scale(self, resolution: Optional[str] = None) -> float:
        res = (resolution or "").strip().lower()
        if res in ("4k", "2160p", "3840x2160", "2160x3840") and self.allow_4k:
            return 2.0
        return 1.0


PLATFORM_SPECS: Dict[str, PlatformSpec] = {
    "youtube": PlatformSpec(
        id="youtube",
        label="YouTube Widescreen (16:9)",
        platform_group="YouTube",
        aspect_ratio="16:9",
        width=1920,
        height=1080,
        composition_id="ViralExplainer16x9",
        thumbnail_composition_id="ViralThumbnail4K",
        thumbnail_platform="youtube",
        resolution_preset="1080p",
        preview_suffix="",
        allow_4k=True,
    ),
    "instagram": PlatformSpec(
        id="instagram",
        label="Instagram Reels & YouTube Shorts (9:16)",
        platform_group="Instagram Reels / YouTube Shorts",
        aspect_ratio="9:16",
        width=1080,
        height=1920,
        composition_id="ViralShorts9x16",
        thumbnail_composition_id="ViralThumbnail9x16",
        thumbnail_platform="reels",
        resolution_preset="reels",
        preview_suffix="_9x16",
        allow_4k=True,
    ),
    "feed": PlatformSpec(
        id="feed",
        label="Instagram Portrait Feed (4:5)",
        platform_group="Instagram Feed",
        aspect_ratio="4:5",
        width=1080,
        height=1350,
        composition_id="InstagramFeed4x5",
        thumbnail_composition_id="ViralThumbnail4x5",
        thumbnail_platform="feed",
        resolution_preset="feed",
        preview_suffix="_4x5",
        allow_4k=False,
    ),
    "square": PlatformSpec(
        id="square",
        label="Instagram Square Post (1:1)",
        platform_group="Instagram Post",
        aspect_ratio="1:1",
        width=1080,
        height=1080,
        composition_id="InstagramSquare1x1",
        thumbnail_composition_id="ViralThumbnail1x1",
        thumbnail_platform="instagram",
        resolution_preset="square",
        preview_suffix="_1x1",
        allow_4k=False,
    ),
}

PLATFORM_ALIASES: Dict[str, str] = {
    "youtube": "youtube",
    "yt": "youtube",
    "16:9": "youtube",
    "landscape": "youtube",
    "youtube_1080p": "youtube",
    "youtube_4k": "youtube",
    "instagram": "instagram",
    "ig": "instagram",
    "reels": "instagram",
    "ig_reels": "instagram",
    "shorts": "instagram",
    "youtube_shorts": "instagram",
    "9:16": "instagram",
    "vertical": "instagram",
    "feed": "feed",
    "instagram_feed": "feed",
    "ig_feed": "feed",
    "4:5": "feed",
    "portrait": "feed",
    "square": "square",
    "instagram_post": "square",
    "instagram_square": "square",
    "ig_post": "square",
    "ig_square": "square",
    "1:1": "square",
}

FORMAT_CHOICES: List[str] = ["youtube", "instagram", "reels", "shorts", "feed", "square"]


def resolve_platform(name: Optional[str], default: str = "youtube") -> PlatformSpec:
    """Resolve any platform name or aspect-ratio alias to its canonical PlatformSpec."""
    key = (name or default).strip().lower()
    canonical = PLATFORM_ALIASES.get(key)
    if canonical and canonical in PLATFORM_SPECS:
        return PLATFORM_SPECS[canonical]
    supported = ", ".join(FORMAT_CHOICES)
    raise ValueError(f"Unsupported platform/format {name!r}. Supported: {supported}")


def detect_platform_from_dimensions(width: int, height: int) -> PlatformSpec:
    """Classify input video dimensions into YouTube (16:9), Reels/Shorts (9:16), Feed (4:5), or Square (1:1)."""
    if width <= 0 or height <= 0:
        return PLATFORM_SPECS["youtube"]
    ratio = width / float(height)
    if ratio < 0.68:
        return PLATFORM_SPECS["instagram"]
    if ratio < 0.90:
        return PLATFORM_SPECS["feed"]
    if ratio <= 1.15:
        return PLATFORM_SPECS["square"]
    return PLATFORM_SPECS["youtube"]
