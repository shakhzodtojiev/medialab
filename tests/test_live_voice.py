"""A filmed person's own sentence is cut out of the clip as it was said: only its loudness is set."""
import json

import numpy as np
import pytest
import soundfile as sf

from src.media import live_voice

SR = 48000


def _voice(tmp_path, quiet=0.03):
    """4 s: silence, a tone from 1 to 3 s, silence."""
    t = np.arange(4 * SR) / SR
    wav = tmp_path / "clip.clean.wav"
    sf.write(str(wav), (quiet * np.sin(2 * np.pi * 220 * t) * ((t >= 1) & (t < 3))).astype(np.float32), SR)
    return wav


def test_a_take_is_the_seconds_asked_for_at_the_narrators_loudness(tmp_path):
    out = tmp_path / "s1.wav"
    assert live_voice.take(_voice(tmp_path), 0.5, 3.5, out) == pytest.approx(3.0, abs=0.001)
    x, _ = sf.read(str(out))
    said = x[int(0.6 * SR):int(2.4 * SR)]
    assert 20 * np.log10(np.sqrt(np.mean(said ** 2))) == pytest.approx(live_voice.LEVEL_DB, abs=0.7)
    assert np.abs(x[:int(0.4 * SR)]).max() < 1e-4 and np.abs(x).max() < 1, "the silence stays silence, nothing is clipped"
    tone = np.fft.rfft(said)
    assert np.argmax(np.abs(tone)) * SR / len(said) == pytest.approx(220, abs=1), "neither pitch nor speed changes"


def test_a_take_is_cut_once_and_again_when_the_cut_changes(tmp_path):
    voice, out = _voice(tmp_path), tmp_path / "s1.wav"
    live_voice.take(voice, 1, 3, out)
    words, made = out.with_suffix(".align.json"), out.stat().st_mtime_ns
    words.write_text("{}")
    assert live_voice.take(voice, 1, 3, out) == pytest.approx(2) and out.stat().st_mtime_ns == made and words.exists()
    assert live_voice.take(voice, 1, 2.5, out) == pytest.approx(1.5) and json.loads(out.with_suffix(".json").read_text())["to"] == 2.5
    assert not words.exists(), "the old cut's word times would put the captions beside the words"


def test_seconds_the_clip_does_not_have_stop(tmp_path):
    with pytest.raises(SystemExit, match="is not in"):
        live_voice.take(_voice(tmp_path), 3, 5, tmp_path / "s1.wav")
