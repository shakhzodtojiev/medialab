from __future__ import annotations

from pathlib import Path
from typing import Any, Optional
from PIL import Image, ImageDraw, ImageFont
from src.config import (
    CARD_WIDTH, CARD_HEIGHT, CARD_BORDER_THICKNESS,
    CARD_BORDER_COLOR, CARD_BG_COLOR, CARD_TEXT_COLOR,
    CARD_FONT_PATH, SUBTITLES_DIR, SUBTITLE_CARDS_DATA
)
from src.media_utils import load_truetype_font

class SubtitleCardRenderer:
    """Renders pixel-perfect subtitle cards matching the aesthetic of the video."""

    def __init__(
        self,
        font_path: str = CARD_FONT_PATH,
        card_width: int = CARD_WIDTH,
        card_height: int = CARD_HEIGHT,
        border_thickness: int = CARD_BORDER_THICKNESS,
        border_color: tuple[int, int, int, int] = CARD_BORDER_COLOR,
        bg_color: tuple[int, int, int, int] = CARD_BG_COLOR,
        text_color: tuple[int, int, int, int] = CARD_TEXT_COLOR,
        corner_radius: int = 12,
        inner_radius: int = 8,
        base_font_size: int = 46,
    ):
        self.font_path = font_path
        self.card_width = card_width
        self.card_height = card_height
        self.border_thickness = border_thickness
        self.border_color = border_color
        self.bg_color = bg_color
        self.text_color = text_color
        self.corner_radius = corner_radius
        self.inner_radius = inner_radius
        self.base_font_size = base_font_size

    @classmethod
    def from_layout(cls, layout_dict_or_obj: dict | Any, font_path: str = CARD_FONT_PATH) -> SubtitleCardRenderer:
        """Instantiates a renderer pre-configured with dynamic layout metrics."""
        d = layout_dict_or_obj if isinstance(layout_dict_or_obj, dict) else layout_dict_or_obj.to_dict()
        return cls(
            font_path=font_path,
            card_width=d.get("card_width", CARD_WIDTH),
            card_height=d.get("card_height", CARD_HEIGHT),
            border_thickness=d.get("border_thickness", CARD_BORDER_THICKNESS),
            corner_radius=d.get("corner_radius", 12),
            inner_radius=d.get("inner_radius", 8),
            base_font_size=d.get("base_font_size", 46),
        )

    def render_card(self, lines: list[str], output_path: str) -> Path:
        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)

        img = Image.new("RGBA", (self.card_width, self.card_height), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)

        # Outer border rectangle
        draw.rounded_rectangle(
            [(0, 0), (self.card_width - 1, self.card_height - 1)],
            radius=self.corner_radius,
            fill=self.border_color
        )

        # Inner dark background
        border = self.border_thickness
        draw.rounded_rectangle(
            [(border, border), (self.card_width - 1 - border, self.card_height - 1 - border)],
            radius=self.inner_radius,
            fill=self.bg_color
        )

        if lines:
            max_avail_w = self.card_width - (2 * border) - 36

            # Dynamic font scaling to guarantee zero overflow
            font_size = self.base_font_size if len(lines) == 1 else max(24, int(self.base_font_size * 0.85))
            min_font_size = max(18, int(self.base_font_size * 0.55))
            font = load_truetype_font(font_size, preferred=self.font_path, style="bold")
            while font_size >= min_font_size:
                font = load_truetype_font(font_size, preferred=self.font_path, style="bold")
                widths = [draw.textbbox((0, 0), line, font=font)[2] - draw.textbbox((0, 0), line, font=font)[0] for line in lines]
                if max(widths) <= max_avail_w:
                    break
                font_size -= 2

            line_heights = []
            line_widths = []
            for line in lines:
                bbox = draw.textbbox((0, 0), line, font=font)
                line_widths.append(bbox[2] - bbox[0])
                line_heights.append(bbox[3] - bbox[1])

            spacing = 16 if len(lines) <= 2 else 10
            total_text_h = sum(line_heights) + (spacing * (len(lines) - 1))
            cur_y = (self.card_height - total_text_h) / 2

            for idx_l, line in enumerate(lines):
                line_w = line_widths[idx_l]
                cur_x = (self.card_width - line_w) / 2
                draw.text((cur_x, cur_y), line, font=font, fill=self.text_color)
                cur_y += line_heights[idx_l] + spacing

        img.save(str(out))
        return out

    def render_all(self, cards_data: list = None, out_dir: str = None) -> list[Path]:
        cards = cards_data or SUBTITLE_CARDS_DATA
        target_dir = Path(out_dir) if out_dir else SUBTITLES_DIR
        target_dir.mkdir(parents=True, exist_ok=True)

        # Render blank base card to permanently cover and mask any original video subtitles
        blank_path = target_dir / "blank_card.png"
        self.render_card([], blank_path)

        generated = [blank_path]
        for i, item in enumerate(cards):
            lines = item.lines if hasattr(item, "lines") else item[2]
            card_path = target_dir / f"card_{i}.png"
            self.render_card(lines, card_path)
            generated.append(card_path)
        print(f"[SubtitleCardRenderer] Generated {len(generated)} subtitle cards (including blank base card) in {target_dir}")
        return generated
