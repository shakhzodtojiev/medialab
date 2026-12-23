"""DocFilm: the kit stays reusable, one shots.json drives a film and its Shorts, the project decides script, clinic
branding and folders."""
import json
import re
import subprocess
from pathlib import Path

import pytest

import src.films.docfilm as df

ROOT = Path(__file__).resolve().parents[1]
SAMPLER = ROOT / "templates" / "youtube" / "sampler.json"
QUESTION = {"id": "a", "kind": "question", "narration": "Tosh o'zi tushadimi?", "p": {"text": "?"}}
CALL = {"id": "call", "kind": "clinicCall", "narration": "Qo'ng'iroq qiling."}


@pytest.fixture
def film(tmp_path, monkeypatch):
    """film(name, shots, **keys) writes data/jobs/<name>/shots.json in a scratch repo and returns its Job."""
    monkeypatch.setattr(df, "ROOT", tmp_path)
    monkeypatch.setattr(df, "STUDIO", tmp_path / "studio")
    monkeypatch.setattr(df, "WORK", tmp_path / "work")
    monkeypatch.setattr(df, "OUTPUT", tmp_path / "out")

    def make(name: str, shots: list, **keys) -> df.Job:
        spec = {"name": name, "title": "Film", "project": "yangizamonurologiya", "fps": 25, "chapters": [], "shots": shots, **keys}
        d = tmp_path / "data" / "jobs" / name
        d.mkdir(parents=True, exist_ok=True)
        (d / "shots.json").write_text(json.dumps(spec, ensure_ascii=False), encoding="utf-8")
        return df.Job(name)

    return make


def test_catalogue_lists_every_kind():
    cat = (df.KIT / "CATALOG.md").read_text(encoding="utf-8")
    assert df.kinds() == set(re.findall(r"^\| (\w+) \|", cat, re.M)) - {"kind"}


def test_the_sample_film_passes_every_check(film):
    """templates/youtube/sampler.json is the worked example new films are copied from."""
    spec = json.loads(SAMPLER.read_text(encoding="utf-8"))
    assert spec["cover"]["lines"] and spec["reels"], "shows a cover and a Short"
    assert df.check(film(**spec))


def test_composition_registered():
    assert 'id="DocFilm"' in (ROOT / "studio/src/Root.tsx").read_text(encoding="utf-8")


def test_chapter_numeral_matches_spoken_ordinal():
    from src.films.docfilm import chapter_number_mismatches

    good = [{"id": "k0", "kind": "chapter", "narration": "Bu videoda avval kasallik.", "p": {"name": "X"}},
            {"id": 4, "kind": "chapter", "narration": "Birinchi usul — ochiq operatsiya.", "p": {"num": "I"}}]
    assert chapter_number_mismatches(good) == []
    bad = [{"id": "k0", "kind": "chapter", "narration": "Bu videoda avval kasallik.", "p": {"num": "I"}},
           {"id": 4, "kind": "chapter", "narration": "Birinchi usul — ochiq operatsiya.", "p": {"num": "II"}}]
    assert [b[0] for b in chapter_number_mismatches(bad)] == ["k0", "4"]


def test_to_cyr_keeps_urls_numerals_and_maps_brands():
    """Owner 2026-12-11: titles, names and YouTube texts in Cyrillic; links, phones and chapter numerals stay."""
    from src.films.docfilm import to_cyr

    assert to_cyr("III · Xolep (HoLEP)") == "III · ХОЛЕП"
    assert to_cyr("Qo'ng'iroq qiling va konsultatsiyaga yoziling.") == "Қўнғироқ қилинг ва консультацияга ёзилинг."
    assert to_cyr("Veb sahifamiz: https://yangizamon.uz") == "Веб саҳифамиз: https://yangizamon.uz"
    assert to_cyr("📱 +99899 504 03 03") == "📱 +99899 504 03 03"
    assert to_cyr("MiLEP Navoiy") == "МИЛЕП Навоий"
    assert to_cyr("простата аденомаси") == "простата аденомаси"


