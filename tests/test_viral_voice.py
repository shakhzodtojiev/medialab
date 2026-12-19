"""Voice-synced captions of the viral Shorts (src/films/viral_voice.py): the silent plan of every spec.

No voice, no model: `preview` times every beat from the syllables and spreads the words over it, the same way
`mix` later places the aligned words of the real takes.
"""
import json
from pathlib import Path

import pytest

from src.films import viral_voice as vv
from src.voice.forced_align import Word, _keep_dashes

SPECS = sorted(p.stem for p in (Path(__file__).resolve().parents[1] / "studio" / "public" / "viral").glob("*.json"))


def _plan(name: str, tmp_path: Path) -> tuple[vv.Short, dict]:
    sh = vv.Short(name)
    sh.public, sh.out_spec = tmp_path, tmp_path / "spec.json"
    return sh, vv.build(sh, silent=True)


@pytest.mark.parametrize("name", SPECS)
def test_captions_follow_every_spoken_word(name, tmp_path):
    sh, spec = _plan(name, tmp_path)
    caps = spec["captions"]
    words = [w for c in caps for w in c["words"]]
    said = [w for b in sh.spec["beats"] if b.get("say") for w in b["say"].split() if any(ch.isalnum() for ch in w)]
    assert len(words) == len(said), "every spoken word gets exactly one caption word"
    assert all(a["s"] <= b["s"] for a, b in zip(words, words[1:])), "words in spoken order"
    assert all(a["start"] <= b["start"] for a, b in zip(caps, caps[1:]))
    total = sum(b["dur"] for b in spec["beats"])
    assert caps[-1]["end"] <= total
    for c in caps:
        assert 1 <= len(c["words"]) <= vv.MAX_WORDS
        text = " ".join(w["w"] for w in c["words"])
        assert len(c["words"]) == 1 or len(text) <= vv.MAX_CHARS, text
        assert not any(ch.isascii() and ch.isalpha() for ch in text), f"captions are Cyrillic: {text}"


@pytest.mark.parametrize("name", SPECS)
def test_beats_fit_voice_and_picture(name, tmp_path):
    sh, spec = _plan(name, tmp_path)
    for b in spec["beats"]:
        assert b["dur"] >= vv._visual_min(b) - 1e-6
        assert abs(b["dur"] * sh.fps - round(b["dur"] * sh.fps)) < 0.01, "whole frames: Python and Remotion agree"
    # the original spec is untouched: the voiced one is written beside it
    assert all("dur" not in b for b in json.loads(sh.src.read_text())["beats"])


def test_pages_never_split_the_clinic_name_or_leave_a_word_alone():
    ws = [{"w": w, "s": i * 0.4, "e": i * 0.4 + 0.3} for i, w in enumerate("Навоийдаги Янги Замон урология марказига қўнғироқ қилинг.".split())]
    pages = [" ".join(w["w"] for w in p["words"]) for p in vv._pages(ws)]
    assert not any(p.endswith("Янги") for p in pages)
    assert all(len(p.split()) > 1 for p in pages[1:]), pages


def test_dash_stays_with_the_word_before_it():
    words = [Word("Ellik", 0, 0.3), Word("bir", 0.3, 0.5), Word("—", 0.5, 0.6), Word("oltmish", 0.7, 1.1)]
    out = _keep_dashes(words)
    assert [w.text for w in out] == ["Ellik", "bir —", "oltmish"]


def test_deliver_puts_one_description_beside_the_short(tmp_path, monkeypatch):
    """A Short of a series: <series>/<title>/<title>.mp4 + <title>.txt from the registry, nothing else."""
    out, root = tmp_path / "out", tmp_path / "repo"
    monkeypatch.setattr(vv, "OUTPUT", out)
    monkeypatch.setattr(vv, "ROOT", root)
    title = "Буйрак тоши ҳақида 4 савол"
    (out / "shorts" / title).mkdir(parents=True)
    (out / "shorts" / title / f"{title}.mp4").write_bytes(b"mp4")
    (root / "projects" / "shorts").mkdir(parents=True)
    (root / "projects" / "shorts" / f"{title}.txt").write_text("САРЛАВҲА:\nx\n", encoding="utf-8")
    folder = vv.deliver(title, "shorts")
    assert folder == out / "shorts" / title
    assert sorted(p.name for p in folder.iterdir()) == [f"{title}.mp4", f"{title}.txt"]
    assert (folder / f"{title}.txt").read_text(encoding="utf-8") == "САРЛАВҲА:\nx\n"


@pytest.mark.parametrize("name", SPECS)
def test_every_short_has_a_description_without_hashtags(name):
    title = json.loads(vv.Short(name).src.read_text(encoding="utf-8"))["title"]
    txt = Path(__file__).resolve().parents[1] / "projects" / "shorts" / f"{title}.txt"
    text = txt.read_text(encoding="utf-8")
    assert text.startswith("САРЛАВҲА:\n") and "\nТАВСИФ:\n" in text and "\nТЕГЛАР:\n" in text
    assert len(text.split("\n")[1]) <= 100, "YouTube titles stop at 100 characters"
    assert "#" not in text, "no hashtags (owner, 2026-12-18)"


def test_clean_keeps_the_takes(tmp_path, monkeypatch):
    """Short done: the master and render leftovers go, the voice takes and takes.json stay."""
    monkeypatch.setattr(vv, "ROOT", tmp_path)

    class Sh:
        dir = tmp_path / "data" / "jobs" / "viral_x"

    take = Sh.dir / "audio" / "elevenlabs_farruh" / "01.wav"
    take.parent.mkdir(parents=True)
    for p in [take, Sh.dir / "takes.json", Sh.dir / "final.mp4", Sh.dir / "draft.raw.mp4", Sh.dir / "render_audio.wav"]:
        p.write_bytes(b"xy")
    assert vv.clean(Sh) == 6
    assert sorted(p.name for p in Sh.dir.rglob("*") if p.is_file()) == ["01.wav", "takes.json"]
