"""One pipeline makes both kinds of video, a long YouTube video and a Short, from one shots.json: the project decides
script, clinic branding and folders, a film may bring its own Shorts, and nothing is voiced or published unchecked."""
import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

import src.films.docfilm as df

ROOT = Path(__file__).resolve().parents[1]
SPECS = sorted((ROOT / "templates").glob("*/*/*.json"))
ASK = {"id": "a", "kind": "consult", "narration": "Tosh o'zi tushadimi?", "title": "Tosh", "p": {"q": "Tushadimi?", "a": "Ha"}}
CALL = {"id": "call", "kind": "clinicCall", "narration": "Qo'ng'iroq qiling."}
CLINIC, CYRILLIC, OTHER = "yangizamonurologiya", "prostataadenomasi", "tizimmuhandisi"


@pytest.fixture
def make(tmp_path, monkeypatch):
    """make(name, shots, **keys) writes data/jobs/<name>/shots.json in a scratch repo and returns its Job."""
    monkeypatch.setattr(df, "ROOT", tmp_path)
    monkeypatch.setattr(df, "STUDIO", tmp_path / "studio")
    monkeypatch.setattr(df, "WORK", tmp_path / "work")
    monkeypatch.setattr(df, "OUTPUT", tmp_path / "out")

    def job(name: str, shots: list, **keys) -> df.Job:
        spec = {"name": name, "title": "Tosh", "project": CLINIC, "shots": shots, **keys}
        d = tmp_path / "data" / "jobs" / name
        d.mkdir(parents=True, exist_ok=True)
        (d / "shots.json").write_text(json.dumps({k: v for k, v in spec.items() if v is not None}, ensure_ascii=False), encoding="utf-8")
        return df.Job(name)

    return job


def own_short(make, project=CLINIC, **keys) -> df.Job:
    """A Short made by itself: the clinic's ends on its card."""
    clinic = project in (CLINIC, CYRILLIC)
    return make("s", [ASK, CALL] if clinic else [ASK], project=project, format="short", **({"endPill": "Maslahat"} if clinic else {}), **keys)


def takes(job, sec=1.0) -> None:
    import numpy as np
    import soundfile as sf

    job.audio.mkdir(parents=True, exist_ok=True)
    for s in job.lines:
        sf.write(str(job.audio / f"{s['id']}.wav"), 0.2 * np.sin(np.arange(int(48000 * sec)) * 0.05), 48000)
    job.takes.write_text(json.dumps({str(s["id"]): sec for s in job.lines}), encoding="utf-8")


def seconds(path: Path) -> float:
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                                capture_output=True, text=True, check=True).stdout)


# ---------------------------------------------------------------- one spec, two formats

@pytest.mark.parametrize("path", SPECS, ids=lambda p: f"{p.parent.parent.name}/{p.stem}")
def test_every_worked_example_passes_every_check(make, path):
    """templates/<youtube|shorts>/<style>/<style>.json is what a new video is copied from."""
    spec = json.loads(path.read_text(encoding="utf-8"))
    assert df.check(make(**spec))


def test_a_film_and_a_short_are_drawn_in_their_own_size(make):
    film, short = make("f", [ASK]).main, own_short(make).main
    assert (film.short, film.comp, film.cover_comp) == (False, "DocFilm", "DocCover")
    assert (short.short, short.comp, short.cover_comp) == (True, "DocShort", "DocShortCover")
    root = (ROOT / "studio/src/Root.tsx").read_text(encoding="utf-8")
    assert all(f'id="{c}"' in root for c in ("DocFilm", "DocCover", "DocShort", "DocShortCover"))
    with pytest.raises(SystemExit, match="format"):
        make("f", [ASK], format="vertical")


