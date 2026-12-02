from __future__ import annotations
import shutil
import subprocess
from pathlib import Path
from typing import List, Optional, Tuple
import numpy as np
import soundfile as sf
from src.config import CARD_OVERLAY_X, CARD_OVERLAY_Y, SUBTITLE_CARDS_DATA

class VideoBuilder:
    """Builds final high-bitrate video with Apple Silicon hardware acceleration."""

    @staticmethod
    def _get_video_duration(video_path: str | Path) -> float:
        probe_cmd = [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(video_path)
        ]
        res = subprocess.run(probe_cmd, capture_output=True, text=True, check=True)
        return float(res.stdout.strip())

    @staticmethod
    def build_dubbed(
        video_path: str | Path,
        audio_path: str | Path,
        output_path: str | Path,
        video_bitrate: str = "20000k",
        audio_bitrate: str = "320k",
        resolution: Optional[str] = None,
    ) -> Path:
        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)

        a_info = sf.info(str(audio_path))
        audio_dur = a_info.duration
        video_dur = VideoBuilder._get_video_duration(video_path)

        is_4k = resolution in ["4k", "2160p", "3840x2160"]
        if is_4k and video_bitrate == "20000k":
            video_bitrate = "40000k"

        if is_4k:
            scale_filter = "scale=3840:2160:flags=lanczos"
            if audio_dur > video_dur:
                ratio = (audio_dur + 0.15) / video_dur
                if ratio <= 1.40:
                    filter_complex = f"[0:v]setpts={ratio:.4f}*PTS,{scale_filter}[vout]"
                else:
                    filter_complex = f"[0:v]loop=loop=-1:size=32767:start=0,{scale_filter}[vout]"
                v_map = "[vout]"
                extra_args = ["-filter_complex", filter_complex, "-c:v", "h264_videotoolbox", "-b:v", video_bitrate, "-profile:v", "high", "-level:v", "5.1"]
            else:
                v_map = "0:v:0"
                extra_args = ["-vf", scale_filter, "-c:v", "h264_videotoolbox", "-b:v", video_bitrate, "-profile:v", "high", "-level:v", "5.1"]
        elif audio_dur > video_dur:
            ratio = (audio_dur + 0.15) / video_dur
            if ratio <= 1.40:
                # Retime video smoothly so it plays continuously across full audio with zero freezing
                filter_complex = f"[0:v]setpts={ratio:.4f}*PTS[vout]"
            else:
                # For much longer audio, loop video continuously rather than freezing
                filter_complex = f"[0:v]loop=loop=-1:size=32767:start=0[vout]"
            v_map = "[vout]"
            extra_args = ["-filter_complex", filter_complex, "-c:v", "h264_videotoolbox", "-b:v", video_bitrate]
        else:
            # Check if input video is already H.264
            probe_c = subprocess.run(
                ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=codec_name", "-of", "default=noprint_wrappers=1:nokey=1", str(video_path)],
                capture_output=True, text=True
            )
            in_codec = probe_c.stdout.strip().lower()
            if in_codec in ["h264", "avc1"]:
                v_map = "0:v:0"
                extra_args = ["-c:v", "copy"]
            else:
                v_map = "0:v:0"
                extra_args = ["-c:v", "h264_videotoolbox", "-b:v", video_bitrate]

        cmd = [
            "ffmpeg", "-y",
            "-i", str(video_path),
            "-i", str(audio_path),
            *extra_args,
            "-map", v_map,
            "-map", "1:a:0",
            "-c:a", "aac",
            "-b:a", audio_bitrate,
            "-ar", "48000",
            "-shortest",
            str(out)
        ]
        print(f"[VideoBuilder] Rendering dubbed video to: {out} (Video: {video_bitrate}, Audio: {audio_bitrate})")
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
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
            "-map", "0:a:0",
            "-map", "1:v:0",
            "-c", "copy",
            "-disposition:v:1", "attached_pic",
            str(temp_out),
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        temp_out.replace(final_out)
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
    ) -> Path:
        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)

        cards = cards_timing or SUBTITLE_CARDS_DATA
        c_dir = Path(cards_dir)

        pos_x = overlay_x if overlay_x is not None else CARD_OVERLAY_X
        pos_y = overlay_y if overlay_y is not None else CARD_OVERLAY_Y

        a_info = sf.info(str(audio_path))
        audio_dur = a_info.duration
        video_dur = VideoBuilder._get_video_duration(video_path)

        blank_card_path = c_dir / "blank_card.png"
        if mask_underlying is None:
            use_blank_card = blank_card_path.exists()
        else:
            use_blank_card = mask_underlying and blank_card_path.exists()

        inputs = ["-i", str(video_path), "-i", str(audio_path)]
        filter_chains = []

        # If audio is longer than video, retime/loop video so it never freezes
        if audio_dur > video_dur:
            ratio = (audio_dur + 0.15) / video_dur
            if ratio <= 1.40:
                # Retime video smoothly so background motion plays continuously without freezing
                filter_chains.append(f"[0:v]setpts={ratio:.4f}*PTS[v_base]")
            else:
                filter_chains.append(f"[0:v]loop=loop=-1:size=32767:start=0[v_base]")
            prev_v = "v_base"
        else:
            prev_v = "0:v"

        input_idx = 2
        # Permanent blank card layer to eliminate ANY underlying English subtitle text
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

            next_v = f"v{input_idx}" if i < total_cards - 1 else "vout"
            filter_chains.append(
                f"[{prev_v}][{input_idx}:v]overlay={pos_x}:{pos_y}:enable='between(t,{start},{end})'[{next_v}]"
            )
            prev_v = next_v
            input_idx += 1

        filter_complex = ";".join(filter_chains)

        cmd = [
            "ffmpeg", "-y",
            *inputs,
            "-filter_complex", filter_complex,
            "-map", f"[{prev_v}]",
            "-map", "1:a:0",
            "-c:v", "h264_videotoolbox",
            "-b:v", video_bitrate,
            "-c:a", "aac",
            "-b:a", audio_bitrate,
            "-ar", "48000",
            "-shortest",
            str(out)
        ]
        print(f"[VideoBuilder] Rendering full video with subtitles to: {out}")
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return out

    @staticmethod
    def enforce_single_output_dir(
        output_dir: Path,
        keep_video: Path,
        keep_thumb: Optional[Path] = None,
    ) -> None:
        """Enforces PROJECT_RULES.md Rule 5: only the master MP4 and thumbnail may live in output_dir."""
        resolved_dir = Path(output_dir).resolve()
        if not resolved_dir.exists() or Path(keep_video).resolve().parent != resolved_dir:
            return
        keep_paths = {Path(keep_video).resolve()}
        if keep_thumb is not None:
            keep_paths.add(Path(keep_thumb).resolve())
        for item in resolved_dir.iterdir():
            resolved_item = item.resolve()
            if resolved_item in keep_paths:
                continue
            if item.is_dir():
                shutil.rmtree(item, ignore_errors=True)
            else:
                try:
                    item.unlink()
                except OSError:
                    pass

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
        """
        if frames.ndim != 4 or frames.shape[0] < 3:
            return []
        arr = frames.astype(np.float32, copy=False)
        anomalies: List[Tuple[int, float, float, float]] = []
        safe_fps = float(fps) if fps > 0 else 30.0
        for i in range(1, arr.shape[0] - 1):
            d1 = arr[i] - arr[i - 1]
            d2 = arr[i + 1] - arr[i]
            mad = float(np.mean(np.abs(d1)))
            if mad <= mad_threshold:
                continue
            rev = float(np.mean(np.minimum(np.abs(d1), np.abs(d2)) * (d1 * d2 < -9.0)))
            if rev > reversal_threshold:
                anomalies.append((i, round(i / safe_fps, 3), round(mad, 2), round(rev, 2)))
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
        raw = subprocess.check_output(cmd)
        frame_bytes = width * height * 3
        n_frames = len(raw) // frame_bytes
        if n_frames < 3:
            return []
        arr = np.frombuffer(raw[: n_frames * frame_bytes], dtype=np.uint8).reshape(n_frames, height, width, 3)
        return VideoBuilder.find_frame_flickers(
            arr,
            fps=fps,
            reversal_threshold=reversal_threshold,
            mad_threshold=mad_threshold,
        )
