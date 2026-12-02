"""
Procedural Sound Effects (SFX) synthesizer for cinematic 3D & viral motion videos.
Generates broadcast-clean whooshes, UI pops, sub-bass impacts, cinematic risers,
deep sub drops, crystalline shimmers, chimes, and mechanical ticks with stereo
room acoustics in pure NumPy/SciPy.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable

import numpy as np
import scipy.signal
import soundfile as sf


@dataclass(frozen=True)
class SFXCue:
    """Single sound-effect trigger on the master timeline."""

    kind: str  # "whoosh" | "pop" | "impact" | "chime" | "tick" | "riser" | "sub_drop" | "shimmer"
    time_sec: float
    gain: float = 0.7
    pan: float = 0.0  # -1.0 (left) to +1.0 (right)


class SFXGenerator:
    """Synthesizes realistic procedural cinematic SFX and mixes stereo cue tracks."""

    SUPPORTED_KINDS = ("whoosh", "pop", "impact", "chime", "tick", "riser", "sub_drop", "shimmer")

    @staticmethod
    def _to_stereo(mono: np.ndarray, pan: float = 0.0) -> np.ndarray:
        pan = float(np.clip(pan, -1.0, 1.0))
        l_gain = np.sqrt(0.5 * (1.0 - pan))
        r_gain = np.sqrt(0.5 * (1.0 + pan))
        return np.stack([mono * l_gain, mono * r_gain], axis=1).astype(np.float32)

    @staticmethod
    def _apply_pan(stereo: np.ndarray, pan: float) -> np.ndarray:
        pan = float(np.clip(pan, -1.0, 1.0))
        if abs(pan) < 1e-3:
            return stereo
        l_gain = np.sqrt(1.0 - max(0.0, pan))
        r_gain = np.sqrt(1.0 + min(0.0, pan))
        out = stereo.copy()
        out[:, 0] *= l_gain
        out[:, 1] *= r_gain
        return out

    @staticmethod
    def _add_room_tail(stereo: np.ndarray, sample_rate: int, wet: float = 0.25) -> np.ndarray:
        """Adds realistic early reflections + stereo room decay."""
        out = stereo.copy()
        n = len(stereo)
        taps = [(0.014, 0.45, 0.2), (0.029, 0.32, -0.35), (0.053, 0.21, 0.4), (0.088, 0.13, -0.25)]
        for delay_s, decay, cross in taps:
            d = int(delay_s * sample_rate)
            if d < n:
                g = wet * decay
                out[d:, 0] += stereo[:-d, 0] * g + stereo[:-d, 1] * (g * abs(cross))
                out[d:, 1] += stereo[:-d, 1] * g + stereo[:-d, 0] * (g * abs(cross))
        return out

    @classmethod
    def synthesize_whoosh(cls, sample_rate: int = 48000, duration: float = 0.42) -> np.ndarray:
        n = int(sample_rate * duration)
        t = np.linspace(0.0, duration, n, endpoint=False, dtype=np.float32)
        rng = np.random.default_rng(101)
        noise = rng.normal(0.0, 1.0, n).astype(np.float32)

        sos_lp_hi = scipy.signal.butter(3, 2400.0, btype="low", fs=sample_rate, output="sos")
        sos_lp_lo = scipy.signal.butter(3, 720.0, btype="low", fs=sample_rate, output="sos")
        sos_hp = scipy.signal.butter(2, 160.0, btype="high", fs=sample_rate, output="sos")

        air_hi = scipy.signal.sosfilt(sos_hp, scipy.signal.sosfilt(sos_lp_hi, noise))
        air_lo = scipy.signal.sosfilt(sos_hp, scipy.signal.sosfilt(sos_lp_lo, noise))

        # Dynamic spectral crossfade from warm low air to bright sweep and back
        sweep_curve = np.sin(np.pi * t / duration) ** 1.5
        shaped = air_lo * (1.0 - 0.65 * sweep_curve) + air_hi * (0.85 * sweep_curve)

        peak_idx = int(n * 0.44)
        env = np.zeros(n, dtype=np.float32)
        env[:peak_idx] = np.linspace(0.0, 1.0, peak_idx, dtype=np.float32) ** 1.9
        env[peak_idx:] = np.linspace(1.0, 0.0, n - peak_idx, dtype=np.float32) ** 2.3

        sweep_freq = 140.0 + 420.0 * np.sin(np.pi * t / duration)
        phase = 2.0 * np.pi * np.cumsum(sweep_freq) / sample_rate
        tonal_air = 0.22 * np.sin(phase)
        mono = (shaped * 0.72 + tonal_air) * env

        # Spatial left-to-right stereo doppler pan across the whoosh
        pan_curve = np.linspace(-0.45, 0.45, n, dtype=np.float32)
        l_g = np.sqrt(0.5 * (1.0 - pan_curve))
        r_g = np.sqrt(0.5 * (1.0 + pan_curve))
        stereo = np.stack([mono * l_g, mono * r_g], axis=1).astype(np.float32)
        stereo = cls._add_room_tail(stereo, sample_rate, wet=0.22)
        peak = float(np.max(np.abs(stereo))) or 1.0
        return stereo * (0.50 / peak)

    @classmethod
    def synthesize_pop(cls, sample_rate: int = 48000, duration: float = 0.11) -> np.ndarray:
        n = int(sample_rate * duration)
        t = np.linspace(0.0, duration, n, endpoint=False, dtype=np.float32)
        freq = 620.0 * np.exp(-t * 32.0) + 190.0
        phase = 2.0 * np.pi * np.cumsum(freq) / sample_rate
        env = np.exp(-t * 40.0) * np.minimum(1.0, t / 0.003)
        body = (np.sin(phase) + 0.25 * np.sin(2.0 * phase)) * env
        stereo = cls._to_stereo(body)
        stereo = cls._add_room_tail(stereo, sample_rate, wet=0.14)
        peak = float(np.max(np.abs(stereo))) or 1.0
        return stereo * (0.44 / peak)

    @classmethod
    def synthesize_impact(cls, sample_rate: int = 48000, duration: float = 0.75) -> np.ndarray:
        n = int(sample_rate * duration)
        t = np.linspace(0.0, duration, n, endpoint=False, dtype=np.float32)
        freq = 36.0 + 88.0 * np.exp(-t * 16.0)
        phase = 2.0 * np.pi * np.cumsum(freq) / sample_rate
        sub = np.tanh(1.5 * np.sin(phase)) * np.exp(-t * 4.4)

        rng = np.random.default_rng(7)
        burst = rng.normal(0.0, 1.0, n).astype(np.float32) * np.exp(-t * 38.0)
        sos_lp = scipy.signal.butter(2, 1300.0, btype="low", fs=sample_rate, output="sos")
        transient = scipy.signal.sosfilt(sos_lp, burst) * 0.34

        env = np.minimum(1.0, t / 0.004)
        mono = (sub + transient) * env
        stereo = cls._to_stereo(mono)
        stereo = cls._add_room_tail(stereo, sample_rate, wet=0.32)
        peak = float(np.max(np.abs(stereo))) or 1.0
        return stereo * (0.68 / peak)

    @classmethod
    def synthesize_sub_drop(cls, sample_rate: int = 48000, duration: float = 0.95) -> np.ndarray:
        """Deep cinema trailer 808/taiko sub-bass drop with punchy attack and hall tail."""
        n = int(sample_rate * duration)
        t = np.linspace(0.0, duration, n, endpoint=False, dtype=np.float32)
        freq = 32.0 + 96.0 * np.exp(-t * 9.5)
        phase = 2.0 * np.pi * np.cumsum(freq) / sample_rate
        sub = np.tanh(1.8 * np.sin(phase)) * np.exp(-t * 3.1)

        # Low-mid chest punch
        punch = np.sin(2.0 * np.pi * (145.0 * np.exp(-t * 24.0) + 55.0) * t) * np.exp(-t * 18.0) * 0.45
        rng = np.random.default_rng(19)
        air_hit = rng.normal(0.0, 1.0, n).astype(np.float32) * np.exp(-t * 22.0)
        sos_bp = scipy.signal.butter(2, [180.0, 1800.0], btype="bandpass", fs=sample_rate, output="sos")
        air_hit = scipy.signal.sosfilt(sos_bp, air_hit) * 0.22

        mono = (sub + punch + air_hit) * np.minimum(1.0, t / 0.003)
        stereo = cls._to_stereo(mono)
        stereo = cls._add_room_tail(stereo, sample_rate, wet=0.35)
        peak = float(np.max(np.abs(stereo))) or 1.0
        return stereo * (0.72 / peak)

    @classmethod
    def synthesize_riser(cls, sample_rate: int = 48000, duration: float = 0.72) -> np.ndarray:
        """Cinematic pre-transition tension swell rising into a scene cut."""
        n = int(sample_rate * duration)
        t = np.linspace(0.0, duration, n, endpoint=False, dtype=np.float32)
        prog = t / duration

        rng = np.random.default_rng(33)
        noise = rng.normal(0.0, 1.0, n).astype(np.float32)
        sos_lp = scipy.signal.butter(2, 3200.0, btype="low", fs=sample_rate, output="sos")
        sos_hp = scipy.signal.butter(2, 260.0, btype="high", fs=sample_rate, output="sos")
        airy = scipy.signal.sosfilt(sos_hp, scipy.signal.sosfilt(sos_lp, noise))

        # Exponential crescendo peaking right before cut, then sharp tail cutoff
        env = (prog ** 2.6) * np.where(prog > 0.94, np.maximum(0.0, (1.0 - prog) / 0.06), 1.0)
        pitch_sweep = 160.0 + 780.0 * (prog ** 2.2)
        phase = 2.0 * np.pi * np.cumsum(pitch_sweep) / sample_rate
        harmonic = 0.35 * np.sin(phase) + 0.15 * np.sin(2.0 * phase)

        mono = (airy * 0.65 + harmonic) * env
        stereo = np.stack(
            [mono * (0.92 + 0.08 * np.sin(12.0 * t)), mono * (0.92 - 0.08 * np.sin(12.0 * t))],
            axis=1,
        ).astype(np.float32)
        peak = float(np.max(np.abs(stereo))) or 1.0
        return stereo * (0.48 / peak)

    @classmethod
    def synthesize_chime(cls, sample_rate: int = 48000, duration: float = 0.65) -> np.ndarray:
        n = int(sample_rate * duration)
        t = np.linspace(0.0, duration, n, endpoint=False, dtype=np.float32)
        tone_l = (
            0.60 * np.sin(2.0 * np.pi * 587.33 * t)
            + 0.35 * np.sin(2.0 * np.pi * 880.00 * t + 0.2)
            + 0.18 * np.sin(2.0 * np.pi * 1174.66 * t)
        )
        tone_r = (
            0.60 * np.sin(2.0 * np.pi * 588.40 * t + 0.35)
            + 0.35 * np.sin(2.0 * np.pi * 881.50 * t)
            + 0.18 * np.sin(2.0 * np.pi * 1176.20 * t + 0.5)
        )
        env = np.exp(-t * 5.2) * np.minimum(1.0, t / 0.006)
        stereo = np.stack([tone_l * env, tone_r * env], axis=1).astype(np.float32)
        stereo = cls._add_room_tail(stereo, sample_rate, wet=0.28)
        peak = float(np.max(np.abs(stereo))) or 1.0
        return stereo * (0.40 / peak)

    @classmethod
    def synthesize_shimmer(cls, sample_rate: int = 48000, duration: float = 0.65) -> np.ndarray:
        """Crystalline holographic reveal chord with airy stereo sparkle."""
        n = int(sample_rate * duration)
        t = np.linspace(0.0, duration, n, endpoint=False, dtype=np.float32)
        freqs = (587.33, 880.00, 1046.50, 1318.51, 1760.00)  # Dm9 upper voicing
        ch_l = np.zeros(n, dtype=np.float32)
        ch_r = np.zeros(n, dtype=np.float32)
        for i, f in enumerate(freqs):
            delay = i * 0.025
            dt = np.maximum(0.0, t - delay)
            active = (t >= delay).astype(np.float32)
            env_i = np.exp(-dt * 4.8) * np.minimum(1.0, dt / 0.015) * active
            ch_l += np.sin(2.0 * np.pi * f * dt) * env_i * (0.35 / (1.0 + 0.2 * i))
            ch_r += np.sin(2.0 * np.pi * (f * 1.003) * dt + 0.4 * i) * env_i * (0.35 / (1.0 + 0.2 * i))

        stereo = np.stack([ch_l, ch_r], axis=1).astype(np.float32)
        stereo = cls._add_room_tail(stereo, sample_rate, wet=0.30)
        peak = float(np.max(np.abs(stereo))) or 1.0
        return stereo * (0.42 / peak)

    @classmethod
    def synthesize_tick(cls, sample_rate: int = 48000, duration: float = 0.055) -> np.ndarray:
        n = int(sample_rate * duration)
        t = np.linspace(0.0, duration, n, endpoint=False, dtype=np.float32)
        # Tactile mechanical relay click + damped body resonance
        click = np.sin(2.0 * np.pi * 1650.0 * t) * np.exp(-t * 110.0)
        body = np.sin(2.0 * np.pi * 420.0 * t) * np.exp(-t * 65.0) * 0.45
        mono = (click + body) * np.minimum(1.0, t / 0.001)
        stereo = cls._to_stereo(mono)
        stereo = cls._add_room_tail(stereo, sample_rate, wet=0.10)
        peak = float(np.max(np.abs(stereo))) or 1.0
        return stereo * (0.32 / peak)

    @classmethod
    def export_pack(cls, out_dir: str | Path, sample_rate: int = 48000) -> Dict[str, Path]:
        """Generates all standard SFX WAV assets inside out_dir."""
        d = Path(out_dir)
        d.mkdir(parents=True, exist_ok=True)
        generators = {
            "whoosh": cls.synthesize_whoosh,
            "pop": cls.synthesize_pop,
            "impact": cls.synthesize_impact,
            "chime": cls.synthesize_chime,
            "tick": cls.synthesize_tick,
            "riser": cls.synthesize_riser,
            "sub_drop": cls.synthesize_sub_drop,
            "shimmer": cls.synthesize_shimmer,
        }
        paths: Dict[str, Path] = {}
        for kind, fn in generators.items():
            wav_path = d / f"{kind}.wav"
            sf.write(str(wav_path), fn(sample_rate=sample_rate), sample_rate, subtype="PCM_16")
            paths[kind] = wav_path
        return paths

    @classmethod
    def assemble_sfx_track(
        cls,
        cues: Iterable[SFXCue],
        total_duration_sec: float,
        output_path: str | Path,
        sample_rate: int = 48000,
    ) -> Path:
        """Places stereo SFX cues onto a single timeline WAV."""
        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)

        total_samples = max(sample_rate, int(total_duration_sec * sample_rate))
        track = np.zeros((total_samples, 2), dtype=np.float32)

        bank = {
            "whoosh": cls.synthesize_whoosh(sample_rate),
            "pop": cls.synthesize_pop(sample_rate),
            "impact": cls.synthesize_impact(sample_rate),
            "chime": cls.synthesize_chime(sample_rate),
            "tick": cls.synthesize_tick(sample_rate),
            "riser": cls.synthesize_riser(sample_rate),
            "sub_drop": cls.synthesize_sub_drop(sample_rate),
            "shimmer": cls.synthesize_shimmer(sample_rate),
        }

        for cue in cues:
            clip = bank.get(cue.kind)
            if clip is None:
                continue
            panned = cls._apply_pan(clip, cue.pan)
            start_idx = max(0, int(cue.time_sec * sample_rate))
            if start_idx >= total_samples:
                continue
            end_idx = min(total_samples, start_idx + len(panned))
            avail = end_idx - start_idx
            track[start_idx:end_idx] += panned[:avail] * float(cue.gain)

        track = np.clip(track, -0.95, 0.95)
        sf.write(str(out), track, sample_rate, subtype="PCM_16")
        return out
