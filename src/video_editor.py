"""
Professional Video, B-Roll & Audio Editing Engine for Medialab Super App.
Provides FFmpeg + VideoToolbox B-Roll compositing (fullscreen / PiP), automated
silence jump-cutting, multi-clip xfade concatenation, cinematic color grading,
speed ramping, YouTube/Instagram smart reframing, and broadcast voice polish.
"""

from __future__ import annotations

import re
import shutil
import subprocess
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

from src.media_utils import build_h264_encode_args, run_checked
from src.platforms import resolve_platform
from src.video_analyzer import VideoAnalyzer

COLOR_PRESETS: Dict[str, str] = {
    "cinematic": "eq=contrast=1.10:brightness=-0.02:saturation=1.14,colorbalance=rs=-0.03:bs=0.05:rh=0.04:bh=-0.03,vignette=PI/6",
    "noir": "hue=s=0,eq=contrast=1.22:brightness=-0.02,vignette=PI/5",
    "warm_editorial": "eq=contrast=1.06:saturation=1.08,colorbalance=rs=0.05:gs=0.02:bs=-0.05:rh=0.04:bh=-0.04",
    "vibrant_reels": "eq=contrast=1.12:brightness=0.02:saturation=1.28:gamma=1.02",
    "clean_studio": "eq=contrast=1.04:brightness=0.02:saturation=1.04",
}

XFADE_TRANSITIONS = (
    "fade",
    "wipeleft",
    "wiperight",
    "slideleft",
    "slideright",
    "smoothleft",
    "smoothright",
    "circleopen",
    "dissolve",
)


def _has_audio_stream(media_path: Path) -> bool:
    res = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "a:0",
            "-show_entries",
            "stream=codec_type",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(media_path),
        ],
        capture_output=True,
        text=True,
    )
    return bool((res.stdout or "").strip())


def _chain_atempo(factor: float) -> str:
    """Build valid FFmpeg chained atempo filters (each stage strictly within [0.5, 2.0])."""
    f = float(factor)
    if f <= 0:
        raise ValueError(f"Speed factor must be > 0 (got {factor})")
    stages: List[str] = []
    while f > 2.0:
        stages.append("atempo=2.0")
        f /= 2.0
    while f < 0.5:
        stages.append("atempo=0.5")
        f *= 2.0
    stages.append(f"atempo={f:.4f}")
    return ",".join(stages)


def _build_piecewise_linear_expr(times: Sequence[float], values: Sequence[int]) -> str:
    """Build an FFmpeg time-dependent piecewise-linear interpolation expression."""
    if not values:
        return "0"
    if len(values) == 1 or len(times) != len(values):
        return str(int(values[0]))
    expr = str(int(values[-1]))
    for i in range(len(values) - 2, -1, -1):
        t0, t1 = float(times[i]), float(times[i + 1])
        v0, v1 = int(values[i]), int(values[i + 1])
        dt = max(0.05, t1 - t0)
        if v0 == v1:
            seg = str(v0)
        else:
            seg = f"({v0}+({v1 - v0})*(t-{t0:.2f})/{dt:.2f})"
        expr = f"if(lt(t,{t1:.2f}),{seg},{expr})"
    return expr


