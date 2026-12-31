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


def test_a_shot_may_hold_its_picture_longer(make):
    line = {**ASK, "narration": "Tosh kichkina bo'lsa, u ko'pincha o'zi tushib ketadi."}  # longer than the shortest shot
    plain, held = (df.timing(make("f", [{**line, **k}, {**ASK, "id": "b"}], project=OTHER).main)["shots"] for k in ({}, {"hold": 1.5}))
    assert held[0]["end"] - plain[0]["end"] == pytest.approx(1.5, abs=0.002)
    assert held[1]["end"] - held[1]["start"] == pytest.approx(plain[1]["end"] - plain[1]["start"], abs=0.002) and "hold" not in held[0]


def _footage(make, *ps, sec=30) -> list[dict]:
    """The shots of a film of real clips (90x160, `sec` long) after timing."""
    public = df.STUDIO / "public"
    public.mkdir(parents=True, exist_ok=True)
    for clip in ("a.mp4", "b.mp4"):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=s=90x160:r=30:d={sec}", "-pix_fmt", "yuv420p", str(public / clip)], check=True)
    return df.timing(make("f", [{**ASK, "id": f"s{i}", **(p if "kind" in p else {"kind": "footage", "p": p})} for i, p in enumerate(ps)], project=OTHER).main)["shots"]


def test_a_clip_runs_on_from_shot_to_shot(make):
    a, b, c, d, _, f = _footage(make, {"clip": "a.mp4", "from": 2}, {"clip": "a.mp4", "rate": 0.5}, {"clip": "a.mp4"}, {"clip": "b.mp4"},
                                {"kind": "consult"}, {"clip": "b.mp4"})
    sec = lambda s: s["end"] - s["start"]  # noqa: E731
    assert a["p"]["from"] == 2 and a["p"]["ratio"] == pytest.approx(90 / 160)
    assert b["p"]["from"] == pytest.approx(2 + sec(a), abs=0.003), "the next sentence goes on where the last one stopped"
    assert c["p"]["from"] == pytest.approx(b["p"]["from"] + sec(b) * 0.5, abs=0.003), "a slowed clip uses less of itself"
    assert d["p"]["from"] == 0 and f["p"]["from"] == 0, "another clip, or a drawing in between, starts it again"


def test_a_slowed_clip_brings_the_second_of_every_picture(make):
    """Its pictures melt into each other; reckoned from the frame rate, a phone's uneven ones came a picture too early for a
    frame, a flash (2026-12-25)."""
    plain, slow = _footage(make, {"clip": "a.mp4", "from": 2}, {"clip": "b.mp4", "from": 3, "rate": 0.5})
    assert "pictures" not in plain["p"], "a clip at its own speed is left to the player"
    shown, end = slow["p"]["pictures"], 3 + (slow["end"] - slow["start"]) * 0.5
    assert shown[0] <= 3 and shown[-1] >= end + 0.25, "from before its first moment until it has dissolved"
    assert shown[1] - shown[0] == pytest.approx(1 / 30, abs=0.0002) and len(shown) < 40 + (end - 3) * 30


def test_a_clip_that_is_missing_or_too_short_stops_the_video(make):
    with pytest.raises(SystemExit, match="no footage"):
        _footage(make, {"clip": "none.mp4"})
    with pytest.raises(SystemExit, match="is 1.0 s long"):
        _footage(make, {"clip": "a.mp4"}, sec=1)


def test_the_surgeons_picture_needs_its_place_on_the_screen(make):
    view = {"clip": "a.mp4", "from": 2, "view": {"marks": [{"t": "tosh", "keys": [[2.5, 50, 50, 20]]}]}}
    with pytest.raises(SystemExit, match="screen_view"):
        _footage(make, view)
    keys = [[n / 10, 40, 50, 12, 9] for n in range(300)]
    (df.STUDIO / "public" / "a.view.json").write_text(json.dumps(keys))
    s, = _footage(make, view)
    assert s["p"]["view"]["marks"] == view["view"]["marks"]
    first, last = (s["p"]["view"]["keys"][i][0] for i in (0, -1))
    assert 1.7 < first <= 2 and s["end"] + 2 <= last < s["end"] + 3.2, "only the seconds it shows, and its dissolve"
    assert s["p"]["pictures"][0] <= 2, "the round picture is laid by the moment of the one it was found in"


