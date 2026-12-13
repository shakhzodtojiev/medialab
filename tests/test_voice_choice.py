"""Per-video voice choice (engine + voice) for DocFilm and viral videos. No credits, no model weights:
every engine here is a fake that writes a short tone and the QC report a real engine would."""
import json

import numpy as np
import pytest

sf = pytest.importorskip("soundfile")

from src.voice.tts.choice import FARRUH, VoiceChoice, choice_block  # noqa: E402

RUSTAMJON = "Mr8H1TFJYJ6b9qiOCDfH"
DEFAULT = {"engine": "elevenlabs", "voice": FARRUH}


@pytest.fixture(autouse=True)
def _clean_settings(tmp_path, monkeypatch):
    monkeypatch.setenv("MEDIALAB_MODELS_CONFIG", str(tmp_path / "no_models.json"))  # built-in defaults only
    for k in ("MEDIALAB_TTS_ENGINE", "MEDIALAB_TTS_VOICE", "MEDIALAB_TTS_MODEL"):
        monkeypatch.delenv(k, raising=False)


# ---------------------------------------------------------------- resolution

def test_default_is_elevenlabs_farruh_in_the_films_folder():
    ch = VoiceChoice.from_spec({}, DEFAULT)
    assert (ch.engine, ch.voice_id, ch.voice, ch.folder) == ("elevenlabs", FARRUH, "farruh", "elevenlabs_farruh")


def test_older_voice_key_keeps_its_take_folder():
    ch = VoiceChoice.from_spec({"voice": RUSTAMJON}, DEFAULT)
    assert ch.engine == "elevenlabs" and ch.folder == f"elevenlabs_{RUSTAMJON[:8]}"


def test_tts_block_alias_and_other_engine():
    assert VoiceChoice.from_spec({"tts": {"engine": "elevenlabs", "voice": "rustamjon"}}, DEFAULT).voice_id == RUSTAMJON
    vl = VoiceChoice.from_spec({"tts": {"engine": "voicelab", "voice": "amir"}}, DEFAULT)
    assert vl.kind == "cloud" and vl.voice_id.startswith("voice_") and vl.folder == "tts_voicelab_amir"


def test_flag_for_another_engine_drops_the_specs_voice():
    spec = {"tts": {"engine": "elevenlabs", "voice": "rustamjon"}}
    assert choice_block(spec, DEFAULT, engine="voicelab") == {"engine": "voicelab"}
    assert choice_block(spec, DEFAULT, voice="farruh") == {"engine": "elevenlabs", "voice": "farruh"}
    assert VoiceChoice.from_spec(spec, DEFAULT, engine="voicelab").voice == "amir"  # the engine's own default


def test_local_engine_needs_a_speaker_and_keeps_it_apart():
    with pytest.raises(ValueError, match="speaker"):
        VoiceChoice.from_spec({"tts": {"engine": "navoiy"}}, DEFAULT)
    a = VoiceChoice.from_spec({"tts": {"engine": "navoiy", "speaker": "Nurli Media"}}, DEFAULT)
    b = VoiceChoice.from_spec({"tts": {"engine": "navoiy", "speaker": "najot_nur"}}, DEFAULT)
    assert a.kind == "local" and a.voice_id is None
    assert (a.folder, b.folder) == ("navoiy_nurli_media", "navoiy_najot_nur")
    assert a.block() == {"engine": "navoiy", "speaker": "Nurli Media"}


def test_unknown_engine_is_refused():
    with pytest.raises(ValueError, match="Unknown TTS engine"):
        VoiceChoice.from_spec({"tts": {"engine": "nope"}}, DEFAULT)


# ---------------------------------------------------------------- fake engine

class FakeEngine:
    chars_used = 0

    def _cost(self, text):
        return len(text)


def _fake_synth(calls):
    def synth(self, eng, text, out, *, previous_text=None, next_text=None, ref=(None, "")):
        calls.append((self.engine, text, previous_text, next_text))
        sr = 24000
        n = int(sr * (0.5 + 0.02 * len(text)))
        sf.write(str(out), (0.1 * np.sin(np.arange(n) * 2 * np.pi * 220 / sr)).astype(np.float32), sr)
        out.with_suffix(".qc.json").write_text(json.dumps({
            "engine": self.engine, "voice_id": self.voice_id, "text": text,
            "chosen_penalty": 0.0, "takes": [{"penalty": 0.0, "cer": 0.0, "missing_words": []}]}))
    return synth


@pytest.fixture
def fake_tts(monkeypatch):
    calls = []
    monkeypatch.setattr(VoiceChoice, "make_engine", lambda self, **kw: FakeEngine())
    monkeypatch.setattr(VoiceChoice, "credits_left", lambda self: None)
    monkeypatch.setattr(VoiceChoice, "synthesize", _fake_synth(calls))
    return calls


# ---------------------------------------------------------------- DocFilm

def _film(root, name, **extra):
    d = root / "data" / "jobs" / name
    d.mkdir(parents=True)
    shots = {"name": name, "fps": 25, "chapters": [], "shots": [
        {"id": 1, "chapter": "a", "kind": "title", "narration": "Salom, bu birinchi gap."},
        {"id": 2, "chapter": "a", "kind": "title", "narration": "Bu ikkinchi gap."}], **extra}
    (d / "shots.json").write_text(json.dumps(shots, ensure_ascii=False))
    return d


@pytest.fixture
def film_root(tmp_path, monkeypatch):
    import src.films.clinic_card as cc
    import src.films.docfilm as df

    monkeypatch.setattr(df, "ROOT", tmp_path)
    monkeypatch.setattr(df, "STUDIO", tmp_path / "studio")
    monkeypatch.setattr(cc, "LINES", [{"id": "wish", "text": "Kuningiz xayrli o'tsin!"}])
    return tmp_path