def test_a_short_speaks_at_once_and_carries_captions(make):
    film, short = df.timing(make("f", [ASK, CALL]).main), df.timing(own_short(make).main)
    lead = lambda s: s["speech"][0] * (s["end"] - s["start"])  # noqa: E731
    assert lead(short["shots"][0]) == pytest.approx(0.1, abs=0.01) and lead(film["shots"][0]) == pytest.approx(0.35, abs=0.01)
    assert [w["w"] for p in short["shots"][0]["captions"] for w in p["words"]] == ["Tosh", "o‘zi", "tushadimi?"]
    assert short["shots"][1]["captions"] == [], "the clinic card is its own text"
    assert "captions" not in film["shots"][0], "a long video has no subtitles"
    for props in (film, short):
        assert props["shots"][1]["start"] == props["shots"][0]["end"] and props["durationSec"] == props["shots"][1]["end"]
        assert props["estimated"] and props["audio"] is None and "narration" not in props["shots"][0]


def test_the_picture_holds_a_moment_after_the_last_word(make):
    line = {**ASK, "narration": "Tosh kichkina bo'lsa, u ko'pincha o'zi tushib ketadi."}
    plain = df.timing(make("f", [line, {**line, "id": "b"}], project=OTHER).main)["shots"]
    assert (plain[1]["end"] - plain[1]["start"]) - (plain[0]["end"] - plain[0]["start"]) == pytest.approx(1.2, abs=0.01)
    card = df.timing(own_short(make).main)["shots"][-1]
    assert (card["end"] - card["start"]) * (1 - card["speech"][1]) == pytest.approx(2.6, abs=0.01), "time to read the phone number"


def test_style_goes_into_the_props_and_unknown_styles_stop(make):
    assert make("s", [ASK]).main.style == "golden"
    for style in ("atlas", "neon"):  # every style in both formats
        assert df.timing(make("s", [ASK], style=style).main)["style"] == style
        assert df.timing(own_short(make, style=style).main)["style"] == style
    with pytest.raises(SystemExit, match="unknown style"):
        make("s", [ASK], style="nope")


def test_music_and_sounds(make, tmp_path):
    """A film has the channel's own score, a Short its style's track; both can choose, and sounds can be turned off."""
    from src.films.kit import style_music

    track = tmp_path / "studio" / "public" / style_music("dusk")
    track.parent.mkdir(parents=True)
    track.write_bytes(b"mp3")
    props = lambda job: df.timing(job.main)  # noqa: E731
    assert props(make("f", [ASK], style="dusk"))["music"] is None, "mixed under the voice by `mix`"
    assert props(make("f", [ASK], style="dusk", music="style"))["music"] == style_music("dusk")
    assert props(own_short(make, style="dusk"))["music"] == style_music("dusk")
    assert props(own_short(make, style="dusk", music=False))["music"] is None
    assert props(own_short(make, style="arena"))["music"] is None, "not downloaded here: said, and rendered without"
    assert props(own_short(make))["sfx"] is False, "the sound pack is not on this computer: said, and rendered without"
    pack = tmp_path / "studio" / "public" / "sfx" / "keynote" / "tap.wav"
    pack.parent.mkdir(parents=True)
    pack.write_bytes(b"wav")
    assert props(own_short(make))["sfx"] is True and props(own_short(make, sfx=False))["sfx"] is False


def test_a_draft_sounds_as_loud_as_the_finished_video(make, monkeypatch, tmp_path):
    """Whatever plays, voice or only the style's music, leaves at -14 LUFS; a video with neither is left alone."""
    levelled = []
    monkeypatch.setattr(df.subprocess, "run", lambda cmd, **kw: Path(cmd[5]).write_bytes(b"video"))
    monkeypatch.setattr(df, "qa", lambda path: True)
    monkeypatch.setattr(df, "level", lambda path: levelled.append(path.name))
    job = own_short(make, music=False)
    assert df.render(job.main).name == "draft_silent.mp4" and levelled == []
    monkeypatch.setattr(df, "_music", lambda c: "music/a.mp3")
    df.render(own_short(make).main)
    assert levelled == ["draft_silent.pending.mp4"]


# ---------------------------------------------------------------- a film's Shorts

