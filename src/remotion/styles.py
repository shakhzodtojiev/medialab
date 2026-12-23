"""Catalogue of every medialab video style, each with a unique name (studio/styles.json).

A style is chosen by its name: `"style": "<name>"` in a video's spec (shots.json or short.json), the Studio composition
ids (`<name>-reel`, `<name>-film`, `<name>-cover`, `<name>-reelcover`; the DocFilm styles share DocFilm, DocReel,
DocCover, DocReelCover) and `./medialab styles <name>`.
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
FORMATS = ("reel", "film", "cover", "reelcover")


class StyleError(ValueError):
    """Unknown style name or a broken catalogue."""


def load_styles(path: Path = CATALOG) -> List[Dict]:
    """All styles in catalogue order. Raises StyleError when a name is missing, malformed or repeated."""
    styles = json.loads(Path(path).read_text(encoding="utf-8"))["styles"]
    seen: Dict[str, int] = {}
    for st in styles:
        name = st.get("name", "")
        if not NAME_RE.match(name):
            raise StyleError(f"Style name {name!r} must be one lowercase Latin word")
        if name in seen:
            raise StyleError(f"Style name {name!r} is used twice in {path}")
        seen[name] = 1
    return styles


def get_style(name: str, path: Path = CATALOG) -> Dict:
    """The style with this unique name (a pre-2026-12-13 viral id such as `savol` is accepted too)."""
    key = (name or "").strip().lower()
    styles = load_styles(path)
    for st in styles:
        if key in (st["name"], (st.get("legacy_id") or "").lower()):
            return st
    names = [st["name"] for st in styles]
    close = difflib.get_close_matches(key.lower(), names, n=1)
    hint = f" Did you mean '{close[0]}'?" if close else ""
    raise StyleError(f"Unknown style '{name}'.{hint} Styles: {', '.join(names)}")


def render_commands(st: Dict) -> List[str]:
    """How to use one style: the key in the video's spec, then the draft and the 4K final (run from the project root)."""
    if st["system"] == "viral":
        return [f"data/jobs/viral_<name>/short.json: \"style\": \"{st['name']}\"",
                "uv run python -m src.films.viral_voice preview <name> --render",
                "uv run python -m src.films.viral_voice render <name> --final"]
    if st["system"] == "docfilm":
        return [f"data/jobs/<job>/shots.json: \"style\": \"{st['name']}\"",
                "uv run python -m src.films.docfilm render <job>",
                "uv run python -m src.films.docfilm render <job> --final"]
    return [st.get("spec", "")]
