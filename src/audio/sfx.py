"""
Procedural Sound Effects (SFX) synthesizer for cinematic 3D & viral motion videos.
Generates broadcast-clean whooshes, UI pops, sub-bass impacts, cinematic risers,
crystalline shimmers, chimes, ticks, stamps and glitches with stereo room acoustics
in pure NumPy/SciPy (the viral sound packs in src/audio/viral_sfx.py are built from them).
"""

from __future__ import annotations

import numpy as np
import scipy.signal


class SFXGenerator:
    """Synthesizes procedural cinematic SFX clips (stereo float32)."""

    @staticmethod
    def _to_stereo(mono: np.ndarray, pan: float = 0.0) -> np.ndarray:
        pan = float(np.clip(pan, -1.0, 1.0))
        l_gain = np.sqrt(0.5 * (1.0 - pan))
        r_gain = np.sqrt(0.5 * (1.0 + pan))
        return np.stack([mono * l_gain, mono * r_gain], axis=1).astype(np.float32)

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
    def synthesize_camera_shutter(cls, sample_rate: int = 48000, duration: float = 0.16) -> np.ndarray:
        """Crisp dual-blade DSLR shutter double-click for snapshot & collage pops."""
        n = int(sample_rate * duration)
        t = np.linspace(0.0, duration, n, endpoint=False, dtype=np.float32)
        rng = np.random.default_rng(212)
        noise = rng.normal(0.0, 1.0, n).astype(np.float32)
        sos_bp = scipy.signal.butter(2, [900.0, 5200.0], btype="bandpass", fs=sample_rate, output="sos")
        mech = scipy.signal.sosfilt(sos_bp, noise)

        c1 = np.exp(-t * 95.0) * np.minimum(1.0, t / 0.0015)
        dt2 = np.maximum(0.0, t - 0.042)
        c2 = np.where(t >= 0.042, np.exp(-dt2 * 85.0) * np.minimum(1.0, dt2 / 0.0015), 0.0)
        tonal = np.sin(2.0 * np.pi * 1950.0 * t) * c1 * 0.45 + np.sin(2.0 * np.pi * 1450.0 * dt2) * c2 * 0.35
        mono = mech * (c1 + 0.85 * c2) + tonal
        stereo = cls._to_stereo(mono)
        stereo = cls._add_room_tail(stereo, sample_rate, wet=0.18)
        peak = float(np.max(np.abs(stereo))) or 1.0
        return stereo * (0.50 / peak)

    @classmethod
    def synthesize_marker_swipe(cls, sample_rate: int = 48000, duration: float = 0.28) -> np.ndarray:
        """Dry felt marker / highlight brush stroke across matte paper."""
        n = int(sample_rate * duration)
        t = np.linspace(0.0, duration, n, endpoint=False, dtype=np.float32)
        rng = np.random.default_rng(409)
        noise = rng.normal(0.0, 1.0, n).astype(np.float32)
        sos_bp = scipy.signal.butter(3, [650.0, 3400.0], btype="bandpass", fs=sample_rate, output="sos")
        grain = scipy.signal.sosfilt(sos_bp, noise)
        texture = 0.65 + 0.35 * np.sin(2.0 * np.pi * 68.0 * t)
        env = np.sin(np.pi * t / duration) ** 1.35
        mono = grain * texture * env
        pan_curve = np.linspace(-0.35, 0.35, n, dtype=np.float32)
        l_g = np.sqrt(0.5 * (1.0 - pan_curve))
        r_g = np.sqrt(0.5 * (1.0 + pan_curve))
        stereo = np.stack([mono * l_g, mono * r_g], axis=1).astype(np.float32)
        stereo = cls._add_room_tail(stereo, sample_rate, wet=0.14)
        peak = float(np.max(np.abs(stereo))) or 1.0
        return stereo * (0.44 / peak)

    @classmethod
    def synthesize_stamp(cls, sample_rate: int = 48000, duration: float = 0.30) -> np.ndarray:
        """Firm studio rubber-stamp / orange-highlight badge impact."""
        n = int(sample_rate * duration)
        t = np.linspace(0.0, duration, n, endpoint=False, dtype=np.float32)
        freq = 52.0 + 115.0 * np.exp(-t * 28.0)
        phase = 2.0 * np.pi * np.cumsum(freq) / sample_rate
        thud = np.tanh(1.6 * np.sin(phase)) * np.exp(-t * 14.0)
        rng = np.random.default_rng(520)
        slap = scipy.signal.sosfilt(
            scipy.signal.butter(2, [450.0, 2600.0], btype="bandpass", fs=sample_rate, output="sos"),
            rng.normal(0.0, 1.0, n).astype(np.float32),
        ) * np.exp(-t * 55.0) * 0.45
        mono = (thud + slap) * np.minimum(1.0, t / 0.002)
        stereo = cls._to_stereo(mono)
        stereo = cls._add_room_tail(stereo, sample_rate, wet=0.22)
        peak = float(np.max(np.abs(stereo))) or 1.0
        return stereo * (0.62 / peak)

    @classmethod
    def synthesize_glitch_blip(cls, sample_rate: int = 48000, duration: float = 0.13) -> np.ndarray:
        """Clean digital HUD UI chirp for cyberpunk / AI telemetry themes."""
        n = int(sample_rate * duration)
        t = np.linspace(0.0, duration, n, endpoint=False, dtype=np.float32)
        steps = np.where(t < 0.045, 920.0, np.where(t < 0.085, 1380.0, 740.0))
        phase = 2.0 * np.pi * np.cumsum(steps) / sample_rate
        env = np.exp(-t * 26.0) * np.minimum(1.0, t / 0.002)
        tone = (np.sin(phase) + 0.30 * np.sign(np.sin(phase)) * 0.35) * env
        stereo = cls._to_stereo(tone)
        stereo = cls._add_room_tail(stereo, sample_rate, wet=0.16)
        peak = float(np.max(np.abs(stereo))) or 1.0
        return stereo * (0.42 / peak)

    @classmethod
    def synthesize_page_flip(cls, sample_rate: int = 48000, duration: float = 0.22) -> np.ndarray:
        """Crisp cardstock sheet turn / pinned note transition."""
        n = int(sample_rate * duration)
        t = np.linspace(0.0, duration, n, endpoint=False, dtype=np.float32)
        rng = np.random.default_rng(608)
        noise = rng.normal(0.0, 1.0, n).astype(np.float32)
        sos_bp = scipy.signal.butter(2, [420.0, 2900.0], btype="bandpass", fs=sample_rate, output="sos")
        paper = scipy.signal.sosfilt(sos_bp, noise)
        flutter = (0.7 + 0.3 * np.sin(2.0 * np.pi * 42.0 * t)) * (np.sin(np.pi * t / duration) ** 1.1)
        body = np.sin(2.0 * np.pi * (160.0 + 180.0 * t / duration) * t) * 0.14
        mono = (paper + body) * flutter
        stereo = cls._to_stereo(mono)
        stereo = cls._add_room_tail(stereo, sample_rate, wet=0.16)
        peak = float(np.max(np.abs(stereo))) or 1.0
        return stereo * (0.44 / peak)