HOOK = {"id": "hk", "kind": "consult", "narration": "Bilasizmi?", "title": "Tosh", "p": {}}
SHORT = {"name": "size", "title": "Tosh o‘zi tushadimi?", "style": "notebook", "shots": ["hk", "a", "call"], "lines": [HOOK], "endPill": "Maslahat"}


def test_a_films_shorts_reuse_its_lines_and_add_their_own(make, tmp_path):
    """The Short's own hook is voiced with the film's takes but never enters the film; each Short has its own look, props
    and folder; every Short of a project lands in the project's `shorts` folder (owner, 2026-12-24)."""
    job = make("film_y", [ASK, CALL], shorts=[SHORT])
    cut = job.shorts["size"]
    assert [s["id"] for s in job.main.shots] == ["a", "call"] and [s["id"] for s in cut.shots] == ["hk", "a", "call"]
    assert [k for k, _, _ in df._items(job) if not k.startswith("card_")] == ["a", "call", "hk"]
    assert (cut.style, job.main.style) == ("notebook", "golden") and cut.comp == "DocShort"
    assert cut.props != job.main.props and cut.work == tmp_path / "work" / "film_y" / "shorts" / "size"
    assert cut.folder == tmp_path / "out" / CLINIC / "shorts" / "Tosh o‘zi tushadimi?"
    assert job.main.folder == tmp_path / "out" / CLINIC / "Tosh"
    with pytest.raises(SystemExit, match="size"):
        job.cuts("nope")
    assert job.cuts(None) == [job.main] and job.cuts("all") == job.cuts("size") == [cut]


def test_a_short_frames_a_wide_object_its_own_way(make):
    """Film objects are 1600 px wide: the Short's `zoom`, then the shot's `shortOverride`, then the Short's `override`."""
    shots = [{**ASK, "shortOverride": {"dy": 9}}, {**ASK, "id": "b", "kind": "crowd"}, CALL]
    job = make("f", shots, shorts=[{**SHORT, "shots": ["a", "b", "call"], "lines": [], "zoom": 0.7, "override": {"b": {"zoom": 0.9}}}])
    framed = [(s.get("zoom"), s.get("dy")) for s in df.timing(job.shorts["size"])["shots"]]
    assert framed == [(0.7, 9), (0.9, None), (None, None)]
    assert "zoom" not in df.timing(job.main)["shots"][0] and "shortOverride" not in df.timing(job.main)["shots"][0]


def test_check_stops_a_short_that_frames_one_object_two_ways(make):
    """Neighbouring shots of the same object stay on the stage in a Short: a different zoom/dx/dy there shows the object
    twice (2026-12-23: 0.66 -> 0.8 doubled the urinary tract)."""
    shots = [ASK, {**ASK, "id": "b", "narration": "Tosh qayerda?"}, CALL]
    short = {**SHORT, "lines": [], "zoom": 0.66, "shots": ["a", "b", "call"], "override": {"b": {"zoom": 0.8}}}
    assert not df.check(make("film_z", shots, shorts=[short]))
    assert df.check(make("film_z", shots, shorts=[{**short, "override": {"a": {"zoom": 0.63, "dx": 32}, "b": {"zoom": 0.63, "dx": 32}}}]))


# ---------------------------------------------------------------- the project decides

@pytest.mark.parametrize("project,script,logo", [(CLINIC, "latin", "brand/logo_latin.png"), (CYRILLIC, "cyrillic", "brand/logo_cyrillic.png"),
                                                 ("shakhzodtojiev", "latin", None), (OTHER, "latin", None)])
def test_project_decides_script_logo_and_clinic(make, project, script, logo):
    clinic = logo is not None
    shots = [ASK, CALL] if clinic else [ASK]
    job = make("f", shots, project=project, shorts=[{"name": "s", "title": "S", "shots": [s["id"] for s in shots]}])
    for props in (df.timing(job.main), df.timing(job.shorts["s"]), df.timing(own_short(make, project).main)):
        assert (props["script"], props["logo"], props["clinic"]) == (script, logo, clinic)
        said = [w["w"] for s in props["shots"] for p in s.get("captions", []) for w in p["words"]]
        assert not said or said[0] == ("Tosh" if script == "latin" else "Тош")


