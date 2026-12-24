"""Templates: every style once as a long YouTube video and once as a Short, in two folders that never mix."""
import json
import re

import pytest

from src.films import docfilm as df
from src.films import templates as tp
from src.qa.craft_check import craft_problems
from src.remotion.styles import load_styles

STYLES = [s["name"] for s in load_styles()]
ALL = [(kind, name) for kind in ("youtube", "shorts") for name in STYLES]


def test_only_two_kinds_and_the_same_styles_in_both():
    """Owner, 2026-12-24: only Shorts and long YouTube videos; each kind in its own folder, the same templates in both."""
    assert sorted(p.name for p in tp.TEMPLATES.iterdir() if p.is_dir()) == ["shorts", "youtube"]
    for kind in ("youtube", "shorts"):
        assert sorted(p.name for p in (tp.TEMPLATES / kind).iterdir() if not p.name.startswith(".")) == sorted(STYLES)
        for name in STYLES:
            files = {p.name for p in (tp.TEMPLATES / kind / name).iterdir() if not p.name.startswith(".")}
            assert files <= {f"{name}.json", f"{name}.mp4", f"{name}.jpg"} and f"{name}.json" in files, (kind, name, files)


@pytest.mark.parametrize("kind,name", ALL)
def test_a_template_is_a_complete_example(kind, name, tmp_path, monkeypatch):
    """The spec passes everything a real video must pass, names its sources and says which style and format it is."""
    monkeypatch.setattr(df, "ROOT", tmp_path)
    monkeypatch.setattr(df, "WORK", tmp_path / "work")
    spec = tp.spec(kind, name)
    assert spec["name"] == name and spec["style"] == name
    assert spec["format"] == ("short" if kind == "shorts" else "youtube")
    assert spec["sources"] and all(re.search(r"https?://|PMID \d|doi", s) for s in spec["sources"]), "a source one can open"
    assert spec["cover"] and spec["description"]
    job = tp.job(kind, name)
    assert df.spec_problems(job) == []
    assert craft_problems(job.main.shots, job.main.short, True) == []


@pytest.mark.parametrize("kind,name", ALL)
def test_a_sample_shows_its_styles_own_cut(kind, name):
    """The style's cut plays where the page turns from dark to light (cuts.tsx `isTurn`): a sample turns it once. A
    Short has one chapter, so without the turn seven of the twelve cuts never appeared in it."""
    eras = [s.get("era", "modern") for s in tp.spec(kind, name)["shots"]]
    turns = [i for i in range(1, len(eras)) if (eras[i] == "archive") != (eras[i - 1] == "archive")]
    assert len(turns) == 1 and eras[0] == "archive" and eras[-1] != "archive", eras


def test_every_style_tells_its_own_story():
    titles = {kind: [tp.spec(kind, n)["title"] for n in STYLES] for kind in ("youtube", "shorts")}
    assert len(set(titles["youtube"])) == len(STYLES)
    assert titles["youtube"] == titles["shorts"], "one story per style, told long and short"


def test_the_index_shows_every_style_in_both_formats(tmp_path, monkeypatch):
    for kind, name in ALL:
        d = tmp_path / kind / name
        d.mkdir(parents=True)
        (d / f"{name}.json").write_text(json.dumps(tp.spec(kind, name)), encoding="utf-8")
    monkeypatch.setattr(tp, "TEMPLATES", tmp_path)
    readme = tp.index().read_text(encoding="utf-8")
    for name in STYLES:
        row = next(line for line in readme.splitlines() if line.startswith(f"| **{name}** |"))
        assert f"youtube/{name}/{name}.mp4" in row and f"shorts/{name}/{name}.mp4" in row
        assert tp.spec("shorts", name)["title"] in row


def test_a_sample_is_built_beside_its_spec_and_leaves_nothing_else(tmp_path, monkeypatch):
    monkeypatch.setattr(df, "ROOT", tmp_path)
    monkeypatch.setattr(df, "WORK", tmp_path / "work")
    monkeypatch.setattr(df, "STUDIO", tmp_path / "studio")
    src = tp.spec("shorts", "neon")
    d = tmp_path / "templates" / "shorts" / "neon"
    d.mkdir(parents=True)
    (d / "neon.json").write_text(json.dumps(src), encoding="utf-8")
    monkeypatch.setattr(tp, "TEMPLATES", tmp_path / "templates")

    def render(c, final=False):
        assert not final, "a sample is silent: it can never be delivered as a finished video"
        c.work.mkdir(parents=True)
        out = c.work / "draft_silent.mp4"
        out.write_bytes(b"video")
        return out

    def cover_jpg(c, jpg):
        jpg.write_bytes(b"cover")
        return jpg

    embedded = []
    monkeypatch.setattr(df, "render", render)
    monkeypatch.setattr(df, "cover_jpg", cover_jpg)
    monkeypatch.setattr(tp, "embed", lambda video, jpg: embedded.append((video.name, jpg.name)))
    tp.build("shorts", "neon")
    assert sorted(p.name for p in d.iterdir()) == ["neon.jpg", "neon.json", "neon.mp4"]
    assert (d / "neon.mp4").read_bytes() == b"video" and embedded == [("neon.mp4", "neon.jpg")]
    assert not list((tmp_path / "data" / "jobs").glob("*")) and not list((tmp_path / "work").glob("*"))


def test_one_rejected_sample_does_not_stop_the_others(tmp_path, monkeypatch, capsys):
    """2026-12-24: a flicker in the 10th sample left the other 14 unbuilt, and its render was gone before one could look."""
    built = []

    def build(kind, style):
        if style == "hazard":
            raise SystemExit("[render] QA failed -> draft_silent.REJECTED.mp4")
        built.append((kind, style))

    monkeypatch.setattr(tp, "build", build)
    monkeypatch.setattr(tp, "index", lambda: built.append("index"))
    monkeypatch.setattr("sys.argv", ["templates", "build"])
    with pytest.raises(SystemExit) as stop:
        tp.main()
    assert stop.value.code not in (0, None)
    assert "youtube/hazard" in str(stop.value.code) and "shorts/hazard" in str(stop.value.code)
    assert len(built) == 2 * (len(STYLES) - 1) + 1 and built[-1] == "index"


def test_a_rejected_render_stays_to_be_looked_at(tmp_path, monkeypatch):
    monkeypatch.setattr(df, "ROOT", tmp_path)
    monkeypatch.setattr(df, "WORK", tmp_path / "work")
    monkeypatch.setattr(df, "STUDIO", tmp_path / "studio")
    spec = tp.spec("shorts", "neon")
    d = tmp_path / "templates" / "shorts" / "neon"
    d.mkdir(parents=True)
    (d / "neon.json").write_text(json.dumps(spec), encoding="utf-8")
    monkeypatch.setattr(tp, "TEMPLATES", tmp_path / "templates")

    def render(c, final=False):
        c.work.mkdir(parents=True)
        (c.work / "draft_silent.REJECTED.mp4").write_bytes(b"bad")
        raise SystemExit("[render] QA failed")

    monkeypatch.setattr(df, "render", render)
    monkeypatch.setattr(df, "cover_jpg", lambda c, jpg: jpg.write_bytes(b"cover"))
    with pytest.raises(SystemExit):
        tp.build("shorts", "neon")
    assert (tmp_path / "work" / "template_shorts_neon" / "draft_silent.REJECTED.mp4").exists()
    assert not (d / "neon.mp4").exists() and not (tmp_path / "data" / "jobs" / "template_shorts_neon").exists()
