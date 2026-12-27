import math
from pathlib import Path
import numpy as np
import scipy.signal
import soundfile as sf
from src.core.media_utils import run_checked

class AudioMixer:
    """Assembles synchronized vocal tracks and mixes them with background music."""

    VOCAL_MASTERING_CHAIN = (
        "highpass=f=75,"
        "equalizer=f=220:t=q:w=1.1:g=2.2,"
        "equalizer=f=480:t=q:w=1.4:g=-2.2,"
        "equalizer=f=3400:t=q:w=0.9:g=1.6,"
        "deesser=i=0.22:m=0.45:f=0.5:s=o,"
        "equalizer=f=10500:t=h:w=1.0:g=1.4,"
        "acompressor=threshold=-19dB:ratio=2.6:attack=14:release=135:makeup=2.3dB,"
        "alimiter=limit=-0.8dB:attack=3:release=40:asc=1"
    )
    TARGET_LUFS = -14.0
    TARGET_TP = -1.0

    @staticmethod
    def _measure_loudness(path: Path) -> dict:
        """First loudnorm pass: integrated loudness / true peak / LRA / threshold as JSON."""
        import json
        import subprocess

        res = subprocess.run(
            [
                "ffmpeg", "-hide_banner", "-nostats", "-i", str(path),
                "-af", f"loudnorm=I={AudioMixer.TARGET_LUFS}:TP={AudioMixer.TARGET_TP}:LRA=11:print_format=json",
                "-f", "null", "-",
            ],
            capture_output=True,
            text=True,
            check=True,
        )
        blob = res.stderr[res.stderr.rfind("{") : res.stderr.rfind("}") + 1]
        return json.loads(blob)

    @staticmethod
    def two_pass_loudnorm(src: Path, dst: Path, post_filters: str = "") -> Path:
        """EBU R128 to -14 LUFS with a single static gain (linear mode): no pumping/breathing.

        One-pass loudnorm runs in dynamic mode and rides the gain continuously, which audibly
        swells room tone in pauses and dips words after loud music hits.
        """
        m = AudioMixer._measure_loudness(src)
        try:
            silent = not math.isfinite(float(m["input_i"])) or float(m["input_i"]) < -69.0
        except (TypeError, ValueError):
            silent = True
        if silent:  # nothing to normalize (silent/near-silent render): pass through unchanged
            run_checked(
                ["ffmpeg", "-y", "-hide_banner", "-i", str(src), "-af",
                 f"aresample=48000{post_filters},aformat=sample_rates=48000:channel_layouts=stereo",
                 "-c:a", "pcm_s24le", str(dst)],
                label="AudioMixer.two_pass_loudnorm",
            )
            return dst
        lra =max(11.0, float(m["input_lra"]) + 1.0)  # loudnorm falls back to dynamic if LRA > target
        flt = (
            f"loudnorm=I={AudioMixer.TARGET_LUFS}:TP={AudioMixer.TARGET_TP}:LRA={lra:.1f}"
            f":measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
            f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true"
            ",aresample=48000"
            f"{post_filters},aformat=sample_rates=48000:channel_layouts=stereo"
        )
        run_checked(
            ["ffmpeg", "-y", "-hide_banner", "-i", str(src), "-af", flt, "-c:a", "pcm_s24le", str(dst)],
            label="AudioMixer.two_pass_loudnorm",
        )
        return dst

    @staticmethod
    def _rms_active_blocks(audio_data: np.ndarray, sr: int, thresh: float = 0.010) -> tuple:
        """Compute active non-silent speech intervals [(start_sec, end_sec, dur_sec)] via vectorized RMS."""
        mono = audio_data.mean(axis=1) if audio_data.ndim > 1 else audio_data
        dur_sec = len(mono) / float(sr)
        frame_len = max(1, int(sr * 0.02))
        hop_len = max(1, int(sr * 0.01))
        if len(mono) <= frame_len:
            return [], dur_sec
        hop_sec = hop_len / float(sr)

        sq = np.concatenate(([0.0], np.cumsum(mono.astype(np.float64) ** 2)))
        starts = np.arange(0, len(mono) - frame_len, hop_len)
        window_energy = (sq[starts + frame_len] - sq[starts]) / float(frame_len)
        rms = np.sqrt(np.maximum(0.0, window_energy))
        times = starts * (1.0 / float(sr))
        is_active = rms > thresh
        if not np.any(is_active):
            return [], dur_sec

        blocks = []
        in_b = False
        b_s = 0.0
        for idx, act in enumerate(is_active):
            if act and not in_b:
                in_b = True
                b_s = float(times[idx])
            elif not act and in_b:
                in_b = False
                b_e = float(times[idx - 1]) + hop_sec
                blocks.append((b_s, b_e, b_e - b_s))
        if in_b:
            b_e = float(times[-1]) + hop_sec
            blocks.append((b_s, b_e, b_e - b_s))
        return blocks, dur_sec

    @staticmethod
    def find_internal_gaps(
        audio_data: np.ndarray,
        sr: int,
        thresh: float = 0.008,
        min_gap_sec: float = 0.45,
    ) -> list:
        """Return unexpected internal silent gaps [(gap_start, gap_dur)] inside spoken audio."""
        blocks, _ = AudioMixer._rms_active_blocks(audio_data, sr, thresh=thresh)
        if len(blocks) < 2:
            return []
        gaps = []
        for idx in range(len(blocks) - 1):
            gap_start = blocks[idx][1]
            gap_dur = blocks[idx + 1][0] - gap_start
            if gap_dur >= min_gap_sec:
                gaps.append((round(gap_start, 3), round(gap_dur, 3)))
        return gaps

    @staticmethod
    def find_orphan_fragments(
        audio_data: np.ndarray,
        sr: int,
        thresh: float = 0.008,
        max_frag_sec: float = 0.25,
        min_gap_sec: float = 0.15,
    ) -> list:
        """Return short isolated sounds [(start, dur)] with silence on both sides inside speech.

        A leftover breath or a cut-off syllable between two sentences splits one long gap into
        two short ones, so `find_internal_gaps` misses it, yet it is heard as a stutter/break.
        Sounds less than 60 ms apart count as one; a word-initial vowel before a double
        consonant ("I-kki") is followed by a ~0.11-0.14 s closure, hence the 0.15 s gap minimum.
        """
        blocks, _ = AudioMixer._rms_active_blocks(audio_data, sr, thresh=thresh)
        merged: list = []
        for start, end, _ in blocks:
            if merged and start - merged[-1][1] < 0.06:
                merged[-1][1] = end
            else:
                merged.append([start, end])
        found = []
        for i in range(1, len(merged) - 1):
            start, end = merged[i]
            if (
                end - start <= max_frag_sec
                and start - merged[i - 1][1] >= min_gap_sec
                and merged[i + 1][0] - end >= min_gap_sec
            ):
                found.append((round(start, 3), round(end - start, 3)))
        return found

    @staticmethod
    def _speech_bounds(audio_data: np.ndarray, sr: int, thresh: float, min_burst_sec: float, gap_sec: float) -> tuple[int, int] | None:
        """First and last sample of the speech (O(N) vectorized RMS), onset and trailing clicks/breaths left out."""
        blocks, dur_sec = AudioMixer._rms_active_blocks(audio_data, sr, thresh=thresh)
        if not blocks:
            return None

        # Filter initial onset click/gasp/breath artifacts
        start_time = blocks[0][0]
        for b_idx in range(len(blocks) - 1):
            curr_b = blocks[b_idx]
            next_b = blocks[b_idx + 1]
            silence_between = next_b[0] - curr_b[1]
            if curr_b[2] < min_burst_sec and silence_between >= gap_sec:
                start_time = next_b[0]
            else:
                start_time = curr_b[0]
                break

        # Filter trailing click/gasp/breath artifacts
        end_time = blocks[-1][1]
        for b_idx in range(len(blocks) - 1, 0, -1):
            curr_b = blocks[b_idx]
            prev_b = blocks[b_idx - 1]
            silence_between = curr_b[0] - prev_b[1]
            if curr_b[2] < min_burst_sec and silence_between >= gap_sec:
                end_time = prev_b[1]
            else:
                end_time = curr_b[1]
                break

        start_sec = max(0.0, start_time - 0.02)
        end_sec = min(dur_sec, end_time + 0.03)

        return int(start_sec * sr), int(end_sec * sr)

    @staticmethod
    def silent_start(path: str | Path) -> float:
        """Seconds before a take's first word. `assemble_vocal_track` cuts them off: whoever wants the words at their
        exact time (captions, a filmed person's lips) adds them to the take's place."""
        data, sr = sf.read(str(path))
        bounds = AudioMixer._speech_bounds(data, sr, 0.010, 0.12, 0.20)
        return bounds[0] / sr if bounds else 0.0

    @staticmethod
    def trim_silence(audio_data: np.ndarray, sr: int, thresh: float = 0.010, min_burst_sec: float = 0.12, gap_sec: float = 0.20) -> np.ndarray:
        """Trims leading and trailing silence and rejects onset clicks/breaths."""
        bounds = AudioMixer._speech_bounds(audio_data, sr, thresh, min_burst_sec, gap_sec)
        if bounds is None:
            return audio_data
        trimmed = audio_data[bounds[0]:bounds[1]].copy()

        fade_len = min(int(sr * 0.015), len(trimmed) // 4)
        if fade_len > 0:
            fade_in = np.linspace(0.0, 1.0, fade_len)
            fade_out = np.linspace(1.0, 0.0, fade_len)
            if trimmed.ndim == 1:
                trimmed[:fade_len] *= fade_in
                trimmed[-fade_len:] *= fade_out
            else:
                trimmed[:fade_len] *= fade_in[:, None]
                trimmed[-fade_len:] *= fade_out[:, None]
        return trimmed

    @staticmethod
    def assemble_vocal_track_detailed(
        timed_segments: list,
        total_duration: float,
        output_path: str | Path,
        sample_rate: int = 48000,
        min_gap: float = 0.20,
        pitch_shift_semitones: float = 0.0,
        target_rms_db: float = -18.5,
        sequential: bool = True,
        strict_anchor: bool = False,
        tail_pad: float = 0.8,
    ) -> tuple[Path, list[tuple[int, float, float]]]:
        """Assemble synchronized vocal track and return (output_path, [(seg_idx, act_start, act_end)])."""
        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)

        ps = None
        if pitch_shift_semitones != 0.0:
            import torch
            import torchaudio.transforms as T
            ps = T.PitchShift(sample_rate=sample_rate, n_steps=pitch_shift_semitones)

        target_rms = 10 ** (target_rms_db / 20.0) if target_rms_db else None

        # Pre-process segments: trim, resample, level RMS
        processed = []
        cur_pos = 0.15
        for i, item in enumerate(timed_segments):
            if len(item) == 3:
                start_sec, end_sec, path = item
            else:
                start_sec, path = item
                end_sec = start_sec + 3.0

            path = Path(path)
            if not path.exists():
                print(f"[AudioMixer] Warning: Segment audio {path} not found, skipping.")
                continue

            data, file_sr = sf.read(str(path))
            trimmed = AudioMixer.trim_silence(data, file_sr)

            # Resample to master sample rate if necessary
            if file_sr != sample_rate:
                g = math.gcd(sample_rate, file_sr)
                up = sample_rate // g
                down = file_sr // g
                trimmed = scipy.signal.resample_poly(trimmed, up, down)

            if trimmed.ndim > 1:
                trimmed = trimmed.mean(axis=1)

            # 1. Segment RMS Leveling (gentle consistency)
            if target_rms is not None:
                act_mask = np.abs(trimmed) > 0.005
                if np.any(act_mask):
                    seg_rms = np.sqrt(np.mean(trimmed[act_mask] ** 2))
                    if seg_rms > 0:
                        gain = float(np.clip(target_rms / seg_rms, 0.5, 2.0))
                        trimmed = trimmed * gain

            # 2. Pitch adjustment
            if ps is not None:
                import torch
                t = torch.from_numpy(trimmed).float().unsqueeze(0)
                with torch.no_grad():
                    trimmed = ps(t).squeeze().detach().numpy()

            dur_sec = len(trimmed) / sample_rate
            if not processed:
                act_start = max(0.12, start_sec)
            elif sequential:
                act_start = cur_pos + min_gap
            else:
                # Frame anchor lock: keep exact scene anchor unless previous speech overlaps it
                min_clear_gap = 0.04
                if start_sec >= cur_pos + min_clear_gap:
                    act_start = start_sec
                else:
                    print(
                        f"[AudioMixer] ADR Warning: Seg {i:2d} anchor {start_sec:.2f}s overlapped "
                        f"by previous segment ending at {cur_pos:.2f}s."
                    )
                    if strict_anchor:
                        act_start = max(0.12, start_sec)
                    else:
                        act_start = cur_pos + min(min_gap, 0.08)

            act_end = act_start + dur_sec
            if not sequential and end_sec > start_sec and act_end > end_sec + 0.08:
                print(
                    f"[AudioMixer] ADR Warning: Seg {i:2d} exceeded scene end "
                    f"({act_end:.2f}s > {end_sec:.2f}s)."
                )
            cur_pos = act_end
            processed.append((i, act_start, act_end, dur_sec, trimmed))

        # Dynamically size the master vocal track so no words are ever truncated
        final_end = processed[-1][2] if processed else total_duration
        effective_duration = max(total_duration, final_end + max(0.05, float(tail_pad)))
        total_samples = int(effective_duration * sample_rate)
        master_audio = np.zeros(total_samples, dtype=np.float32)

        prev_end = 0.0
        placements: list[tuple[int, float, float]] = []
        for idx_p, (seg_idx, act_start, act_end, dur_sec, trimmed) in enumerate(processed):
            pause_before = act_start - prev_end if idx_p > 0 else act_start
            print(f"[AudioMixer] Seg {seg_idx:2d}: placed at {act_start:5.2f}s - {act_end:5.2f}s "
                  f"(dur: {dur_sec:4.2f}s, pause before: {pause_before:4.2f}s)")

            start_sample = int(act_start * sample_rate)
            end_sample = start_sample + len(trimmed)
            if end_sample <= len(master_audio):
                master_audio[start_sample:end_sample] += trimmed
            else:
                avail = len(master_audio) - start_sample
                master_audio[start_sample:] += trimmed[:avail]
            prev_end = act_end
            placements.append((seg_idx, round(act_start, 3), round(act_end, 3)))

        # Add ultra-subtle warm studio room tone (-64 dBFS) across track so silent pauses sound natural
        rng = np.random.default_rng(1986)
        room_noise = rng.normal(0.0, 1.0, total_samples).astype(np.float32)
        sos_room = scipy.signal.butter(2, 420.0, btype="low", fs=sample_rate, output="sos")
        room_floor = scipy.signal.sosfilt(sos_room, room_noise)
        room_floor *= 0.0006  # ~ -64 dBFS warm close-mic air floor
        master_audio = np.clip(master_audio + room_floor, -0.98, 0.98)

        # Write master vocal track as broadcast-quality 24-bit / 48kHz WAV
        sf.write(str(out), master_audio, sample_rate, subtype="PCM_24")
        print(f"[AudioMixer] Assembled master vocal track: {out} ({effective_duration:.2f}s, {sample_rate}Hz)")
        return out, placements

    @staticmethod
    def assemble_vocal_track(
        timed_segments: list,
        total_duration: float,
        output_path: str | Path,
        sample_rate: int = 48000,
        min_gap: float = 0.20,
        pitch_shift_semitones: float = 0.0,
        target_rms_db: float = -18.5,
        sequential: bool = True,
        strict_anchor: bool = False,
        tail_pad: float = 0.8,
    ) -> Path:
        out, _ = AudioMixer.assemble_vocal_track_detailed(
            timed_segments=timed_segments,
            total_duration=total_duration,
            output_path=output_path,
            sample_rate=sample_rate,
            min_gap=min_gap,
            pitch_shift_semitones=pitch_shift_semitones,
            target_rms_db=target_rms_db,
            sequential=sequential,
            strict_anchor=strict_anchor,
            tail_pad=tail_pad,
        )
        return out

    @staticmethod
    def mix(
        background_music_path: str | Path,
        vocal_track_path: str | Path,
        output_path: str | Path,
        bg_volume: float = 0.35,
        vocal_volume: float = 1.55,
        sfx_track_path: str | Path | None = None,
        sfx_volume: float = 0.85,
        target_duration: float | None = None,
    ) -> Path:
        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)

        # Human-Like Studio Vocal Mastering Chain (EBU R128 + natural warmth & de-esser):
        # 1. High-pass filter at 75Hz (clean sub-rumble removal without thinning voice chest)
        # 2. Chest resonance at 220Hz (+2.2dB) -> rich, natural human body
        # 3. De-mud clarification at 480Hz (-2.2dB) -> clean midrange focus
        # 4. Balanced Presence at 3400Hz (+1.6dB, wide Q) -> crisp consonants without synthetic bite
        # 5. Native FFmpeg De-Esser -> smooths sharp AI sibilants ("s/sh/ch")
        # 6. Air & Brilliance at 10500Hz (+1.4dB) -> natural open condenser air
        # 7. Natural optical compressor + True-peak limiter (-0.8 dBTP)
        # Deliberately NO aexciter (synthetic harmonics amplify vocoder buzz on TTS) and NO
        # short aecho (14/29 ms reflections comb-filter the voice -> metallic/phasey timbre).
        vocal_mastering = AudioMixer.VOCAL_MASTERING_CHAIN

        # Probe vocal duration to ensure music covers the full speech and fades gracefully
        v_info = sf.info(str(vocal_track_path))
        v_dur = v_info.duration
        mix_dur = max(v_dur, float(target_duration)) if target_duration is not None else (v_dur + 0.8)
        fade_dur = 1.2 if target_duration is not None else 2.0
        fade_start = max(0.0, mix_dur - fade_dur)
        post_trim = f",atrim=0:{mix_dur:.4f},asetpts=PTS-STARTPTS" if target_duration is not None else ""

        # Dynamic sidechain compression ducking + EBU R128 Loudness Normalization (-14 LUFS):
        # We split the mastered vocals into two streams: one for sidechain ducking the ambient bed,
        # one for the master mix. Optional SFX stems bypass ducking so transitions remain punchy.
        cmd = [
            "ffmpeg", "-y",
            "-i", str(background_music_path),
            "-i", str(vocal_track_path),
        ]
        if sfx_track_path is not None:
            cmd.extend(["-i", str(sfx_track_path)])
            mix_filter = (
                f"[1:a]{vocal_mastering},volume={vocal_volume},asplit=2[vox_sc][vox_mix];"
                f"[0:a]aloop=loop=-1:size=2e+09,atrim=0:{mix_dur:.4f},afade=t=out:st={fade_start:.4f}:d={fade_dur}[bg_looped];"
                f"[bg_looped][vox_sc]sidechaincompress=threshold=0.025:ratio=4.5:attack=25:release=300[bg_ducked];"
                f"[bg_ducked]volume={bg_volume}[bg];"
                f"[2:a]atrim=0:{mix_dur:.4f},volume={sfx_volume}[sfx];"
                f"[bg][vox_mix][sfx]amix=inputs=3:duration=longest:dropout_transition=0:normalize=0,"
                f"alimiter=limit=-0.8dB:attack=2:release=40:asc=1[out]"
            )
        else:
            mix_filter = (
                f"[1:a]{vocal_mastering},volume={vocal_volume},asplit=2[vox_sc][vox_mix];"
                f"[0:a]aloop=loop=-1:size=2e+09,atrim=0:{mix_dur:.4f},afade=t=out:st={fade_start:.4f}:d={fade_dur}[bg_looped];"
                f"[bg_looped][vox_sc]sidechaincompress=threshold=0.025:ratio=4.5:attack=25:release=300[bg_ducked];"
                f"[bg_ducked]volume={bg_volume}[bg];"
                f"[bg][vox_mix]amix=inputs=2:duration=longest:dropout_transition=0:normalize=0,volume=0.5,"  # == old weights=1 1 averaging
                f"alimiter=limit=-0.8dB:attack=2:release=40:asc=1[out]"
            )

        pre = out.with_name(out.stem + ".premaster.wav")
        cmd.extend([
            "-filter_complex", mix_filter,
            "-map", "[out]",
            "-c:a", "pcm_f32le",
            str(pre)
        ])
        print(f"[AudioMixer] Mixing background score and mastered vocals into: {out}")
        try:
            run_checked(cmd, label="AudioMixer.mix")
            AudioMixer.two_pass_loudnorm(pre, out, post_filters=post_trim)
        finally:
            pre.unlink(missing_ok=True)
        return out
