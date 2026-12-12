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
