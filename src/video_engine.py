#!/usr/bin/env python3
"""
Video Engine for Medialab Super App.
Provides video inspection, hardware-accelerated transcoding/compression,
zero-loss stream trimming, audio extraction, neural inpainting, and dubbing muxer.
"""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

ROOT_DIR = Path(__file__).resolve().parent.parent

from src.ai_inpaint import AIWatermarkRemover
from src.media_utils import build_h264_encode_args, resolve_realesrgan_binary, run_checked
from src.thumbnail_generator import ThumbnailGenerator
from src.video_analyzer import VideoAnalyzer, VideoMetadata
from src.video_builder import VideoBuilder


class VideoEngine:
    """Comprehensive video processing engine with Apple Silicon acceleration."""

    @staticmethod
    def probe(video_path: str | Path) -> VideoMetadata:
        """Inspects resolution, fps, duration, aspect ratio, and audio channels."""
        return VideoAnalyzer.probe(video_path)

    @staticmethod
    def extract_frame(
        video_path: str | Path,
        output_path: str | Path,
        timestamp_sec: float = 0.0,
    ) -> Path:
        """Extracts a pristine full-resolution video frame at specified timestamp."""
        return ThumbnailGenerator.extract_frame(video_path, output_path, timestamp_sec=timestamp_sec)

    @staticmethod
    def extract_best_frame(
        video_path: str | Path,
        output_path: Optional[str | Path] = None,
        timestamp_sec: Optional[float] = None,
    ) -> Path:
        """Extracts the highest-quality, most visually dynamic keyframe from video."""
        return ThumbnailGenerator.extract_best_frame(video_path, output_path, timestamp_sec=timestamp_sec)

    @staticmethod
    def extract_candidates(
        video_path: str | Path,
        output_dir: str | Path,
        count: int = 6,
    ) -> List[Tuple[float, Path]]:
        """Extracts multiple candidate frames across video duration for preview/selection."""
        return ThumbnailGenerator.extract_candidates(video_path, output_dir, count=count)

    @staticmethod
    def trim(
        video_path: str | Path,
        output_path: str | Path,
        start_sec: float = 0.0,
        duration_sec: Optional[float] = None,
    ) -> Path:
        """
        Extracts a video clip instantly using zero-loss stream copy (no re-encoding).
        """
        v_in = Path(video_path).resolve()
        v_out = Path(output_path).resolve()
        v_out.parent.mkdir(parents=True, exist_ok=True)

        cmd = ["ffmpeg", "-y", "-ss", str(start_sec), "-i", str(v_in)]
        if duration_sec is not None and duration_sec > 0:
            cmd.extend(["-t", str(duration_sec)])
        cmd.extend(["-c", "copy", str(v_out)])

        print(f"[VideoEngine] Trimming {v_in.name} [{start_sec}s -> +{duration_sec}s] to {v_out.name}...")
        run_checked(cmd, label="VideoEngine.trim")
        return v_out

    @staticmethod
    def extract_audio(
        video_path: str | Path,
        output_path: str | Path,
        sample_rate: int = 48000,
        channels: int = 2,
    ) -> Path:
        """Extracts pristine audio from a video file into WAV or MP3."""
        v_in = Path(video_path).resolve()
        a_out = Path(output_path).resolve()
        a_out.parent.mkdir(parents=True, exist_ok=True)

        cmd = [
            "ffmpeg", "-y",
            "-i", str(v_in),
            "-vn",
            "-ar", str(sample_rate),
            "-ac", str(channels),
        ]
        if a_out.suffix.lower() == ".mp3":
            cmd.extend(["-c:a", "libmp3lame", "-b:a", "256k"])
        else:
            cmd.extend(["-c:a", "pcm_s16le"])
        cmd.append(str(a_out))

        print(f"[VideoEngine] Extracting audio from {v_in.name} to {a_out.name}...")
        run_checked(cmd, label="VideoEngine.extract_audio")
        return a_out

    @staticmethod
    def compress(
        video_path: str | Path,
        output_path: str | Path,
        quality: str = "medium",  # "high", "medium", "low"
        target_resolution: Optional[str] = None,  # "1080p", "720p", "480p"
    ) -> Path:
        """
        Compresses video with hardware-accelerated Apple Silicon VideoToolbox
        or optimal H.264 profiles for web and social media delivery.
        """
        v_in = Path(video_path).resolve()
        v_out = Path(output_path).resolve()
        v_out.parent.mkdir(parents=True, exist_ok=True)

        bitrate_map = {
            "high": "6000k",
            "medium": "3200k",
            "low": "1500k",
        }
        b_rate = bitrate_map.get(quality.lower(), "3200k")

        cmd = ["ffmpeg", "-y", "-i", str(v_in)]

        # Scale filter if requested
        if target_resolution:
            res_map = {
                "1080p": "scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2",
                "720p": "scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2",
                "480p": "scale=854:480:force_original_aspect_ratio=decrease,pad=854:480:(ow-iw)/2:(oh-ih)/2",
            }
            if target_resolution in res_map:
                cmd.extend(["-vf", res_map[target_resolution]])

        cmd.extend(build_h264_encode_args(b_rate))
        cmd.extend(["-c:a", "aac", "-b:a", "192k", str(v_out)])

        print(f"[VideoEngine] Compressing {v_in.name} ({quality}) to {v_out.name}...")
        run_checked(cmd, label="VideoEngine.compress")
        return v_out

    @staticmethod
    def inpaint(
        video_path: str | Path,
        output_path: str | Path,
        mask_path: Optional[str | Path] = None,
        bbox: Optional[Tuple[int, int, int, int]] = None,
        preserve_audio: bool = True,
    ) -> Path:
        """Removes hardcoded text/watermarks from video with Big-LaMa neural inpainting."""
        remover = AIWatermarkRemover(mask_path=mask_path, bbox=bbox)
        return remover.inpaint_video(video_path, output_path, preserve_audio=preserve_audio)

    @staticmethod
    def dub(
        video_path: str | Path,
        audio_path: str | Path,
        output_path: str | Path,
        video_bitrate: str = "20000k",
        resolution: Optional[str] = None,
    ) -> Path:
        """Assembles video and dubbed master audio into high-bitrate MP4 (supports resolution='4k')."""
        return VideoBuilder.build_dubbed(video_path, audio_path, output_path, video_bitrate=video_bitrate, resolution=resolution)

    @staticmethod
    def upscale_ai(
        video_path: str | Path,
        output_path: str | Path,
        scale: int = 2,
        model_name: Optional[str] = None,  # None = slot "upscaler"
        audio_path: Optional[str | Path] = None,
        bitrate: str = "35000k",
        start_sec: Optional[float] = None,
        duration_sec: Optional[float] = None,
    ) -> Path:
        """
        Upscales video to 4K Ultra HD using Tencent ARC Lab's Real-ESRGAN neural network.
        Extracts frames, performs neural super-resolution via Apple Silicon Metal/GPU,
        and re-assembles into high-bitrate broadcast video with master audio.
        """
        from src.model_settings import model_for

        model_name = model_for("upscaler", model_name)
        import tempfile
        v_in = Path(video_path).resolve()
        v_out = Path(output_path).resolve()
        v_out.parent.mkdir(parents=True, exist_ok=True)

        realesr_bin, models_dir = resolve_realesrgan_binary(ROOT_DIR)

        meta = VideoAnalyzer.probe(v_in)
        fps = meta.fps or 25.0

        with tempfile.TemporaryDirectory(prefix="medialab_upscale_") as tmp_dir_str:
            tmp_d = Path(tmp_dir_str)
            frames_in = tmp_d / "in"
            frames_out = tmp_d / "out"
            frames_in.mkdir()
            frames_out.mkdir()

            # 1. Extract lossless PNG frames so JPEG compression is never amplified by 4K AI
            extract_cmd = ["ffmpeg", "-y"]
            if start_sec is not None and start_sec > 0:
                extract_cmd.extend(["-ss", str(start_sec)])
            if duration_sec is not None and duration_sec > 0:
                extract_cmd.extend(["-t", str(duration_sec)])
            extract_cmd.extend([
                "-i", str(v_in),
                str(frames_in / "frame_%08d.png"),
            ])
            print(f"[VideoEngine] Extracting lossless frames from {v_in.name}...")
            run_checked(extract_cmd, label="VideoEngine.upscale_ai.extract")

            # 2. Run Real-ESRGAN
            print(f"[VideoEngine] Running Real-ESRGAN ({model_name}, {scale}x)...")
            upscale_cmd = [
                str(realesr_bin),
                "-m", str(models_dir),
                "-i", str(frames_in),
                "-o", str(frames_out),
                "-n", model_name,
                "-s", str(scale),
                "-j", "2:2:2",
                "-f", "png",
            ]
            run_checked(upscale_cmd, label="VideoEngine.upscale_ai.realesrgan")

            # 3. Mux into 4K master video
            print(f"[VideoEngine] Assembling 4K Ultra HD video ({bitrate}) to {v_out.name}...")
            mux_cmd = [
                "ffmpeg", "-y",
                "-r", str(fps),
                "-i", str(frames_out / "frame_%08d.png"),
            ]
            if audio_path and Path(audio_path).exists():
                mux_cmd.extend(["-i", str(audio_path), "-map", "0:v:0", "-map", "1:a:0"])
            else:
                mux_cmd.extend(["-i", str(v_in), "-map", "0:v:0", "-map", "1:a:0?"])

            mux_cmd.extend([
                *build_h264_encode_args(bitrate, is_4k=True),
                "-c:a", "aac",
                "-b:a", "320k",
                "-ar", "48000",
                "-shortest",
                str(v_out),
            ])
            run_checked(mux_cmd, label="VideoEngine.upscale_ai.mux")

        print(f"[VideoEngine] Successfully upscaled {v_in.name} to 4K Ultra HD: {v_out}")
        return v_out

    @staticmethod
    def insert_broll(
        a_roll_video: str | Path,
        b_roll_video: str | Path,
        output_path: str | Path,
        *,
        start_sec: float = 0.0,
        duration_sec: Optional[float] = None,
        mode: str = "fullscreen",
        pip_position: str = "top-right",
        bitrate: str = "16000k",
    ) -> Path:
        """Composite B-Roll footage over A-Roll while keeping A-Roll audio intact."""
        from src.video_editor import VideoEditor

        return VideoEditor.insert_broll(
            a_roll_video,
            b_roll_video,
            output_path,
            start_sec=start_sec,
            duration_sec=duration_sec,
            mode=mode,
            pip_position=pip_position,
            bitrate=bitrate,
        )

    @staticmethod
    def remove_silences(
        video_path: str | Path,
        output_path: str | Path,
        *,
        noise_db: str = "-34dB",
        min_silence_sec: float = 0.45,
        pad_sec: float = 0.08,
    ) -> Path:
        """Auto jump-cut quiet pauses from a video while keeping clean A/V sync."""
        from src.video_editor import VideoEditor

        return VideoEditor.remove_silences(
            video_path,
            output_path,
            noise_db=noise_db,
            min_silence_sec=min_silence_sec,
            pad_sec=pad_sec,
        )

    @staticmethod
    def concat_clips(
        clips: List[str | Path],
        output_path: str | Path,
        *,
        transition: str = "fade",
        transition_sec: float = 0.4,
    ) -> Path:
        """Concatenate multiple video clips with smooth xfade transitions and audio crossfade."""
        from src.video_editor import VideoEditor

        return VideoEditor.concat_clips(
            clips,
            output_path,
            transition=transition,
            transition_sec=transition_sec,
        )

    @staticmethod
    def color_grade(
        video_path: str | Path,
        output_path: str | Path,
        *,
        preset: str = "cinematic",
    ) -> Path:
        """Apply cinematic LUT/EQ preset to video while preserving original audio."""
        from src.video_editor import VideoEditor

        return VideoEditor.color_grade(video_path, output_path, preset=preset)

    @staticmethod
    def change_speed(
        video_path: str | Path,
        output_path: str | Path,
        *,
        factor: float = 1.25,
    ) -> Path:
        """Adjust video playback speed (0.25x..4.0x) with pitch-preserved audio tempo."""
        from src.video_editor import VideoEditor

        return VideoEditor.change_speed(video_path, output_path, factor=factor)

    @staticmethod
    def reframe(
        video_path: str | Path,
        output_path: str | Path,
        *,
        platform: str = "instagram",
        blur_bg: bool = True,
        smart_track: bool = False,
    ) -> Path:
        """Smart reframe video for YouTube (16:9) or Instagram (9:16 Reels, 4:5 Feed, 1:1 Square)."""
        from src.video_editor import VideoEditor

        return VideoEditor.reframe(
            video_path, output_path, platform=platform, blur_bg=blur_bg, smart_track=smart_track
        )
