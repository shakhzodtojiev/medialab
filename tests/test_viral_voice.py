"""Viral Shorts (src/films/viral_voice.py): one short.json drives a Short, the project decides its script, clinic
branding and folder. No voice, no model, no render: `preview` times every beat from the syllables and spreads the words
over it, the same way `mix` later places the aligned words of the real takes."""
import copy
import json
from pathlib import Path

import pytest

from src.core.projects import get_project
from src.films import docfilm as df, viral_voice as vv
from src.films.docfilm import latin_screen
from src.voice.forced_align import Word, _keep_dashes
from src.voice.uzbek_normalizer import cyrillic_to_latin

SHORT = {
    "project": "prostataadenomasi", "style": "confetti", "title": "Кунига қанча сув керак?", "brand": "БУЙРАК ТОШИ", "fps": 30, "fx": False,
    "beats": [
        {"type": "hook", "say": "Kuniga qancha suv ichasiz?", "text": "ҚАНЧА *СУВ* ИЧАСИЗ?", "art": {"kind": "waterDay"}},
        {"type": "quiz", "n": 1, "of": 1, "say": "Suv kam ichilsa, siydik quyuqlashadi — tosh shundan boshlanadi.", "text": "Сувни кам ичасизми?"},
        {"type": "chat", "say": "Shakarsiz choy ham hisobga kiradi.", "messages": [{"who": "q", "text": "Чой ҳам ҳисобми?"}, {"who": "a", "text": "Ҳа, шакарсиз бўлса."}]},
        {"type": "versus", "say": "Ikki litr suv toshning oldini oladi.", "left": {"label": "КАМ СУВ"}, "right": {"label": "2 ЛИТР"},
         "rows": [{"label": "Сийдик", "l": "тўқ", "r": "оч", "win": "r"}, {"label": "Тош", "l": "кўп", "r": "кам", "win": "r"}]},
        {"type": "stat", "text": "ҲАР КУНИ", "value": 2, "suffix": " ЛИТР"},
        {"type": "cta", "say": "Navoiydagi Yangi Zamon urologiya markaziga qo'ng'iroq qiling.", "text": "МАСЛАҲАТ ОЛИНГ", "share": "Яқинингизга юборинг"},
    ],
    "cover": {"lines": ["ҚАНЧА СУВ", "КЕРАК?"], "badge": "ҲАР КУНИ", "art": {"kind": "waterDay"}, "mark": "VS"},
}
CLINIC, LATIN_CLINIC, OTHER = "prostataadenomasi", "yangizamonurologiya", "tizimmuhandisi"


def spec_for(project: str) -> dict:
    """The sample Short as `project` publishes it: its script, and outside the clinic no clinic card and no urologist."""
    def latin(v, key=""):
        if isinstance(v, str):
            return v if key == "say" else latin_screen(cyrillic_to_latin(v))
        if isinstance(v, dict):
            return {k: latin(x, k) for k, x in v.items()}
        return [latin(x) for x in v] if isinstance(v, list) else v

    spec, p = copy.deepcopy(SHORT), get_project(project)
    if p.latin:
        spec = latin(spec)
    if not p.clinic:
        spec["beats"].pop()
        spec["beats"][2].update(name="Muhandis", icon="gear")
    return {**spec, "project": project}


@pytest.fixture
def short(tmp_path, monkeypatch):
    """short(project, **changes) writes data/jobs/viral_x/short.json in a scratch repo and returns its Short."""
    monkeypatch.setattr(vv, "ROOT", tmp_path)
    monkeypatch.setattr(vv, "STUDIO", tmp_path / "studio")
    monkeypatch.setattr(vv, "OUTPUT", tmp_path / "out")

    def make(project: str = CLINIC, name: str = "x", **changes) -> vv.Short:
        d = tmp_path / "data" / "jobs" / f"viral_{name}"
        d.mkdir(parents=True, exist_ok=True)
        (d / "short.json").write_text(json.dumps({**spec_for(project), **changes}, ensure_ascii=False), encoding="utf-8")
        return vv.Short(name)

    return make


def text_for(sh: vv.Short) -> str:
    h = ("SARLAVHA", "TAVSIF", "TEGLAR") if sh.project.latin else ("САРЛАВҲА", "ТАВСИФ", "ТЕГЛАР")
    return f"{h[0]}:\n{sh.title}\n\n{h[1]}:\n…\n\n{h[2]}:\n…\n"


# ---------------------------------------------------------------- timing and captions

