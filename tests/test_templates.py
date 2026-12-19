"""Style templates: every style of studio/styles.json gets a folder, metadata and a README row."""
import json

from src.films import templates as tp
from src.remotion.styles import load_styles


def test_index_lists_every_style_by_kind(tmp_path, monkeypatch):
    monkeypatch.setattr(tp, "TEMPLATES", tmp_path)
    readme = tp.index().read_text(encoding="utf-8")
    styles = load_styles()
    for st in styles:
        kind = "youtube" if st["system"] == "docfilm" else "shorts"
        meta = json.loads((tmp_path / kind / st["name"] / f"{st['name']}.json").read_text(encoding="utf-8"))
        assert meta["name"] == st["name"] and meta["bestFor"] == st["bestFor"]
        assert f'"style": "{st["name"]}"' in meta["spec"]
        assert f"| **{st['name']}** |" in readme
    golden = json.loads((tmp_path / "youtube" / "golden" / "golden.json").read_text(encoding="utf-8"))
    assert golden["realVideos"], "the finished golden films are listed as real examples"
    yt, sh = readme.split("## Shorts")
    assert "**lumen**" in yt and "**neon**" in sh and "**neon**" not in yt


def test_sampler_is_a_valid_docfilm_job():
    data = json.loads(tp.SAMPLER.read_text(encoding="utf-8"))
    ids = {s["id"] for s in data["shots"]}
    assert set(map(str, data["reel"]["shots"])) <= ids
    assert {s["chapter"] for s in data["shots"]} <= {c["id"] for c in data["chapters"]}
    assert "style" not in data, "the style is set per template by `build`"