def test_a_second_screen_stands_beside_the_footage(make):
    """The camera's picture beside the ultrasound's: the round picture out of another clip, at its own seconds."""
    p = {"clip": "b.mp4", "from": 1, "view": {"clip": "a.mp4", "from": 9, "rate": 0.5, "name": "kamera"}}
    with pytest.raises(SystemExit, match="a.view.json"):
        _footage(make, p)
    (df.STUDIO / "public" / "a.view.json").write_text(json.dumps([[n / 10, 40, 50, 12, 9] for n in range(300)]))
    s, = _footage(make, p)
    v, end = s["p"]["view"], 9 + (s["end"] - s["start"]) * 0.5
    assert s["p"]["clip"] == "b.mp4" and s["p"]["from"] == 1 and "pictures" not in s["p"], "the footage itself is as it was"
    assert v["pictures"][0] <= 9 and v["pictures"][-1] >= end and 8.7 < v["keys"][0][0] <= 9 and v["keys"][-1][0] >= end - 0.1
    with pytest.raises(SystemExit, match="no `view` clip"):
        _footage(make, {**p, "view": {"clip": "none.mp4"}})
    with pytest.raises(SystemExit, match="the `view` clip is 30.0 s long"):
        _footage(make, {**p, "view": {**p["view"], "from": 29.9}})


# ---------------------------------------------------------------- a filmed person speaks, a long video with captions

SAYS = {"kind": "footage", "narration": "Mana, tosh shu yerda.", "who": "Shifokor", "title": "Tosh"}


@pytest.fixture
def filmed(make, monkeypatch):
    """filmed(shots, **keys): a film whose clip a.mp4 (30 s) has a voice; no model cleans it or finds its words."""
    import numpy as np
    import soundfile as sf

    from src.media import live_voice
    from src.voice import forced_align
    from src.voice.forced_align import Word

    def clean(clip, out):
        out.parent.mkdir(parents=True, exist_ok=True)
        if not out.exists():
            sf.write(str(out), 0.1 * np.sin(np.arange(48000 * 30) * 0.05), 48000)
        return out

    def align(wav, text, local=False):
        assert local, "a filmed person's words never leave this computer"
        return [Word(w, i * 0.4, i * 0.4 + 0.3) for i, w in enumerate(text.split())]

    monkeypatch.setattr(live_voice, "clean", clean)
    monkeypatch.setattr(forced_align, "align", align)
    public = df.STUDIO / "public"
    public.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=s=90x160:r=30:d=30", "-pix_fmt", "yuv420p", str(public / "a.mp4")], check=True)
    return lambda shots, **keys: make("f", shots, project=OTHER, voice="someone", music=False, **keys)


def _says(sid, a, b, **keys) -> dict:
    return {**SAYS, "id": sid, "live": {"from": a, "to": b}, "p": {"clip": "a.mp4"}, **keys}


def test_the_lips_move_with_a_filmed_persons_words(filmed):
    a, b, c, _ = df.timing(filmed([_says("s1", 4, 7), _says("s2", 7.8, 10), _says("s3", 14, 16), ASK]).main)["shots"]
    for s, start, sec in ((a, 4, 3), (b, 7.8, 2.2), (c, 14, 2)):
        lead = s["speech"][0] * (s["end"] - s["start"])
        assert s["p"]["from"] + lead == pytest.approx(start, abs=0.004), "the clip stands at the word when the word is heard"
        assert (s["speech"][1] - s["speech"][0]) * (s["end"] - s["start"]) == pytest.approx(sec, abs=0.004)
        assert "live" not in s and s["who"] == "Shifokor"
    assert b["p"]["from"] == pytest.approx(a["p"]["from"] + a["end"] - a["start"], abs=0.004), "a short pause of the speaker's own is kept: no jump"
    assert c["p"]["from"] > b["p"]["from"] + b["end"] - b["start"] + 1, "a long one is cut out"
    assert a["p"]["who"] == b["p"]["who"] == "Shifokor", "three seconds are too short to read who speaks: the name stays"
    assert "who" not in c["p"], "but not at every sentence"