def _estimate_smart_crop_vf(
    video_path: Path,
    src_w: int,
    src_h: int,
    target_w: int,
    target_h: int,
    duration: float,
) -> str:
    """Track active speaker/subject motion+edges via FFmpeg gray stream + NumPy and build crop filter."""
    import numpy as np

    src_aspect = src_w / float(max(1, src_h))
    dst_aspect = target_w / float(max(1, target_h))

    if abs(src_aspect - dst_aspect) <= 0.02:
        return f"scale={target_w}:{target_h}:flags=lanczos,setsar=1"

    if src_aspect > dst_aspect:
        crop_h = src_h - (src_h % 2)
        crop_w = int(round(crop_h * dst_aspect))
        crop_w = min(src_w, max(2, crop_w - (crop_w % 2)))
        axis = "x"
        max_offset = max(0, src_w - crop_w)
    else:
        crop_w = src_w - (src_w % 2)
        crop_h = int(round(crop_w / dst_aspect))
        crop_h = min(src_h, max(2, crop_h - (crop_h % 2)))
        axis = "y"
        max_offset = max(0, src_h - crop_h)

    if max_offset < 4:
        return f"scale={target_w}:{target_h}:force_original_aspect_ratio=increase,crop={target_w}:{target_h},setsar=1"

    gw, gh = 96, 54
    sample_fps = 2.0
    res = subprocess.run(
        [
            "ffmpeg", "-v", "error", "-i", str(video_path),
            "-vf", f"fps={sample_fps},scale={gw}:{gh}:flags=fast_bilinear,format=gray",
            "-f", "rawvideo", "-pix_fmt", "gray", "pipe:1",
        ],
        capture_output=True,
    )
    frame_bytes = gw * gh
    n_frames = len(res.stdout) // frame_bytes
    if n_frames <= 0:
        cx = (src_w - crop_w) // 2
        cy = (src_h - crop_h) // 2
        return f"crop={crop_w}:{crop_h}:{cx}:{cy},scale={target_w}:{target_h}:flags=lanczos,setsar=1"

    frames = np.frombuffer(res.stdout[: n_frames * frame_bytes], dtype=np.uint8).reshape(n_frames, gh, gw).astype(np.float32)

    centers: List[float] = []
    # Focus weight in central head/torso band to resist edge watermarks or letterbox bars
    row_lo, row_hi = int(gh * 0.10), int(gh * 0.85)
    col_lo, col_hi = int(gw * 0.08), int(gw * 0.92)
    coords = np.arange(gw if axis == "x" else gh, dtype=np.float32)

    for idx in range(n_frames):
        cur = frames[idx]
        if axis == "x":
            band = cur[row_lo:row_hi, :]
            edges = np.abs(np.diff(band, axis=1, prepend=band[:, :1])).sum(axis=0)
            motion = (
                np.abs(band - frames[idx - 1][row_lo:row_hi, :]).sum(axis=0)
                if idx > 0
                else edges * 0.5
            )
            sal = motion * 0.72 + edges * 0.28
        else:
            band = cur[:, col_lo:col_hi]
            edges = np.abs(np.diff(band, axis=0, prepend=band[:1, :])).sum(axis=1)
            motion = (
                np.abs(band - frames[idx - 1][:, col_lo:col_hi]).sum(axis=1)
                if idx > 0
                else edges * 0.5
            )
            sal = motion * 0.72 + edges * 0.28

        if float(sal.sum()) <= 1e-3:
            centers.append(0.5)
            continue
        peak = int(np.argmax(sal))
        radius = 14 if axis == "x" else 10
        lo = max(0, peak - radius)
        hi = min(len(sal), peak + radius + 1)
        win = sal[lo:hi]
        win_sum = float(win.sum())
        c_px = float((coords[lo:hi] * win).sum() / win_sum) if win_sum > 1e-3 else float(peak)
        centers.append(c_px / float(max(1, len(sal) - 1)))

    # Bidirectional moving average smoothing to eliminate camera micro-jitter
    smoothed = np.convolve(np.pad(np.array(centers, dtype=np.float32), 2, mode="edge"), np.ones(5) / 5.0, mode="valid")
    step = max(1, len(smoothed) // 12)
    sample_indices = list(range(0, len(smoothed), step))
    if sample_indices[-1] != len(smoothed) - 1:
        sample_indices.append(len(smoothed) - 1)

    times = [round(min(duration, i / sample_fps), 2) for i in sample_indices]
    if axis == "x":
        xs = [int(max(0, min(max_offset, round(smoothed[i] * src_w - crop_w / 2.0)))) for i in sample_indices]
        x_expr = _build_piecewise_linear_expr(times, xs)
        return f"crop={crop_w}:{crop_h}:x='{x_expr}':y=0,scale={target_w}:{target_h}:flags=lanczos,setsar=1"
    else:
        ys = [int(max(0, min(max_offset, round(smoothed[i] * src_h - crop_h / 2.0)))) for i in sample_indices]
        y_expr = _build_piecewise_linear_expr(times, ys)
        return f"crop={crop_w}:{crop_h}:x=0:y='{y_expr}',scale={target_w}:{target_h}:flags=lanczos,setsar=1"


class VideoEditor:
    """Pro NLE operations backed by hardware-accelerated FFmpeg."""

    @staticmethod
    def insert_broll(
        a_roll_video: str | Path,
        b_roll_video: str | Path,
        output_path: str | Path,
        *,
        start_sec: float = 0.0,
        duration_sec: Optional[float] = None,
        mode: str = "fullscreen",  # "fullscreen" | "pip"
        pip_position: str = "top-right",
        bitrate: str = "16000k",
    ) -> Path:
        """Composite B-Roll clip cleanly over A-Roll while preserving A-Roll audio."""
        a_in = Path(a_roll_video).resolve()
        b_in = Path(b_roll_video).resolve()
        out = Path(output_path).resolve()
        out.parent.mkdir(parents=True, exist_ok=True)
        if not a_in.exists():
            raise FileNotFoundError(f"A-Roll video not found: {a_in}")
        if not b_in.exists():
            raise FileNotFoundError(f"B-Roll video not found: {b_in}")

        a_meta = VideoAnalyzer.probe(a_in)
        b_meta = VideoAnalyzer.probe(b_in)
        b_dur = duration_sec if duration_sec and duration_sec > 0 else min(max(0.5, b_meta.duration), max(0.5, a_meta.duration - start_sec))
        t0 = max(0.0, float(start_sec))
        t1 = min(a_meta.duration, t0 + float(b_dur))
        eff_dur = max(0.2, t1 - t0)
        eff_mode = (mode or "fullscreen").strip().lower()

        if eff_mode == "pip":
            pip_w = max(180, int(round(a_meta.width * 0.34)) // 2 * 2)
            pad = max(24, int(round(min(a_meta.width, a_meta.height) * 0.04)))
            pos_map = {
                "top-right": (f"W-w-{pad}", f"{pad}"),
                "top-left": (f"{pad}", f"{pad}"),
                "bottom-right": (f"W-w-{pad}", f"H-h-{pad}"),
                "bottom-left": (f"{pad}", f"H-h-{pad}"),
            }
            ox, oy = pos_map.get(pip_position, pos_map["top-right"])
            vf_complex = (
                f"[1:v]trim=0:{eff_dur:.3f},setpts=PTS-STARTPTS+{t0:.3f}/TB,"
                f"scale={pip_w}:-2,setsar=1[broll];"
                f"[0:v][broll]overlay=x={ox}:y={oy}:enable='between(t,{t0:.3f},{t1:.3f})'[vout]"
            )
        elif eff_mode == "fullscreen":
            vf_complex = (
                f"[1:v]trim=0:{eff_dur:.3f},setpts=PTS-STARTPTS+{t0:.3f}/TB,"
                f"scale={a_meta.width}:{a_meta.height}:force_original_aspect_ratio=increase,"
                f"crop={a_meta.width}:{a_meta.height},setsar=1[broll];"
                f"[0:v][broll]overlay=x=0:y=0:enable='between(t,{t0:.3f},{t1:.3f})'[vout]"
            )
        else:
            raise ValueError(f"Unsupported B-Roll mode {mode!r}; expected 'fullscreen' or 'pip'.")

        cmd = ["ffmpeg", "-y", "-i", str(a_in), "-i", str(b_in), "-filter_complex", vf_complex, "-map", "[vout]"]
        if _has_audio_stream(a_in):
            cmd.extend(["-map", "0:a:0", "-c:a", "aac", "-b:a", "320k"])
        else:
            cmd.append("-an")
        cmd.extend(build_h264_encode_args(bitrate))
        cmd.append(str(out))

        print(f"[VideoEditor] Inserting {eff_mode} B-Roll ({b_in.name}) at {t0:.2f}s..{t1:.2f}s -> {out.name}")
        run_checked(cmd, label="VideoEditor.insert_broll")
        return out

    @staticmethod
    def detect_active_speech_windows(
        media_path: str | Path,
        *,
        noise_db: str = "-34dB",
        min_silence_sec: float = 0.45,
        pad_sec: float = 0.08,
    ) -> List[Tuple[float, float]]:
        """Analyze audio silences via FFmpeg silencedetect and return active spoken [start, end] spans."""
        in_p = Path(media_path).resolve()
        meta = VideoAnalyzer.probe(in_p)
        total = max(0.1, float(meta.duration))
        if not _has_audio_stream(in_p):
            return [(0.0, total)]

        res = subprocess.run(
            [
                "ffmpeg",
                "-i",
                str(in_p),
                "-af",
                f"silencedetect=noise={noise_db}:d={min_silence_sec}",
                "-f",
                "null",
                "-",
            ],
            capture_output=True,
            text=True,
        )
        log = res.stderr or ""
        starts = [float(x) for x in re.findall(r"silence_start:\s*([0-9.]+)", log)]
        ends = [float(x) for x in re.findall(r"silence_end:\s*([0-9.]+)", log)]
        if not starts:
            return [(0.0, total)]

        silences: List[Tuple[float, float]] = []
        for idx, s0 in enumerate(starts):
            s1 = ends[idx] if idx < len(ends) else total
            silences.append((max(0.0, s0), min(total, s1)))

        windows: List[Tuple[float, float]] = []
        cursor = 0.0
        for s0, s1 in silences:
            w0 = max(0.0, cursor - pad_sec) if windows else 0.0
            w1 = min(total, s0 + pad_sec)
            if w1 - w0 >= 0.12:
                windows.append((round(w0, 3), round(w1, 3)))
            cursor = s1
        if total - cursor >= 0.12:
            w0 = max(0.0, cursor - pad_sec)
            windows.append((round(w0, 3), round(total, 3)))
        return windows or [(0.0, total)]

    @staticmethod
    def remove_silences(
        video_path: str | Path,
        output_path: str | Path,
        *,
        noise_db: str = "-34dB",
        min_silence_sec: float = 0.45,
        pad_sec: float = 0.08,
        bitrate: str = "16000k",
    ) -> Path:
        """Auto Jump-Cut: strips quiet pauses while preserving crisp A/V sync."""
        v_in = Path(video_path).resolve()
        out = Path(output_path).resolve()
        out.parent.mkdir(parents=True, exist_ok=True)
        meta = VideoAnalyzer.probe(v_in)
        windows = VideoEditor.detect_active_speech_windows(
            v_in, noise_db=noise_db, min_silence_sec=min_silence_sec, pad_sec=pad_sec
        )

        if len(windows) <= 1 and (windows[0][1] - windows[0][0]) >= meta.duration - 0.15:
            shutil.copy2(v_in, out)
            return out

        has_a = _has_audio_stream(v_in)
        parts: List[str] = []
        cat_inputs: List[str] = []
        for i, (w0, w1) in enumerate(windows):
            parts.append(f"[0:v]trim=start={w0:.3f}:end={w1:.3f},setpts=PTS-STARTPTS[v{i}]")
            cat_inputs.append(f"[v{i}]")
            if has_a:
                parts.append(f"[0:a]atrim=start={w0:.3f}:end={w1:.3f},asetpts=PTS-STARTPTS[a{i}]")
                cat_inputs.append(f"[a{i}]")

        n = len(windows)
        if has_a:
            parts.append(f"{''.join(cat_inputs)}concat=n={n}:v=1:a=1[vout][aout]")
        else:
            parts.append(f"{''.join(cat_inputs)}concat=n={n}:v=1:a=0[vout]")

        cmd = ["ffmpeg", "-y", "-i", str(v_in), "-filter_complex", ";".join(parts), "-map", "[vout]"]
        if has_a:
            cmd.extend(["-map", "[aout]", "-c:a", "aac", "-b:a", "320k"])
        else:
            cmd.append("-an")
        cmd.extend(build_h264_encode_args(bitrate))
        cmd.append(str(out))

        print(f"[VideoEditor] Auto Jump-Cut keeping {n} active segments from {v_in.name} -> {out.name}")
        run_checked(cmd, label="VideoEditor.remove_silences")
        return out

    @staticmethod
    def concat_clips(
        clips: Sequence[str | Path],
        output_path: str | Path,
        *,
        transition: str = "fade",
        transition_sec: float = 0.4,
        bitrate: str = "16000k",
    ) -> Path:
        """Join multiple clips smoothly with xfade visual transitions and audio crossfades."""
        if len(clips) < 2:
            raise ValueError("concat_clips requires at least 2 input video clips.")
        paths = [Path(c).resolve() for c in clips]
        for p in paths:
            if not p.exists():
                raise FileNotFoundError(f"Clip not found: {p}")
        out = Path(output_path).resolve()
        out.parent.mkdir(parents=True, exist_ok=True)

        metas = [VideoAnalyzer.probe(p) for p in paths]
        tw, th = metas[0].width, metas[0].height
        fps = max(24, int(round(metas[0].fps or 30)))
        all_audio = all(_has_audio_stream(p) for p in paths)

        eff_trans = (transition or "fade").strip().lower()
        t_dur = max(0.0, float(transition_sec)) if eff_trans != "cut" else 0.0
        if eff_trans != "cut" and eff_trans not in XFADE_TRANSITIONS:
            raise ValueError(f"Unsupported transition {transition!r}. Choose from 'cut' or {XFADE_TRANSITIONS}")

        cmd = ["ffmpeg", "-y"]
        for p in paths:
            cmd.extend(["-i", str(p)])

        filters: List[str] = []
        for idx in range(len(paths)):
            filters.append(
                f"[{idx}:v]scale={tw}:{th}:force_original_aspect_ratio=decrease,"
                f"pad={tw}:{th}:(ow-iw)/2:(oh-ih)/2,fps={fps},setsar=1,format=yuv420p[vn{idx}]"
            )
            if all_audio:
                filters.append(f"[{idx}:a]aformat=sample_rates=48000:channel_layouts=stereo,asetpts=PTS-STARTPTS[an{idx}]")

        if t_dur <= 0.0:
            v_ins = "".join(f"[vn{i}]" for i in range(len(paths)))
            if all_audio:
                pair_ins = "".join(f"[vn{i}][an{i}]" for i in range(len(paths)))
                filters.append(f"{pair_ins}concat=n={len(paths)}:v=1:a=1[vout][aout]")
            else:
                filters.append(f"{v_ins}concat=n={len(paths)}:v=1:a=0[vout]")
        else:
            cur_v = "[vn0]"
            cur_a = "[an0]"
            acc_dur = metas[0].duration
            for idx in range(1, len(paths)):
                clip_t = min(t_dur, max(0.1, metas[idx].duration * 0.4), max(0.1, acc_dur * 0.4))
                offset = max(0.05, acc_dur - clip_t)
                nxt_v = f"[vx{idx}]" if idx < len(paths) - 1 else "[vout]"
                filters.append(f"{cur_v}[vn{idx}]xfade=transition={eff_trans}:duration={clip_t:.3f}:offset={offset:.3f}{nxt_v}")
                cur_v = nxt_v
                if all_audio:
                    nxt_a = f"[ax{idx}]" if idx < len(paths) - 1 else "[aout]"
                    filters.append(f"{cur_a}[an{idx}]acrossfade=d={clip_t:.3f}{nxt_a}")
                    cur_a = nxt_a
                acc_dur = offset + metas[idx].duration

        cmd.extend(["-filter_complex", ";".join(filters), "-map", "[vout]"])
        if all_audio:
            cmd.extend(["-map", "[aout]", "-c:a", "aac", "-b:a", "320k"])
        else:
            cmd.append("-an")
        cmd.extend(build_h264_encode_args(bitrate))
        cmd.append(str(out))

        print(f"[VideoEditor] Concatenating {len(paths)} clips ({eff_trans}, {t_dur}s) -> {out.name}")
        run_checked(cmd, label="VideoEditor.concat_clips")
        return out

    @staticmethod
    def color_grade(
        video_path: str | Path,
        output_path: str | Path,
        *,
        preset: str = "cinematic",
        bitrate: str = "16000k",
    ) -> Path:
        """Apply cinematic LUT-style color grading preset to video while keeping original audio."""
        v_in = Path(video_path).resolve()
        out = Path(output_path).resolve()
        out.parent.mkdir(parents=True, exist_ok=True)
        key = (preset or "cinematic").strip().lower()
        if key not in COLOR_PRESETS:
            raise ValueError(f"Unsupported color preset {preset!r}. Choose from {list(COLOR_PRESETS)}")

        vf = COLOR_PRESETS[key]
        cmd = ["ffmpeg", "-y", "-i", str(v_in), "-vf", vf]
        if _has_audio_stream(v_in):
            cmd.extend(["-c:a", "copy"])
        else:
            cmd.append("-an")
        cmd.extend(build_h264_encode_args(bitrate))
        cmd.append(str(out))

        print(f"[VideoEditor] Color grading ({key}) {v_in.name} -> {out.name}")
        run_checked(cmd, label="VideoEditor.color_grade")
        return out

    @staticmethod
    def change_speed(
        video_path: str | Path,
        output_path: str | Path,
        *,
        factor: float = 1.25,
        bitrate: str = "16000k",
    ) -> Path:
        """Change playback speed (0.25x .. 4.0x) with chained pitch-safe audio tempo adjustment."""
        v_in = Path(video_path).resolve()
        out = Path(output_path).resolve()
        out.parent.mkdir(parents=True, exist_ok=True)
        f = float(factor)
        if f < 0.25 or f > 4.0:
            raise ValueError(f"Speed factor must be within [0.25, 4.0] (got {factor})")

        has_a = _has_audio_stream(v_in)
        cmd = ["ffmpeg", "-y", "-i", str(v_in), "-filter:v", f"setpts={1.0/f:.5f}*PTS"]
        if has_a:
            cmd.extend(["-filter:a", _chain_atempo(f), "-c:a", "aac", "-b:a", "320k"])
        else:
            cmd.append("-an")
        cmd.extend(build_h264_encode_args(bitrate))
        cmd.append(str(out))

        print(f"[VideoEditor] Changing speed x{f:.2f} on {v_in.name} -> {out.name}")
        run_checked(cmd, label="VideoEditor.change_speed")
        return out

    @staticmethod
    def reframe(
        video_path: str | Path,
        output_path: str | Path,
        *,
        platform: str = "instagram",
        blur_bg: bool = True,
        smart_track: bool = False,
        bitrate: str = "16000k",
    ) -> Path:
        """Reframe any video cleanly for YouTube (16:9) or Instagram (9:16 Reels, 4:5 Feed, 1:1 Square)."""
        v_in = Path(video_path).resolve()
        out = Path(output_path).resolve()
        out.parent.mkdir(parents=True, exist_ok=True)
        plat = resolve_platform(platform)
        tw, th = plat.width, plat.height

        if smart_track:
            meta = VideoAnalyzer.probe(v_in)
            vf = _estimate_smart_crop_vf(v_in, meta.width, meta.height, tw, th, max(0.5, meta.duration))
            cmd = ["ffmpeg", "-y", "-i", str(v_in), "-vf", vf]
            if _has_audio_stream(v_in):
                cmd.extend(["-c:a", "copy"])
            else:
                cmd.append("-an")
        elif blur_bg:
            vf = (
                f"[0:v]split=2[bg][fg];"
                f"[bg]scale={tw}:{th}:force_original_aspect_ratio=increase,crop={tw}:{th},boxblur=24:4[bgblur];"
                f"[fg]scale={tw}:{th}:force_original_aspect_ratio=decrease[fgfit];"
                f"[bgblur][fgfit]overlay=(W-w)/2:(H-h)/2,setsar=1[vout]"
            )
            cmd = ["ffmpeg", "-y", "-i", str(v_in), "-filter_complex", vf, "-map", "[vout]"]
            if _has_audio_stream(v_in):
                cmd.extend(["-map", "0:a:0", "-c:a", "copy"])
            else:
                cmd.append("-an")
        else:
            vf = f"scale={tw}:{th}:force_original_aspect_ratio=increase,crop={tw}:{th},setsar=1"
            cmd = ["ffmpeg", "-y", "-i", str(v_in), "-vf", vf]
            if _has_audio_stream(v_in):
                cmd.extend(["-c:a", "copy"])
            else:
                cmd.append("-an")

        cmd.extend(build_h264_encode_args(bitrate))
        cmd.append(str(out))

        print(f"[VideoEditor] Reframing {v_in.name} -> {plat.id} ({tw}x{th}, blur_bg={blur_bg}, smart_track={smart_track})")
        run_checked(cmd, label="VideoEditor.reframe")
        return out

    @staticmethod
    def enhance_voice(
        media_path: str | Path,
        output_path: str | Path,
    ) -> Path:
        """Apply broadcast voice EQ, compression, and EBU R128 -14 LUFS loudness polish to audio or video."""
        in_p = Path(media_path).resolve()
        out = Path(output_path).resolve()
        out.parent.mkdir(parents=True, exist_ok=True)
        af = (
            "highpass=f=75,"
            "equalizer=f=220:t=q:w=1.2:g=2.4,"
            "equalizer=f=480:t=q:w=1.5:g=-1.8,"
            "equalizer=f=3400:t=q:w=1.2:g=3.0,"
            "acompressor=threshold=-18dB:ratio=3:attack=12:release=120,"
            "loudnorm=I=-14:TP=-1.0:LRA=11"
        )
        is_video_out = out.suffix.lower() in (".mp4", ".mov", ".mkv", ".webm")
        cmd = ["ffmpeg", "-y", "-i", str(in_p), "-af", af]
        if is_video_out:
            cmd.extend(["-c:v", "copy", "-c:a", "aac", "-b:a", "320k"])
        elif out.suffix.lower() == ".mp3":
            cmd.extend(["-vn", "-c:a", "libmp3lame", "-b:a", "320k"])
        else:
            cmd.extend(["-vn", "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le"])
        cmd.append(str(out))

        print(f"[VideoEditor] Enhancing broadcast vocal clarity (-14 LUFS) -> {out.name}")
        run_checked(cmd, label="VideoEditor.enhance_voice")
        return out

    @staticmethod
    def fade_audio(
        media_path: str | Path,
        output_path: str | Path,
        *,
        fade_in: float = 0.35,
        fade_out: float = 0.60,
    ) -> Path:
        """Apply clean audio fade-in and fade-out to standalone audio or video tracks."""
        in_p = Path(media_path).resolve()
        out = Path(output_path).resolve()
        out.parent.mkdir(parents=True, exist_ok=True)
        meta = VideoAnalyzer.probe(in_p)
        dur = max(0.5, float(meta.duration))
        fi = min(max(0.0, float(fade_in)), dur * 0.4)
        fo = min(max(0.0, float(fade_out)), dur * 0.4)
        fo_start = max(0.0, dur - fo)

        filters: List[str] = []
        if fi > 0:
            filters.append(f"afade=t=in:st=0:d={fi:.3f}")
        if fo > 0:
            filters.append(f"afade=t=out:st={fo_start:.3f}:d={fo:.3f}")
        af = ",".join(filters) or "anull"

        is_video_out = out.suffix.lower() in (".mp4", ".mov", ".mkv", ".webm")
        cmd = ["ffmpeg", "-y", "-i", str(in_p), "-af", af]
        if is_video_out:
            cmd.extend(["-c:v", "copy", "-c:a", "aac", "-b:a", "320k"])
        else:
            cmd.extend(["-vn", "-ar", "48000", "-c:a", "pcm_s16le"])
        cmd.append(str(out))

        print(f"[VideoEditor] Applying audio fades (in={fi}s, out={fo}s) -> {out.name}")
        run_checked(cmd, label="VideoEditor.fade_audio")
        return out
