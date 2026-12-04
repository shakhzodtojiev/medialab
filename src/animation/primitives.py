"""
Drawing primitives, easing curves, color themes, and typography helpers
for pure-Python 2D explainer motion graphics.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from src.media_utils import load_truetype_font

RGB = Tuple[int, int, int]
RGBA = Tuple[int, int, int, int]


@dataclass(frozen=True)
class Theme:
    """Color palette for an animated explainer video."""

    name: str
    bg_top: RGB
    bg_bottom: RGB
    grid_color: RGBA
    card_bg: RGBA
    card_border: RGBA
    text_primary: RGB
    text_muted: RGB
    accent_primary: RGB
    accent_secondary: RGB
    accent_gold: RGB
    accent_success: RGB
    accent_danger: RGB


THEMES: Dict[str, Theme] = {
    "midnight": Theme(
        name="midnight",
        bg_top=(11, 16, 33),
        bg_bottom=(20, 29, 58),
        grid_color=(100, 140, 220, 22),
        card_bg=(22, 31, 56, 232),
        card_border=(78, 114, 184, 160),
        text_primary=(244, 247, 255),
        text_muted=(162, 178, 212),
        accent_primary=(56, 189, 248),     # Cyan
        accent_secondary=(167, 139, 250),  # Violet
        accent_gold=(251, 191, 36),        # Amber Gold
        accent_success=(52, 211, 153),     # Emerald
        accent_danger=(248, 113, 113),     # Coral Red
    ),
    "obsidian": Theme(
        name="obsidian",
        bg_top=(14, 15, 20),
        bg_bottom=(26, 28, 38),
        grid_color=(255, 255, 255, 16),
        card_bg=(30, 33, 46, 235),
        card_border=(96, 106, 140, 150),
        text_primary=(250, 250, 252),
        text_muted=(170, 175, 194),
        accent_primary=(251, 191, 36),
        accent_secondary=(56, 189, 248),
        accent_gold=(245, 158, 11),
        accent_success=(74, 222, 128),
        accent_danger=(248, 113, 113),
    ),
    "emerald": Theme(
        name="emerald",
        bg_top=(6, 24, 23),
        bg_bottom=(12, 44, 42),
        grid_color=(94, 234, 212, 18),
        card_bg=(8, 28, 28, 235),
        card_border=(45, 212, 191, 130),
        text_primary=(240, 253, 250),
        text_muted=(167, 243, 208),
        accent_primary=(52, 211, 153),
        accent_secondary=(34, 211, 238),
        accent_gold=(251, 191, 36),
        accent_success=(74, 222, 128),
        accent_danger=(251, 113, 133),
    ),
    "crimson": Theme(
        name="crimson",
        bg_top=(21, 9, 18),
        bg_bottom=(43, 19, 34),
        grid_color=(253, 164, 175, 18),
        card_bg=(26, 12, 22, 235),
        card_border=(251, 113, 133, 130),
        text_primary=(255, 241, 242),
        text_muted=(254, 205, 211),
        accent_primary=(251, 113, 133),
        accent_secondary=(251, 191, 36),
        accent_gold=(245, 158, 11),
        accent_success=(52, 211, 153),
        accent_danger=(239, 68, 68),
    ),
    "tech_neon": Theme(
        name="tech_neon",
        bg_top=(7, 13, 31),
        bg_bottom=(14, 36, 73),
        grid_color=(34, 211, 238, 28),
        card_bg=(10, 17, 36, 226),
        card_border=(34, 211, 238, 160),
        text_primary=(240, 249, 255),
        text_muted=(186, 230, 253),
        accent_primary=(34, 211, 238),
        accent_secondary=(168, 85, 247),
        accent_gold=(250, 204, 21),
        accent_success=(52, 211, 153),
        accent_danger=(251, 113, 133),
    ),
    "editorial_gold": Theme(
        name="editorial_gold",
        bg_top=(11, 9, 7),
        bg_bottom=(41, 34, 26),
        grid_color=(253, 230, 138, 22),
        card_bg=(28, 23, 18, 240),
        card_border=(245, 158, 11, 140),
        text_primary=(254, 252, 232),
        text_muted=(231, 229, 228),
        accent_primary=(245, 158, 11),
        accent_secondary=(251, 113, 133),
        accent_gold=(251, 191, 36),
        accent_success=(74, 222, 128),
        accent_danger=(248, 113, 113),
    ),
    "corporate_clean": Theme(
        name="corporate_clean",
        bg_top=(248, 250, 252),
        bg_bottom=(226, 232, 240),
        grid_color=(100, 116, 139, 28),
        card_bg=(255, 255, 255, 245),
        card_border=(148, 163, 184, 150),
        text_primary=(15, 23, 42),
        text_muted=(71, 85, 105),
        accent_primary=(37, 99, 235),
        accent_secondary=(2, 132, 199),
        accent_gold=(217, 119, 6),
        accent_success=(5, 150, 105),
        accent_danger=(220, 38, 38),
    ),
    "viral_kinetic": Theme(
        name="viral_kinetic",
        bg_top=(4, 4, 6),
        bg_bottom=(25, 19, 12),
        grid_color=(251, 191, 36, 20),
        card_bg=(16, 16, 20, 244),
        card_border=(251, 191, 36, 190),
        text_primary=(255, 255, 255),
        text_muted=(253, 230, 138),
        accent_primary=(251, 191, 36),
        accent_secondary=(251, 113, 133),
        accent_gold=(250, 204, 21),
        accent_success=(74, 222, 128),
        accent_danger=(244, 63, 94),
    ),
    "apple_keynote": Theme(
        name="apple_keynote",
        bg_top=(7, 11, 20),
        bg_bottom=(29, 38, 59),
        grid_color=(255, 255, 255, 10),
        card_bg=(255, 255, 255, 26),
        card_border=(255, 255, 255, 65),
        text_primary=(248, 250, 252),
        text_muted=(203, 213, 225),
        accent_primary=(96, 165, 250),
        accent_secondary=(192, 132, 252),
        accent_gold=(251, 191, 36),
        accent_success=(52, 211, 153),
        accent_danger=(248, 113, 113),
    ),
    "emerald_heritage": Theme(
        name="emerald_heritage",
        bg_top=(3, 17, 15),
        bg_bottom=(14, 56, 50),
        grid_color=(251, 191, 36, 22),
        card_bg=(7, 30, 27, 238),
        card_border=(245, 158, 11, 145),
        text_primary=(236, 253, 245),
        text_muted=(167, 243, 208),
        accent_primary=(52, 211, 153),
        accent_secondary=(251, 191, 36),
        accent_gold=(245, 158, 11),
        accent_success=(74, 222, 128),
        accent_danger=(251, 113, 133),
    ),
    "editorial_white": Theme(
        name="editorial_white",
        bg_top=(250, 250, 252),
        bg_bottom=(216, 216, 222),
        grid_color=(24, 24, 27, 18),
        card_bg=(255, 255, 255, 250),
        card_border=(24, 24, 27, 24),
        text_primary=(24, 24, 27),
        text_muted=(107, 114, 128),
        accent_primary=(56, 189, 248),
        accent_secondary=(82, 82, 91),
        accent_gold=(24, 24, 27),
        accent_success=(22, 163, 74),
        accent_danger=(220, 38, 38),
    ),
    "brand_story": Theme(
        name="brand_story",
        bg_top=(5, 5, 6),
        bg_bottom=(24, 24, 27),
        grid_color=(255, 255, 255, 16),
        card_bg=(17, 17, 20, 240),
        card_border=(255, 255, 255, 42),
        text_primary=(250, 250, 250),
        text_muted=(161, 161, 170),
        accent_primary=(234, 88, 12),
        accent_secondary=(250, 250, 250),
        accent_gold=(234, 88, 12),
        accent_success=(34, 197, 94),
        accent_danger=(239, 68, 68),
    ),
    "crimson_collage": Theme(
        name="crimson_collage",
        bg_top=(252, 250, 245),
        bg_bottom=(235, 228, 211),
        grid_color=(17, 17, 19, 36),
        card_bg=(255, 255, 255, 252),
        card_border=(17, 17, 19, 42),
        text_primary=(17, 17, 19),
        text_muted=(82, 82, 91),
        accent_primary=(225, 29, 46),
        accent_secondary=(24, 24, 27),
        accent_gold=(225, 29, 46),
        accent_success=(22, 163, 74),
        accent_danger=(225, 29, 46),
    ),
}


def clamp(val: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return max(lo, min(hi, val))


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def ease_out_cubic(t: float) -> float:
    t = clamp(t)
    return 1.0 - (1.0 - t) ** 3


def ease_in_out_cubic(t: float) -> float:
    t = clamp(t)
    return 4.0 * t * t * t if t < 0.5 else 1.0 - ((-2.0 * t + 2.0) ** 3) / 2.0


def ease_out_back(t: float, s: float = 1.45) -> float:
    t = clamp(t)
    t1 = t - 1.0
    return 1.0 + (s + 1.0) * (t1 ** 3) + s * (t1 ** 2)


def ease_out_expo(t: float) -> float:
    t = clamp(t)
    return 1.0 if t >= 1.0 else 1.0 - (2.0 ** (-10.0 * t))


def sub_progress(progress: float, start: float, end: float) -> float:
    """Maps scene progress [0, 1] into a sub-window [start, end]."""
    if end <= start:
        return 1.0 if progress >= start else 0.0
    return clamp((progress - start) / (end - start))


def rgba_with_alpha(color: RGB | RGBA, alpha_scale: float) -> RGBA:
    a = color[3] if len(color) == 4 else 255
    return (color[0], color[1], color[2], int(clamp(alpha_scale) * a))


def blend_rgb(c1: RGB, c2: RGB, t: float) -> RGB:
    t = clamp(t)
    return (
        int(lerp(c1[0], c2[0], t)),
        int(lerp(c1[1], c2[1], t)),
        int(lerp(c1[2], c2[2], t)),
    )


def load_font(size: int, style: str = "sans") -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    return load_truetype_font(size=size, style=style)


@lru_cache(maxsize=8)
def build_backdrop_array(width: int, height: int, theme_name: str = "midnight") -> np.ndarray:
    """Pre-renders gradient + radial vignette + architectural grid as uint8 RGB array."""
    theme = THEMES.get(theme_name, THEMES["midnight"])
    y = np.linspace(0.0, 1.0, height, dtype=np.float32)[:, None, None]
    top = np.array(theme.bg_top, dtype=np.float32)[None, None, :]
    bot = np.array(theme.bg_bottom, dtype=np.float32)[None, None, :]
    arr = top * (1.0 - y) + bot * y

    # Subtle radial glow in upper-center
    yy, xx = np.mgrid[0:height, 0:width].astype(np.float32)
    nx = (xx / max(1, width) - 0.5) * 1.4
    ny = (yy / max(1, height) - 0.35) * 1.4
    dist2 = nx * nx + ny * ny
    glow = np.exp(-dist2 * 2.2)[:, :, None]
    accent = np.array(theme.accent_primary, dtype=np.float32)[None, None, :]
    arr = np.clip(arr + glow * accent * 0.10, 0, 255).astype(np.uint8)

    img = Image.fromarray(arr, mode="RGB").convert("RGBA")
    overlay = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    step = max(48, width // 24)
    for x_pos in range(0, width, step):
        draw.line([(x_pos, 0), (x_pos, height)], fill=theme.grid_color, width=1)
    for y_pos in range(0, height, step):
        draw.line([(0, y_pos), (width, y_pos)], fill=theme.grid_color, width=1)

    composited = Image.alpha_composite(img, overlay).convert("RGB")
    return np.asarray(composited, dtype=np.uint8)


def draw_ambient_particles(
    draw: ImageDraw.ImageDraw,
    width: int,
    height: int,
    time_sec: float,
    theme: Theme,
    count: int = 18,
) -> None:
    """Draws subtle deterministic drifting luminous dots."""
    for i in range(count):
        seed_x = ((i * 397 + 73) % 1000) / 1000.0
        seed_y = ((i * 613 + 191) % 1000) / 1000.0
        speed = 0.012 + (i % 5) * 0.004
        px = ((seed_x + time_sec * speed * (1 if i % 2 == 0 else -1)) % 1.0) * width
        py = ((seed_y + math.sin(time_sec * 0.6 + i) * 0.025) % 1.0) * height
        radius = 2 + (i % 3) * 2
        alpha = int(35 + 25 * (0.5 + 0.5 * math.sin(time_sec * 1.3 + i * 1.7)))
        col = theme.accent_primary if i % 2 == 0 else theme.accent_secondary
        draw.ellipse(
            [px - radius, py - radius, px + radius, py + radius],
            fill=(col[0], col[1], col[2], alpha),
        )


def draw_glow_circle(
    draw: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    radius: float,
    color: RGB,
    alpha_scale: float = 1.0,
    rings: int = 4,
) -> None:
    for r_idx in range(rings, 0, -1):
        rr = radius * (1.0 + r_idx * 0.32)
        a = int(32 * alpha_scale / r_idx)
        draw.ellipse(
            [cx - rr, cy - rr, cx + rr, cy + rr],
            fill=(color[0], color[1], color[2], a),
        )
    draw.ellipse(
        [cx - radius, cy - radius, cx + radius, cy + radius],
        fill=(color[0], color[1], color[2], int(230 * clamp(alpha_scale))),
    )


def draw_card(
    draw: ImageDraw.ImageDraw,
    box: Sequence[float],
    theme: Theme,
    alpha: float = 1.0,
    radius: int = 24,
    border_color: RGB | RGBA | None = None,
    border_width: int = 3,
    fill_color: RGB | RGBA | None = None,
) -> None:
    x1, y1, x2, y2 = box
    if x2 <= x1 or y2 <= y1 or alpha <= 0.01:
        return
    a = clamp(alpha)
    # Soft drop shadow
    shadow_pad = 8
    draw.rounded_rectangle(
        [x1 + 4, y1 + shadow_pad, x2 + 4, y2 + shadow_pad],
        radius=radius,
        fill=(0, 0, 0, int(90 * a)),
    )
    fill = rgba_with_alpha(fill_color or theme.card_bg, a)
    outline = rgba_with_alpha(border_color or theme.card_border, a)
    draw.rounded_rectangle(
        [x1, y1, x2, y2],
        radius=radius,
        fill=fill,
        outline=outline,
        width=border_width,
    )


def wrap_text(
    draw: ImageDraw.ImageDraw,
    text: str,
    font: ImageFont.FreeTypeFont | ImageFont.ImageFont,
    max_width: float,
) -> List[str]:
    words = text.split()
    if not words:
        return []
    lines: List[str] = []
    current = words[0]
    for w in words[1:]:
        candidate = f"{current} {w}"
        bbox = draw.textbbox((0, 0), candidate, font=font)
        if (bbox[2] - bbox[0]) <= max_width:
            current = candidate
        else:
            lines.append(current)
            current = w
    lines.append(current)
    return lines


def draw_wrapped_text(
    draw: ImageDraw.ImageDraw,
    text: str,
    x: float,
    y: float,
    max_width: float,
    font: ImageFont.FreeTypeFont | ImageFont.ImageFont,
    color: RGB | RGBA,
    align: str = "center",
    line_spacing: float = 1.28,
    alpha: float = 1.0,
) -> float:
    """Draws wrapped text anchored horizontally around x (if center) or starting at x (if left)."""
    lines = wrap_text(draw, text, font, max_width)
    if not lines or alpha <= 0.01:
        return y
    col = rgba_with_alpha(color, alpha)
    sample_bbox = draw.textbbox((0, 0), "Ag", font=font)
    line_h = (sample_bbox[3] - sample_bbox[1]) * line_spacing
    cy = y
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        w = bbox[2] - bbox[0]
        if align == "center":
            tx = x - w / 2.0
        elif align == "right":
            tx = x - w
        else:
            tx = x
        draw.text((tx, cy), line, font=font, fill=col)
        cy += line_h
    return cy


def draw_badge(
    draw: ImageDraw.ImageDraw,
    label: str,
    cx: float,
    cy: float,
    font: ImageFont.FreeTypeFont | ImageFont.ImageFont,
    accent: RGB,
    alpha: float = 1.0,
    pad_x: int = 24,
    pad_y: int = 10,
    align: str = "center",
) -> Tuple[float, float, float, float]:
    if alpha <= 0.01:
        return (cx, cy, cx, cy)
    bbox = draw.textbbox((0, 0), label, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    bw = tw + pad_x * 2
    bh = th + pad_y * 2
    x1 = cx if align == "left" else (cx - bw / 2)
    box = (x1, cy - bh / 2, x1 + bw, cy + bh / 2)
    draw.rounded_rectangle(
        box,
        radius=int(bh / 2),
        fill=(accent[0], accent[1], accent[2], int(38 * clamp(alpha))),
        outline=(accent[0], accent[1], accent[2], int(210 * clamp(alpha))),
        width=2,
    )
    draw.text(
        (x1 + pad_x, cy - th / 2 - bbox[1] * 0.35),
        label,
        font=font,
        fill=(accent[0], accent[1], accent[2], int(255 * clamp(alpha))),
    )
    return box


def draw_animated_arrow(
    draw: ImageDraw.ImageDraw,
    p1: Tuple[float, float],
    p2: Tuple[float, float],
    progress: float,
    color: RGB,
    alpha: float = 1.0,
    width: int = 4,
    pulse_phase: float | None = None,
) -> None:
    t = ease_out_cubic(progress)
    if t <= 0.02 or alpha <= 0.01:
        return
    ex = lerp(p1[0], p2[0], t)
    ey = lerp(p1[1], p2[1], t)
    col = rgba_with_alpha(color, alpha)
    draw.line([p1, (ex, ey)], fill=col, width=width)

    if t > 0.25:
        angle = math.atan2(p2[1] - p1[1], p2[0] - p1[0])
        head_len = 14
        a1 = angle + math.pi * 0.82
        a2 = angle - math.pi * 0.82
        draw.polygon(
            [
                (ex, ey),
                (ex + head_len * math.cos(a1), ey + head_len * math.sin(a1)),
                (ex + head_len * math.cos(a2), ey + head_len * math.sin(a2)),
            ],
            fill=col,
        )

    if pulse_phase is not None and t > 0.85:
        pt = pulse_phase % 1.0
        px = lerp(p1[0], p2[0], pt)
        py = lerp(p1[1], p2[1], pt)
        draw_glow_circle(draw, px, py, 6, color, alpha_scale=alpha, rings=2)
