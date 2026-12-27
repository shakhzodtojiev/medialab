"""What a spec may name (scenes, objects, illustrations, icons, maps, music) is read from the Remotion kit itself."""
import json
import re

import pytest

from src.films import kit

DOCS = kit.KIT / "SCENES.md"


def table(text: str, heading: str) -> set[str]:
    """The names in the first column of the tables under a heading of SCENES.md / CATALOG.md."""
    part = text.split(heading, 1)[1].split("\n## ", 1)[0] if heading else text
    return set(re.findall(r"^\| `?(\w+)`? \|", part, re.M)) - {"kind", "art", "icon"}


def test_every_name_has_one_meaning():
    """A scene, an object and an illustration never share a name: `"kind": "bars"` drew the scene while the catalogue
    described another picture (2026-12-24)."""
    names = [kit.scenes(), kit.objects(), kit.arts()]
    assert all(names) and sum(map(len, names)) == len(set().union(*names))


def test_the_docs_list_exactly_what_the_kit_draws():
    scenes = DOCS.read_text(encoding="utf-8")
    assert table(scenes, "## Scenes") == kit.scenes()
    assert table(scenes, "## Illustrations") == kit.arts()
    assert set(re.findall(r"`(\w+)`", scenes.split("## Icons", 1)[1].split("\n## ", 1)[0])) == kit.icons()
    assert table((kit.KIT / "CATALOG.md").read_text(encoding="utf-8"), "") == kit.objects()


def test_a_name_the_kit_does_not_have_is_found_before_rendering():
    good = [{"id": "a", "kind": "open", "p": {"art": "ship"}}, {"id": "f", "kind": "say", "p": {"icon": "moon"}}, {"id": "b", "kind": "map", "p": {"geo": "aral"}},
            {"id": "c", "kind": "icons", "p": {"items": [{"icon": "scan"}]}},  # an object's own icon set, not Lucide's
            {"id": "d", "kind": "picture", "p": {"art": {"kind": "urinaryTract"}}}, {"id": "e", "kind": "recap", "p": {"items": ["x", {"t": "y", "icon": "fish"}]}}]
    assert kit.unknown_names(good) == []
    for shot, name in [({"kind": "opne"}, "opne"), ({"kind": "open", "p": {"art": "shpi"}}, "shpi"), ({"kind": "duel", "p": {"a": {"art": {"kind": "nope"}}}}, "nope"),
                       ({"kind": "recap", "p": {"items": [{"icon": "fsh"}]}}, "fsh"), ({"kind": "map", "p": {"geo": "mars"}}, "mars"), ({"kind": "map", "p": {}}, "geo")]:
        found = kit.unknown_names([{"id": "a", **shot}])
        assert len(found) == 1 and found[0].startswith("a: ") and name in found[0], found
    assert kit.unknown_names([], covers={"cover": {"art": {"kind": "ship"}}, "short x cover": {"art": {"kind": "patient"}}}) == []
    assert "say" in kit.unknown_names([], covers={"cover": {"art": {"kind": "say"}}})[0], "a cover shows an illustration or an object"
    assert kit.unknown_names([], covers={"cover": {"answer": "Haqiqiy operatsiya", "icon": "video"}}) == []
    assert "videos" in kit.unknown_names([], covers={"cover": {"answer": "Haqiqiy operatsiya", "icon": "videos"}})[0], "the picture before the answer"


def test_a_scenes_parameters_are_read_from_the_guide():
    """SCENES.md says what each scene takes; the check reads the same table."""
    p = kit.scene_params()
    assert set(p) == kit.scenes()
    assert p["versus"] == {"a": None, "b": None, "rows": {"label", "a", "b", "win"}, "kicker": None, "at": None}
    assert p["duel"]["a"] == p["duel"]["b"] == {"name", "v", "text", "note", "art", "icon"} and p["duel"]["win"] is None
    assert p["recap"]["items"] == {"t", "icon", "tone"} and p["study"]["facts"] is None
    assert p["map"]["big"] == {"n", "from", "unit", "d", "label", "at"} and p["map"]["tags"] == {"t", "at", "from", "c", "size"}


def test_a_parameter_a_scene_does_not_take_is_found_before_rendering():
    """2026-12-24: `rows[{t}]` instead of `rows[{label}]` stopped a render after the check had said OK."""
    rows = [{"label": "Artrit", "a": "yo‘q", "b": "yo‘q"}]
    good = [{"id": "a", "kind": "versus", "p": {"a": "x", "b": "y", "rows": rows, "at": [0.1]}}, {"id": "b", "kind": "recap", "p": {"items": ["x", {"t": "y"}]}},
            {"id": "c", "kind": "icons", "p": {"whatever": 1}}, {"id": "d", "kind": "open"}]  # an object's parameters are its own
    assert kit.unknown_names(good) == []
    for shot, name in [({"kind": "versus", "p": {"rows": [{"t": "Artrit", "a": "1", "b": "2"}]}}, "rows[0].t"), ({"kind": "big", "p": {"num": 5}}, "num"),
                       ({"kind": "duel", "p": {"b": {"title": "Choy"}}}, "b.title")]:
        found = kit.unknown_names([{"id": "a", **shot}])
        assert len(found) == 1 and found[0].startswith("a: ") and f"`{name}`" in found[0], found


