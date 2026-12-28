"""Tests for Uzbek ASR scoring helpers (no model download needed)."""

import numpy as np

from src.voice.uzbek_asr import (
    allowed_pause_count,
    error_rates,
    find_internal_pauses,
    find_unnatural_pauses,
    normalize_for_scoring,
    word_diff,
)

SR = 16000


def _tone(sec):
    t = np.arange(int(SR * sec)) / SR
    return 0.3 * np.sin(2 * np.pi * 220 * t)


def _speech_with_pauses(pauses):
    parts = [_tone(0.5)]
    for p in pauses:
        parts += [np.zeros(int(SR * p)), _tone(0.5)]
    return np.concatenate(parts)


def test_normalization_unifies_apostrophes_and_cyrillic():
    assert normalize_for_scoring("Soʻngra TOʻQIMA, oʻsadi!") == normalize_for_scoring("so'ngra to‘qima o’sadi")
    assert normalize_for_scoring("Қовуқ") == normalize_for_scoring("qovuq")


def test_error_rates_and_word_diff():
    ref = "Prostatani golmiy lazer bilan olish"
    assert error_rates(ref, "prostatani golmiy lazer bilan olish") == (0.0, 0.0)
    cer, wer = error_rates(ref, "prostatani gol milan olish")
    assert cer > 0.05 and wer >= 0.4
    missing, extra = word_diff(ref, "prostatani gol milan olish")
    assert "golmiy" in missing and "lazer" in missing and "milan" in extra


def test_internal_pause_detection_ignores_short_closures():
    audio = _speech_with_pauses([0.12, 0.37])
    pauses = find_internal_pauses(audio, SR)
    assert len(pauses) == 1 and abs(pauses[0].dur_sec - 0.37) < 0.03


def test_unnatural_pause_respects_punctuation():
    audio = _speech_with_pauses([0.35])
    assert allowed_pause_count("Shundan so'ng, asbob kiritiladi.") == 1
    assert find_unnatural_pauses(audio, SR, "Shundan so'ng, asbob kiritiladi.") == []
    odd = find_unnatural_pauses(audio, SR, "Amaliyot bir yoki ikki soat davom etadi.")
    assert len(odd) == 1


def test_foreign_flag_needs_uzbek_asr_corroboration(tmp_path):
    """A Cyrillic/garbage vanilla-Whisper transcript must not reject a take the Uzbek ASR hears perfectly."""
    from pathlib import Path
    from unittest.mock import MagicMock, patch

    import soundfile as sf

    from src.voice.tts.navoiy_engine import NavoiyTTSEngine
    from src.voice.uzbek_asr import AsrScore

    engine = NavoiyTTSEngine.__new__(NavoiyTTSEngine)
    engine.emotions, engine.emotion_lookup, engine.seed = [], {}, 2026
    engine.model = MagicMock(sample_rate=SR)
    seen = []

    def fake_synth(text, speaker_wav, output_path, **kw):
        seen.append(kw.get("seed"))
        sf.write(str(output_path), _tone(1.0), SR)
        return Path(output_path)

    fake_asr = MagicMock()
    fake_asr.score.return_value = AsrScore("rezektoskop kiritiladi", 0.0, 0.0, [], [])
    with patch.object(engine, "synthesize", side_effect=fake_synth), \
         patch("src.voice.word_aligner.WordAligner.align_segment", return_value=([], "резектоскоп")), \
         patch("src.voice.uzbek_asr.UzbekASR", return_value=fake_asr):
        engine.synthesize_with_qc(
            "Rezektoskop kiritiladi.", tmp_path / "ref.wav", tmp_path / "seg.wav",
            seeds=[1, 2, 3], use_uzbek_asr=True,
        )
    assert seen == [1]  # first take accepted as clean, no needless re-synthesis


def test_word_split_by_asr_is_not_missing():
    missing, extra = word_diff("Rezektoskop ichiga lazer kiritilib", "rezekto skop ichiga lazer kiritilib")
    assert missing == [] and extra == []
    assert word_diff("Nyu-York universitetida", "nyuyork universitetida") == ([], [])


