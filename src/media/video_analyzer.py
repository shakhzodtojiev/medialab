"""
Video Analyzer & Dynamic Subtitle Layout Engine.
Probes video containers using ffprobe to extract resolution, aspect ratio,
duration, and frame rates, and computes proportional subtitle card geometries.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path

from src.core.media_utils import run_checked


@dataclass
class VideoMetadata:
    width: int
    height: int
    duration: float
    fps: float
    aspect_ratio: str  # "9:16", "16:9", "1:1", "4:5", etc.
    is_vertical: bool
    sample_rate: int = 44100
    channels: int = 2

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class SubtitleLayout:
    card_width: int
    card_height: int
    overlay_x: int
    overlay_y: int
    border_thickness: int
    corner_radius: int
    inner_radius: int
    base_font_size: int

    def to_dict(self) -> dict:
        return asdict(self)


class VideoAnalyzer:
    """Probes video media streams and computes responsive layout properties."""

    @staticmethod
    def probe(video_path: str | Path) -> VideoMetadata:
        """Extracts container and stream metadata from a video using ffprobe."""
        path = Path(video_path)
        if not path.exists():
            raise FileNotFoundError(f"Video file not found at: {path}")

        cmd = [
            "ffprobe",
            "-v", "error",
            "-show_entries", "stream=width,height,r_frame_rate,duration,sample_rate,channels",
            "-show_entries", "format=duration",
            "-of", "json",
            str(path)
        ]

        res = run_checked(cmd, label="VideoAnalyzer.probe")
        data = json.loads(res.stdout)

        # Video stream
        v_stream = next((s for s in data.get("streams", []) if "width" in s and s.get("width")), None)
        if not v_stream:
            raise ValueError(f"No valid video stream found in: {path}")

        width = int(v_stream["width"])
        height = int(v_stream["height"])

        # Frame rate calculation
        r_fps = v_stream.get("r_frame_rate", "30/1")
        if "/" in r_fps:
            num, den = r_fps.split("/")
            fps = round(float(num) / float(den), 2) if float(den) > 0 else 30.0
        else:
            fps = float(r_fps)

        # Duration resolution (stream vs format)
        dur_str = v_stream.get("duration") or data.get("format", {}).get("duration", "0.0")
        duration = float(dur_str)

        # Audio stream
        a_stream = next((s for s in data.get("streams", []) if "sample_rate" in s), None)
        sample_rate = int(a_stream["sample_rate"]) if a_stream else 44100
        channels = int(a_stream["channels"]) if a_stream else 2

        # Aspect ratio determination
        ratio_val = width / height
        is_vertical = height > width

        if abs(ratio_val - 9 / 16) < 0.05:
            aspect_ratio = "9:16"
        elif abs(ratio_val - 16 / 9) < 0.05:
            aspect_ratio = "16:9"
        elif abs(ratio_val - 1.0) < 0.05:
            aspect_ratio = "1:1"
        elif abs(ratio_val - 4 / 5) < 0.05:
            aspect_ratio = "4:5"
        else:
            aspect_ratio = f"{width}:{height}"

        return VideoMetadata(
            width=width,
            height=height,
            duration=duration,
            fps=fps,
            aspect_ratio=aspect_ratio,
            is_vertical=is_vertical,
            sample_rate=sample_rate,
            channels=channels,
        )

    @staticmethod
    def frame_times(video_path: str | Path) -> list[float]:
        """The second at which every picture of a video begins, in order. A phone takes them unevenly, so they cannot be
        reckoned from the frame rate."""
        res = run_checked(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "packet=pts_time", "-of", "json", str(video_path)],
                          label="VideoAnalyzer.frame_times")
        return sorted(float(q["pts_time"]) for q in json.loads(res.stdout).get("packets", []) if "pts_time" in q)

    @staticmethod
    def calculate_layout(meta: VideoMetadata) -> SubtitleLayout:
        """
        Calculates proportional, aesthetic subtitle card dimensions and coordinates
        tailored specifically to the video resolution and aspect ratio.
        """
        w, h = meta.width, meta.height

        if meta.is_vertical:
            # Vertical 9:16 (Shorts, Reels, TikTok)
            # Reference: 1080x1920 -> width=818, height=220, x=131, y=972
            scale = w / 1080.0
            card_w = int(round(818 * scale))
            card_h = int(round(220 * scale))
            overlay_x = int(round((w - card_w) / 2))
            # Lower-third: ~50.6% from top
            overlay_y = int(round(h * (972 / 1920)))
            border = max(8, int(round(16 * scale)))
            radius = max(6, int(round(12 * scale)))
            inner_r = max(4, int(round(8 * scale)))
            font_size = max(24, int(round(44 * scale)))
        elif meta.aspect_ratio == "1:1":
            # Square (Feed videos)
            card_w = int(round(w * 0.82))
            card_h = int(round(card_w * 0.25))
            overlay_x = int(round((w - card_w) / 2))
            overlay_y = int(round(h * 0.65))
            scale = w / 1080.0
            border = max(8, int(round(14 * scale)))
            radius = max(6, int(round(12 * scale)))
            inner_r = max(4, int(round(8 * scale)))
            font_size = max(22, int(round(38 * scale)))
        else:
            # Horizontal 16:9 (YouTube, standard widescreen)
            # Reference: 1920x1080 -> width=1280, height=160, x=320, y=820
            scale = h / 1080.0
            card_w = int(round(w * 0.68))
            card_h = int(round(160 * scale))
            overlay_x = int(round((w - card_w) / 2))
            # Lower-third: ~76% from top
            overlay_y = int(round(h * 0.76))
            border = max(8, int(round(14 * scale)))
            radius = max(6, int(round(10 * scale)))
            inner_r = max(4, int(round(6 * scale)))
            font_size = max(24, int(round(36 * scale)))

        return SubtitleLayout(
            card_width=card_w,
            card_height=card_h,
            overlay_x=overlay_x,
            overlay_y=overlay_y,
            border_thickness=border,
            corner_radius=radius,
            inner_radius=inner_r,
            base_font_size=font_size,
        )