def test_a_video_needs_its_project_and_cannot_contradict_it(make):
    with pytest.raises(SystemExit, match="shots.json.*yangizamonurologiya"):
        make("f", [ASK], project=None)
    with pytest.raises(SystemExit, match="script"):
        make("f", [ASK], project=CYRILLIC, script="latin")


def test_outside_the_clinic_projects_a_voice_must_be_chosen(make):
    """Farruh is the clinic's voice: other projects never get it by default, and nothing is voiced without a choice."""
    assert make("f", [ASK]).voice_id == df.FARRUH
    job = make("f", [ASK], project=OTHER)
    assert job.voice_id is None and [k for k, _, _ in df._items(job)] == ["a"], "no clinic card to voice"
    with pytest.raises(SystemExit, match="voice"):
        df.voice(job, set())


def test_the_end_card_is_voiced_for_films_only(make):
    """A Short ends on its clinicCall line; the film's end card speaks after it."""
    assert any(k.startswith("card_") for k, _, _ in df._items(make("f", [ASK])))
    assert not any(k.startswith("card_") for k, _, _ in df._items(own_short(make)))


def test_a_sentence_already_voiced_for_another_video_costs_nothing(make, tmp_path):
    """The clinic's call line is the same in many videos: its take is copied, not voiced again."""
    job = own_short(make)
    take = tmp_path / "data" / "jobs" / "film" / "audio" / "elevenlabs_farruh" / "x.wav"
    take.parent.mkdir(parents=True)
    take.write_bytes(b"take")
    take.with_suffix(".qc.json").write_text(json.dumps({"text": CALL["narration"], "engine": "elevenlabs", "voice_id": job.voice_id}), encoding="utf-8")
    line, text, out = df._items(job)[-1]
    assert df._reuse_takes(job, [(line, text, out)]) == ["call"] and out.read_bytes() == b"take"


# ---------------------------------------------------------------- voiced

def test_the_voice_sets_the_time_and_captions_follow_it(make, monkeypatch):
    from src.voice import forced_align
    from src.voice.forced_align import Word

    job = own_short(make, OTHER, voice="someone", music=False)
    takes(job, 1.6)
    monkeypatch.setattr(forced_align, "align", lambda wav, text: [Word("Tosh", 0.2, 0.5), Word("o'zi", 0.6, 0.9), Word("tushadimi?", 1.0, 1.5)])
    props = df.mix(job.main)
    words = [w for p in props["shots"][0]["captions"] for w in p["words"]]
    assert [w["w"] for w in words] == ["Tosh", "o‘zi", "tushadimi?"] and words[0]["s"] == pytest.approx(0.3)
    assert props["audio"] and not props["estimated"] and props == json.loads(job.main.props.read_text(encoding="utf-8"))
    assert seconds(job.public / Path(props["audio"]).name) == pytest.approx(props["durationSec"], abs=0.1)

    def broken(wav, text):
        raise RuntimeError("no network")

    monkeypatch.setattr(forced_align, "align", broken)
    assert df.mix(job.main)["shots"][0]["captions"], "a failed alignment falls back to the estimate, never stops the video"


def test_outside_the_clinic_projects_a_film_ends_with_its_last_shot(make):
    job = make("f", [ASK, {**ASK, "id": "b"}], project="shakhzodtojiev", voice="someone", music=False)
    takes(job)
    props = df.mix(job.main)
    assert "clinicTiming" not in props and abs(seconds(job.public / "audio.m4a") - props["durationSec"]) < 0.1


