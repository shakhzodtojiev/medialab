"""Model-agnostic TTS layer: engine/voice resolution, settings, shared cloud QC loop, take reuse."""

from __future__ import annotations

import json

import numpy as np
import pytest
import soundfile as sf

from src.voice.tts import base as tts_base
from src.voice.tts import registry


@pytest.fixture(autouse=True)
def isolated_settings(tmp_path, monkeypatch):
    monkeypatch.setenv("MEDIALAB_MODELS_CONFIG", str(tmp_path / "models.json"))
    for var in ("MEDIALAB_TTS_ENGINE", "MEDIALAB_TTS_VOICE", "MEDIALAB_TTS_MODEL", "MEDIALAB_TARGET_SYL_RATE",
                "MEDIALAB_MODEL_TRANSCRIBER", "MEDIALAB_MODEL_SEPARATOR", "MEDIALAB_MODEL_UZBEK_ASR", "MEDIALAB_MODEL_ALIGNER"):
        monkeypatch.delenv(var, raising=False)
    yield tmp_path


# -- resolution ------------------------------------------------------------------------------

def test_default_engine_is_navoiy_and_all_engines_registered():
    assert registry.resolve_engine_name() == "navoiy"
    assert {"navoiy", "elevenlabs", "voicelab"} <= {e.name for e in registry.list_engines()}


def test_engine_precedence_explicit_env_project_settings(monkeypatch):
    registry.set_active_engine("voicelab")
    assert registry.resolve_engine_name() == "voicelab"
    assert registry.resolve_engine_name(project_engine="elevenlabs") == "elevenlabs"
    monkeypatch.setenv("MEDIALAB_TTS_ENGINE", "navoiy")
    assert registry.resolve_engine_name(project_engine="elevenlabs") == "navoiy"
    assert registry.resolve_engine_name("elevenlabs") == "elevenlabs"


def test_unknown_engine_is_rejected():
    with pytest.raises(ValueError, match="Unknown TTS engine"):
        registry.resolve_engine_name("bogus")


def test_voice_aliases_raw_ids_env_and_settings(monkeypatch):
    assert registry.resolve_voice("elevenlabs") == "9TwIsobDB8LwfbmaVTlt"  # default alias farruh
    assert registry.resolve_voice("elevenlabs", "Farruh") == "9TwIsobDB8LwfbmaVTlt"
    assert registry.resolve_voice("elevenlabs", "rawVoiceId123") == "rawVoiceId123"
    monkeypatch.setenv("MEDIALAB_TTS_VOICE", "abror")
    assert registry.resolve_voice("elevenlabs") == "nXdUXfIGcAbTyJ2kC04t"
    monkeypatch.delenv("MEDIALAB_TTS_VOICE")
    registry.add_voice_alias("voicelab", "Mynarrator", "voice_xyz")
    registry.set_active_engine("voicelab", voice="mynarrator")
    assert registry.resolve_voice("voicelab") == "voice_xyz"
    assert registry.resolve_voice("navoiy") is None  # cloning engine: no catalogue voice


def test_speaker_profile_voice_map_is_used(monkeypatch):
    from src.voice.speaker_manager import SpeakerProfile

    prof = SpeakerProfile(id="spk", name="Spk", audio_path="", voices={"elevenlabs": "fromSpeaker"})
    monkeypatch.setattr("src.voice.speaker_manager.SpeakerManager.get_speaker", classmethod(lambda cls, q=None: prof))
    assert registry.resolve_voice("elevenlabs", speaker="spk") == "fromSpeaker"
    assert SpeakerProfile.from_dict(prof.to_dict()).voices == {"elevenlabs": "fromSpeaker"}


def test_create_engines_with_settings_and_overrides(monkeypatch):
    el = registry.create_tts_engine("elevenlabs", voice="george")
    assert type(el).__name__ == "ElevenLabsTTSEngine"
    assert (el.voice_id, el.model_id, el.max_takes) == ("JBFqnCBsd6RMkjVDRZzb", "eleven_v4", 3)
    vl = registry.create_tts_engine("voicelab", model="lison")
    assert type(vl).__name__ == "VoiceLabTTSEngine" and vl.credits_per_char == 1.0
    assert registry.create_tts_engine("voicelab").credits_per_char == 1.5
    monkeypatch.setenv("MEDIALAB_TTS_MODEL", "eleven_turbo")
    assert registry.create_tts_engine("elevenlabs").model_id == "eleven_turbo"

    made = {}
    monkeypatch.setitem(registry._REGISTRY, "navoiy", registry.EngineSpec(
        name="navoiy", kind="local", description="stub", factory=lambda **kw: made.setdefault("e", object())))
    assert registry.create_tts_engine() is made["e"]


