"""Every video style has one unique name; the catalogue, the looks in Remotion and the templates agree on it, and every
style exists in both formats."""

import json
import re

import pytest

from src.remotion.styles import CATALOG, FORMATS, ROOT, StyleError, get_style, load_styles, render_commands

NAMES = [s["name"] for s in load_styles()]


def test_names_are_unique_lowercase_words():
    assert len(NAMES) == len(set(NAMES)) == 12
    assert all(re.fullmatch(r"[a-z]+", n) for n in NAMES)


def test_the_catalogue_and_the_looks_in_remotion_are_the_same_styles():
    ts = (ROOT / "studio/src/docfilm/looks.ts").read_text(encoding="utf-8")
    assert NAMES == re.findall(r'"(\w+)"', re.search(r"DOC_STYLES = \[([^\]]+)\]", ts).group(1))


def test_a_style_belongs_to_no_format():
    """Owner, 2026-12-24: the same templates for Shorts and for long YouTube videos."""
    for st in load_styles():
        assert set(st) == {"name", "label", "look", "use", "bestFor"}, st["name"]
        assert st["bestFor"] and not re.search(r"\bfilm|\bShort|YouTube|vertical", json.dumps(st)), st["name"]


def test_both_formats_have_their_compositions():
    root = (ROOT / "studio/src/Root.tsx").read_text(encoding="utf-8")
    assert list(FORMATS) == ["youtube", "shorts"]
    for f in FORMATS.values():
        for comp in (f["video"], f["cover"]):
            assert f'id="{comp}"' in root
    assert (FORMATS["youtube"]["size"], FORMATS["shorts"]["size"]) == ("1920x1080", "1080x1920")


def test_lookup_accepts_case_and_suggests():
    assert get_style(" Neon ")["name"] == "neon"
    with pytest.raises(StyleError, match="Did you mean 'neon'"):
        get_style("nion")


def test_a_repeated_name_is_rejected(tmp_path):
    data = json.loads(CATALOG.read_text(encoding="utf-8"))
    data["styles"].append(dict(data["styles"][1]))
    p = tmp_path / "styles.json"
    p.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(StyleError):
        load_styles(p)


def test_commands_start_from_the_styles_template_in_both_formats():
    text = "\n".join(render_commands(get_style("arena")))
    for f in FORMATS:
        assert f"templates/{f}/arena/arena.json" in text
    assert "src.films.docfilm render <job>" in text and "--final" in text


def test_the_command_shows_a_style(capsys):
    from types import SimpleNamespace

    from src.cli.commands.system import cmd_styles

    cmd_styles(SimpleNamespace(name="dusk"))
    out = capsys.readouterr().out
    assert "templates/youtube/dusk/" in out and "templates/shorts/dusk/" in out
    cmd_styles(SimpleNamespace(name=None))
    out = capsys.readouterr().out
    assert all(n in out for n in NAMES)
