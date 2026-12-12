"""
Procedural cinematic background score generator for 3D & motion-graphics videos.
Synthesizes lush, copyright-free analog-style stereo pads, deep sub-bass roots,
rhythmic ambient plucks, and stereo room reverb in pure NumPy/SciPy.
"""

from __future__ import annotations

from pathlib import Path
from typing import Sequence, Tuple

import numpy as np
import scipy.signal
import soundfile as sf


class AmbientScoreGenerator:
    """Generates warm, cinematic stereo music beds with movement and acoustic depth."""

    # Dm9 -> Bbmaj7 -> Fmaj9 -> Csus4/C (emotional, curious, epic documentary progression)
    CHORD_PROGRESSION: Tuple[Tuple[float, ...], ...] = (
        (146.83, 220.00, 261.63, 329.63, 349.23),  # Dm9
        (116.54, 174.61, 233.08, 293.66, 349.23),  # Bbmaj7
        (174.61, 220.00, 261.63, 329.63, 392.00),  # Fmaj9
        (130.81, 196.00, 246.94, 293.66, 329.63),  # Cmaj9
    )

    @staticmethod
    def _apply_stereo_reverb(stereo: np.ndarray, sample_rate: int) -> np.ndarray:
        """Applies multi-tap early reflections and stereo shimmer diffusion."""
        out = stereo.copy()
        taps_l = [(0.019, 0.24), (0.037, 0.17), (0.061, 0.12), (0.097, 0.08)]
        taps_r = [(0.023, 0.24), (0.043, 0.17), (0.071, 0.12), (0.109, 0.08)]
        n = len(stereo)
        for delay_s, gain in taps_l:
            d = int(delay_s * sample_rate)
            if d < n:
                out[d:, 0] += stereo[:-d, 0] * gain
                out[d:, 1] += stereo[:-d, 0] * (gain * 0.35)
        for delay_s, gain in taps_r:
            d = int(delay_s * sample_rate)
            if d < n:
                out[d:, 1] += stereo[:-d, 1] * gain
                out[d:, 0] += stereo[:-d, 1] * (gain * 0.35)
        return out

    @classmethod
    def generate(
        cls,
        duration_sec: float,
        output_path: str | Path,
        sample_rate: int = 48000,
        chord_duration_sec: float = 4.0,
        seed: int = 42,
    ) -> Path:
        """Synthesizes a lush, stereo cinematic background score WAV file."""
        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)

        total_samples = max(int(duration_sec * sample_rate), sample_rate)
        t = np.linspace(0.0, total_samples / sample_rate, total_samples, endpoint=False, dtype=np.float32)

        left = np.zeros(total_samples, dtype=np.float32)
        right = np.zeros(total_samples, dtype=np.float32)

        chord_samples = int(chord_duration_sec * sample_rate)
        n_chords = max(1, int(np.ceil(total_samples / chord_samples)))
        rng = np.random.default_rng(seed)

        # Warm analog low-pass filter to tame upper harmonics into a silky pad
        sos_warm = scipy.signal.butter(3, 1450.0, btype="low", fs=sample_rate, output="sos")
        # Gentle sub/low-mid shaping
        sos_sub = scipy.signal.butter(2, 180.0, btype="low", fs=sample_rate, output="sos")

        for idx in range(n_chords):
            start = idx * chord_samples
            end = min(total_samples, start + chord_samples)
            seg_len = end - start
            if seg_len <= 0:
                continue

            chord: Sequence[float] = cls.CHORD_PROGRESSION[idx % len(cls.CHORD_PROGRESSION)]
            t_seg = t[start:end]

            # Smooth overlapping crossfade envelope per chord
            env = np.ones(seg_len, dtype=np.float32)
            fade = min(int(sample_rate * 1.1), seg_len // 3)
            if fade > 0:
                ramp = 0.5 - 0.5 * np.cos(np.linspace(0.0, np.pi, fade, dtype=np.float32))
                env[:fade] *= ramp
                env[-fade:] *= ramp[::-1]

            pad_l = np.zeros(seg_len, dtype=np.float32)
            pad_r = np.zeros(seg_len, dtype=np.float32)

            # 1. Detuned supersaw/triangle warm pad voices
            for v_i, freq in enumerate(chord):
                detune_a = 1.0 + rng.uniform(-0.0028, -0.0008)
                detune_b = 1.0 + rng.uniform(0.0008, 0.0028)
                # Rich odd+even soft harmonic blend (analog string feel)
                w_l = (
                    0.62 * np.sin(2.0 * np.pi * freq * detune_a * t_seg)
                    + 0.24 * np.sin(4.0 * np.pi * freq * detune_a * t_seg + 0.2)
                    + 0.11 * np.sin(6.0 * np.pi * freq * detune_a * t_seg + 0.5)
                )
                w_r = (
                    0.62 * np.sin(2.0 * np.pi * freq * detune_b * t_seg + 0.4 * (v_i + 1))
                    + 0.24 * np.sin(4.0 * np.pi * freq * detune_b * t_seg + 0.7)
                    + 0.11 * np.sin(6.0 * np.pi * freq * detune_b * t_seg + 1.1)
                )
                weight = 0.20 / (1.0 + 0.22 * v_i)
                pad_l += weight * w_l
                pad_r += weight * w_r

            pad_l = scipy.signal.sosfilt(sos_warm, pad_l)
            pad_r = scipy.signal.sosfilt(sos_warm, pad_r)

            # 2. Deep cinematic sub-bass root pulse (half-octave below root)
            root_sub = chord[0] * 0.5
            sub_wave = np.tanh(1.35 * np.sin(2.0 * np.pi * root_sub * t_seg)) * 0.22
            sub_wave = scipy.signal.sosfilt(sos_sub, sub_wave)

            # 3. Subtle rhythmic documentary pulse (muted 8th-note shimmer)
            beat_sec = 0.50
            step_samples = int(beat_sec * sample_rate)
            pulse_l = np.zeros(seg_len, dtype=np.float32)
            pulse_r = np.zeros(seg_len, dtype=np.float32)
            n_steps = max(1, seg_len // max(1, step_samples))
            for s_i in range(n_steps):
                s0 = s_i * step_samples
                s1 = min(seg_len, s0 + step_samples)
                if s1 - s0 < 64:
                    continue
                note_f = chord[(s_i + idx) % len(chord)] * 2.0
                dt = np.linspace(0.0, (s1 - s0) / sample_rate, s1 - s0, endpoint=False, dtype=np.float32)
                pluck_env = np.exp(-dt * 8.5) * np.minimum(1.0, dt / 0.012)
                tone = (0.75 * np.sin(2.0 * np.pi * note_f * dt) + 0.25 * np.sin(4.0 * np.pi * note_f * dt)) * pluck_env
                # Alternate subtle stereo ping-pong pan
                pan_l = 0.65 if s_i % 2 == 0 else 0.35
                pan_r = 1.0 - pan_l
                pulse_l[s0:s1] += tone * 0.085 * pan_l
                pulse_r[s0:s1] += tone * 0.085 * pan_r

            # Slow filter/amplitude breathing LFO
            lfo = 0.86 + 0.14 * np.sin(2.0 * np.pi * 0.25 * t_seg)
            left[start:end] += (pad_l * lfo + sub_wave + pulse_l) * env
            right[start:end] += (pad_r * lfo + sub_wave + pulse_r) * env

        stereo = np.stack([left, right], axis=1)
        stereo = cls._apply_stereo_reverb(stereo, sample_rate)

        # Global fade-in and fade-out
        g_fade_in = min(int(sample_rate * 1.0), total_samples // 4)
        g_fade_out = min(int(sample_rate * 2.2), total_samples // 4)
        if g_fade_in > 0:
            r_in = np.linspace(0.0, 1.0, g_fade_in, dtype=np.float32)[:, None]
            stereo[:g_fade_in] *= r_in
        if g_fade_out > 0:
            r_out = np.linspace(1.0, 0.0, g_fade_out, dtype=np.float32)[:, None]
            stereo[-g_fade_out:] *= r_out

        # Soft analog tape saturation + clean headroom (-12 dBFS peak)
        stereo = np.tanh(stereo * 1.15)
        peak = float(np.max(np.abs(stereo)))
        if peak > 0:
            stereo = stereo * (0.26 / peak)

        sf.write(str(out), stereo, sample_rate, subtype="PCM_16")
        return out