def test_takes_dirname_and_label():
    el = registry.create_tts_engine("elevenlabs", voice="farruh")
    assert registry.takes_dirname(el) == "tts_elevenlabs_farruh"
    assert registry.engine_label(el) == "elevenlabs:farruh"
    assert registry.takes_dirname(object()) == "navoiy"


def test_settings_persist_only_user_layer(isolated_settings):
    from src.core.model_settings import get_setting, load_settings

    registry.set_active_engine("elevenlabs", voice="farruh", model="eleven_v4")
    stored = json.loads((isolated_settings / "models.json").read_text())
    assert stored == {"tts": {"engine": "elevenlabs"}, "engines": {"elevenlabs": {"voice": "farruh", "model": "eleven_v4"}}}
    assert get_setting("engines.elevenlabs.voices.abror") == "nXdUXfIGcAbTyJ2kC04t"  # defaults still merged
    assert load_settings()["engines"]["voicelab"]["model"] == "lison-v2"


# -- take reuse ----------------------------------------------------------------------------

def test_take_matches_engine_voice_and_legacy_reports(tmp_path):
    rep = tmp_path / "a.qc.json"
    rep.write_text(json.dumps({"text": "Salom.", "engine": "elevenlabs", "voice_id": "v1"}))
    assert tts_base.take_matches(rep, "Salom.", "elevenlabs", "v1")
    assert not tts_base.take_matches(rep, "Salom.", "elevenlabs", "v2")
    assert not tts_base.take_matches(rep, "Salom.", "voicelab", "v1")
    assert not tts_base.take_matches(rep, "Boshqa.", "elevenlabs", "v1")
    rep.write_text(json.dumps({"text": "Salom."}))  # pre-registry Navoiy report
    assert tts_base.take_matches(rep, "Salom.", "navoiy")
    assert not tts_base.take_matches(rep, "Salom.", "elevenlabs", "v1")


# -- shared cloud QC loop ---------------------------------------------------------------------

class _FakeScore:
    def __init__(self, cer, missing=()):
        self.cer, self.missing_words, self.transcript = cer, list(missing), "fake"


class _FakeCloud(tts_base.CloudTTSEngine):
    name = "fakecloud"

    def __init__(self, cers, **kw):
        super().__init__(voice_id="fv", model_id="fm", **kw)
        self.cers = list(cers)
        self.renders = 0

    def _render(self, text, output_path, *, attempt, seed, previous_text, next_text, speed):
        self.renders += 1
        sr = 16000
        t = np.arange(int(sr * 1.2)) / sr
        sf.write(str(output_path), (0.3 * np.sin(2 * np.pi * 180 * t)).astype(np.float32), sr)


@pytest.fixture
def fake_asr(monkeypatch):
    import src.voice.uzbek_asr as uz

    state = {"cers": []}

    class FakeASR:
        def score(self, audio, text, sr=16000):
            return _FakeScore(state["cers"].pop(0) if state["cers"] else 0.0)

    monkeypatch.setattr(uz, "UzbekASR", FakeASR)
    monkeypatch.setattr(uz, "find_unnatural_pauses", lambda *a, **k: [])
    monkeypatch.setattr(uz, "articulation_rate", lambda *a, **k: 5.75)
    return state


def test_cloud_qc_keeps_best_take_and_stops_on_clean(tmp_path, fake_asr):
    eng = _FakeCloud([], max_takes=3)
    fake_asr["cers"] = [0.20, 0.0]
    out, words, _, dur = eng.synthesize_with_qc("Bir ikki uch.", None, tmp_path / "s.wav")
    assert eng.renders == 2  # second take was clean -> no third take
    rep = json.loads(out.with_suffix(".qc.json").read_text())
    assert rep["engine"] == "fakecloud" and rep["voice_id"] == "fv" and rep["chosen_penalty"] == 0.0
    assert dur > 1.0 and [w.word for w in words]  # caption word timings provided
    assert not list(tmp_path.glob("*.take*.wav"))

    # same text + engine + voice: reused without any new render (no credits)
    eng.synthesize_with_qc("Bir ikki uch.", None, tmp_path / "s.wav")
    assert eng.renders == 2
    # another voice must not reuse it
    other = _FakeCloud([], max_takes=1)
    other.voice_id = "other"
    fake_asr["cers"] = [0.0]
    other.synthesize_with_qc("Bir ikki uch.", None, tmp_path / "s.wav")
    assert other.renders == 1