@pytest.mark.parametrize("project", [CLINIC, LATIN_CLINIC])
def test_captions_follow_every_spoken_word_in_the_projects_script(short, project):
    sh = short(project)
    spec = vv.build(sh, silent=True)
    caps = spec["captions"]
    words = [w for c in caps for w in c["words"]]
    said = [w for b in sh.spec["beats"] if b.get("say") for w in b["say"].split() if any(ch.isalnum() for ch in w)]
    assert len(words) == len(said), "every spoken word gets exactly one caption word"
    assert all(a["s"] <= b["s"] for a, b in zip(words, words[1:])), "words in spoken order"
    assert all(a["start"] <= b["start"] for a, b in zip(caps, caps[1:]))
    assert caps[-1]["end"] <= sum(b["dur"] for b in spec["beats"])
    for c in caps:
        assert 1 <= len(c["words"]) <= vv.MAX_WORDS
        text = " ".join(w["w"] for w in c["words"])
        assert len(c["words"]) == 1 or len(text) <= vv.MAX_CHARS, text
        assert not any(ch.isalpha() and ch.isascii() != sh.project.latin for ch in text if ch not in "‘’"), text
    assert ("qo‘ng‘iroq" if sh.project.latin else "қўнғироқ") in [w["w"] for w in words]


def test_beats_fit_voice_and_picture(short):
    sh = short()
    for b in vv.build(sh, silent=True)["beats"]:
        assert b["dur"] >= vv._visual_min(b) - 1e-6
        assert abs(b["dur"] * sh.fps - round(b["dur"] * sh.fps)) < 0.01, "whole frames: Python and Remotion agree"
    # the original spec is untouched: the voiced one is written beside it
    assert all("dur" not in b for b in json.loads(sh.src.read_text())["beats"])


@pytest.mark.parametrize("line,first", [("Навоийдаги Янги Замон урология марказига қўнғироқ қилинг.", "Янги"),
                                        ("Navoiydagi Yangi Zamon urologiya markaziga qo‘ng‘iroq qiling.", "Yangi")])
def test_pages_never_split_the_clinic_name_or_leave_a_word_alone(line, first):
    ws = [{"w": w, "s": i * 0.4, "e": i * 0.4 + 0.3} for i, w in enumerate(line.split())]
    pages = [" ".join(w["w"] for w in p["words"]) for p in vv._pages(ws)]
    assert not any(p.endswith(first) for p in pages)
    assert all(len(p.split()) > 1 for p in pages[1:]), pages


def test_dash_stays_with_the_word_before_it():
    words = [Word("Ellik", 0, 0.3), Word("bir", 0.3, 0.5), Word("—", 0.5, 0.6), Word("oltmish", 0.7, 1.1)]
    out = _keep_dashes(words)
    assert [w.text for w in out] == ["Ellik", "bir —", "oltmish"]


# ---------------------------------------------------------------- the project decides

def drawn(sh, monkeypatch) -> list[dict]:
    """What Remotion gets: the built spec of the video and the thumbnail's props."""
    cmds = []
    vv.build(sh, silent=True)
    monkeypatch.setattr(vv.subprocess, "run", lambda cmd, **kw: cmds.append(cmd))
    vv.cover(sh)
    props = next(a.removeprefix("--props=") for a in cmds[0] if a.startswith("--props="))
    return [json.loads(Path(f).read_text(encoding="utf-8")) for f in (sh.out_spec, props)]


@pytest.mark.parametrize("project,script,clinic", [(CLINIC, "cyrillic", True), (LATIN_CLINIC, "latin", True), (OTHER, "latin", False)])
def test_video_and_cover_are_drawn_for_their_project(short, monkeypatch, project, script, clinic):
    """The kit's own labels (Савол 1/3, ҲА, ЙЎҚ) follow `script`; the call card falls back to the clinic's contact
    in the clinic's projects only."""
    for props in drawn(short(project), monkeypatch):
        assert (props["script"], props["clinic"]) == (script, clinic)


def test_a_short_without_a_pill_does_not_get_the_samples(short, monkeypatch):
    """Remotion fills a missing `brand` from the template's sample, and that one names the clinic."""
    for brand, shown in [({}, None), ({"brand": "SUV"}, "SUV")]:
        sh = short(OTHER)
        sh.src.write_text(json.dumps({**{k: v for k, v in sh.spec.items() if k != "brand"}, **brand}), encoding="utf-8")
        for props in drawn(vv.Short(sh.name), monkeypatch):
            assert "brand" in props and props["brand"] == shown


@pytest.mark.parametrize("project", [CLINIC, LATIN_CLINIC, OTHER])
def test_a_short_lands_in_the_shorts_folder_of_its_project(short, tmp_path, project):
    sh = short(project)
    assert sh.folder == tmp_path / "out" / project / "shorts" / sh.title
    publish = lambda: vv.deliver_text(sh.text, sh.folder, sh.project)  # noqa: E731
    assert not publish(), "no text written yet: said, not invented"
    sh.text.write_text(text_for(sh) + "#tosh\n", encoding="utf-8")
    assert not publish() and not sh.folder.exists(), "a text with hashtags is not published"
    sh.text.write_text(text_for(sh), encoding="utf-8")
    assert publish()
    assert [(p.name, p.read_text(encoding="utf-8")) for p in sh.folder.iterdir()] == [(f"{sh.title}.txt", text_for(sh))]


def test_a_short_needs_its_project(short):
    sh = short()
    sh.src.write_text(json.dumps({k: v for k, v in sh.spec.items() if k != "project"}), encoding="utf-8")
    with pytest.raises(SystemExit, match="short.json.*yangizamonurologiya"):
        vv.Short(sh.name)


