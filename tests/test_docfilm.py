"""DocFilm kit stays reusable: every object kind is catalogued, every job uses only real kinds."""
import re
import unittest
from pathlib import Path

from src.films.docfilm import KIT, Job, kinds

ROOT = Path(__file__).resolve().parents[1]


class DocFilmKitTest(unittest.TestCase):
    def test_catalogue_lists_every_kind(self):
        cat = (KIT / "CATALOG.md").read_text(encoding="utf-8")
        listed = set(re.findall(r"^\| (\w+) \|", cat, re.M)) - {"kind"}
        self.assertEqual(kinds(), listed)

    def test_jobs_use_known_kinds_and_spoken_numbers(self):
        known = kinds()
        for shots in (ROOT / "data" / "jobs").glob("*/shots.json"):
            job = Job(shots.parent.name)
            for s in job.shots:
                self.assertIn(s["kind"], known, f"{shots.parent.name}: {s['id']}")
                self.assertNotRegex(s["narration"], r"\d", f"{shots.parent.name}: {s['id']}")

    def test_composition_registered(self):
        self.assertIn('id="DocFilm"', (ROOT / "studio/src/Root.tsx").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()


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


def test_silent_reel_estimates_timing_without_audio(tmp_path, monkeypatch):
    """A golden Short is reviewed silent: no takes -> estimated speech, no audio, --final refused."""
    import json

    import pytest

    import src.films.docfilm as df

    monkeypatch.setattr(df, "ROOT", tmp_path)
    monkeypatch.setattr(df, "STUDIO", tmp_path / "studio")
    monkeypatch.setattr(df, "WORK", tmp_path / "work")
    jd = tmp_path / "data" / "jobs" / "short_x"
    jd.mkdir(parents=True)
    shots = [{"id": "h", "kind": "question", "narration": "Kechasi yana hojatga borasizmi?", "p": {"text": "?"}},
             {"id": "call", "kind": "clinicCall", "narration": "Qo'ng'iroq qiling."}]
    (jd / "shots.json").write_text(json.dumps({"name": "short_x", "fps": 25, "shots": shots,
                                               "reel": {"shots": ["h", "call"], "endPill": "X"}}), encoding="utf-8")
    seen = {}
    monkeypatch.setattr(df, "_reel_render", lambda job, props, final, stills, silent, out=None: seen.update(props=props, silent=silent))
    df.reel(df.Job("short_x"), final=False)
    props = seen["props"]
    assert seen["silent"] and props["audio"] is None
    assert [s["id"] for s in props["shots"]] == ["h", "call"]
    assert props["shots"][0]["captions"] and props["shots"][1]["captions"] == []
    assert props["shots"][1]["start"] == props["shots"][0]["end"] and props["durationSec"] == props["shots"][1]["end"]
    with pytest.raises(SystemExit):
        df.reel(df.Job("short_x"), final=True)


def test_named_reels_reuse_film_lines_and_voice_their_own(tmp_path, monkeypatch):
    """Several Shorts per film (`reels`): film lines + a Short's own hook; the hook is voiced with the film's takes but
    never enters the film; a missing take keeps the Short silent; each Short has its own props and folder."""
    import json

    import pytest

    import src.films.docfilm as df

    monkeypatch.setattr(df, "ROOT", tmp_path)
    monkeypatch.setattr(df, "STUDIO", tmp_path / "studio")
    monkeypatch.setattr(df, "WORK", tmp_path / "work")
    monkeypatch.setattr(df, "OUTPUT", tmp_path / "out")
    jd = tmp_path / "data" / "jobs" / "film_y"
    jd.mkdir(parents=True)
    shots = [{"id": "a", "kind": "question", "narration": "Tosh o'zi tushadimi?", "p": {"text": "?"}},
             {"id": "call", "kind": "clinicCall", "narration": "Qo'ng'iroq qiling."}]
    reels = [{"name": "size", "title": "Tosh o'zi tushadimi?", "style": "notebook", "shots": ["hk", "a", "call"],
              "lines": [{"id": "hk", "kind": "question", "narration": "Bilasizmi?", "p": {"text": "?"}}]}]
    (jd / "shots.json").write_text(json.dumps({"name": "film_y", "title": "Film Y", "fps": 25, "script": "latin",
                                               "shots": shots, "reels": reels, "reel": {"shots": ["a", "call"]}}),
                                   encoding="utf-8")
    job = df.Job("film_y")
    assert [s["id"] for s in job.shots] == ["a", "call"] and [s["id"] for s in job.lines] == ["a", "call", "hk"]
    assert [k for k, _, _ in df._items(job) if not k.startswith("card_")] == ["a", "call", "hk"]
    (jd / "takes.json").write_text(json.dumps({"a": 1.2, "call": 2.0}), encoding="utf-8")  # the hook not voiced yet
    seen = {}
    monkeypatch.setattr(df, "_reel_render", lambda job, props, final, stills, silent, out=None: seen.update(props=props, silent=silent, out=out))
    df.reel(job, final=False, name="size")
    assert seen["silent"] and [s["id"] for s in seen["props"]["shots"]] == ["hk", "a", "call"]
    assert seen["props"]["style"] == "notebook" and job.style == "golden"  # a Short's own look, the film keeps its own
    out = seen["out"]
    assert out.props.name == "reel_size_props.json" and out.work == tmp_path / "work" / "film_y" / "reels" / "size"
    # Downloads: each Short in its own title folder right in the film folder, no shorts/ level (owner, 2026-12-23)
    assert out.folder == tmp_path / "out" / "Film Y" / "Tosh o'zi tushadimi?"
    assert df.ReelOut(job, None).folder == tmp_path / "out" / "Film Y" / "Film Y"  # the film's own reel: titled like the film
    assert out.text == tmp_path / "projects" / "Film Y" / "shorts" / "Tosh o'zi tushadimi?.txt"
    with pytest.raises(SystemExit):
        df.reel(job, final=True, name="size")
    with pytest.raises(SystemExit):
        df.reel(job, final=False, name="nope")


def test_check_stops_a_short_that_frames_one_object_two_ways(tmp_path, monkeypatch):
    """Neighbouring shots of the same object dissolve into each other in a Short: a different zoom/dx/dy there shows
    the object twice (kidney Short, 2026-12-23: colic h2 at 0.66 -> h3 at 0.8 doubled the urinary tract)."""
    import json

    import src.films.docfilm as df

    monkeypatch.setattr(df, "ROOT", tmp_path)
    monkeypatch.setattr(df, "STUDIO", tmp_path / "studio")
    monkeypatch.setattr(df, "WORK", tmp_path / "work")
    monkeypatch.setattr(df, "kinds", lambda: {"question", "clinicCall"})
    jd = tmp_path / "data" / "jobs" / "film_z"
    jd.mkdir(parents=True)
    shots = [{"id": "a", "kind": "question", "narration": "Tosh bormi?", "p": {"text": "?"}},
             {"id": "b", "kind": "question", "narration": "Tosh qayerda?", "p": {"text": "?"}},
             {"id": "call", "kind": "clinicCall", "narration": "Qo'ng'iroq qiling."}]

    def job_with(reel):
        (jd / "shots.json").write_text(json.dumps({"name": "film_z", "title": "Film Z", "fps": 25, "script": "latin",
                                                   "shots": shots, "reels": [reel]}), encoding="utf-8")
        return df.Job("film_z")

    reel = {"name": "z", "title": "Tosh", "zoom": 0.66, "shots": ["a", "b", "call"], "override": {"b": {"zoom": 0.8}}}
    assert not df.check(job_with(reel))
    reel["override"] = {"a": {"zoom": 0.63, "dx": 32}, "b": {"zoom": 0.63, "dx": 32}}
    assert df.check(job_with(reel))


def test_clean_deletes_only_rebuildable_leftovers(tmp_path, monkeypatch):
    """Project done: drafts, stills, mix wavs and voice tests go; shots, texts, takes and studio props stay."""
    import json

    import src.films.docfilm as df

    monkeypatch.setattr(df, "ROOT", tmp_path)
    monkeypatch.setattr(df, "STUDIO", tmp_path / "studio")
    monkeypatch.setattr(df, "WORK", tmp_path / "work")
    jd = tmp_path / "data" / "jobs" / "film_x"
    jd.mkdir(parents=True)
    (jd / "shots.json").write_text(json.dumps({"name": "film_x", "shots": []}), encoding="utf-8")
    job = df.Job("film_x")
    keep = [jd / "shots.json", jd / "RESEARCH.md", jd / "takes.json", job.audio / "a0.wav", job.audio / "a0.qc.json",
            job.props, job.public / "audio.m4a"]
    gone = [job.work / "draft_1080p.mp4", job.work / "stills_0.5" / "a0.png", job.audio / "master.wav",
            job.audio / "vocals.wav", job.audio / "score.wav", jd / "voice_test" / "Farruh.wav"]
    for p in keep + gone:
        p.parent.mkdir(parents=True, exist_ok=True)
        p.exists() or p.write_bytes(b"x")
    assert df.clean(job) == len(gone)
    assert all(p.exists() for p in keep)
    assert not job.work.exists() and not (jd / "voice_test").exists()
    assert not any(p.exists() for p in gone)


def test_style_goes_into_the_props_and_unknown_styles_stop(tmp_path, monkeypatch):
    import json

    import pytest

    import src.films.docfilm as df

    monkeypatch.setattr(df, "ROOT", tmp_path)
    monkeypatch.setattr(df, "STUDIO", tmp_path / "studio")
    monkeypatch.setattr(df, "WORK", tmp_path / "work")
    jd = tmp_path / "data" / "jobs" / "film_s"
    jd.mkdir(parents=True)
    base = {"name": "film_s", "fps": 25, "chapters": [], "shots": [{"id": "a", "kind": "question", "chapter": "", "era": "modern", "narration": "Salom.", "p": {}}]}
    (jd / "shots.json").write_text(json.dumps(base), encoding="utf-8")
    assert df.Job("film_s").style == "golden"
    (jd / "shots.json").write_text(json.dumps({**base, "style": "atlas"}), encoding="utf-8")
    assert df.timing(df.Job("film_s"))["style"] == "atlas"
    (jd / "shots.json").write_text(json.dumps({**base, "style": "neon"}), encoding="utf-8")
    with pytest.raises(SystemExit, match="unknown style"):
        df.Job("film_s")