def test_cloud_credit_budget_and_reserve(tmp_path, fake_asr):
    eng = _FakeCloud([], max_takes=3, char_budget=30)
    eng.reserve = 15
    fake_asr["cers"] = [0.3, 0.3, 0.3]
    eng.synthesize_with_qc("Matn o'n besh b.", None, tmp_path / "a.wav")  # 15 chars
    assert eng.renders == 1  # a retry would eat the reserve kept for later segments
    with pytest.raises(tts_base.CreditBudgetExceeded):
        eng.synthesize("x" * 40, None, tmp_path / "b.wav")


def test_cloud_generate_all_segments_names_and_context(tmp_path, fake_asr):
    seen = []

    class Ctx(_FakeCloud):
        def _render(self, text, output_path, *, attempt, seed, previous_text, next_text, speed):
            seen.append((previous_text, next_text))
            super()._render(text, output_path, attempt=attempt, seed=seed, previous_text=previous_text,
                            next_text=next_text, speed=speed)

    eng = Ctx([], max_takes=1)
    segs = [{"start": 0.0, "end": 3.0, "text": "Birinchi."}, {"start": 3.0, "end": 6.0, "text": "Ikkinchi."}]
    res = eng.generate_all_segments(segs, None, tmp_path, file_prefix="seg")
    assert [p.name for _, _, p in res] == ["seg_0.wav", "seg_1.wav"]
    assert seen == [(None, "Ikkinchi."), ("Birinchi.", None)]


def test_the_voice_never_gets_cyrillic(tmp_path, fake_asr):
    """Owner, 2026-12-27: a voice model reads Cyrillic wrong, so every engine is given Latin, whoever calls it."""
    sent = []

    class Rec(_FakeCloud):
        def _render(self, text, output_path, *, attempt, seed, previous_text, next_text, speed):
            sent.append((previous_text, text, next_text))
            super()._render(text, output_path, attempt=attempt, seed=seed, previous_text=previous_text, next_text=next_text, speed=speed)

    assert tts_base.voice_text("Сийдик нега тўхтади?") == "Siydik nega to'xtadi?"
    assert tts_base.voice_text("МИЛЕПдан кейин ХОЛЕП") == "MiLEPdan keyin HoLEP"  # the names as the finished takes say them
    assert tts_base.voice_text("Bo'ldi, «MiLEP».") == "Bo'ldi, «MiLEP»." and tts_base.voice_text(None) is None  # Latin is not touched

    eng = Rec([], max_takes=1)
    eng.synthesize("Тош олинди.", None, tmp_path / "a.wav", previous_text="Ҳа.", next_text="Йўқ.")
    out, _, _, _ = eng.synthesize_with_qc("Тош олинди.", None, tmp_path / "b.wav")
    assert json.loads(out.with_suffix(".qc.json").read_text())["text"] == "Tosh olindi."
    eng.synthesize_with_qc("Tosh olindi.", None, tmp_path / "b.wav")  # the same words in Latin: the take is reused
    eng.generate_all_segments([{"start": 0, "end": 3, "text": "Биринчи."}, {"start": 3, "end": 6, "text": "Иккинчи."}], None, tmp_path)
    assert sent == [("Ha.", "Tosh olindi.", "Yo'q."), (None, "Tosh olindi.", None), (None, "Birinchi.", "Ikkinchi."), ("Birinchi.", "Ikkinchi.", None)]


# -- pipelines use whichever engine is selected ----------------------------------------------


def test_manifest_carries_model_choice(tmp_path):
    from src.core.manifest import JobManifest

    m = JobManifest(name="m", input_video="v.mp4", tts_engine="voicelab", tts_voice="amir")
    m.save(tmp_path / "m.json")
    m2 = JobManifest.load(tmp_path / "m.json")
    assert (m2.tts_engine, m2.tts_voice) == ("voicelab", "amir")