def test_outside_the_clinic_projects_a_voice_must_be_chosen(short):
    assert short().voice_id == vv.FARRUH
    with pytest.raises(SystemExit, match="voice"):
        vv.voice(short(OTHER), set())


def test_a_sentence_already_voiced_for_another_video_costs_nothing(short, tmp_path, monkeypatch):
    """The clinic's call line is the same in many Shorts: its take is copied, not voiced again."""
    monkeypatch.setattr(df, "ROOT", tmp_path)
    sh = short()
    beat, line, out = sh.lines[-1]
    take = tmp_path / "data" / "jobs" / "film" / "audio" / "elevenlabs_farruh" / "call.wav"
    take.parent.mkdir(parents=True)
    take.write_bytes(b"take")
    take.with_suffix(".qc.json").write_text(json.dumps({"text": line, "engine": "elevenlabs", "voice_id": sh.voice_id}), encoding="utf-8")
    assert vv._reuse_takes(sh, [(beat, line, out)]) == [beat] and out.read_bytes() == b"take"


# ---------------------------------------------------------------- check

@pytest.mark.parametrize("project", [CLINIC, LATIN_CLINIC, OTHER])
def test_check_accepts_a_good_short(short, project):
    sh = short(project)
    sh.text.write_text(text_for(sh), encoding="utf-8")
    assert vv.check(sh)


def beats(*, first=None, last=None, second=None) -> dict:
    """The sample's beats with some keys of one beat changed (None = key removed)."""
    out = copy.deepcopy(SHORT["beats"])
    for i, change in ((0, first), (1, second), (-1, last)):
        out[i] = {k: v for k, v in {**out[i], **(change or {})}.items() if v is not None}
    return {"beats": out}


@pytest.mark.parametrize("why,changes", [
    ("a striking first frame has an object, not text alone", beats(first={"art": None})),
    ("opens with a hook", beats(first={"type": "point"})),
    ("ends on the clinic card", {"beats": SHORT["beats"][:-1]}),
    ("the clinic card asks to pass the video on", beats(last={"share": None})),
    ("no emoji stickers", beats(second={"sticker": "🔥"})),
    ("no open-surgery comparison", beats(second={"text": "Очиқ операция керакми?"})),
    ("calm effects only", {"fx": True}),
    ("never published with the test overlay on", {"safeZones": True}),
    ("Cyrillic project, Latin text", beats(second={"text": "Suv ichasizmi?"})),
    ("Cyrillic project, Latin cover", {"cover": {"lines": ["SUV"]}}),
    ("numbers are written as words for the voice", beats(second={"say": "Kuniga 2 litr suv iching."})),
    ("an object that is not in the catalogue", beats(first={"art": {"kind": "nope"}})),
    ("a style that does not exist", {"style": "nope"}),
    ("a short exact title", {"title": "Сув — қанча ичиш керак"}),
])
def test_check_stops(short, why, changes):
    assert not vv.check(short(**changes)), why


def test_check_stops_a_wrong_text_before_the_final(short):
    sh = short()
    sh.text.write_text(text_for(sh).replace(sh.title, "Сув"), encoding="utf-8")
    assert not vv.check(sh)


def test_check_keeps_the_clinic_out_of_the_other_projects(short):
    """The call card shows only what the Short gives; the chat header falls back to a urologist, so it needs its own."""
    good = spec_for(OTHER)["beats"]
    assert vv.check(short(OTHER, beats=good + [{"type": "cta", "text": "OBUNA BO‘LING"}]))
    chat = {k: v for k, v in good[2].items() if k != "name"}
    assert not vv.check(short(OTHER, beats=[*good[:2], chat, *good[3:]]))


# ---------------------------------------------------------------- cleaning up

def job_files(sh) -> tuple[list, list]:
    keep = [sh.src, sh.text, sh.takes, sh.audio / "01.wav", sh.out_spec]
    gone = [sh.dir / "final.mp4", sh.dir / "draft.raw.mp4", sh.dir / "render_audio.wav"]
    for p in keep + gone:
        p.parent.mkdir(parents=True, exist_ok=True)
        p.exists() or p.write_bytes(b"xy")
    return keep, gone


def test_clean_keeps_the_takes(short):
    """The master and render leftovers go, the spec, the text, the voice takes and takes.json stay."""
    sh = short()
    keep, gone = job_files(sh)
    assert vv.clean(sh) == 2 * len(gone)
    assert all(p.exists() for p in keep) and not any(p.exists() for p in gone)


def test_clean_finished_leaves_nothing_of_the_short_in_the_repo(short):
    sh, other = short(), short(name="y")
    job_files(sh), job_files(other)
    final = sh.folder / f"{sh.title}.mp4"
    final.parent.mkdir(parents=True)
    final.write_bytes(b"mp4")
    vv.clean(sh, finished=True)
    assert not sh.dir.exists() and not sh.public.exists()
    assert other.src.exists() and final.exists(), "other Shorts and Downloads are never touched"
