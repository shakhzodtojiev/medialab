import json

import numpy as np
import soundfile as sf

from src.voice import voice_match as vm


def _tone_mix(low: float, high: float, sec: float = 2.0) -> np.ndarray:
    t = np.arange(int(vm.SR * sec)) / vm.SR
    rng = np.random.default_rng(0)
    return (low * np.sin(2 * np.pi * 150 * t) + high * np.sin(2 * np.pi * 4000 * t)
            + 0.01 * rng.standard_normal(t.size)).astype(np.float32)


def test_eq_curve_is_flat_for_identical_spectra():
    db = vm.band_spectrum(_tone_mix(0.5, 0.2))
    assert np.allclose(vm.eq_curve(db, [db, db]), 0.0, atol=1e-6)


def test_eq_moves_a_thin_take_towards_the_reference_and_keeps_level():
    ref, thin = _tone_mix(0.6, 0.2), _tone_mix(0.2, 0.2)
    gains = vm.eq_curve(vm.band_spectrum(ref), [vm.band_spectrum(thin)])
    assert gains[np.argmin(abs(vm.BANDS - 150))] > 3.0  # bass lifted
    out = vm.apply_eq(thin, gains)
    assert np.isclose(np.sqrt(np.mean(out**2)), np.sqrt(np.mean(thin**2)), rtol=0.02)
    before = vm.band_spectrum(thin) - vm.band_spectrum(ref)
    after = vm.band_spectrum(out) - vm.band_spectrum(ref)
    i150, i4k = np.argmin(abs(vm.BANDS - 150)), np.argmin(abs(vm.BANDS - 4000))
    assert abs((after[i150] - after[i4k])) < abs((before[i150] - before[i4k]))


def test_profile_lives_beside_the_reference_and_is_applied(tmp_path):
    ref = tmp_path / "reference.wav"
    sf.write(ref, _tone_mix(0.6, 0.2), vm.SR)
    assert vm.load(ref) is None
    gains = [3.0] * len(vm.BANDS)
    vm.profile_path(ref).write_text(json.dumps({"syl_rate": 4.4, "eq": gains}))
    assert vm.load(ref)["syl_rate"] == 4.4
    take = tmp_path / "take.wav"
    sf.write(take, _tone_mix(0.2, 0.2), vm.SR)
    assert vm.apply_to_file(take, vm.load(ref))


def test_long_pauses_are_shortened_and_short_ones_kept():
    sr = vm.SR
    tone = (0.3 * np.sin(2 * np.pi * 150 * np.arange(int(0.5 * sr)) / sr)).astype(np.float32)
    gap = lambda s: np.zeros(int(s * sr), dtype=np.float32)  # noqa: E731
    y = np.concatenate([tone, gap(1.4), tone, gap(0.3), tone])
    out = vm.limit_pauses(y, sr, max_sec=0.55)
    assert abs(len(out) / sr - (len(y) / sr - (1.4 - 0.55))) < 0.05
    assert len(vm.limit_pauses(np.concatenate([tone, gap(0.3), tone]), sr)) == int(1.3 * sr)