def test_a_changed_spec_is_never_drawn_with_old_timing(make):
    """`stills`, `render` and `cover` time the video again when its spec or its takes changed, and only then."""
    first = df.ready(make("f", [ASK], project=OTHER, voice="v", music=False).main)
    assert first["estimated"]
    job = make("f", [ASK, {**ASK, "id": "b"}], project=OTHER, voice="v", music=False)
    assert len(df.ready(job.main)["shots"]) == 2
    takes(job)
    voiced = df.ready(job.main)
    assert voiced["audio"] and not voiced["estimated"]
    stamp = job.main.props.stat().st_mtime_ns
    assert df.ready(job.main) == voiced and job.main.props.stat().st_mtime_ns == stamp


# ---------------------------------------------------------------- check

def test_check_stops_the_other_script_on_the_screen(make):
    good = {**ASK, "title": "TOSH", "p": {"q": "TOSH?", "tone": "bad"}}
    assert df.check(make("f", [good]))
    for bad in ({**good, "title": "ТОШ"}, {**good, "p": {"q": "ТОШ?"}}):
        assert not df.check(make("f", [bad]))
    assert not df.check(make("f", [good], title="Тош")), "the title names the files"
    for cover in ({"lines": ["ТОШ"]}, {"title": "*Тош*"}, {"title": "Tosh", "art": {"kind": "ship", "p": {"t": "Тош"}}}):
        assert not df.check(make("f", [good], cover=cover))
    assert not df.check(make("f", [good], project=CYRILLIC, title="Тош")), "a Cyrillic project, a Latin headline"
    assert not df.check(own_short(make, title="Тош"))


def test_check_wants_short_exact_titles(make):
    """Owner, 2026-12-24: «Buyrak toshi va siydik rangi», without « — qancha suv ichish kerak»."""
    short = {**SHORT, "title": "Tosh"}
    assert df.check(make("f", [ASK, CALL], shorts=[short]))
    assert not df.check(make("f", [ASK, CALL], shorts=[short], title="Tosh — davolash"))
    assert not df.check(make("f", [ASK, CALL], shorts=[{**short, "title": "Tosh — davolash"}]))


def test_check_keeps_the_clinic_out_of_the_other_projects(make):
    assert df.check(make("f", [ASK], project="shakhzodtojiev", shorts=[{"name": "s", "title": "S", "shots": ["a"]}]))
    assert not df.check(make("f", [ASK, CALL], project="shakhzodtojiev"))


def test_a_clinic_short_ends_on_the_call(make):
    assert df.check(own_short(make))
    assert not df.check(make("s", [ASK], format="short", endPill="X")), "ends on the clinic's card"
    assert not df.check(make("s", [ASK, CALL], format="short")), "and says what for (endPill)"
    for short in ({"shots": ["a"], "endPill": "X"}, {"shots": ["a", "call"]}, {"shots": ["a", "zz", "call"], "endPill": "X"}):
        assert not df.check(make("f", [ASK, CALL], shorts=[{"name": "s", "title": "S", **short}]))


def shot(**keys) -> dict:
    return {"id": "x", "kind": "say", "narration": "Suv iching.", "title": "Suv", **keys}


@pytest.mark.parametrize("why,bad", [
    ("numbers are written as words for the voice", shot(narration="Kuniga 2 litr suv iching.")),
    ("a scene that does not exist", shot(kind="sya")),
    ("an illustration that does not exist", shot(kind="picture", p={"art": "shpi"})),
    ("an icon that does not exist", shot(p={"icon": "wtaer"})),
    ("a number without a source", shot(title="Kuniga *2 litr*")),
    ("no emoji", shot(title="Suv 💧")),
    ("a chat says who writes", shot(kind="chat", p={"msgs": [{"t": "Salom"}]})),
    ("two shots with one id", {**shot(), "id": "a"}),
])
def test_check_stops(make, why, bad):
    assert df.check(make("f", [ASK, shot()], project=OTHER)), "the same video without the fault"
    for fmt in ("youtube", "short"):
        assert not df.check(make("f", [ASK, bad], project=OTHER, format=fmt)), why