def test_a_filmed_person_is_heard_before_the_narrator_is_recorded(filmed, monkeypatch):
    import numpy as np
    import soundfile as sf

    job = filmed([ASK, _says("s1", 4, 7)])
    props = df.ready(job.main)
    assert props["estimated"] and props["audio"], "still a draft, but it speaks"
    x, sr = sf.read(str(job.main.work / "vocals.wav"))
    s = props["shots"][1]
    at = s["start"] + s["speech"][0] * (s["end"] - s["start"])
    loud = lambda a, b: float(np.sqrt(np.mean(x[int(a * sr):int(b * sr)] ** 2)))  # noqa: E731
    assert loud(0, at - 0.1) < 1e-4 < 0.02 < loud(at + 0.1, at + 2.8)
    assert [str(i) for i, *_ in df._items(job)] == ["a"], "the narrator is not asked, or paid, to say it"


@pytest.mark.parametrize("why,bad", [
    ("from before to", {"live": {"from": 7, "to": 4}}),
    ("who speaks", {"who": None}),
    ("own speed", {"p": {"clip": "a.mp4", "rate": 0.5}}),
    ("own start", {"p": {"clip": "a.mp4", "from": 2}}),
    ("a clip to speak from", {"kind": "say", "p": {}}),
])
def test_check_stops_a_filmed_sentence_without(filmed, why, bad):
    assert df.check(filmed([ASK, _says("s1", 4, 7)]))
    assert not df.check(filmed([ASK, {**_says("s1", 4, 7), **bad}])), why


def test_a_long_video_never_carries_captions(make):
    for keys in ({}, {"captions": True}):  # an old spec may still ask for them
        assert "captions" not in df.timing(make("f", [ASK], project=OTHER, **keys).main)["shots"][0]


def test_a_filmed_persons_words_in_a_short_stand_at_their_own_moments(filmed):
    s = df.timing(filmed([_says("s1", 4, 7), ASK], format="short").main)["shots"][0]
    at = s["start"] + s["speech"][0] * (s["end"] - s["start"])
    words = [w for p in s["captions"] for w in p["words"]]
    assert words[0]["s"] == pytest.approx(at, abs=0.002) and words[1]["s"] == pytest.approx(at + 0.4, abs=0.002)


def test_style_goes_into_the_props_and_unknown_styles_stop(make):
    assert make("s", [ASK]).main.style == "golden"
    for style in ("atlas", "neon"):  # every style in both formats
        assert df.timing(make("s", [ASK], style=style).main)["style"] == style
        assert df.timing(own_short(make, style=style).main)["style"] == style
    with pytest.raises(SystemExit, match="unknown style"):
        make("s", [ASK], style="nope")


def test_the_titles_of_a_films_shorts_are_set_in_its_typeface(make):
    """Owner, 2026-12-25: the titles at the top of the Shorts in one typeface, the film's; captions, page and colours stay each Short's own."""
    job = make("film_y", [ASK, CALL], style="atlas", shorts=[SHORT, {**SHORT, "name": "own", "title": "Tosh", "letters": "lumen"}])
    assert (df.timing(job.shorts["size"])["style"], df.timing(job.shorts["size"])["letters"]) == ("notebook", "atlas")
    assert df.timing(job.shorts["own"])["letters"] == "lumen"
    assert df.timing(job.main)["letters"] is None and df.timing(own_short(make, style="neon").main)["letters"] is None
    with pytest.raises(SystemExit, match="unknown style"):
        make("film_z", [ASK, CALL], shorts=[{**SHORT, "letters": "nope"}])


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

@pytest.mark.parametrize("said, stays", [("Tosh o'zi tushadimi?", True), ("Eski gap edi.", False)])
def test_an_old_take_outlives_a_redo_only_when_it_says_the_same_sentence(make, monkeypatch, said, stays):
    import soundfile as sf

    import src.voice.tts.registry as registry
    j = make("redo_words", [ASK], project=OTHER, engine="voicelab", voice="v1")
    _, text, out = df._items(j)[0]

    heard = {"penalty": 0, "missing_words": [], "cer": 0, "unnatural_pauses": 0, "internal_gaps": 0}

    def take(path: Path, words: str, penalty: float, seconds: float) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        sf.write(str(path), [0.0] * int(16000 * seconds), 16000)
        path.with_suffix(".qc.json").write_text(json.dumps({"engine": "voicelab", "voice_id": "v1", "text": words, "chosen_penalty": penalty, "takes": [heard]}))

    class Engine:
        chars_used = 0
        synthesize_with_qc = staticmethod(lambda txt, _ref, path, **_: take(path, txt, 9.0, 2.0))  # a worse score than the old take

    monkeypatch.setattr(registry, "create_tts_engine", lambda *a, **k: Engine())
    take(out, said, 1.0, 1.0)
    df.voice(j, {"a"})
    assert (json.loads(out.with_suffix(".qc.json").read_text())["text"], sf.info(str(out)).duration) == (text, 1.0 if stays else 2.0)
    assert not list(out.parent.glob("*.old.*"))
    assert [sf.info(str(f)).duration for f in out.parent.glob("*.spare.wav")] == ([2.0] if stays else []), "a take that was paid for is never thrown away"