def test_small_type_is_taken_only_by_the_scenes_that_draw_it():
    """2026-12-25: `note` of a `steps` and a `people` scene passed the check and never stood on the screen."""
    code = "\n".join(f.read_text(encoding="utf-8") for f in sorted((kit.KIT / "scenes").glob("*.tsx")))
    draws = {k: re.search(rf"^const {c}: React\.FC<SceneProps> = .*?^\}};$", code, re.M | re.S).group() for k, c in re.findall(r"^  (\w+): \{ C: (\w+)", code, re.M)}
    takes = kit.scene_params()
    assert set(draws) == set(takes)
    for name in ("kicker", "note"):
        assert {k for k in takes if name in takes[k]} == {k for k, body in draws.items() if f"p.{name}" in body}, name


def test_every_style_has_its_track():
    names = [s["name"] for s in json.loads((kit.STUDIO / "styles.json").read_text(encoding="utf-8"))["styles"]]
    assert all(re.fullmatch(r"music/mixkit_\d+\.mp3", kit.style_music(n)) for n in names)
    with pytest.raises(KeyError):
        kit.style_music("nope")


# the two sides of a comparison (duel, score, versus) must stay two colours for everyone, colour-blind viewers too
_LMS = [[0.4122214708, 0.5363325363, 0.0514459929], [0.2119034982, 0.6806995451, 0.1073969566], [0.0883024619, 0.2817188376, 0.6299787005]]
_LAB = [[0.2104542553, 0.7936177850, -0.0040720468], [1.9779984951, -2.4285922050, 0.4505937099], [0.0259040371, 0.4072426305, -0.4329466735]]
_SEEN = {"normal": None,  # Machado et al. 2009, severity 1
         "deutan": [[0.367322, 0.860646, -0.227968], [0.280085, 0.672501, 0.047413], [-0.011820, 0.042940, 0.968881]],
         "protan": [[0.152286, 1.052583, -0.204868], [0.114503, 0.786281, 0.099216], [-0.003882, -0.048116, 1.051998]]}


def _apart(a: str, b: str, eye: str) -> float:
    """OKLab distance x 100 between two hex colours as this eye sees them."""
    import numpy as np

    def lab(h):
        c = np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])
        c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
        if _SEEN[eye]:
            c = np.clip(np.array(_SEEN[eye]) @ c, 0, 1)
        return np.array(_LAB) @ np.cbrt(np.array(_LMS) @ c)

    return float(np.linalg.norm(lab(a) - lab(b)) * 100)


def test_the_two_sides_of_a_comparison_are_told_apart_in_every_style():
    ts = (kit.KIT / "looks.ts").read_text(encoding="utf-8")
    ts = ts.split("const GOLDEN", 1)[1]  # past the shared base card
    pairs = re.findall(r'bg: "[^"]+", ink: "[^"]+", muted: "[^"]+", accent: "(#\w{6})", alt: "(#\w{6})"', ts)
    assert len(pairs) == 24, "a dark and a light card of each style"
    close = [(a, b) for a, b in pairs if _apart(a, b, "normal") < 15 or min(_apart(a, b, e) for e in ("deutan", "protan")) < 8]
    assert not close, close


SANS = {"Inter", "GolosText", "JetBrainsMono", "Onest", "Montserrat", "Oswald", "Exo2", "Nunito"}


def test_no_thin_or_curly_letters_anywhere():
    """Owner, 2026-12-25: no thin, curly typeface in the project (serifs, handwriting); only firm sans faces, 500 and up."""
    seen, thin = set(), []
    for f in sorted(p for p in (kit.STUDIO / "src").rglob("*.ts*")):
        text = f.read_text(encoding="utf-8")
        seen |= set(re.findall(r"@remotion/google-fonts/(\w+)", text))
        thin += [f"{f.name}: {m}" for m in re.findall(r"""(?:fontWeight(?:=\{|: )|\bw=\{|weight: )[1-4]00\b|weights: \[[^\]]*"[1-4]00"[^\]]*\]""", text)]
        thin += [f"{f.name}: {m}" for m in re.findall(r"""(?i)font(?:-?family)?[^\n]{0,40}(?:georgia|times|(?<!sans-)serif|cursive)""", text)]
    assert "GolosText" in seen and not seen - SANS, seen - SANS
    assert not thin, thin