def test_check_keeps_open_surgery_out_of_the_clinics_shorts(make):
    """The clinic's Shorts are calm; a film may tell how the methods changed."""
    cut = shot(title="Ochiq operatsiya *kerakmi?*")
    assert df.check(make("f", [ASK, cut]))
    assert not df.check(make("s", [ASK, cut, CALL], format="short", endPill="X"))


def test_sources_come_from_the_spec_or_the_research(make):
    claim = shot(title="Kuniga *2 litr*")
    assert df.check(make("f", [ASK, claim], sources=["WHO 2023"]))
    job = make("f", [ASK, claim], sources=None)
    assert not df.check(job)
    (job.dir / "RESEARCH.md").write_text("| F1 | Suv | EAU 2024, PMID 1 |\n", encoding="utf-8")
    assert df.check(job)


def test_chapter_numeral_matches_spoken_ordinal():
    good = [{"id": "k0", "kind": "chapter", "narration": "Bu videoda avval kasallik.", "p": {"name": "X"}},
            {"id": 4, "kind": "chapter", "narration": "Birinchi usul — ochiq operatsiya.", "p": {"num": "I"}}]
    assert df.chapter_number_mismatches(good) == []
    bad = [{**good[0], "p": {"num": "I"}}, {**good[1], "p": {"num": "II"}}]
    assert [b[0] for b in df.chapter_number_mismatches(bad)] == ["k0", "4"]


# ---------------------------------------------------------------- the text of the upload

SOURCES = ["EAU Guidelines 2024. https://uroweb.org", "PMID 12345678"]


def test_a_films_text_has_chapters_sources_and_the_clinic(make):
    job = make("f", [{**ASK, "chapter": "bir"}, {**shot(), "chapter": "ikki"}], description="Tosh haqida to'liq.", tags=["tosh"], sources=SOURCES,
               chapters=[{"id": "bir", "label": "Tosh nima?"}, {"id": "ikki", "label": "Suv"}])
    text = df.description(job.main).read_text(encoding="utf-8")
    assert text.startswith("SARLAVHA:\nTosh\n\nTAVSIF:\nTosh haqida to‘liq.\n\nMundarija:\n0:00 Tosh nima?\n0:02 Suv\n")
    assert "1. EAU Guidelines 2024. https://uroweb.org\n2. PMID 12345678" in text and text.endswith("TEGLAR:\ntosh\n") and "+998" in text
    assert "+998" not in df.description(make("g", [ASK], project=OTHER, description="Matn").main).read_text(encoding="utf-8")
    cyr = df.description(make("h", [ASK], project=CYRILLIC, title="Тош", description="Tosh haqida.", tags=["tosh"], sources=SOURCES).main)
    assert "ТАВСИФ:\nТош ҳақида." in cyr.read_text(encoding="utf-8") and "EAU Guidelines" in cyr.read_text(encoding="utf-8")


def test_a_short_has_one_text_for_youtube_and_instagram(make):
    """Made from its description, tags and sources, or written by hand beside the job; never invented, never hashtags."""
    job = own_short(make, description="Suv haqida.", tags=["suv", "tosh"], sources=SOURCES)
    out = df.description(job.main)
    text = out.read_text(encoding="utf-8")
    assert out == job.main.folder / "Tosh.txt" and "Suv haqida." in text and "TEGLAR:\nsuv, tosh\n" in text and "Mundarija" not in text
    assert "1. EAU" in text and "#" not in text
    job.main.text.parent.mkdir(parents=True, exist_ok=True)
    job.main.text.write_text("SARLAVHA:\nTosh\n\nTAVSIF:\nQo‘lda yozilgan.\n\nTEGLAR:\ntosh\n", encoding="utf-8")
    assert "Qo‘lda yozilgan." in df.description(job.main).read_text(encoding="utf-8")
    job.main.text.write_text("SARLAVHA:\nTosh\n\nTAVSIF:\n#tosh\n\nTEGLAR:\ntosh\n", encoding="utf-8")
    assert df.description(job.main) is None and not df.check(job), "a text with hashtags is not published"
    assert df.description(own_short(make, OTHER).main) is None, "nothing written yet: said, not invented"