def test_a_line_may_be_voiced_by_another_service(make, monkeypatch, tmp_path):
    """The same speaker on two services in one Short: each line's take lies in its own voice's folder, is judged by its own
    engine, and both are heard equally loud; credits kept back stop only the service that has too few."""
    import numpy as np
    import soundfile as sf

    import src.voice.tts.registry as registry
    from src.voice.tts.elevenlabs_engine import ElevenLabsTTSEngine
    j = make("two", [ASK, {**ASK, "id": "b", "narration": "Tosh qayerda?", "engine": "elevenlabs", "voice": "e1"}],
             project=OTHER, format="short", engine="voicelab", voice="v1")
    heard, made = {"penalty": 0, "missing_words": [], "cer": 0, "unnatural_pauses": 0, "internal_gaps": 0}, []

    def engine(name, voice=None, char_budget=None, **_):
        def say(txt, _ref, path, **_k):
            made.append((name, voice, path.parent.name, path.stem))
            rate, loud = (24000, 0.3) if name == "voicelab" else (44100, 0.1)
            sf.write(str(path), (loud * np.sin(np.arange(rate * 2) * 2 * np.pi * 220 / rate)).astype("float32"), rate)
            path.with_suffix(".qc.json").write_text(json.dumps({"engine": name, "voice_id": voice, "text": txt, "chosen_penalty": 0, "takes": [heard]}))
        return type("E", (), {"chars_used": 0, "synthesize_with_qc": staticmethod(say)})()

    left = [100]
    monkeypatch.setattr(registry, "create_tts_engine", engine)
    monkeypatch.setattr(ElevenLabsTTSEngine, "credits_left", staticmethod(lambda: left[0]))
    with pytest.raises(SystemExit, match="not enough"):
        df.voice(j, set())
    assert not made, "nothing is paid for when one service has too few credits"
    df.voice(j, set(), reserve=50)
    assert made == [("voicelab", "v1", "voicelab_v1", "a"), ("elevenlabs", "e1", "elevenlabs_e1", "b")]
    df.voice(j, set())
    assert len(made) == 2, "both takes are found again, and few credits stop nothing when nothing is voiced"

    monkeypatch.setattr(df, "_words", lambda *a: [])
    props = df.mix(j.main)
    assert not any({"engine", "voice"} & s.keys() for s in props["shots"])
    x, sr = sf.read(str(j.main.work / "vocals.wav"))
    rms = [float(np.sqrt(np.mean(x[int((s["start"] + s["speech"][0] * (s["end"] - s["start"]) + 0.2) * sr):][: int(1.5 * sr)] ** 2))) for s in props["shots"]]
    assert rms[1] == pytest.approx(rms[0], rel=0.05)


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

    monkeypatch.setattr(forced_align, "align", lambda wav, text, local=False: [Word(w, i + 0.5, i + 0.9) for i, w in enumerate(text.split())] if local else broken(wav, text))
    assert df.mix(job.main)["shots"][0]["captions"][0]["words"][0]["s"] == pytest.approx(0.6), "no credits left: timed on this computer"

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


def test_check_wants_the_covers_photo_on_the_disk(make):
    good = {**ASK, "title": "TOSH", "p": {"q": "TOSH?", "tone": "bad"}}
    cover = {"title": "Tosh", "photo": {"src": "jobs/f/doctor.jpg"}}
    assert any("photo" in m for m in df._cut_problems(make("f", [good], cover=cover).main))
    file = df.STUDIO / "public" / "jobs" / "f" / "doctor.jpg"
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_bytes(b"jpg")
    assert not df._cut_problems(make("f", [good], cover=cover).main)
    assert df._cut_problems(make("f", [good], cover={"title": "Tosh", "photo": {}}).main), "a photo without its file"
    two = {"title": "Tosh", "photo": {"src": "jobs/f/doctor.jpg", "front": {"src": "jobs/f/stone.jpg"}}}
    assert any("stone.jpg" in m for m in df._cut_problems(make("f", [good], cover=two).main)), "the picture in front too"
    file.with_name("stone.jpg").write_bytes(b"jpg")
    assert not df._cut_problems(make("f", [good], cover=two).main)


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


