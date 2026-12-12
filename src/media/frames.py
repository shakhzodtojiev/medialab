"""
Frames: pick and extract real frames from a video (or download a video's own thumbnail).

Pure media handling with ffmpeg and image statistics. Nothing is drawn here: every cover is
designed and rendered in Remotion (src/remotion/covers.py).
"""

from __future__ import annotations

import os
import shutil
from pathlib import Path
from typing import List, Optional, Tuple

from PIL import Image, ImageStat

from src.core.media_utils import run_checked

VIDEO_EXTENSIONS = {".mp4", ".mov", ".mkv", ".webm", ".avi", ".m4v"}


class Frames:
    """Frame extractor: exact timestamp, best-looking keyframe, evenly spaced candidates."""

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
        run_checked(cmd, label="Frames.extract_frame")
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
            return Frames.extract_frame(v_in, final_out, timestamp_sec)

        # Probe video duration
        from src.media.video_analyzer import VideoAnalyzer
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
                    Frames.extract_frame(v_in, cand_p, timestamp_sec=ts)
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
            Frames.extract_frame(v_in, final_out, timestamp_sec=fallback_ts)

        print(f"[Frames] Extracted optimal video keyframe to: {final_out} (score: {best_score:.1f})")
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

        from src.media.video_analyzer import VideoAnalyzer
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
            Frames.extract_frame(v_in, frame_path, timestamp_sec=ts)
            results.append((ts, frame_path))

        print(f"[Frames] Extracted {len(results)} candidate frames to: {out_d}")
        return results

    @staticmethod
    def download_thumbnail(video_or_url: str | Path, output_path: str | Path) -> Path:
        """Downloads high-res thumbnail via yt-dlp or direct image URL."""
        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        url_str = str(video_or_url)

        if url_str.startswith("http://") or url_str.startswith("https://"):
            from yt_dlp import YoutubeDL

            print(f"[Frames] Downloading thumbnail from: {url_str}")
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