def test_a_final_waits_for_its_voice_cover_and_text(make, monkeypatch):
    """Found before the twenty-minute render, not after it."""
    monkeypatch.setattr(df.subprocess, "run", lambda *a, **k: pytest.fail("rendered an unfinished video"))
    with pytest.raises(SystemExit) as e:
        df.render(own_short(make, OTHER, voice="v").main, final=True)
    assert all(w in str(e.value) for w in ("voice", "cover", "description"))


# ---------------------------------------------------------------- cleaning up

def job_files(job) -> tuple[list, list]:
    keep = [job.dir / "shots.json", job.dir / "RESEARCH.md", job.takes, job.audio / "a0.wav", job.audio / "a0.qc.json",
            job.main.props, job.public / "audio.m4a"]
    gone = [job.work / "draft.mp4", job.work / "stills" / "a0.png", job.work / "shorts" / "x" / "final.mp4", job.audio / "master.wav",
            job.audio / "vocals.wav", job.audio / "score.wav", job.dir / "voice_test" / "Farruh.wav"]
    for p in keep + gone:
        p.parent.mkdir(parents=True, exist_ok=True)
        p.exists() or p.write_bytes(b"x")
    return keep, gone


def test_check_reads_the_spelling_of_what_is_seen_and_said(make):
    """What is typed for the voice, the title and the upload may carry a plain apostrophe: it is turned into ‘ and ’."""
    job = own_short(make, title="Tosh o'zi tushadimi", description="Suv ko'p iching.", tags=["o'zbekcha"])
    assert "rule" not in (fine := "\n".join(df.spec_problems(job))) and "U+" not in fine
    wrong = make("w", [{**ASK, "title": "Sog'lom buyrak", "narration": "Bu buyrakga zarar."}, CALL], format="short", endPill="Maslahat")
    said = "\n".join(df.spec_problems(wrong))
    assert "U+2018" in said and "-ka" in said


def test_clean_deletes_only_rebuildable_leftovers(make):
    """Drafts, stills, masters, mix wavs and voice tests go; shots, texts, takes and studio props stay."""
    job = make("film_x", [])
    keep, gone = job_files(job)
    assert df.clean(job) == len(gone)
    assert all(p.exists() for p in keep) and not any(p.exists() for p in gone)
    assert not job.work.exists() and not (job.dir / "voice_test").exists()


def test_clean_finished_leaves_nothing_of_the_video_in_the_repo(make, tmp_path):
    """The owner said the video and its Shorts are finished: spec, texts, takes and props go too; other jobs, the shared
    clinic card and Downloads are never touched."""
    job, other = make("film_x", []), make("film_y", [])
    job_files(job), job_files(other)
    others = [other.dir / "shots.json", job.card / "00_name.wav", tmp_path / "out" / CLINIC / "Film" / "Film.mp4"]
    for p in others[1:]:
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(b"x")
    df.clean(job, finished=True)
    assert not job.dir.exists() and not job.public.exists() and not job.work.exists()
    assert all(p.exists() for p in others)


# ---------------------------------------------------------------- the style's exact colours

BLUE = (0x29, 0x97, 0xFF)   # lumen's accent


def _clip(path: Path, tagged: bool) -> Path:
    """Half a second of the blue with a tone, as Remotion writes it with (and without) the HD colour table."""
    table = ["-vf", "scale=out_color_matrix=bt709:out_range=tv,setparams=range=tv:colorspace=bt709:color_primaries=bt709:color_trc=bt709,format=yuv420p"] if tagged else ["-pix_fmt", "yuv420p"]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=0x2997ff:s=320x180:r=30:d=0.5", "-f", "lavfi", "-i", "sine=d=0.5",
                    *table, "-c:v", "libx264", "-c:a", "aac", "-shortest", str(path)], check=True)
    return path