BLADDER = {"art": {"kind": "bladderStone", "p": {"stage": "form"}}}


@pytest.mark.parametrize("before, after, ok", [
    ({"p": BLADDER}, {"p": {"art": {"kind": "bladderStone", "p": {"stage": "out"}}, "keep": True}}, True),
    ({"p": BLADDER}, {"p": {"art": "kettle", "keep": True}}, False),
    ({"p": BLADDER}, {"p": {"art": {"kind": "bladderStone", "s": 0.9}, "keep": True}}, False),
    ({"p": BLADDER}, {"p": {**BLADDER, "keep": True}, "chapter": "next"}, False),
    ({"p": BLADDER}, {"p": {**BLADDER, "keep": True}, "era": "modern"}, False),
    ({"kind": "say", "p": {}}, {"p": {**BLADDER, "keep": True}}, False),
], ids=["another stage", "another drawing", "another size", "a new chapter", "a new page", "no drawing before"])
def test_a_drawing_stands_on_only_where_it_stood(before, after, ok):
    """`keep`: only the words change, so the drawing must be there already, the same and in the same place."""
    a, b = ({"id": i, "kind": "picture", "chapter": "one", "era": "archive", **q} for i, q in (("a", before), ("b", after)))
    assert bool(df._standing_problems([a, b])) != ok
    assert df._standing_problems([b])  # nothing stands before the first shot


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


# ---------------------------------------------------------------- the subtitle file of a long video

def _timed(monkeypatch, seen: list) -> None:
    from src.voice import forced_align
    from src.voice.forced_align import Word

    def align(wav, text, local=False):
        seen.append((wav.stem, local))
        return [Word(w, 0.1 + i * 0.4, 0.4 + i * 0.4) for i, w in enumerate(text.split())]

    monkeypatch.setattr(forced_align, "align", align)


def test_a_long_video_brings_its_subtitles_as_a_file(make, monkeypatch):
    """YouTube's CC file beside the video (owner, 2026-12-25): never in the picture, no credits, words at their moment."""
    seen: list = []
    _timed(monkeypatch, seen)
    job = make("f", [ASK, {**ASK, "id": "b", "narration": "Ha, o'zi tushadi."}], project=OTHER, voice="v", music=False)
    takes(job, 1.6)
    out = df.subtitles(job.main)
    assert out == job.main.folder / "Tosh.srt" and seen == [("a", True), ("b", True)], "timed on this computer"
    props = json.loads(job.main.props.read_text(encoding="utf-8"))
    assert not any(s.get("captions") for s in props["shots"])
    rows = out.read_text(encoding="utf-8").split("\n")
    assert rows[0] == "1" and rows[2] == "Tosh o‘zi tushadimi?" and rows[6] == "Ha, o‘zi tushadi."
    h, m, sec = rows[5].split(" --> ")[0].replace(",", ".").split(":")
    b = props["shots"][1]
    said = b["start"] + b["speech"][0] * (b["end"] - b["start"]) + 0.1
    assert (h, m) == ("00", "00") and float(sec) == pytest.approx(said, abs=0.1)


def test_the_clinic_card_is_in_the_subtitles_too(make, monkeypatch):
    _timed(monkeypatch, [])
    job = make("f", [ASK], project=CYRILLIC, title="Тош", music=False)
    takes(job, 1.6)
    card = df._card(job)
    import numpy as np
    import soundfile as sf

    job.card.mkdir(parents=True, exist_ok=True)
    for i in range(len(card.LINES)):
        sf.write(str(card.take_path(i)), 0.2 * np.sin(np.arange(48000 * 3) * 0.05), 48000)
    text = df.subtitles(job.main).read_text(encoding="utf-8")
    phone = re.search(r'phone: "(.*?)"', (ROOT / "studio/src/medkit/brand.ts").read_text(encoding="utf-8")).group(1)
    assert phone in text and "Тош ўзи тушадими?" in text and "Кунингиз хайрли ўтсин!" in text