def test_docfilm_voices_with_the_films_own_engine(film_root, fake_tts):
    import src.films.docfilm as df

    _film(film_root, "f1", tts={"engine": "voicelab", "voice": "jasur"})
    job = df.Job("f1")
    assert job.audio.name == "tts_voicelab_jasur"
    assert job.card.name == "tts_voicelab_jasur"  # the clinic card in the same voice
    df.voice(job, set())
    assert [c[0] for c in fake_tts] == ["voicelab"] * 3
    assert fake_tts[0][3] == "Bu ikkinchi gap."  # neighbour sentence passed on
    takes = json.loads(job.takes.read_text())
    assert set(takes) == {"1", "2"} and all(v > 0.5 for v in takes.values())

    fake_tts.clear()
    df.voice(df.Job("f1"), set())  # unchanged text: nothing voiced again
    assert fake_tts == []
    df.voice(df.Job("f1", voice="amir"), set())  # another voice: its own folder, voiced anew
    assert len(fake_tts) == 3 and (film_root / "data/jobs/f1/audio/tts_voicelab_amir/1.wav").exists()


def test_docfilm_reuses_only_the_same_voice_from_other_films(film_root, fake_tts, monkeypatch):
    import src.films.docfilm as df

    _film(film_root, "a", tts={"engine": "navoiy", "speaker": "s1"})
    _film(film_root, "b", tts={"engine": "navoiy", "speaker": "s1"})
    _film(film_root, "c", tts={"engine": "navoiy", "speaker": "s2"})
    (film_root / "ref.wav").write_bytes(b"x")
    monkeypatch.setattr(VoiceChoice, "reference", lambda self: (film_root / "ref.wav", ""))
    df.voice(df.Job("a"), set())
    assert len(fake_tts) == 3  # two shots + the clinic card line
    df.voice(df.Job("b"), set())  # same speaker: every line copied from film a, 0 new takes
    assert len(fake_tts) == 3
    df.voice(df.Job("c"), set())  # another speaker's clone is never reused
    assert len(fake_tts) == 6


def test_docfilm_tts_command_pins_the_choice(film_root, capsys):
    import src.films.docfilm as df

    _film(film_root, "f2", voice=RUSTAMJON)
    df.tts(df.Job("f2", engine="voicelab", voice="amir"), save=True)
    saved = json.loads((film_root / "data/jobs/f2/shots.json").read_text())
    assert saved["tts"] == {"engine": "voicelab", "voice": "amir"} and "voice" not in saved
    assert df.Job("f2").audio.name == "tts_voicelab_amir"
    assert "voicelab" in capsys.readouterr().out


# ---------------------------------------------------------------- viral

def test_viral_estimate_matches_timing_ts():
    from src.films.viral_voice import estimate

    assert estimate({"type": "cta"}) == 6
    assert estimate({"type": "versus", "rows": [{}, {}]}) == pytest.approx(6.6)
    assert estimate({"type": "point", "say": "bir ikki uch"}) == pytest.approx(2.8)
    assert estimate({"type": "hook", "say": " ".join(["so'z"] * 10)}) == pytest.approx(4.8)


def test_viral_plan_fits_the_voice_but_never_cuts_the_look():
    from src.films.viral_voice import BREATH, LEAD, plan

    beats = [{"type": "hook", "say": "a b"}, {"type": "quiz", "say": "x"}, {"type": "cta", "dur": 7}]
    t = plan(beats, {0: 5.0, 1: 1.0}, fps=30)
    assert t[0] == {"start": 0.0, "dur": round(LEAD + 5.0 + BREATH, 2)}
    assert t[1]["dur"] == 4.5  # the quiz card needs longer than its short line
    assert t[2]["dur"] == 7 and t[2]["start"] == pytest.approx((round(t[0]["dur"] * 30) + round(4.5 * 30)) / 30)


def test_viral_voice_step_fills_dur_and_audio(tmp_path, monkeypatch, fake_tts):
    import shutil

    import src.films.viral_voice as vv

    if not shutil.which("ffmpeg"):
        pytest.skip("ffmpeg not installed")
    monkeypatch.setattr(vv, "ROOT", tmp_path)
    monkeypatch.setattr(vv, "STUDIO", tmp_path / "studio")
    spec = tmp_path / "studio/public/viral/demo.json"
    spec.parent.mkdir(parents=True)
    spec.write_text(json.dumps({"style": "neon", "title": "T", "cover": {"lines": ["A"]}, "beats": [
        {"type": "hook", "say": "Buyrakda tosh bormi?"},
        {"type": "point", "n": 3, "say": "Ko'p suv iching."},
        {"type": "cta"}]}, ensure_ascii=False))

    assert vv.run(str(spec), set(), dry=True, engine="voicelab", voice="jasur")["todo"] == [0, 1]
    assert fake_tts == []  # dry run voices nothing
    vv.run(str(spec), set(), engine="voicelab", voice="jasur")
    out = json.loads(spec.read_text())
    assert out["tts"] == {"engine": "voicelab", "voice": "jasur"}
    assert out["audio"] == "viral/audio/demo.m4a" and (tmp_path / "studio/public/viral/audio/demo.m4a").exists()
    assert all(b["dur"] > 0 for b in out["beats"]) and out["beats"][2]["dur"] == 6
    assert (tmp_path / "data/jobs/viral_demo/audio/tts_voicelab_jasur/00_hook.wav").exists()
    assert spec.with_suffix(".json.bak").exists()

    fake_tts.clear()
    vv.run(str(spec), set())  # the pinned voice, unchanged text: nothing voiced again
    assert fake_tts == []
    vv.run(str(spec), {1})
    assert [c[1] for c in fake_tts] == ["Ko'p suv iching."]
