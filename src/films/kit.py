"""What a video's spec may name, read from the Remotion kit itself (studio/src/docfilm): full-frame scenes and
illustrations (SCENES.md), catalogue objects (CATALOG.md), icons, maps and each style's music track."""
from __future__ import annotations

import re
from pathlib import Path
from typing import Iterator

STUDIO = Path(__file__).resolve().parents[2] / "studio"
KIT = STUDIO / "src" / "docfilm"


def _maps(files: list[Path], name: str) -> Iterator[str]:
    """The bodies of `const <name>… = { … };` in these files."""
    for f in files:
        yield from re.findall(rf"const {name}[^=\n]*=\s*\{{\n(.*?)\n\}};", f.read_text(encoding="utf-8"), re.S)


def scenes() -> set[str]:
    """Scenes that fill the frame, title included, in every style and both formats."""
    return {n for body in _maps(sorted((KIT / "scenes").glob("*.tsx")), r"[A-Z]+_OBJECTS") for n in re.findall(r"^  (\w+): \{ C:", body, re.M)}


def objects() -> set[str]:
    """Catalogue objects: 1600 x 700 drawings that stand under the shot's title."""
    return {n for body in _maps(sorted(KIT.glob("*.tsx")), r"[A-Z_]*OBJECTS") for n in re.findall(r"^\s*(\w+)\s*[:,]", body, re.M)}


def kinds() -> set[str]:
    """Everything a shot's `kind` may be."""
    return scenes() | objects()


def arts() -> set[str]:
    """Illustrations a scene or a cover shows as its `art` (a catalogue object works there too)."""
    return {n for body in _maps(sorted((KIT / "scenes").glob("art*.tsx")), r"ARTS\w*") for n in re.findall(r"(\w+): \w+", body)}


def icons() -> set[str]:
    return {n for body in _maps([KIT / "scenes" / "icons.tsx"], "ICONS") for n in re.findall(r"(\w+): \w+", body)}


def geos() -> set[str]:
    """Map shapes: studio/public/geo/<name>.json"""
    return {f.stem for f in (STUDIO / "public" / "geo").glob("*.json")}


def style_music(style: str) -> str:
    """The style's own track, a file in studio/public (sound.tsx STYLE_MUSIC); KeyError for an unknown style."""
    return dict(re.findall(r'(\w+): "(music/[^"]+)"', next(_maps([KIT / "sound.tsx"], "STYLE_MUSIC"))))[style]


def _fields(text: str) -> set[str]:
    """The names inside `{label, v or text, win: a / b, at: [lon, lat]}`"""
    inner = re.sub(r"\[[^\]]*\]", "", text[text.index("{") + 1:text.rindex("}")])
    return {re.split(r"[:\s]", f.strip())[0] for part in inner.split(",") for f in part.split(" or ")}


def scene_params() -> dict[str, dict[str, set[str] | None]]:
    """What each scene takes, from the table and the map notes of SCENES.md: parameter -> the fields of its items, or
    None where a plain value or a free list goes."""
    guide = (KIT / "SCENES.md").read_text(encoding="utf-8")
    table = guide.split("## Scenes", 1)[1].split("\n## ", 1)[0]
    params: dict[str, dict[str, set[str] | None]] = {}
    for kind, cell in re.findall(r"^\| (\w+) \| .*? \| (.*) \|$", table, re.M):
        if kind == "kind":
            continue
        own: dict[str, set[str] | None] = {}
        for span in re.findall(r"`([^`]+)`", cell):
            name = re.match(r"\w*", span).group()
            fields = _fields(span) if "{" in span else None
            if name:
                own[name] = fields
            else:  # `a`, `b` `{name, art}`: the fields of the names before it
                own = {k: v or fields for k, v in own.items()}
        params[kind] = own | {"at": None}  # every list may have it
    for span in re.findall(r"`(\w+\[\{[^`]+\}\])`", guide.split("## Maps", 1)[1].split("\n## ", 1)[0]):
        params["map"][span.split("[", 1)[0]] = _fields(span)
    return params


def _unknown_params(p: dict, known: dict[str, set[str] | None]) -> Iterator[str]:
    """`num`, `rows[0].t`: what a scene is given but does not take."""
    for k, v in p.items():
        fields = known.get(k)
        if k not in known:
            yield k
        elif fields:
            for place, item in ([(f"{k}[{i}]", x) for i, x in enumerate(v)] if isinstance(v, list) else [(k, v)]):
                if isinstance(item, dict):
                    yield from (f"{place}.{f}" for f in item if f not in fields)


def _named(value: object, key: str = "") -> Iterator[tuple[str, str]]:
    """("art" | "icon", name) everywhere inside a scene's params."""
    if key == "art" and value:
        yield "art", value if isinstance(value, str) else value.get("kind", "")
    elif key == "icon" and isinstance(value, str):
        yield "icon", value
    if isinstance(value, dict):
        for k, v in value.items():
            if key != "art":  # an illustration's own params are its own
                yield from _named(v, k)
    elif isinstance(value, list):
        for v in value:
            yield from _named(v)


def unknown_names(shots: list[dict], covers: dict[str, dict] | None = None) -> list[str]:
    """Names in a spec that the kit does not have, a scene's parameters included: they would stop the render minutes
    later, or the picture would come without them."""
    known = {"art": arts() | objects(), "icon": icons()}
    full, every, params, bad = scenes(), kinds(), scene_params(), []
    for s in shots:
        if s["kind"] not in every:
            bad.append(f"{s['id']}: unknown kind '{s['kind']}' (studio/src/docfilm/SCENES.md, CATALOG.md)")
            continue
        if s["kind"] not in full:
            continue  # a catalogue object has its own parameters
        p = s.get("p") or {}
        bad += [f"{s['id']}: unknown {what} '{n}' (studio/src/docfilm/SCENES.md)" for what, n in _named(p) if n not in known[what]]
        bad += [f"{s['id']}: '{s['kind']}' has no parameter `{n}` (studio/src/docfilm/SCENES.md)" for n in _unknown_params(p, params[s["kind"]])]
        if s["kind"] == "map" and p.get("geo") not in geos():
            bad.append(f"{s['id']}: `geo` {p.get('geo')!r}: no such map in studio/public/geo ({', '.join(sorted(geos()))})")
    for place, c in (covers or {}).items():
        c = c or {}
        kind, icon = (c.get("art") or {}).get("kind"), c.get("icon")
        if kind and kind not in known["art"]:
            bad.append(f"{place}: unknown art '{kind}' (an illustration of SCENES.md or an object of CATALOG.md)")
        if icon and icon not in known["icon"]:
            bad.append(f"{place}: unknown icon '{icon}' (SCENES.md, Icons)")
    return bad