def test_no_subtitles_that_do_not_fit_the_finished_video(make, monkeypatch):
    _timed(monkeypatch, [])
    job = make("f", [ASK], project=OTHER, voice="v", music=False)
    with pytest.raises(SystemExit, match="voice"):
        df.subtitles(job.main)
    takes(job, 1.6)
    job.main.folder.mkdir(parents=True)
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=s=16x16:d=9", str(job.main.folder / "Tosh.mp4")], check=True)
    assert df.subtitles(job.main) is None and not list(job.main.folder.glob("*.srt")), "the script changed after the render"
    assert df.subtitles(own_short(make).main) is None, "a Short's captions are in its picture"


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


def test_a_cover_is_a_preview_until_the_video_is_finished(make, monkeypatch):
    """The owner looks at the cover together with the draft; nothing reaches Downloads before the video itself does."""
    from src.media.video_builder import VideoBuilder

    monkeypatch.setattr(df, "cover_jpg", lambda c, jpg: (jpg.parent.mkdir(parents=True, exist_ok=True), jpg.write_bytes(b"jpg"), jpg)[2])
    monkeypatch.setattr(VideoBuilder, "embed_cover_art", lambda video, jpg: None)
    c = make("f", [{**ASK, "title": "TOSH", "p": {"q": "TOSH?", "tone": "bad"}}], cover={"title": "Tosh"}).main
    assert df.cover(c) == c.work / "cover.jpg" and not c.folder.exists()
    c.folder.mkdir(parents=True)
    (c.folder / f"{c.title}.mp4").write_bytes(b"mp4")
    assert df.cover(c) == c.folder / f"{c.title}.jpg"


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


def test_a_final_is_compared_with_the_draft_of_the_same_version_only(make, monkeypatch):
    """The draft is looked at frame by frame; the 4K must show the same frames. After a change of the spec there is nothing to compare."""
    c, compared = own_short(make).main, []
    props = {"estimated": False, "audio": None, "music": None, "shots": ["one"], "cover": {"title": "Tosh"}, "madeFrom": "a1"}
    monkeypatch.setattr(df, "standing", lambda *_: [])

    def seen(video, draft=None):
        compared.append(draft and draft.name)
        return draft is None  # a draft passes, a final compared with it is found faulty

    monkeypatch.setattr(df, "_unfinished", lambda _: [])
    monkeypatch.setattr(df, "ready", lambda _: dict(props))
    monkeypatch.setattr(df.subprocess, "run", lambda cmd, **_: Path(cmd[5]).write_bytes(b""))
    monkeypatch.setattr(df, "qa", seen)
    df.render(c)
    props.update(cover={"title": "Another cover, the same video"}, madeFrom="b2")
    with pytest.raises(SystemExit, match="QA failed"):
        df.render(c, final=True)
    props["shots"] = ["another"]
    monkeypatch.setattr(df, "cover", lambda *_: None)
    monkeypatch.setattr(df, "description", lambda *_: None)
    df.render(c, final=True)
    assert compared == [None, "draft.mp4", None]


def test_a_filmed_picture_that_stands_under_moving_words_is_found(tmp_path, monkeypatch):
    """2026-12-28: the player stopped a slowed clip for six seconds; the captions went on, so the whole frame never stood still."""
    def film(name, moves, words=True):  # the picture above moves or not, the "words" below always do
        noise = "geq=lum='mod(X*7+Y*3+N*40\\,255)':cb=128:cr=128"
        top = f"color=gray:s=270x360:r=30:d=4,{noise if moves else noise.replace('N*40', '0')}"
        df._ffmpeg("-f", "lavfi", "-i", top, "-f", "lavfi", "-i", f"color=gray:s=270x120:r=30:d=4,{noise if words else noise.replace('N*40', '0')}",
            "-filter_complex", "[0][1]vstack", "-pix_fmt", "yuv420p", tmp_path / name)
        return tmp_path / name

    monkeypatch.setattr(df, "STUDIO", tmp_path)
    (tmp_path / "public").mkdir()
    film("public/clip.mp4", True)
    film("public/photo.mp4", False, words=False)
    shot = {"id": "a", "kind": "footage", "start": 0, "end": 4, "p": {"clip": "clip.mp4", "full": True}}
    assert df.standing(film("good.mp4", True), [shot], True) == []
    stands = film("stands.mp4", False)
    assert [x.split()[0] for x in df.standing(stands, [shot], True)] == ["a"]
    assert df.standing(stands, [{**shot, "p": {**shot["p"], "clip": "photo.mp4"}}], True) == [], "a photo may stand"
    assert df.standing(stands, [{**shot, "kind": "say"}], True) == [], "drawn scenes are not footage"


