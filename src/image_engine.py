#!/usr/bin/env python3
"""
Image & Thumbnail Engine for Medialab Super App.
Provides YouTube thumbnail localization, aspect ratio cropping for social platforms
(1:1 Instagram, 9:16 Reels/Shorts, 16:9 YouTube), image optimization, and format conversion.
"""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from PIL import Image, ImageOps

ROOT_DIR = Path(__file__).resolve().parent.parent

from src.media_utils import resolve_realesrgan_binary, run_checked
from src.thumbnail_generator import PRESET_VARIANTS, ThumbnailGenerator


class ImageEngine:
    """Comprehensive image and graphic asset processing engine."""

    @staticmethod
    def thumbnail(
        base_image: str | Path,
        output_path: str | Path,
        variant: str = "1",
        text1: Optional[str] = None,
        text2: Optional[str] = None,
        text3: Optional[str] = None,
    ) -> Path:
        """Renders localized Uzbek YouTube thumbnail with authentic typography."""
        var_conf = PRESET_VARIANTS.get(variant, PRESET_VARIANTS["1"])
        t1 = text1 or var_conf["t1"]
        t2 = text2 or var_conf["t2"]
        t3 = text3 or var_conf["t3"]

        return ThumbnailGenerator.render_uzbek_thumbnail(
            base_image_path=base_image,
            output_path=output_path,
            text1=t1,
            text2=t2,
            text3=t3,
            f1_size=var_conf.get("f1_size", 92),
            f2_size=var_conf.get("f2_size", 68),
            f3_size=var_conf.get("f3_size", 76),
        )

    @staticmethod
    def thumbnail_from_video(
        video_path: str | Path,
        output_path: str | Path,
        platform: str = "youtube",
        variant: str = "1",
        timestamp_sec: Optional[float] = None,
        text1: Optional[str] = None,
        text2: Optional[str] = None,
        text3: Optional[str] = None,
    ) -> Path:
        """
        Extracts optimal keyframe from video and renders platform-specific localized thumbnail.
        Supports: 'youtube' (16:9), 'instagram' (1:1), 'reels' (9:16), 'feed' (4:5).
        """
        frame = ThumbnailGenerator.extract_best_frame(video_path, timestamp_sec=timestamp_sec)
        var_conf = PRESET_VARIANTS.get(variant, PRESET_VARIANTS["1"])
        t1 = text1 or var_conf["t1"]
        t2 = text2 or var_conf["t2"]
        t3 = text3 or var_conf["t3"]

        return ThumbnailGenerator.render_social_thumbnail(
            base_image_path=frame,
            output_path=output_path,
            platform=platform,
            text1=t1,
            text2=t2,
            text3=t3,
        )

    @staticmethod
    def generate_multiplatform_pack(
        video_or_image: str | Path,
        output_dir: Optional[str | Path] = None,
        variant: str = "1",
        timestamp_sec: Optional[float] = None,
        text1: Optional[str] = None,
        text2: Optional[str] = None,
        text3: Optional[str] = None,
    ) -> Dict[str, Path]:
        """
        Generates full social media thumbnail suite:
        - YouTube (16:9), Instagram Post (1:1), Reels/Shorts (9:16), Portrait Feed (4:5).
        """
        return ThumbnailGenerator.generate_multiplatform_pack(
            base_image_or_video=video_or_image,
            output_dir=output_dir,
            variant=variant,
            timestamp_sec=timestamp_sec,
            text1=text1,
            text2=text2,
            text3=text3,
        )

    @staticmethod
    def optimize(
        image_path: str | Path,
        output_path: str | Path,
        max_width: int = 1920,
        quality: int = 90,
    ) -> Path:
        """Resizes image to max_width preserving aspect ratio and compresses to JPEG/WebP."""
        in_p = Path(image_path).resolve()
        out_p = Path(output_path).resolve()
        out_p.parent.mkdir(parents=True, exist_ok=True)

        with Image.open(in_p) as img:
            img = ImageOps.exif_transpose(img)
            w, h = img.size
            if w > max_width:
                new_h = int(h * (max_width / w))
                img = img.resize((max_width, new_h), Image.Resampling.LANCZOS)

            fmt = "JPEG" if out_p.suffix.lower() in [".jpg", ".jpeg"] else ("WEBP" if out_p.suffix.lower() == ".webp" else "PNG")
            if fmt == "JPEG":
                img = img.convert("RGB")
                img.save(out_p, format=fmt, quality=quality, optimize=True)
            elif fmt == "WEBP":
                img.save(out_p, format=fmt, quality=quality)
            else:
                img.save(out_p, format=fmt, optimize=True)

        print(f"[ImageEngine] Optimized {in_p.name} -> {out_p.name} ({out_p.stat().st_size / 1024:.1f} KB)")
        return out_p

    @staticmethod
    def crop_social(
        image_path: str | Path,
        output_path: str | Path,
        aspect_ratio: str = "1:1",  # "1:1", "16:9", "9:16", "4:5"
    ) -> Path:
        """Crops image centered to exact target social media aspect ratio."""
        in_p = Path(image_path).resolve()
        out_p = Path(output_path).resolve()
        out_p.parent.mkdir(parents=True, exist_ok=True)

        ratio_map = {
            "1:1": (1, 1),
            "16:9": (16, 9),
            "9:16": (9, 16),
            "4:5": (4, 5),
        }
        rw, rh = ratio_map.get(aspect_ratio, (1, 1))
        target_aspect = rw / rh

        with Image.open(in_p) as img:
            img = ImageOps.exif_transpose(img)
            w, h = img.size
            curr_aspect = w / h

            if curr_aspect > target_aspect:
                # Too wide -> crop sides
                new_w = int(h * target_aspect)
                x0 = (w - new_w) // 2
                cropped = img.crop((x0, 0, x0 + new_w, h))
            else:
                # Too tall -> crop top/bottom
                new_h = int(w / target_aspect)
                y0 = (h - new_h) // 2
                cropped = img.crop((0, y0, w, y0 + new_h))

            if out_p.suffix.lower() in {".jpg", ".jpeg"} and cropped.mode not in ("RGB", "L"):
                cropped = cropped.convert("RGB")
            cropped.save(out_p, quality=95)

        print(f"[ImageEngine] Cropped {in_p.name} ({aspect_ratio}) -> {out_p.name}")
        return out_p

    @staticmethod
    def upscale_ai(
        image_path: str | Path,
        output_path: str | Path,
        scale: int = 2,
        model_name: Optional[str] = None,  # None = slot "upscaler"
    ) -> Path:
        """
        Upscales image to Ultra HD using Tencent ARC Lab's Real-ESRGAN neural network.
        Supports: scale=2, 3, 4.
        Models: 'realesr-animevideov3' (illustrations/animation), 'realesrgan-x4plus-anime', 'realesrgan-x4plus'.
        """
        from src.model_settings import model_for

        model_name = model_for("upscaler", model_name)
        in_p = Path(image_path).resolve()
        out_p = Path(output_path).resolve()
        out_p.parent.mkdir(parents=True, exist_ok=True)

        realesr_bin, models_dir = resolve_realesrgan_binary(ROOT_DIR)

        cmd = [
            str(realesr_bin),
            "-m", str(models_dir),
            "-i", str(in_p),
            "-o", str(out_p),
            "-n", model_name,
            "-s", str(scale),
        ]
        print(f"[ImageEngine] Upscaling {in_p.name} with Real-ESRGAN ({model_name}, {scale}x) to {out_p.name}...")
        run_checked(cmd, label="ImageEngine.upscale_ai")
        return out_p
