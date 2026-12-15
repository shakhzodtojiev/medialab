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
    words = [Word("Ellik", 0, 0.3), Word("bir", 0.3, 0.5), Word("oltmish", 0.7, 1.1)]
    out = _keep_dashes("Ellik bir — oltmish", words)
    assert [w.text for w in out] == ["Ellik", "bir —", "oltmish"]