def test_caption_chunks_cover_the_take_in_order():
    """Reel captions: Cyrillic, ≤ 3 words, inside the speech span, in time order."""
    from src.films.docfilm import _caption_chunks

    chunks = _caption_chunks("Kechasi uyqudan turib, yana hojatga borasizmi?", 1.0, 4.0)
    words = [w["w"] for c in chunks for w in c["words"]]
    assert words == ["Кечаси", "уйқудан", "туриб,", "яна", "ҳожатга", "борасизми?"]
    assert all(len(c["words"]) <= 3 for c in chunks)
    assert chunks[0]["start"] == 1.0 and abs(chunks[-1]["end"] - 4.0) < 1e-6
    starts = [w["s"] for c in chunks for w in c["words"]]
    assert starts == sorted(starts)


def test_caption_chunks_follow_exact_word_timing():
    """A Short's final: each word lights up when the voice says it (forced alignment), dashes stay out of the caption."""
    from src.films.docfilm import _caption_chunks

    exact = [("Og'riq", 1.0, 1.4), ("o'tdi —", 1.5, 1.9), ("demak,", 2.6, 3.0), ("tosh", 3.1, 3.3), ("tushdi.", 3.4, 3.9)]
    chunks = _caption_chunks("Og'riq o'tdi — demak, tosh tushdi.", 1.0, 3.9, latin=True, exact=exact)
    words = [(w["w"], w["s"]) for c in chunks for w in c["words"]]
    assert words == [("Og‘riq", 1.0), ("o‘tdi", 1.5), ("demak,", 2.6), ("tosh", 3.1), ("tushdi.", 3.4)]


def catch_render(monkeypatch) -> dict:
    """reel() without Remotion: what it would render."""
    seen = {}
    monkeypatch.setattr(df, "_reel_render", lambda job, props, final, stills, silent, out: seen.update(props=props, silent=silent, out=out))
    return seen


def test_silent_reel_estimates_timing_without_audio(film, monkeypatch):
    """A Short is reviewed silent: no takes -> estimated speech, no audio, --final refused."""
    job = film("short_x", [QUESTION, CALL], reels=[{"name": "s", "title": "Tosh", "shots": ["a", "call"], "endPill": "X"}])
    seen = catch_render(monkeypatch)
    df.reel(job, "s")
    props = seen["props"]
    assert seen["silent"] and props["audio"] is None
    assert [s["id"] for s in props["shots"]] == ["a", "call"]
    assert props["shots"][0]["captions"] and props["shots"][1]["captions"] == []
    assert props["shots"][1]["start"] == props["shots"][0]["end"] and props["durationSec"] == props["shots"][1]["end"]
    with pytest.raises(SystemExit):
        df.reel(job, "s", final=True)


def test_shorts_reuse_film_lines_and_voice_their_own(film, monkeypatch, tmp_path):
    """Several Shorts per film (`reels`): film lines + a Short's own hook; the hook is voiced with the film's takes but
    never enters the film; a missing take keeps the Short silent; each Short has its own props and folder."""
    hook = {"id": "hk", "kind": "question", "narration": "Bilasizmi?", "p": {"text": "?"}}
    job = film("film_y", [QUESTION, CALL], title="Film Y",
               reels=[{"name": "size", "title": "Tosh o'zi tushadimi?", "style": "notebook", "shots": ["hk", "a", "call"], "lines": [hook]}])
    assert [s["id"] for s in job.shots] == ["a", "call"] and [s["id"] for s in job.lines] == ["a", "call", "hk"]
    assert [k for k, _, _ in df._items(job) if not k.startswith("card_")] == ["a", "call", "hk"]
    job.takes.write_text(json.dumps({"a": 1.2, "call": 2.0}), encoding="utf-8")  # the hook not voiced yet
    seen = catch_render(monkeypatch)
    df.reel(job, "size")
    assert seen["silent"] and [s["id"] for s in seen["props"]["shots"]] == ["hk", "a", "call"]
    assert seen["props"]["style"] == "notebook" and job.style == "golden"  # a Short's own look, the film keeps its own
    out = seen["out"]
    assert out.props.name == "reel_size_props.json" and out.work == tmp_path / "work" / "film_y" / "reels" / "size"
    # every Short of a project lands in the project's own `shorts` folder (owner, 2026-12-24)
    assert out.folder == tmp_path / "out" / "yangizamonurologiya" / "shorts" / "Tosh o'zi tushadimi?"
    assert out.text == job.dir / "shorts" / "Tosh o'zi tushadimi?.txt"
    with pytest.raises(SystemExit):
        df.reel(job, "size", final=True)
    with pytest.raises(SystemExit, match="size"):
        df.reel(job, "nope")