def _qc_run(tmp_path, scores):
    """Run the navoiy QC loop on fake takes; `scores(i)` gives the AsrScore of take i. Returns the seeds synthesised."""
    from pathlib import Path
    from unittest.mock import MagicMock, patch

    import soundfile as sf

    from src.voice.tts.navoiy_engine import NavoiyTTSEngine

    engine = NavoiyTTSEngine.__new__(NavoiyTTSEngine)
    engine.emotions, engine.emotion_lookup, engine.seed = [], {}, 2026
    engine.model = MagicMock(sample_rate=SR)
    seen = []

    def fake_synth(text, speaker_wav, output_path, **kw):
        seen.append(kw.get("seed"))
        sf.write(str(output_path), _tone(1.0), SR)
        return Path(output_path)

    fake_asr = MagicMock()
    fake_asr.score.side_effect = lambda *a, **k: scores(len(seen) - 1)
    with patch.object(engine, "synthesize", side_effect=fake_synth), \
         patch("src.voice.word_aligner.WordAligner.align_segment", return_value=([], "buni davolasa boladi")), \
         patch("src.voice.uzbek_asr.UzbekASR", return_value=fake_asr):
        engine.synthesize_with_qc("Buni davolasa bo'ladi.", tmp_path / "ref.wav", tmp_path / "seg.wav",
                                  use_uzbek_asr=True, accept_after=3)
    return seen


def test_qc_stops_when_the_same_word_is_missed_in_every_take(tmp_path):
    from src.voice.uzbek_asr import AsrScore

    # The ASR hears "bo'ladi" as "bo'ldi" whatever the seed: more seeds cannot fix it.
    seen = _qc_run(tmp_path, lambda i: AsrScore("buni davolasa boldi", 0.01, 0.33, ["boladi"], ["boldi"]))
    assert len(seen) == 3  # was 14 (both seed waves) before the persistent-miss rule


def test_qc_keeps_trying_when_missed_words_change_between_takes(tmp_path):
    from src.voice.uzbek_asr import AsrScore

    words = ["buni", "davolasa", "boladi"]
    seen = _qc_run(tmp_path, lambda i: AsrScore("x", 0.01, 0.33, [words[i % 3]], []))
    assert len(seen) > 3  # a real slip that moves between seeds still gets more takes


def test_a_take_that_starts_at_once_is_heard_with_silence_around_it(monkeypatch):
    """Whisper dropped «Uchinchi bosqich» at the start of a take without a lead-in (2026-12-26): a good line was called bad."""
    from types import SimpleNamespace

    import torch

    from src.voice.uzbek_asr import UzbekASR

    heard = []

    def processor(chunk, sampling_rate, return_tensors):
        heard.append(chunk)
        return SimpleNamespace(input_features=torch.zeros(1))

    processor.batch_decode = lambda ids, skip_special_tokens: [" salom "]
    asr = UzbekASR()
    monkeypatch.setattr(asr, "_load", lambda: (processor, SimpleNamespace(device="cpu", generate=lambda *a, **k: None)))
    speech = np.full(SR * 40, 0.3, dtype=np.float32)
    assert asr.transcribe(speech, SR) == "salom salom"
    quiet = int(SR * 0.3)
    for chunk in heard:
        assert not chunk[:quiet].any() and not chunk[-quiet:].any() and chunk[quiet] and len(chunk) <= SR * 30
    assert sum(len(c) - 2 * quiet for c in heard) == len(speech)


def test_the_recognisers_take_the_gpu_unless_told_otherwise(monkeypatch):
    import torch

    from src.voice.uzbek_asr import judge_device

    monkeypatch.setattr(torch.cuda, "is_available", lambda: False)
    monkeypatch.delenv("MEDIALAB_ASR_DEVICE", raising=False)
    for gpu, device in ((True, "mps"), (False, "cpu")):
        monkeypatch.setattr(torch.backends.mps, "is_available", lambda: gpu)
        assert judge_device() == device
    monkeypatch.setenv("MEDIALAB_ASR_DEVICE", "cuda")
    assert judge_device() == "cuda"