def _seen(path: Path, sec: float) -> tuple[int, ...]:
    """The colour in the middle of the frame as an HD player shows it. Exact rounding: ffmpeg's fast path is up to 3 off,
    by a different amount on Intel and ARM (red in CI on 2026-12-24, green on the Mac)."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(sec), "-i", str(path), "-frames:v", "1", "-vf",
                          "scale=flags=accurate_rnd+full_chroma_int:in_color_matrix=bt709:in_range=tv,format=rgb24,crop=2:2:160:90", "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    return tuple(raw[:3])


@pytest.mark.skipif(not shutil.which("ffmpeg"), reason="needs ffmpeg")
def test_a_render_without_the_hd_colour_table_is_rejected(tmp_path):
    assert df.qa(_clip(tmp_path / "hd.mp4", True)) is True
    assert df.qa(_clip(tmp_path / "old.mp4", False)) is False


@pytest.mark.skipif(not shutil.which("ffmpeg"), reason="needs ffmpeg")
def test_a_render_whose_sound_overshoots_is_rejected(tmp_path):
    """2026-12-24: the AAC encoder put a click 2.3 dB over full scale into a film mixed to -1 dB; nothing measured it."""
    good, loud = _clip(tmp_path / "good.mp4", True), tmp_path / "loud.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(good), "-c:v", "copy", "-af", "volume=24dB", "-c:a", "aac", str(loud)], check=True)
    assert df.qa(good) is True
    assert df.qa(loud) is False


@pytest.mark.skipif(not shutil.which("ffmpeg"), reason="needs ffmpeg")
def test_the_finished_sound_keeps_its_headroom(tmp_path):
    """-1 dBTP is a promise about the file, not about the mix: the AAC encode adds up to half a dB (found on every sample
    by the borrowed ffmpeg skill's check, 2026-12-24)."""
    from src.audio.audio_mixer import AudioMixer
    from src.films.remotion_medkit import true_peak

    mp4 = tmp_path / "v.mp4"  # drum-like bursts of noise: what an encoder overshoots on
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "color=black:s=64x64:r=30:d=6", "-f", "lavfi", "-i",
                    "anoisesrc=d=6:c=white:a=0.5:seed=3:r=48000,volume='0.05+0.6*exp(-14*mod(t,0.5))':eval=frame", "-c:a", "aac", "-b:a", "320k", "-ac", "2", "-shortest", str(mp4)], check=True)
    df.level(mp4)
    assert true_peak(mp4) <= AudioMixer.TARGET_TP
    assert sorted(f.name for f in tmp_path.iterdir()) == ["v.mp4"]


def test_every_sound_is_encoded_with_the_one_setting():
    """The encoder's temporal noise shaping makes clicks, so it is off everywhere (media_utils.AAC)."""
    from src.core.media_utils import AAC

    assert AAC[:2] == ["-c:a", "aac"] and AAC[AAC.index("-aac_tns") + 1] == "0"
    src = Path(df.STUDIO).parent / "src"
    loose = [str(f.relative_to(src)) for f in src.rglob("*.py") if f.name != "media_utils.py" and re.search(r'"-c:a",\s*"aac"', f.read_text(encoding="utf-8"))]
    assert loose == []


def test_remotion_writes_the_hd_colour_table():
    config = (Path(df.STUDIO) / "remotion.config.ts").read_text(encoding="utf-8")
    assert re.search(r'^Config\.setColorSpace\("bt709"\);', config, re.M)


@pytest.mark.skipif(not shutil.which("ffmpeg"), reason="needs ffmpeg")
def test_a_shorts_cover_and_picture_keep_their_colour(tmp_path):
    png = tmp_path / "cover.png"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=0x2997ff:s=640x360", "-frames:v", "1", str(png)], check=True)
    out = df.prepend_cover(_clip(tmp_path / "m.mp4", True), png, tmp_path / "out.mp4", sec=0.5)
    for sec in (0.2, 0.8):
        assert max(abs(a - b) for a, b in zip(_seen(out, sec), BLUE)) <= 3, f"{_seen(out, sec)} at {sec} s"
    assert df.qa(out)