def test_check_stops_a_short_that_frames_one_object_two_ways(film):
    """Neighbouring shots of the same object dissolve into each other in a Short: a different zoom/dx/dy there shows
    the object twice (2026-12-23: 0.66 -> 0.8 doubled the urinary tract)."""
    shots = [QUESTION, {"id": "b", "kind": "question", "narration": "Tosh qayerda?", "p": {"text": "?"}}, CALL]
    reel = {"name": "z", "title": "Tosh", "endPill": "X", "zoom": 0.66, "shots": ["a", "b", "call"], "override": {"b": {"zoom": 0.8}}}
    assert not df.check(film("film_z", shots, reels=[reel]))
    reel["override"] = {"a": {"zoom": 0.63, "dx": 32}, "b": {"zoom": 0.63, "dx": 32}}
    assert df.check(film("film_z", shots, reels=[reel]))


# ---------------------------------------------------------------- the project decides

@pytest.mark.parametrize("project,script,logo", [("yangizamonurologiya", "latin", "brand/logo_latin.png"),
                                                 ("prostataadenomasi", "cyrillic", "brand/logo_cyrillic.png"),
                                                 ("shakhzodtojiev", "latin", None), ("tizimmuhandisi", "latin", None)])
def test_project_decides_script_logo_and_clinic(film, monkeypatch, project, script, logo):
    job = film("f", [QUESTION], project=project, reels=[{"name": "s", "title": "S", "shots": ["a"]}])
    seen = catch_render(monkeypatch)
    df.reel(job, "s")
    for props in (df.timing(job), seen["props"]):
        assert (props["script"], props["logo"], props["clinic"]) == (script, logo, project not in ("shakhzodtojiev", "tizimmuhandisi"))


def test_a_film_needs_its_project_and_cannot_contradict_it(film):
    with pytest.raises(SystemExit, match="shots.json.*yangizamonurologiya"):
        film("f", [QUESTION], project=None)
    with pytest.raises(SystemExit, match="script"):
        film("f", [QUESTION], project="prostataadenomasi", script="latin")


def test_a_film_lands_in_its_projects_folder(film, tmp_path):
    job = film("f", [QUESTION], title="Tosh", description="Matn", tags=["tosh"])
    df.timing(job)
    df.description(job)
    assert (tmp_path / "out" / "yangizamonurologiya" / "Tosh" / "Tosh.txt").read_text(encoding="utf-8").startswith("SARLAVHA:\nTosh\n")


def test_check_stops_the_other_script_on_the_screen(film):
    good = {**QUESTION, "title": "TOSH", "p": {"text": "TOSH?", "tone": "bad"}}
    assert df.check(film("f", [good]))
    for bad in ({**good, "title": "ТОШ"}, {**good, "p": {"text": "ТОШ?"}}):
        assert not df.check(film("f", [bad]))
    assert not df.check(film("f", [good], title="Тош")), "the title names the files"
    assert not df.check(film("f", [good], cover={"lines": ["ТОШ"]}))
    assert not df.check(film("f", [good], project="prostataadenomasi", title="Тош")), "a Cyrillic project, a Latin headline"


def test_check_wants_short_exact_titles(film):
    """Owner, 2026-12-24: «Buyrak toshi va siydik rangi», without « — qancha suv ichish kerak»."""
    reel = {"name": "s", "title": "Tosh", "endPill": "X", "shots": ["a", "call"]}
    assert df.check(film("f", [QUESTION, CALL], reels=[reel]))
    assert not df.check(film("f", [QUESTION, CALL], reels=[reel], title="Tosh — davolash"))
    assert not df.check(film("f", [QUESTION, CALL], reels=[{**reel, "title": "Tosh — davolash"}]))


