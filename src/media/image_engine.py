#!/usr/bin/env python3
"""
Image Engine for medialab: image optimisation, social aspect cropping, AI upscaling and format
conversion of real images. Covers are designed and rendered in Remotion (src/remotion/covers.py).
"""

from __future__ import annotations

from pathlib import Path
from typing import Optional

from PIL import Image, ImageOps

ROOT_DIR = Path(__file__).resolve().parents[2]

from src.core.media_utils import resolve_realesrgan_binary, run_checked


class ImageEngine:
    """Comprehensive image and graphic asset processing engine."""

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
        from src.core.model_settings import model_for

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
