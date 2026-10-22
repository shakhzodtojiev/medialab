from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from src.config import (
    CARD_WIDTH, CARD_HEIGHT, CARD_BORDER_THICKNESS,
    CARD_BORDER_COLOR, CARD_BG_COLOR, CARD_TEXT_COLOR,
    CARD_FONT_PATH, SUBTITLES_DIR, SUBTITLE_CARDS_DATA
)

class SubtitleCardRenderer:
    """Renders pixel-perfect subtitle cards matching the aesthetic of the video."""

    def __init__(self, font_path: str = CARD_FONT_PATH):
        self.font_path = font_path

    def render_card(self, lines: list[str], output_path: str) -> Path:
        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)

        img = Image.new("RGBA", (CARD_WIDTH, CARD_HEIGHT), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)

        # Outer border rectangle
        draw.rounded_rectangle([(0, 0), (CARD_WIDTH - 1, CARD_HEIGHT - 1)], radius=12, fill=CARD_BORDER_COLOR)

        # Inner dark background
        border = CARD_BORDER_THICKNESS
        draw.rounded_rectangle(
            [(border, border), (CARD_WIDTH - 1 - border, CARD_HEIGHT - 1 - border)],
            radius=8,
            fill=CARD_BG_COLOR
        )

        font_size = 44 if len(lines) == 1 else 38
        font = ImageFont.truetype(self.font_path, font_size)

        line_heights = []
        line_widths = []
        for line in lines:
            bbox = draw.textbbox((0, 0), line, font=font)
            line_widths.append(bbox[2] - bbox[0])
            line_heights.append(bbox[3] - bbox[1])

        total_text_h = sum(line_heights) + (14 * (len(lines) - 1))
        cur_y = (CARD_HEIGHT - total_text_h) / 2

        for idx_l, line in enumerate(lines):
            line_w = line_widths[idx_l]
            cur_x = (CARD_WIDTH - line_w) / 2
            draw.text((cur_x, cur_y), line, font=font, fill=CARD_TEXT_COLOR)
            cur_y += line_heights[idx_l] + 14

        img.save(str(out))
        return out

    def render_all(self, cards_data: list = None, out_dir: str = None) -> list[Path]:
        cards = cards_data or SUBTITLE_CARDS_DATA
        target_dir = Path(out_dir) if out_dir else SUBTITLES_DIR
        target_dir.mkdir(parents=True, exist_ok=True)

        generated = []
        for i, item in enumerate(cards):
            lines = item[2]
            card_path = target_dir / f"card_{i}.png"
            self.render_card(lines, card_path)
            generated.append(card_path)
        print(f"[SubtitleCardRenderer] Generated {len(generated)} subtitle cards in {target_dir}")
        return generated