def test_a_corrected_letter_makes_the_captions_again(make, monkeypatch, tmp_path):
    """2026-12-28: «Йена» was corrected in captions.py, and the Short was rendered with the old «Ена»."""
    c = own_short(make).main
    before = df._made_from(c)
    (tmp_path / "letters.py").write_text("another table of letters", encoding="utf-8")
    monkeypatch.setattr(df, "LETTERS", tmp_path / "letters.py")
    assert df._made_from(c) != before


def test_a_slowed_clip_is_asked_for_from_its_own_beginning():
    """The player clamps a frame to what its sequence has left: late in a video a later second of a clip stood still (2026-12-28)."""
    code = (df.STUDIO / "src/docfilm/scenes/footage.tsx").read_text(encoding="utf-8")
    assert "<Freeze frame={moment - first}><Video {...own} trimBefore={first} />" in code


def test_the_voices_text_is_latin_in_every_project(make):
    line = {"id": "a", "kind": "say", "title": "Тош нега пайдо бўлади?", "narration": "Тош нега пайдо бўлади?"}
    bad = "\n".join(df.spec_problems(make("c", [line, CALL], project=CYRILLIC)))
    assert "shot a: Cyrillic in the narration" in bad
    good = "\n".join(df.spec_problems(make("c", [{**line, "narration": "Tosh nega paydo bo'ladi?"}, CALL], project=CYRILLIC)))
    assert "Cyrillic in the narration" not in good


def test_a_4k_render_opens_fewer_tabs_than_a_draft(make, monkeypatch):
    """2026-12-25: seven tabs at 4K filled 8 GB. The render took three times as long as with three, and in 16 frames the filmed
    picture was an old one or missing."""
    c, tabs = own_short(make).main, []

    def remotion(cmd, **_):
        tabs.extend(int(x.split("=")[1]) for x in cmd if x.startswith("--concurrency="))
        Path(cmd[5]).write_bytes(b"")

    monkeypatch.setattr(df, "_unfinished", lambda _: [])
    monkeypatch.setattr(df, "ready", lambda _: {"estimated": False, "audio": None, "music": None})
    monkeypatch.setattr(df.subprocess, "run", remotion)
    monkeypatch.setattr(df, "qa", lambda *_: False)
    for final in (False, True):
        with pytest.raises(SystemExit, match="QA failed"):
            df.render(c, final)
    assert tabs == [4, 3]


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


def test_a_filmed_persons_voice_keeps_its_speed_and_loudness_beside_the_narrator(tmp_path):
    """The narrator's takes are 24 kHz, a person's 48 kHz: laid on one track unconverted, the doctor spoke at half speed,
    an octave lower and over the next line (2026-12-25)."""
    import numpy as np
    import soundfile as sf

    def tone(name, sr, hz, amp, sec=2.0):
        sf.write(str(tmp_path / name), (amp * np.sin(2 * np.pi * hz * np.arange(int(sec * sr)) / sr)).astype(np.float32), sr)
        return tmp_path / name

    narrator, doctor, out = tone("n.wav", 24000, 300, 0.3), tone("d.wav", 48000, 220, 0.1), tmp_path / "vocals.wav"
    df._place([(0.0, 2.0, narrator), (3.0, 2.0, doctor)], 8.0, out, guests={doctor})
    x, sr = sf.read(str(out))
    assert len(x) / sr == pytest.approx(8.02, abs=0.01)
    said = x[int(3.2 * sr):int(4.8 * sr)]
    assert np.argmax(np.abs(np.fft.rfft(said))) * sr / len(said) == pytest.approx(220, abs=1), "the pitch is the person's own"
    assert np.abs(x[int(5.1 * sr):]).max() < 1e-3, "and the sentence ends where it ended"
    rms = lambda a: float(np.sqrt(np.mean(a ** 2)))  # noqa: E731
    assert rms(said) == pytest.approx(rms(x[int(0.2 * sr):int(1.8 * sr)]), rel=0.05), "as loud as the narrator"
