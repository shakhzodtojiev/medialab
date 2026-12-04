#!/usr/bin/env python3
"""
Thumbnail Generator & Localizer for Medialab.
Downloads original YouTube thumbnails, clears original text boxes cleanly,
and renders pixel-perfect Uzbek text in authentic headline typography.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps, ImageStat

from src.media_utils import load_truetype_font, resolve_font_path, run_checked

# Project root
ROOT_DIR = Path(__file__).resolve().parent.parent

# Brand and layout colors
ORANGE = (255, 140, 1)
WHITE = (255, 255, 255)
BLACK = (12, 12, 12)

# Cross-platform headline font resolution
DEFAULT_FONT_PATH = resolve_font_path(style="black") or "/System/Library/Fonts/Supplemental/Arial Black.ttf"

VIDEO_EXTENSIONS = {".mp4", ".mov", ".mkv", ".webm", ".avi", ".m4v"}

PRESET_VARIANTS: Dict[str, Dict[str, Any]] = {
    "1": {
        "id": "asoschisi",
        "description": "Eng muvozanatli va qat'iy (Algoritm asoschisi bo'lgan Al-Xorazmiy)",
        "t1": "ALGORITM",
        "t2": "ASOSCHISI BO'LGAN",
        "t3": "AL-XORAZMIY",
        "f1_size": 92,
        "f2_size": 68,
        "f3_size": 76,
    },
    "2": {
        "id": "kashf_etgan_inson",
        "description": "Asl inglizcha sarlavhaga to'liq mos (Algoritmlarni kashf etgan inson)",
        "t1": "ALGORITMLARNI",
        "t2": "KASHF ETGAN INSON",
        "t3": "AL-XORAZMIY",
        "f1_size": 68,
        "f2_size": 70,
        "f3_size": 76,
    },
    "3": {
        "id": "buyuk_daho",
        "description": "Yirik va qisqa harflar (Algoritmni kashf etgan buyuk daho)",
        "t1": "ALGORITMNI",
        "t2": "KASHF ETGAN",
        "t3": "BUYUK DAHO",
        "f1_size": 88,
        "f2_size": 82,
        "f3_size": 84,
    },
    "4": {
        "id": "kim_kashf_etgan",
        "description": "Intriga / Savol uslubi (Algoritmni kim kashf etgan?)",
        "t1": "ALGORITMNI",
        "t2": "KIM KASHF ETGAN?",
        "t3": "AL-XORAZMIY",
        "f1_size": 88,
        "f2_size": 70,
        "f3_size": 76,
    },
}


class ThumbnailGenerator:
    """Production-grade thumbnail downloader, cleaner, frame extractor, and localizer."""

    @staticmethod
    def extract_frame(
        video_path: str | Path,
        output_path: str | Path,
        timestamp_sec: float = 0.0,
    ) -> Path:
        """Extracts a pristine full-resolution video frame at specified timestamp."""
        v_in = Path(video_path).resolve()
        out = Path(output_path).resolve()
        out.parent.mkdir(parents=True, exist_ok=True)

        cmd = [
            "ffmpeg", "-y",
            "-ss", str(timestamp_sec),
            "-i", str(v_in),
            "-vframes", "1",
            "-q:v", "2",
            str(out),
        ]
        run_checked(cmd, label="ThumbnailGenerator.extract_frame")
        return out

    @staticmethod
    def extract_best_frame(
        video_path: str | Path,
        output_path: Optional[str | Path] = None,
        timestamp_sec: Optional[float] = None,
    ) -> Path:
        """
        Extracts the highest-quality, most visually dynamic keyframe from video.
        If timestamp_sec is specified, extracts that exact frame.
        Otherwise, samples 5 timestamps across video duration, scores contrast
        and brightness distribution to avoid black/blank/blurry scenes, and picks the best.
        """
        v_in = Path(video_path).resolve()
        if output_path:
            final_out = Path(output_path).resolve()
        else:
            import tempfile
            final_out = Path(tempfile.gettempdir()) / f"{v_in.stem}_keyframe_{os.getpid()}.jpg"
        final_out.parent.mkdir(parents=True, exist_ok=True)

        if timestamp_sec is not None:
            return ThumbnailGenerator.extract_frame(v_in, final_out, timestamp_sec)

        # Probe video duration
        from src.video_analyzer import VideoAnalyzer
        try:
            meta = VideoAnalyzer.probe(v_in)
            dur = meta.duration if meta.duration > 0.2 else 10.0
        except Exception:
            dur = 60.0

        # Sample 5 candidates across timeline (avoiding intro fade-ins on longer videos)
        if dur > 4.0:
            timestamps = [
                max(2.0, dur * 0.12),
                dur * 0.25,
                dur * 0.45,
                dur * 0.65,
                dur * 0.82,
            ]
        else:
            timestamps = [round(dur * f, 3) for f in (0.15, 0.35, 0.50, 0.70, 0.85)]

        best_score = -1.0

        import tempfile
        with tempfile.TemporaryDirectory(prefix="medialab_thumb_") as tmp_dir:
            temp_dir = Path(tmp_dir)
            for i, ts in enumerate(timestamps):
                cand_p = temp_dir / f"cand_{i}.jpg"
                try:
                    ThumbnailGenerator.extract_frame(v_in, cand_p, timestamp_sec=ts)
                    if cand_p.exists():
                        with Image.open(cand_p) as img:
                            stat = ImageStat.Stat(img.convert("L"))
                            mean = stat.mean[0]
                            std = stat.stddev[0]
                            # Reward balanced contrast, penalize extremes (<30 or >230)
                            balance = 1.0 - (abs(mean - 128.0) / 128.0)
                            score = std * balance
                            if score > best_score:
                                best_score = score
                                shutil.copy2(cand_p, final_out)
                except Exception:
                    continue

        # Fallback if no candidate scored
        if not final_out.exists():
            fallback_ts = 5.0 if dur > 6.0 else max(0.0, dur * 0.25)
            ThumbnailGenerator.extract_frame(v_in, final_out, timestamp_sec=fallback_ts)

        print(f"[ThumbnailGenerator] Extracted optimal video keyframe to: {final_out} (score: {best_score:.1f})")
        return final_out

    @staticmethod
    def extract_candidates(
        video_path: str | Path,
        output_dir: str | Path,
        count: int = 6,
    ) -> List[Tuple[float, Path]]:
        """
        Extracts multiple evenly-spaced candidate frames across video duration
        so users can preview and choose their preferred frame for thumbnails.
        """
        v_in = Path(video_path).resolve()
        out_d = Path(output_dir).resolve()
        out_d.mkdir(parents=True, exist_ok=True)

        from src.video_analyzer import VideoAnalyzer
        try:
            meta = VideoAnalyzer.probe(v_in)
            dur = meta.duration if meta.duration > 2.0 else 10.0
        except Exception:
            dur = 60.0

        step = dur / (count + 1)
        results: List[Tuple[float, Path]] = []

        for i in range(1, count + 1):
            ts = round(step * i, 2)
            frame_path = out_d / f"frame_{i:02d}_{int(ts)}s.jpg"
            ThumbnailGenerator.extract_frame(v_in, frame_path, timestamp_sec=ts)
            results.append((ts, frame_path))

        print(f"[ThumbnailGenerator] Extracted {len(results)} candidate frames to: {out_d}")
        return results

    @staticmethod
    def download_thumbnail(video_or_url: str | Path, output_path: str | Path) -> Path:
        """Downloads high-res thumbnail via yt-dlp or direct image URL."""
        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        url_str = str(video_or_url)

        if url_str.startswith("http://") or url_str.startswith("https://"):
            from yt_dlp import YoutubeDL

            print(f"[ThumbnailGenerator] Downloading thumbnail from: {url_str}")
            ydl_opts = {
                "skip_download": True,
                "writethumbnail": True,
                "outtmpl": str(out.with_suffix("")),
                "quiet": True,
            }
            with YoutubeDL(ydl_opts) as ydl:
                ydl.extract_info(url_str, download=True)

            # Check downloaded file (.webp, .jpg, .png)
            for ext in [".webp", ".jpg", ".png", ".jpeg"]:
                candidate = out.with_suffix(ext)
                if candidate.exists():
                    img = Image.open(candidate).convert("RGB")
                    img.save(out, quality=95)
                    if candidate.resolve() != out.resolve():
                        candidate.unlink(missing_ok=True)
                    return out

        raise FileNotFoundError(f"Could not download thumbnail from: {video_or_url}")

    @staticmethod
    def derive_headline_lines(title: str) -> Tuple[str, str, str]:
        """Split a job title or slug into 3 punchy uppercase headline lines."""
        cleaned = title.replace("_", " ").replace("-", " ").strip().upper()
        words = [w for w in cleaned.split() if w]
        if not words:
            return ("O'ZBEKCHA", "MAXSUS", "SON")
        if len(words) == 1:
            return (words[0], "O'ZBEK TILIDA", "TO'LIQ TAHLIL")
        if len(words) == 2:
            return (words[0], words[1], "O'ZBEK TILIDA")
        third = max(1, len(words) // 3)
        two_thirds = max(third + 1, (2 * len(words)) // 3)
        return (
            " ".join(words[:third]),
            " ".join(words[third:two_thirds]),
            " ".join(words[two_thirds:]),
        )

    @staticmethod
    def _fit_font(text: str, preferred: Optional[str], start_size: int, max_width: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
        size = int(start_size)
        font = load_truetype_font(size, preferred=preferred, style="black")
        while size > 24:
            font = load_truetype_font(size, preferred=preferred, style="black")
            bb = font.getbbox(text)
            if (bb[2] - bb[0]) <= max_width:
                break
            size -= 4
        return font

    @staticmethod
    def render_uzbek_thumbnail(
        base_image_path: str | Path,
        output_path: str | Path,
        text1: str = "ALGORITM",
        text2: str = "ASOSCHISI BO'LGAN",
        text3: str = "AL-XORAZMIY",
        f1_size: int = 92,
        f2_size: int = 68,
        f3_size: int = 76,
        font_path: Optional[str] = None,
    ) -> Path:
        """Renders 3-box localized headline plates over base thumbnail or video frame."""
        b_path = Path(base_image_path).resolve()
        # If input is a video file, extract best keyframe automatically
        if b_path.suffix.lower() in VIDEO_EXTENSIONS:
            print(f"[ThumbnailGenerator] Input is video ({b_path.name}). Extracting best frame...")
            b_path = ThumbnailGenerator.extract_best_frame(b_path)

        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)

        img = Image.open(b_path).convert("RGB")
        # Ensure standard YouTube 1280x720 canvas
        if img.size != (1280, 720):
            # Scale or fit to 1280x720
            w, h = img.size
            if abs(w / h - 16 / 9) < 0.05:
                img = img.resize((1280, 720), Image.Resampling.LANCZOS)
            else:
                # Center crop to 16:9
                target_w = int(h * 16 / 9)
                if target_w <= w:
                    x0 = (w - target_w) // 2
                    img = img.crop((x0, 0, x0 + target_w, h)).resize((1280, 720), Image.Resampling.LANCZOS)
                else:
                    target_h = int(w * 9 / 16)
                    y0 = (h - target_h) // 2
                    img = img.crop((0, y0, w, y0 + target_h)).resize((1280, 720), Image.Resampling.LANCZOS)

        draw = ImageDraw.Draw(img)

        # 1. Clear original text plates with pixel-accurate color rectangles
        # Box 1: [44, 30, 676, 144]
        # Box 2: [42, 148, 864, 245]
        # Box 3: [44, 246, 678, 344]
        draw.rectangle([44, 30, 676, 144], fill=ORANGE)
        draw.rectangle([42, 148, 864, 245], fill=WHITE)
        draw.rectangle([44, 246, 678, 344], fill=ORANGE)

        f_path = font_path or DEFAULT_FONT_PATH
        f1 = ThumbnailGenerator._fit_font(text1, f_path, f1_size, 584)
        f2 = ThumbnailGenerator._fit_font(text2, f_path, f2_size, 778)
        f3 = ThumbnailGenerator._fit_font(text3, f_path, f3_size, 586)

        # Draw Box 1 (White on Orange)
        bb1 = f1.getbbox(text1)
        h1 = bb1[3] - bb1[1]
        y1 = 30 + (114 - h1) // 2 - bb1[1]
        x1 = 44 + 24
        draw.text((x1, y1), text1, font=f1, fill=WHITE)

        # Draw Box 2 (Black on White)
        bb2 = f2.getbbox(text2)
        h2 = bb2[3] - bb2[1]
        y2 = 148 + (97 - h2) // 2 - bb2[1]
        x2 = 42 + 22
        draw.text((x2, y2), text2, font=f2, fill=BLACK)

        # Draw Box 3 (White on Orange)
        bb3 = f3.getbbox(text3)
        h3 = bb3[3] - bb3[1]
        y3 = 246 + (98 - h3) // 2 - bb3[1]
        x3 = 44 + 24
        draw.text((x3, y3), text3, font=f3, fill=WHITE)

        img.save(out, quality=95)
        print(f"[ThumbnailGenerator] Saved localized thumbnail to: {out}")
        return out

    @staticmethod
    def render_social_thumbnail(
        base_image_path: str | Path,
        output_path: str | Path,
        platform: str = "youtube",  # "youtube", "instagram", "reels", "feed"
        text1: str = "ALGORITM",
        text2: str = "ASOSCHISI BO'LGAN",
        text3: str = "AL-XORAZMIY",
        f1_size: Optional[int] = None,
        f2_size: Optional[int] = None,
        f3_size: Optional[int] = None,
        font_path: Optional[str] = None,
    ) -> Path:
        """
        Renders localized thumbnails specifically composed and framed for each social platform:
        - 'youtube': 16:9 widescreen (1280x720) with signature 3-box headline
        - 'instagram': 1:1 square (1080x1080) with centered focal crop and top safe-zone header
        - 'reels': 9:16 vertical (1080x1920) with blurred ambient fill and upper-third safe-zone headline
        - 'feed': 4:5 portrait (1080x1350) optimized for Instagram / Facebook mobile feed
        """
        b_path = Path(base_image_path).resolve()
        if b_path.suffix.lower() in VIDEO_EXTENSIONS:
            b_path = ThumbnailGenerator.extract_best_frame(b_path)

        out = Path(output_path).resolve()
        out.parent.mkdir(parents=True, exist_ok=True)

        raw_img = Image.open(b_path).convert("RGB")
        w_raw, h_raw = raw_img.size

        platform = platform.lower()
        if platform in ["youtube", "16:9", "yt", "landscape"]:
            return ThumbnailGenerator.render_uzbek_thumbnail(
                base_image_path=b_path,
                output_path=out,
                text1=text1,
                text2=text2,
                text3=text3,
                f1_size=f1_size or 92,
                f2_size=f2_size or 68,
                f3_size=f3_size or 76,
                font_path=font_path,
            )

        f_path = font_path or DEFAULT_FONT_PATH

        if platform in ["instagram", "1:1", "square", "instagram_post", "ig_post"]:
            target_w, target_h = 1080, 1080
            min_dim = min(w_raw, h_raw)
            x0 = (w_raw - min_dim) // 2
            y0 = (h_raw - min_dim) // 2
            img = raw_img.crop((x0, y0, x0 + min_dim, y0 + min_dim)).resize((target_w, target_h), Image.Resampling.LANCZOS)
            start_y = 70
            font_s1, font_s2, font_s3 = (f1_size or 68, f2_size or 54, f3_size or 60)

        elif platform in ["reels", "shorts", "tiktok", "9:16", "vertical", "ig_reels"]:
            target_w, target_h = 1080, 1920
            bg = raw_img.resize((target_w, target_h), Image.Resampling.LANCZOS).filter(ImageFilter.GaussianBlur(25))
            fg_w = target_w
            fg_h = int(fg_w * h_raw / w_raw) if w_raw > 0 else int(target_w * 9 / 16)
            fg = raw_img.resize((fg_w, fg_h), Image.Resampling.LANCZOS)
            bg.paste(fg, (0, (target_h - fg_h) // 2))
            img = bg
            start_y = 280
            font_s1, font_s2, font_s3 = (f1_size or 70, f2_size or 56, f3_size or 62)

        elif platform in ["feed", "portrait", "4:5", "instagram_feed", "ig_feed"]:
            target_w, target_h = 1080, 1350
            bg = raw_img.resize((target_w, target_h), Image.Resampling.LANCZOS).filter(ImageFilter.GaussianBlur(25))
            fg_w = target_w
            fg_h = int(fg_w * h_raw / w_raw) if w_raw > 0 else int(target_w * 9 / 16)
            fg = raw_img.resize((fg_w, fg_h), Image.Resampling.LANCZOS)
            bg.paste(fg, (0, (target_h - fg_h) // 2))
            img = bg
            start_y = 110
            font_s1, font_s2, font_s3 = (f1_size or 70, f2_size or 56, f3_size or 62)

        else:
            raise ValueError(f"Unknown platform '{platform}'. Choose from: 'youtube', 'instagram', 'reels', 'feed'.")

        draw = ImageDraw.Draw(img)
        max_plate_w = target_w - 148
        f1 = ThumbnailGenerator._fit_font(text1, f_path, font_s1, max_plate_w)
        f2 = ThumbnailGenerator._fit_font(text2, f_path, font_s2, max_plate_w)
        f3 = ThumbnailGenerator._fit_font(text3, f_path, font_s3, max_plate_w)

        pad_x, pad_y = 24, 16
        curr_y = start_y
        box_left = 50

        # Draw Box 1 (White on Orange)
        bb1 = f1.getbbox(text1)
        w1 = (bb1[2] - bb1[0]) + pad_x * 2
        h1 = (bb1[3] - bb1[1]) + pad_y * 2
        draw.rectangle([box_left, curr_y, box_left + w1, curr_y + h1], fill=ORANGE)
        draw.text((box_left + pad_x, curr_y + pad_y - bb1[1]), text1, font=f1, fill=WHITE)
        curr_y += h1 + 10

        # Draw Box 2 (Black on White)
        bb2 = f2.getbbox(text2)
        w2 = (bb2[2] - bb2[0]) + pad_x * 2
        h2 = (bb2[3] - bb2[1]) + pad_y * 2
        draw.rectangle([box_left, curr_y, box_left + w2, curr_y + h2], fill=WHITE)
        draw.text((box_left + pad_x, curr_y + pad_y - bb2[1]), text2, font=f2, fill=BLACK)
        curr_y += h2 + 10

        # Draw Box 3 (White on Orange)
        bb3 = f3.getbbox(text3)
        w3 = (bb3[2] - bb3[0]) + pad_x * 2
        h3 = (bb3[3] - bb3[1]) + pad_y * 2
        draw.rectangle([box_left, curr_y, box_left + w3, curr_y + h3], fill=ORANGE)
        draw.text((box_left + pad_x, curr_y + pad_y - bb3[1]), text3, font=f3, fill=WHITE)

        img.save(out, quality=95)
        print(f"[ThumbnailGenerator] Saved {platform.upper()} thumbnail to: {out} ({img.size[0]}x{img.size[1]})")
        return out

    @staticmethod
    def generate_multiplatform_pack(
        base_image_or_video: str | Path,
        output_dir: Optional[str | Path] = None,
        variant: str = "1",
        timestamp_sec: Optional[float] = None,
        text1: Optional[str] = None,
        text2: Optional[str] = None,
        text3: Optional[str] = None,
    ) -> Dict[str, Path]:
        """
        Generates complete social thumbnail pack from video or image:
        - YouTube (16:9)
        - Instagram Feed (1:1)
        - Reels / Shorts (9:16)
        - Portrait Feed (4:5)
        Also updates the single master thumbnail at data/output/thumbnail.jpg.
        """
        b_input = Path(base_image_or_video).resolve()
        out_d = Path(output_dir) if output_dir else (ROOT_DIR / "data" / "input" / ".social_thumbnails")
        out_d.mkdir(parents=True, exist_ok=True)

        # If video, extract best frame once
        if b_input.suffix.lower() in VIDEO_EXTENSIONS:
            frame_cache = out_d / f"{b_input.stem}_frame.jpg"
            b_frame = ThumbnailGenerator.extract_best_frame(b_input, output_path=frame_cache, timestamp_sec=timestamp_sec)
        else:
            b_frame = b_input

        var_conf = PRESET_VARIANTS.get(variant, PRESET_VARIANTS["1"])
        t1 = text1 or var_conf["t1"]
        t2 = text2 or var_conf["t2"]
        t3 = text3 or var_conf["t3"]

        results: Dict[str, Path] = {}
        for plat in ["youtube", "instagram", "reels", "feed"]:
            dest = out_d / f"thumbnail_{plat}.jpg"
            ThumbnailGenerator.render_social_thumbnail(
                base_image_path=b_frame,
                output_path=dest,
                platform=plat,
                text1=t1,
                text2=t2,
                text3=t3,
            )
            results[plat] = dest

        # Single output guarantee: save YouTube thumbnail to data/output/thumbnail.jpg
        master_thumb = ROOT_DIR / "data" / "output" / "thumbnail.jpg"
        master_thumb.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(results["youtube"], master_thumb)
        results["master"] = master_thumb

        # Ensure no stray data/output/thumbnails folder exists
        stray = ROOT_DIR / "data" / "output" / "thumbnails"
        if stray.exists():
            shutil.rmtree(stray, ignore_errors=True)

        print(f"[ThumbnailGenerator] Primary master thumbnail updated: {master_thumb}")

        return results

    @staticmethod
    def generate_variants(
        base_image_path: str | Path,
        output_dir: str | Path,
        primary_variant: str = "1",
    ) -> List[Path]:
        """Generates all 4 preset thumbnail variants and copies the primary one to data/output/thumbnail.jpg."""
        out_d = Path(output_dir)
        out_d.mkdir(parents=True, exist_ok=True)
        results = []

        for key, conf in PRESET_VARIANTS.items():
            fname = f"thumbnail_uzbek_v{key}_{conf['id']}.jpg"
            out_file = out_d / fname
            ThumbnailGenerator.render_uzbek_thumbnail(
                base_image_path=base_image_path,
                output_path=out_file,
                text1=conf["t1"],
                text2=conf["t2"],
                text3=conf["t3"],
                f1_size=conf["f1_size"],
                f2_size=conf["f2_size"],
                f3_size=conf["f3_size"],
            )
            results.append(out_file)

        # Copy primary to data/output/thumbnail.jpg
        chosen_conf = PRESET_VARIANTS.get(primary_variant, PRESET_VARIANTS["1"])
        primary_src = out_d / f"thumbnail_uzbek_v{primary_variant}_{chosen_conf['id']}.jpg"
        if primary_src.exists():
            root_out = ROOT_DIR / "data" / "output"
            root_out.mkdir(parents=True, exist_ok=True)
            shutil.copy2(primary_src, root_out / "thumbnail.jpg")
            print(f"[ThumbnailGenerator] Set primary thumbnail: {root_out / 'thumbnail.jpg'}")

        # Ensure no stray data/output/thumbnails folder exists
        stray = ROOT_DIR / "data" / "output" / "thumbnails"
        if stray.exists():
            shutil.rmtree(stray, ignore_errors=True)

        return results
