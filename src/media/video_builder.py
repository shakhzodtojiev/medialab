from __future__ import annotations
import subprocess
from pathlib import Path
from typing import List, Optional, Tuple
import numpy as np
import soundfile as sf
from src.core.config import CARD_OVERLAY_X, CARD_OVERLAY_Y
from src.core.media_utils import AAC, build_h264_encode_args, run_checked


def _build_retime_chain(
    audio_dur: float,
    video_dur: float,
    scale_filter: Optional[str] = None,
) -> Optional[str]:
    """Return FFmpeg filter expression to extend/scale video when audio exceeds video duration."""
    parts: List[str] = []
    if video_dur > 0 and audio_dur > video_dur:
        ratio = (audio_dur + 0.15) / video_dur
        if ratio <= 1.40:
            parts.append(f"setpts={ratio:.4f}*PTS")
        else:
            parts.append("loop=loop=-1:size=32767:start=0")
    if scale_filter:
        parts.append(scale_filter)
    return ",".join(parts) if parts else None


class VideoBuilder:
    """Builds final high-bitrate video with cross-platform hardware/software H.264 acceleration."""

    @staticmethod
    def _probe_dimensions(video_path: str | Path) -> Tuple[int, int]:
        probe_cmd = [
            "ffprobe", "-v", "error",
            "-select_streams", "v:0",
            "-show_entries", "stream=width,height",
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(video_path),
        ]
        res = subprocess.run(probe_cmd, capture_output=True, text=True)
        parts = (res.stdout or "").split()
        if res.returncode == 0 and len(parts) >= 2:
            try:
                return int(parts[0]), int(parts[1])
            except ValueError:
                pass
        return 1920, 1080

    @staticmethod
    def _resolve_4k_scale_filter(video_path: str | Path) -> str:
        """Preserve landscape (3840x2160) vs portrait (2160x3840) orientation for 4K upscaling."""
        w, h = VideoBuilder._probe_dimensions(video_path)
        if h > w:
            return "scale=2160:3840:flags=lanczos"
        return "scale=3840:2160:flags=lanczos"

    @staticmethod
    def _probe_fps(video_path: str | Path) -> str:
        """The frame rate as ffprobe writes it, e.g. 24000/1001."""
        return run_checked(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate",
                            "-of", "default=noprint_wrappers=1:nokey=1", str(video_path)], label="VideoBuilder.probe").stdout.strip()

    @staticmethod
    def _get_video_duration(video_path: str | Path) -> float:
        probe_cmd = [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(video_path),
        ]
        res = run_checked(probe_cmd, label="VideoBuilder.probe")
        return float(res.stdout.strip())

    @staticmethod
    def build_dubbed(
        video_path: str | Path,
        audio_path: str | Path,
        output_path: str | Path,
        video_bitrate: str = "20000k",
        audio_bitrate: str = "320k",
        resolution: Optional[str] = None,
        overlays: Optional[list] = None,
    ) -> Path:
        """The dubbed video. `overlays`: Uzbek labels over the original's, (clip, first frame, last frame) each."""
        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)

        a_info = sf.info(str(audio_path))
        audio_dur = a_info.duration
        video_dur = VideoBuilder._get_video_duration(video_path)

        is_4k = resolution in ["4k", "2160p", "3840x2160"]
        if is_4k and video_bitrate == "20000k":
            video_bitrate = "40000k"

        scale_filter = VideoBuilder._resolve_4k_scale_filter(video_path) if is_4k else None
        retime_expr = _build_retime_chain(audio_dur, video_dur, scale_filter=scale_filter)

        if overlays:
            from src.dubbing.labels import overlay_chain

            if audio_dur > video_dur + 1.0:
                raise ValueError(f"the voice ({audio_dur:.1f} s) runs past the video ({video_dur:.1f} s): shorten the last lines")
            v_map = "[labelled]"
            extra_args = [
                "-filter_complex", overlay_chain(overlays, VideoBuilder._probe_fps(video_path), 2, before=scale_filter),
                *build_h264_encode_args(video_bitrate, is_4k=is_4k),
            ]
        elif retime_expr:
            if audio_dur > video_dur:
                v_map = "[vout]"
                extra_args = [
                    "-filter_complex", f"[0:v]{retime_expr}[vout]",
                    *build_h264_encode_args(video_bitrate, is_4k=is_4k),
                ]
            else:
                v_map = "0:v:0"
                extra_args = [
                    "-vf", retime_expr,
                    *build_h264_encode_args(video_bitrate, is_4k=is_4k),
                ]
        else:
            probe_c = subprocess.run(
                [
                    "ffprobe", "-v", "error",
                    "-select_streams", "v:0",
                    "-show_entries", "stream=codec_name",
                    "-of", "default=noprint_wrappers=1:nokey=1",
                    str(video_path),
                ],
                capture_output=True,
                text=True,
            )
            in_codec = probe_c.stdout.strip().lower()
            v_map = "0:v:0"
            if in_codec in ["h264", "avc1"]:
                extra_args = ["-c:v", "copy"]
            else:
                extra_args = build_h264_encode_args(video_bitrate, is_4k=is_4k)

        cmd = [
            "ffmpeg", "-y",
            "-i", str(video_path),
            "-i", str(audio_path),
            *(arg for clip, _first, _last in overlays or [] for arg in ("-i", str(clip))),
            *extra_args,
            "-map", v_map,
            "-map", "1:a:0",
            *AAC,
            "-b:a", audio_bitrate,
            "-ar", "48000",
            "-shortest",
            str(out),
        ]
        print(f"[VideoBuilder] Rendering dubbed video to: {out} (Video: {video_bitrate}, Audio: {audio_bitrate})")
        run_checked(cmd, label="VideoBuilder.build_dubbed")
        return out

    @staticmethod
    def replace_audio(finished: str | Path, audio_path: str | Path, audio_bitrate: str = "320k") -> Path:
        """New sound under a finished file's picture, which is copied, not encoded again (4K of 26 minutes: seconds, not 13 min)."""
        out = Path(finished).resolve()
        temp = out.with_suffix(".sound_temp.mp4")
        try:
            run_checked(["ffmpeg", "-y", "-i", str(out), "-i", str(audio_path), "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy",
                         *AAC, "-b:a", audio_bitrate, "-ar", "48000", "-shortest", str(temp)], label="VideoBuilder.replace_audio")
            temp.replace(out)
        finally:
            temp.unlink(missing_ok=True)
        return out

    @staticmethod
    def embed_cover_art(
        video_path: str | Path,
        thumbnail_path: str | Path,
        output_path: Optional[str | Path] = None,
    ) -> Path:
        """
        Embeds a thumbnail image directly into the MP4 container as cover art / poster frame (attached_pic).
        Zero re-encoding (stream copy) in ~0.2s.
        """
        v_in = Path(video_path).resolve()
        thumb = Path(thumbnail_path).resolve()
        temp_out = v_in.with_suffix(".cover_temp.mp4")
        final_out = Path(output_path).resolve() if output_path else v_in

        cmd = [
            "ffmpeg", "-y",
            "-i", str(v_in),
            "-i", str(thumb),
            "-map", "0:v:0",
            "-map", "0:a:0?",
            "-map", "1:v:0",
            "-c", "copy",
            "-disposition:v:1", "attached_pic",
            str(temp_out),
        ]
        try:
            run_checked(cmd, label="VideoBuilder.embed_cover_art")
            temp_out.replace(final_out)
        except Exception:
            temp_out.unlink(missing_ok=True)
            raise
        print(f"[VideoBuilder] Embedded cover art thumbnail into: {final_out}")
        return final_out

    @staticmethod
    def build_full(
        video_path: str | Path,
        audio_path: str | Path,
        cards_dir: str | Path,
        output_path: str | Path,
        cards_timing: list = None,
        video_bitrate: str = "20000k",
        audio_bitrate: str = "320k",
        overlay_x: int = None,
        overlay_y: int = None,
        mask_underlying: Optional[bool] = None,
        resolution: Optional[str] = None,
    ) -> Path:
        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)

        cards = cards_timing or []
        c_dir = Path(cards_dir)

        pos_x = overlay_x if overlay_x is not None else CARD_OVERLAY_X
        pos_y = overlay_y if overlay_y is not None else CARD_OVERLAY_Y

        a_info = sf.info(str(audio_path))
        audio_dur = a_info.duration
        video_dur = VideoBuilder._get_video_duration(video_path)

        is_4k = resolution in ["4k", "2160p", "3840x2160"]
        if is_4k and video_bitrate == "20000k":
            video_bitrate = "40000k"

        blank_card_path = c_dir / "blank_card.png"
        if mask_underlying is None:
            use_blank_card = blank_card_path.exists()
        else:
            use_blank_card = mask_underlying and blank_card_path.exists()

        if not cards and not use_blank_card:
            return VideoBuilder.build_dubbed(
                video_path=video_path,
                audio_path=audio_path,
                output_path=out,
                video_bitrate=video_bitrate,
                audio_bitrate=audio_bitrate,
                resolution=resolution,
            )

        inputs = ["-i", str(video_path), "-i", str(audio_path)]
        filter_chains = []

        retime_only = _build_retime_chain(audio_dur, video_dur)
        if retime_only:
            filter_chains.append(f"[0:v]{retime_only}[v_base]")
            prev_v = "v_base"
        else:
            prev_v = "0:v"

        input_idx = 2
        # Permanent blank card layer to eliminate ANY underlying foreign subtitle text
        if use_blank_card:
            inputs.extend(["-i", str(blank_card_path)])
            filter_chains.append(
                f"[{prev_v}][{input_idx}:v]overlay={pos_x}:{pos_y}:enable='between(t,0,99999)'[v_clean_base]"
            )
            prev_v = "v_clean_base"
            input_idx += 1

        total_cards = len(cards)
        for i, item in enumerate(cards):
            start = item.start if hasattr(item, "start") else item[0]
            end = item.end if hasattr(item, "end") else item[1]
            card_filename = f"card_{i}.png"
            card_path = c_dir / card_filename
            inputs.extend(["-i", str(card_path)])

            is_final_card = i == total_cards - 1
            next_v = "vout" if (is_final_card and not is_4k) else f"v{input_idx}"
            filter_chains.append(
                f"[{prev_v}][{input_idx}:v]overlay={pos_x}:{pos_y}:enable='between(t,{start},{end})'[{next_v}]"
            )
            prev_v = next_v
            input_idx += 1

        if is_4k:
            scale_4k = VideoBuilder._resolve_4k_scale_filter(video_path)
            filter_chains.append(f"[{prev_v}]{scale_4k}[vout]")
            prev_v = "vout"

        filter_complex = ";".join(filter_chains)

        cmd = [
            "ffmpeg", "-y",
            *inputs,
            "-filter_complex", filter_complex,
            "-map", f"[{prev_v}]",
            "-map", "1:a:0",
            *build_h264_encode_args(video_bitrate, is_4k=is_4k),
            *AAC,
            "-b:a", audio_bitrate,
            "-ar", "48000",
            "-shortest",
            str(out),
        ]
        print(f"[VideoBuilder] Rendering full video with subtitles to: {out}")
        run_checked(cmd, label="VideoBuilder.build_full")
        return out

    @staticmethod
    def find_frame_flickers(
        frames: np.ndarray,
        fps: float = 30.0,
        reversal_threshold: float = 9.5,
        mad_threshold: float = 12.0,
    ) -> List[Tuple[int, float, float, float]]:
        """Detect isolated single-frame visual glitches / flashes via bidirectional diff reversal.

        Returns list of (frame_idx, time_sec, mad, reversal_amp) where a sudden frame jump
        immediately reverses on the next frame (characteristic of compositor tiling or flash).
        The first and the last frame have nothing on one side: there a jump three times the next
        one is a frame that stands alone (reversal_amp 0).
        """
        if frames.ndim != 4 or frames.shape[0] < 3:
            return []
        n, safe_fps = frames.shape[0], float(fps) if fps > 0 else 30.0
        anomalies: List[Tuple[int, float, float, float]] = []

        def diff(i: int) -> np.ndarray:
            return frames[i].astype(np.float32) - frames[i - 1].astype(np.float32)

        def flag(i: int, mad: float, rev: float = 0.0) -> None:
            anomalies.append((i, round(i / safe_fps, 3), round(mad, 2), round(rev, 2)))

        d1 = first = diff(1)
        d2 = diff(2)
        jump, after = float(np.mean(np.abs(first))), float(np.mean(np.abs(d2)))
        if jump > mad_threshold and jump > 3 * after:
            flag(0, jump)
        mad = jump
        for i in range(1, n - 1):
            d2 = diff(i + 1)
            if mad > mad_threshold:
                rev = float(np.mean(np.minimum(np.abs(d1), np.abs(d2)) * (d1 * d2 < -9.0)))
                if rev > reversal_threshold:
                    flag(i, mad, rev)
            before, d1, mad = mad, d2, float(np.mean(np.abs(d2)))
        if mad > mad_threshold and mad > 3 * before:
            flag(n - 1, mad)
        return anomalies

    @staticmethod
    def detect_video_flicker(
        video_path: str | Path,
        reversal_threshold: float = 9.5,
        mad_threshold: float = 12.0,
        width: int = 320,
        height: int = 180,
    ) -> List[Tuple[int, float, float, float]]:
        """Decode video at lightweight proxy resolution and flag single-frame compositor glitches."""
        v_path = Path(video_path)
        if not v_path.exists():
            return []

        fps_cmd = [
            "ffprobe", "-v", "error",
            "-select_streams", "v:0",
            "-show_entries", "stream=r_frame_rate",
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(v_path),
        ]
        fps = 30.0
        try:
            fps_str = subprocess.check_output(fps_cmd, text=True).strip()
            if "/" in fps_str:
                num, den = fps_str.split("/", 1)
                fps = float(num) / float(den) if float(den) > 0 else 30.0
            elif fps_str:
                fps = float(fps_str)
        except Exception:
            fps = 30.0

        cmd = [
            "ffmpeg", "-v", "error", "-i", str(v_path),
            "-vf", f"scale={width}:{height}",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-",
        ]
        res = subprocess.run(cmd, capture_output=True)
        if res.returncode != 0:
            err = (res.stderr or b"").decode("utf-8", errors="replace").strip()
            raise RuntimeError(f"[VideoBuilder.detect_video_flicker] ffmpeg failed (exit {res.returncode}):\n{err[-1200:]}")
        raw = res.stdout
        frame_bytes = width * height * 3
        n_frames = len(raw) // frame_bytes
        if n_frames < 3:
            return []
        arr = np.frombuffer(raw, dtype=np.uint8, count=n_frames * frame_bytes).reshape(n_frames, height, width, 3)
        return VideoBuilder.find_frame_flickers(
            arr,
            fps=fps,
            reversal_threshold=reversal_threshold,
            mad_threshold=mad_threshold,
        )

    @staticmethod
    def stray_frames(video: str | Path, draft: str | Path, limit: float = 10.0) -> Optional[List[int]]:
        """Frames of a render that differ from the same frame of its draft while the frames around them do not: a filmed picture
        that stayed behind or is missing (the browser's screenshot came too early), however small. None: not of the same length,
        so not the same video.

        Measured as the worst of 16 x 9 squares; on the 4K film of 2026-12-25 faulty frames stood 19 to 180 above their
        neighbours, sound ones at most 5.
        """
        wide, high = VideoBuilder._probe_dimensions(video)
        w, h = (480, 270) if wide >= high else (270, 480)
        size, square = w * h, 30
        readers = [subprocess.Popen(["ffmpeg", "-v", "error", "-hwaccel", "auto", "-i", str(v), "-vf", f"scale={w}:{h}:flags=area,format=gray", "-f", "rawvideo", "-"],
                                    stdout=subprocess.PIPE, bufsize=size * 8) for v in (video, draft)]
        worst: List[float] = []
        try:
            while True:
                a, b = (r.stdout.read(size) for r in readers)
                if len(a) < size or len(b) < size:
                    break
                off = np.abs(np.frombuffer(a, np.uint8).astype(np.int16) - np.frombuffer(b, np.uint8)).reshape(h // square, square, w // square, square)
                worst.append(float(off.mean((1, 3)).max()))
            same_length = len(a) == len(b) == 0
        finally:
            for r in readers:
                r.stdout.close()
                r.wait()
        if not same_length or not worst:
            return None
        around = np.median(np.lib.stride_tricks.sliding_window_view(np.pad(worst, 15, mode="edge"), 31), axis=1)
        return [int(i) for i in np.nonzero(np.array(worst) - around > limit)[0]]
