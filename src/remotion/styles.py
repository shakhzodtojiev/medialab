"""Catalogue of every medialab video style, each with a unique name (studio/styles.json).

A style is chosen by its name, `"style": "<name>"` in a video's shots.json, and makes both kinds of video: a long
YouTube video and a Short. `./medialab styles <name>` shows one.
"""

from __future__ import annotations

import difflib
import json
import re
from pathlib import Path
from typing import Dict, List

ROOT = Path(__file__).resolve().parents[2]
CATALOG = ROOT / "studio" / "styles.json"
NAME_RE = re.compile(r"^[a-z]+$")

# the two kinds of video, by their folder in templates/: `format` in shots.json, the Remotion compositions, the size
FORMATS: Dict[str, Dict[str, str]] = {
    "youtube": {"format": "youtube", "video": "DocFilm", "cover": "DocCover", "size": "1920x1080", "what": "long YouTube video"},
    "shorts": {"format": "short", "video": "DocShort", "cover": "DocShortCover", "size": "1080x1920", "what": "Short"},
}


class StyleError(ValueError):
    """Unknown style name or a broken catalogue."""


def load_styles(path: Path = CATALOG) -> List[Dict]:
    """All styles in catalogue order. Raises StyleError when a name is missing, malformed or repeated."""
    styles = json.loads(Path(path).read_text(encoding="utf-8"))["styles"]
    seen = set()
    for st in styles:
        name = st.get("name", "")
        if not NAME_RE.match(name):
            raise StyleError(f"Style name {name!r} must be one lowercase Latin word")
        if name in seen:
            raise StyleError(f"Style name {name!r} is used twice in {path}")
        seen.add(name)
    return styles


def get_style(name: str, path: Path = CATALOG) -> Dict:
    """The style with this unique name."""
    key = (name or "").strip().lower()
    styles = {st["name"]: st for st in load_styles(path)}
    if key in styles:
        return styles[key]
    close = difflib.get_close_matches(key, styles, n=1)
    hint = f" Did you mean '{close[0]}'?" if close else ""
    raise StyleError(f"Unknown style '{name}'.{hint} Styles: {', '.join(styles)}")


def render_commands(st: Dict) -> List[str]:
    """How to make a video in this style (run from the project root)."""
    return [
        *(f"{f['what']}: copy templates/{kind}/{st['name']}/{st['name']}.json to data/jobs/<job>/shots.json" for kind, f in FORMATS.items()),
        "uv run python -m src.films.docfilm check <job>",
        "uv run python -m src.films.docfilm render <job>            # silent draft",
        "uv run python -m src.films.docfilm render <job> --final    # after the voice",
    ]