def test_cli_global_model_flags(monkeypatch):
    import os

    from src.cli import _apply_model_flags

    for var in ("MEDIALAB_TTS_ENGINE", "MEDIALAB_TTS_VOICE", "MEDIALAB_TTS_MODEL"):
        monkeypatch.setenv(var, "")  # recorded, so teardown removes what the CLI sets
    rest = _apply_model_flags(["animate", "sb.json", "--tts-engine", "elevenlabs", "--tts-voice=farruh", "--no-tts"])
    assert rest == ["animate", "sb.json", "--no-tts"]
    assert os.environ["MEDIALAB_TTS_ENGINE"] == "elevenlabs" and os.environ["MEDIALAB_TTS_VOICE"] == "farruh"
    assert registry.resolve_engine_name() == "elevenlabs"


# ── Non-TTS model slots and Navoiy checkpoint selection ─────────────────────────────

def test_model_slots_precedence(monkeypatch):
    from src.core.model_settings import MODEL_SLOTS, model_for, set_model

    assert model_for("transcriber") == MODEL_SLOTS["transcriber"]["default"]
    set_model("transcriber", "medium")
    assert model_for("transcriber") == "medium"
    monkeypatch.setenv("MEDIALAB_MODEL_TRANSCRIBER", "large-v3")
    assert model_for("transcriber") == "large-v3"
    assert model_for("transcriber", "tiny") == "tiny"
    monkeypatch.delenv("MEDIALAB_MODEL_TRANSCRIBER")
    set_model("transcriber", None)
    assert model_for("transcriber") == "small"
    with pytest.raises(ValueError):
        model_for("nope")


def test_slots_reach_the_code(monkeypatch, tmp_path):
    """Each slot is read where the model is loaded."""
    from src.core.model_settings import set_model
    from src.audio.vocal_separator import VocalSeparator

    set_model("separator", "htdemucs_ft")
    seen = {}

    def fake_run(cmd, label=""):
        seen["cmd"] = cmd
        raise RuntimeError("stop")

    monkeypatch.setattr("src.audio.vocal_separator.run_checked", fake_run)
    with pytest.raises(RuntimeError):
        VocalSeparator.separate(tmp_path / "a.wav", tmp_path)
    assert seen["cmd"][seen["cmd"].index("-n") + 1] == "htdemucs_ft"

    from src.voice.uzbek_asr import UzbekASR

    monkeypatch.setenv("MEDIALAB_MODEL_UZBEK_ASR", "some-org/whisper-uz")
    assert UzbekASR().model_ref == "some-org/whisper-uz"


def test_cli_use_model_flag(monkeypatch):
    from src.cli import _apply_model_flags

    monkeypatch.setenv("MEDIALAB_MODEL_ALIGNER", "")
    rest = _apply_model_flags(["--use-model", "aligner=small", "status"])
    assert rest == ["status"]
    import os

    assert os.environ["MEDIALAB_MODEL_ALIGNER"] == "small"


def test_navoiy_checkpoint_variant_keeps_takes_apart(monkeypatch):
    from src.voice.tts.registry import engine_label, navoiy_paths, resolve_identity, takes_dirname

    stock = resolve_identity("navoiy")
    assert takes_dirname(stock) == "navoiy" and engine_label(stock) == "navoiy"
    monkeypatch.setenv("MEDIALAB_TTS_MODEL", "pretrained_models/navoiy-tts/my_ft_v2.pt")
    ft = resolve_identity("navoiy")
    assert takes_dirname(ft) == "navoiy_my_ft_v2" and engine_label(ft) == "navoiy:my_ft_v2"
    monkeypatch.setenv("MEDIALAB_TTS_MODEL", "eleven_v4")  # cloud model id is ignored by Navoiy
    assert navoiy_paths()["checkpoint_path"] is None


def test_elevenlabs_reads_tur_as_a_word(monkeypatch, tmp_path):
    """In capitals it was spelled out letter by letter, "te-u-er" (2026-12-31); the subtitles need the capitals, so only what is
    sent changes. Other capitals stay."""
    from src.voice.tts import elevenlabs_engine as el

    sent = []

    def run(cmd, **_):
        sent.append(cmd)
        return type("R", (), {"returncode": 0, "stdout": b"x" * 2000, "stderr": b""})()

    monkeypatch.setattr(el.subprocess, "run", run)
    el.ElevenLabsTTSEngine()._render("Menga TUR, TURP yoki lazer? IBM.", tmp_path / "a.wav", attempt=0, seed=None,
                                     previous_text="TUR usuli.", next_text=None, speed=None)
    cmd = sent[0]
    assert cmd[cmd.index("--text") + 1] == "Menga tur, TURP yoki lazer? IBM."
    assert cmd[cmd.index("--previous-text") + 1] == "Tur usuli."
