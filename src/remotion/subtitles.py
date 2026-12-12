"""
Subtitle plates rendered in Remotion (Still "SubtitleCard", transparent PNG), laid over the dubbed
video by ffmpeg at their times (VideoBuilder.build_full). Only used with --burn-subtitles.

Output contract (unchanged for VideoBuilder): <dir>/blank_card.png + <dir>/card_<i>.png.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional

from src.core.config import (CARD_BG_COLOR, CARD_BORDER_COLOR, CARD_BORDER_THICKNESS, CARD_HEIGHT, CARD_TEXT_COLOR,
                             CARD_WIDTH, SUBTITLE_CARDS_DATA, SUBTITLES_DIR)
from src.remotion import bridge

COMPOSITION = "SubtitleCard"


def _rgb(c) -> str:
    return f"rgb({int(c[0])},{int(c[1])},{int(c[2])})"


def card_style(layout: Optional[Any] = None) -> Dict[str, Any]:
    """SubtitleCard props from a manifest layout (dict or object with to_dict())."""
    d = layout if isinstance(layout, dict) else (layout.to_dict() if layout is not None else {})
    return {
        "width": int(d.get("card_width", CARD_WIDTH)),
        "height": int(d.get("card_height", CARD_HEIGHT)),
        "border": int(d.get("border_thickness", CARD_BORDER_THICKNESS)),
        "radius": int(d.get("corner_radius", 12)),
        "innerRadius": int(d.get("inner_radius", 8)),
        "baseFont": int(d.get("base_font_size", 46)),
        "borderColor": _rgb(CARD_BORDER_COLOR),
        "bgColor": _rgb(CARD_BG_COLOR),
        "textColor": _rgb(CARD_TEXT_COLOR),
    }


def _lines(item) -> List[str]:
    return list(item.lines if hasattr(item, "lines") else item[2])


def render_cards(cards: Optional[Iterable] = None, out_dir: Optional[str | Path] = None,
                 layout: Optional[Any] = None) -> List[Path]:
    """Render the blank base plate and one plate per card; returns their paths (blank first)."""
    items = list(cards if cards is not None else SUBTITLE_CARDS_DATA)
    target = Path(out_dir) if out_dir else SUBTITLES_DIR
    style = card_style(layout)
    jobs = [{"composition": COMPOSITION, "props": {**style, "lines": []}, "output": str(target / "blank_card.png")}]
    jobs += [{"composition": COMPOSITION, "props": {**style, "lines": _lines(it)}, "output": str(target / f"card_{i}.png")}
             for i, it in enumerate(items)]
    paths = bridge.stills(jobs)
    print(f"[Subtitles] {len(paths)} plates (incl. blank base) in {target}")
    return paths