def test_check_keeps_the_clinic_out_of_the_other_projects(film):
    assert df.check(film("f", [QUESTION], project="shakhzodtojiev", reels=[{"name": "s", "title": "S", "shots": ["a"]}]))
    assert not df.check(film("f", [QUESTION, CALL], project="shakhzodtojiev"))
    assert not df.check(film("f", [QUESTION, CALL], reels=[{"name": "s", "title": "S", "endPill": "X", "shots": ["a"]}])), "a clinic Short ends on the call"
    assert not df.check(film("f", [QUESTION, CALL], reels=[{"name": "s", "title": "S", "shots": ["a", "call"]}])), "and says what for (endPill)"


def test_outside_the_clinic_projects_a_voice_must_be_chosen(film):
    """Farruh is the clinic's voice: other projects never get it by default, and nothing is voiced without a choice."""
    assert film("f", [QUESTION]).voice_id == df.FARRUH
    job = film("f", [QUESTION], project="tizimmuhandisi")
    assert job.voice_id is None and [k for k, _, _ in df._items(job)] == ["a"], "no clinic card to voice"
    with pytest.raises(SystemExit, match="voice"):
        df.voice(job, set())


def test_outside_the_clinic_projects_a_film_ends_with_its_last_shot(film):
    import numpy as np
    import soundfile as sf

    job = film("f", [QUESTION, {**QUESTION, "id": "b"}], project="shakhzodtojiev", voice="someone", music=False)
    job.audio.mkdir(parents=True)
    for k in ("a", "b"):
        sf.write(str(job.audio / f"{k}.wav"), 0.2 * np.sin(np.arange(48000) * 0.05), 48000)
    job.takes.write_text(json.dumps({"a": 1.0, "b": 1.0}), encoding="utf-8")
    job.public.mkdir(parents=True)
    df.mix(job)
    props = json.loads(job.props.read_text(encoding="utf-8"))
    sec = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(job.public / "audio.m4a")],
                               capture_output=True, text=True, check=True).stdout)
    assert "clinicTiming" not in props and abs(sec - props["durationSec"]) < 0.1


# ---------------------------------------------------------------- cleaning up

def job_files(job) -> tuple[list, list]:
    keep = [job.dir / "shots.json", job.dir / "RESEARCH.md", job.takes, job.audio / "a0.wav", job.audio / "a0.qc.json",
            job.props, job.public / "audio.m4a"]
    gone = [job.work / "draft_1080p.mp4", job.work / "stills_0.5" / "a0.png", job.audio / "master.wav",
            job.audio / "vocals.wav", job.audio / "score.wav", job.dir / "voice_test" / "Farruh.wav"]
    for p in keep + gone:
        p.parent.mkdir(parents=True, exist_ok=True)
        p.exists() or p.write_bytes(b"x")
    return keep, gone


def test_clean_deletes_only_rebuildable_leftovers(film):
    """Drafts, stills, mix wavs and voice tests go; shots, texts, takes and studio props stay."""
    job = film("film_x", [])
    keep, gone = job_files(job)
    assert df.clean(job) == len(gone)
    assert all(p.exists() for p in keep) and not any(p.exists() for p in gone)
    assert not job.work.exists() and not (job.dir / "voice_test").exists()


def test_clean_finished_leaves_nothing_of_the_video_in_the_repo(film, tmp_path):
    """The owner said the video and its Shorts are finished: spec, texts, takes and props go too; other jobs, the shared
    clinic card and Downloads are never touched."""
    job, other = film("film_x", []), film("film_y", [])
    job_files(job), job_files(other)
    others = [other.dir / "shots.json", job.card / "00_name.wav", tmp_path / "out" / "yangizamonurologiya" / "Film" / "Film.mp4"]
    for p in others[1:]:
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(b"x")
    df.clean(job, finished=True)
    assert not job.dir.exists() and not job.public.exists() and not job.work.exists()
    assert all(p.exists() for p in others)


def test_style_goes_into_the_props_and_unknown_styles_stop(film):
    assert film("s", [QUESTION]).style == "golden"
    assert df.timing(film("s", [QUESTION], style="atlas"))["style"] == "atlas"
    with pytest.raises(SystemExit, match="unknown style"):
        film("s", [QUESTION], style="neon")
