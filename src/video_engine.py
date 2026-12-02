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
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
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
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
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

        # Try hardware encoder first on macOS
        has_videotoolbox = True
        try:
            check = subprocess.run(["ffmpeg", "-encoders"], capture_output=True, text=True)
            if "h264_videotoolbox" not in check.stdout:
                has_videotoolbox = False
        except Exception:
            has_videotoolbox = False

        if has_videotoolbox:
            cmd.extend(["-c:v", "h264_videotoolbox", "-b:v", b_rate])
        else:
            cmd.extend(["-c:v", "libx264", "-crf", "22", "-preset", "fast"])

        cmd.extend(["-c:a", "aac", "-b:a", "192k", str(v_out)])

        print(f"[VideoEngine] Compressing {v_in.name} ({quality}) to {v_out.name}...")
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return v_out

    @staticmethod
    def inpaint(
        video_path: str | Path,
        output_path: str | Path,
        mask_path: Optional[str | Path] = None,
    ) -> Path:
        """Removes hardcoded text/watermarks from video with Big-LaMa neural inpainting."""
        remover = AIWatermarkRemover(mask_path=mask_path)
        return remover.inpaint_video(video_path, output_path)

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
        model_name: str = "realesr-animevideov3",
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
        import tempfile
        v_in = Path(video_path).resolve()
        v_out = Path(output_path).resolve()
        v_out.parent.mkdir(parents=True, exist_ok=True)

        realesr_bin = ROOT_DIR / "pretrained_models" / "realesrgan" / "realesrgan-ncnn-vulkan"
        models_dir = ROOT_DIR / "pretrained_models" / "realesrgan" / "models"

        if not realesr_bin.exists():
            raise FileNotFoundError(f"Real-ESRGAN binary not found at {realesr_bin}")

        meta = VideoAnalyzer.probe(v_in)
        fps = meta.fps or 25.0

        with tempfile.TemporaryDirectory(prefix="medialab_upscale_") as tmp_dir_str:
            tmp_d = Path(tmp_dir_str)
            frames_in = tmp_d / "in"
            frames_out = tmp_d / "out"
            frames_in.mkdir()
            frames_out.mkdir()

            # 1. Extract frames
            extract_cmd = ["ffmpeg", "-y"]
            if start_sec is not None and start_sec > 0:
                extract_cmd.extend(["-ss", str(start_sec)])
            if duration_sec is not None and duration_sec > 0:
                extract_cmd.extend(["-t", str(duration_sec)])
            extract_cmd.extend([
                "-i", str(v_in),
                "-qscale:v", "1",
                str(frames_in / "frame_%08d.jpg")
            ])
            print(f"[VideoEngine] Extracting frames from {v_in.name}...")
            subprocess.run(extract_cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

            # 2. Run Real-ESRGAN
            print(f"[VideoEngine] Running Real-ESRGAN ({model_name}, {scale}x) on Apple Silicon GPU...")
            upscale_cmd = [
                str(realesr_bin),
                "-m", str(models_dir),
                "-i", str(frames_in),
                "-o", str(frames_out),
                "-n", model_name,
                "-s", str(scale),
                "-j", "2:2:2",
                "-f", "jpg"
            ]
            subprocess.run(upscale_cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

            # 3. Mux into 4K master video
            print(f"[VideoEngine] Assembling 4K Ultra HD video ({bitrate}) to {v_out.name}...")
            mux_cmd = [
                "ffmpeg", "-y",
                "-r", str(fps),
                "-i", str(frames_out / "frame_%08d.jpg"),
            ]
            if audio_path and Path(audio_path).exists():
                mux_cmd.extend(["-i", str(audio_path), "-map", "0:v:0", "-map", "1:a:0"])
            else:
                mux_cmd.extend(["-i", str(v_in), "-map", "0:v:0", "-map", "1:a:0?"])

            mux_cmd.extend([
                "-c:v", "h264_videotoolbox",
                "-b:v", bitrate,
                "-c:a", "aac",
                "-b:a", "320k",
                "-ar", "48000",
                "-pix_fmt", "yuv420p",
                "-shortest",
                str(v_out)
            ])
            subprocess.run(mux_cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        print(f"[VideoEngine] Successfully upscaled {v_in.name} to 4K Ultra HD: {v_out}")
        return v_out
