#!/usr/bin/env python3
"""
Full-Frame Visual QA & Overlay Mask Leak Auditor for Medialab.

Prevents partial-frame sampling blind spots (such as midpoint-only QA missing
elastic zoom/bounce overshoots at +/-0.24s around scene transitions) by scanning
100% of video frames in both source and rendered master videos.
"""

from __future__ import annotations

import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np

from src.media.video_builder import VideoBuilder


Box = Tuple[int, int, int, int]  # (x0, y0, x1, y1) in base 1080p or canvas pixels


@dataclass(frozen=True)
class SlideMaskSpec:
    """Temporal window and white/opaque mask boxes protecting a localized slide."""

    id: str
    start: float
    end: float
    mask_boxes: Tuple[Box, ...]
    allow_top_corner_y: int = 108  # Exclude top-bar corner logo region if masked separately
    # Extra masks active only for part of the window: (t0, t1, box) in absolute seconds.
    # Used for short zoom/bounce overshoots that would otherwise force a mask over a diagram.
    timed_mask_boxes: Tuple[Tuple[float, float, Box], ...] = ()
    # RGB colors of the ORIGINAL foreign slide text. Pixels of these colors are flagged even
    # inside diagram ignore_boxes when they sit next to a mask edge (clipped-letter slivers).
    text_colors: Tuple[Tuple[int, int, int], ...] = ()
    # Diagram parts that share the text palette and were VISUALLY VERIFIED as non-text
    # (e.g. a navy arrow, a blue valve ring). Exempt from the text-ink guard only.
    ink_exempt_boxes: Tuple[Box, ...] = ()


@dataclass(frozen=True)
class FrameLeakFinding:
    """Single-frame leak or edge-clipping anomaly detected during full-frame QA."""

    slide_id: str
    frame_idx: int
    time_sec: float
    side: str
    pixel_count: int
    detail: str


def find_white_cut_boundaries(
    video_path: str | Path,
    max_duration: Optional[float] = None,
    fps: float = 25.0,
    ignore_top_corners: bool = True,
    white_threshold: int = 245,
    max_nonwhite_pixels: int = 20,
) -> List[Tuple[int, int, float, float]]:
    """
    Scan every frame of a slide-based explainer video at proxy resolution (480x270)
    to locate exact pure-white cut frames between scenes.

    Returns list of (start_frame, end_frame, start_sec, end_sec) for each white gap.
    """
    v_path = Path(video_path)
    if not v_path.exists():
        raise FileNotFoundError(f"Video not found: {v_path}")

    pw, ph = 480, 270
    cmd = ["ffmpeg", "-v", "error", "-i", str(v_path)]
    if max_duration is not None:
        cmd.extend(["-t", f"{max_duration:.3f}"])
    cmd.extend(["-vf", f"scale={pw}:{ph}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"])

    raw = subprocess.check_output(cmd)
    n_frames = len(raw) // (pw * ph * 3)
    if n_frames == 0:
        return []
    arr = np.frombuffer(raw[: n_frames * pw * ph * 3], dtype=np.uint8).reshape(n_frames, ph, pw, 3)

    roi_mask = np.ones((ph, pw), dtype=bool)
    if ignore_top_corners:
        roi_mask[:28, :90] = False
        roi_mask[:28, 445:] = False

    nonwhite = np.sum(np.min(arr, axis=3)[:, roi_mask] < white_threshold, axis=1)
    white_indices = [i for i, cnt in enumerate(nonwhite) if cnt <= max_nonwhite_pixels]

    groups: List[List[int]] = []
    for idx in white_indices:
        if not groups or idx > groups[-1][1] + 1:
            groups.append([idx, idx])
        else:
            groups[-1][1] = idx

    safe_fps = fps if fps > 0 else 25.0
    return [(a, b, round(a / safe_fps, 3), round(b / safe_fps, 3)) for a, b in groups]


def _text_ink(fr: np.ndarray, colors: Sequence[Tuple[int, int, int]], tol: int) -> np.ndarray:
    ink = np.zeros(fr.shape[:2], dtype=bool)
    f16 = fr.astype(np.int16)
    for c in colors:
        ink |= np.abs(f16 - np.array(c, dtype=np.int16)).max(axis=2) <= tol
    return ink


def detect_perimeter_leaks_on_frames(
    frames: np.ndarray,
    slide_id: str,
    start_sec: float,
    fps: float,
    mask_boxes: Sequence[Box],
    border_px: Optional[int] = 160,
    white_threshold: int = 240,
    min_leak_pixels: int = 12,
    ignore_top_y: int = 108,
    ignore_boxes: Sequence[Box] = (),
    timed_mask_boxes: Sequence[Tuple[float, float, Box]] = (),
    text_colors: Sequence[Tuple[int, int, int]] = (),
    text_color_tol: int = 55,
    edge_band_px: int = 60,
    min_ink_pixels: int = 6,
    ink_exempt_boxes: Sequence[Box] = (),
) -> List[FrameLeakFinding]:
    """
    Scan every frame in `frames` (N, H, W, 3) for foreign pixels left visible outside a
    slide's masks (e.g. letter slivers from an elastic zoom/bounce overshoot).

    Two checks per frame:
    1. Any non-white pixel outside masks/ignore_boxes (in the ring, or the whole frame when
       `border_px` is None/<=0).
    2. Guard band: ignore_boxes (diagram zones) are NOT a blind spot. Inside them, within
       `edge_band_px` of a mask edge, pixels matching `text_colors` still count as leaks -
       this catches a clipped "L" hiding next to a diagram cord.
    """
    if frames.ndim != 4 or frames.shape[0] == 0 or not mask_boxes:
        return []
    n_frames, h, w, _ = frames.shape

    def clip(b: Box) -> Box:
        return max(0, b[0]), max(0, b[1]), min(w, b[2]), min(h, b[3])

    inside_mask = np.zeros((h, w), dtype=bool)
    near_mask = np.zeros((h, w), dtype=bool)
    full_frame = border_px is None or border_px <= 0
    ring_mask = np.ones((h, w), dtype=bool) if full_frame else np.zeros((h, w), dtype=bool)
    for box in mask_boxes:
        cx0, cy0, cx1, cy1 = clip(box)
        inside_mask[cy0:cy1, cx0:cx1] = True
        bx0, by0, bx1, by1 = clip((cx0 - edge_band_px, cy0 - edge_band_px, cx1 + edge_band_px, cy1 + edge_band_px))
        near_mask[by0:by1, bx0:bx1] = True
        if not full_frame:
            rx0, ry0, rx1, ry1 = clip((cx0 - border_px, max(ignore_top_y, cy0 - border_px), cx1 + border_px, cy1 + border_px))
            ring_mask[ry0:ry1, rx0:rx1] = True

    outside = ~inside_mask
    if ignore_top_y > 0:
        outside[:ignore_top_y, :] = False
    ring_mask &= outside
    ignored = np.zeros((h, w), dtype=bool)
    for ib in ignore_boxes:
        ix0, iy0, ix1, iy1 = clip(ib)
        ignored[iy0:iy1, ix0:ix1] = True
    ring_mask &= ~ignored
    guard_mask = ignored & near_mask & outside if text_colors else np.zeros((h, w), dtype=bool)
    for eb in ink_exempt_boxes:
        ex0, ey0, ex1, ey1 = clip(eb)
        guard_mask[ey0:ey1, ex0:ex1] = False

    if not np.any(ring_mask) and not np.any(guard_mask):
        return []

    findings: List[FrameLeakFinding] = []
    safe_fps = fps if fps > 0 else 25.0
    for f_idx in range(n_frames):
        t = start_sec + f_idx / safe_fps
        fr = frames[f_idx]
        leaked = (np.min(fr, axis=2) < white_threshold) & ring_mask
        ink_leak = _text_ink(fr, text_colors, text_color_tol) & guard_mask if text_colors else None
        for t0, t1, tb in timed_mask_boxes:
            if t0 - 1e-6 <= t <= t1 + 1e-6:
                x0, y0, x1, y1 = clip(tb)
                leaked[y0:y1, x0:x1] = False
                if ink_leak is not None:
                    ink_leak[y0:y1, x0:x1] = False
        checks = [(leaked, min_leak_pixels, "non-white")]
        if ink_leak is not None:
            checks.append((ink_leak, min_ink_pixels, "text-ink@mask-edge"))
        for pix, min_px, kind in checks:
            cnt = int(np.sum(pix))
            if cnt < min_px:
                continue
            ys, xs = np.where(pix)
            mx0, my0, mx1, my1 = mask_boxes[0]
            side = "outer"
            if xs.min() < mx0:
                side = "left"
            elif xs.max() >= mx1:
                side = "right"
            elif ys.min() < my0:
                side = "top"
            elif ys.max() >= my1:
                side = "bottom"
            findings.append(
                FrameLeakFinding(
                    slide_id=slide_id,
                    frame_idx=f_idx,
                    time_sec=round(t, 3),
                    side=side,
                    pixel_count=cnt,
                    detail=f"{kind} bbox=({int(xs.min())},{int(ys.min())},{int(xs.max())},{int(ys.max())})",
                )
            )
    return findings


def _probe_video_geometry(video_path: Path) -> Tuple[int, int, float]:
    out = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "v:0",
            "-show_entries",
            "stream=width,height,r_frame_rate",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(video_path),
        ],
        text=True,
    ).strip().splitlines()
    w = int(out[0]) if len(out) >= 1 else 1920
    h = int(out[1]) if len(out) >= 2 else 1080
    fps = 25.0
    if len(out) >= 3 and "/" in out[2]:
        num, den = out[2].split("/", 1)
        if float(den) > 0:
            fps = float(num) / float(den)
    elif len(out) >= 3 and out[2]:
        fps = float(out[2])
    return w, h, fps


def _decode_window(video_path: Path, start: float, end: float, w: int = 1920, h: int = 1080) -> np.ndarray:
    dur = max(0.0, end - start)
    if dur <= 0.0:
        return np.zeros((0, h, w, 3), dtype=np.uint8)
    cmd = [
        "ffmpeg", "-v", "error",
        "-ss", f"{start:.3f}", "-t", f"{dur:.3f}",
        "-i", str(video_path),
        "-vf", f"scale={w}:{h}",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-",
    ]
    raw = subprocess.check_output(cmd)
    n = len(raw) // (w * h * 3)
    return np.frombuffer(raw[: n * w * h * 3], dtype=np.uint8).reshape(n, h, w, 3)


def _scan_slides(
    video_path: Path,
    slides: Sequence[SlideMaskSpec],
    ignore_map: Dict[str, Sequence[Box]],
    border_px: Optional[int],
    min_leak_pixels: int,
) -> Tuple[int, List[FrameLeakFinding]]:
    eval_w, eval_h = 1920, 1080
    _, _, fps = _probe_video_geometry(video_path)
    findings: List[FrameLeakFinding] = []
    total = 0
    for sp in slides:
        # Full-screen covers have nothing outside them to audit
        if any(b == (0, 0, eval_w, eval_h) for b in sp.mask_boxes):
            continue
        arr = _decode_window(video_path, sp.start, sp.end, eval_w, eval_h)
        total += arr.shape[0]
        findings.extend(
            detect_perimeter_leaks_on_frames(
                arr,
                slide_id=sp.id,
                start_sec=sp.start,
                fps=fps,
                mask_boxes=sp.mask_boxes,
                border_px=border_px,
                min_leak_pixels=min_leak_pixels,
                ignore_top_y=sp.allow_top_corner_y,
                ignore_boxes=ignore_map.get(sp.id, ()),
                timed_mask_boxes=sp.timed_mask_boxes,
                text_colors=sp.text_colors,
                ink_exempt_boxes=sp.ink_exempt_boxes,
            )
        )
    return total, findings


def audit_source_mask_coverage(
    source_video: str | Path,
    slides: Sequence[SlideMaskSpec],
    ignore_boxes_by_slide: Optional[Dict[str, Sequence[Box]]] = None,
    min_leak_pixels: int = 12,
) -> Dict[str, object]:
    """
    PRE-RENDER gate: scan 100% of SOURCE frames in each slide window, full-frame.

    Every non-white pixel outside the slide's mask_boxes (and outside declared diagram
    ignore_boxes / the top logo band) is original content that will stay visible after
    the overlay. If foreign slide text ever reaches there - including on the few frames of
    an elastic zoom/bounce overshoot - the masks are too small and rendering must not start.
    """
    src = Path(source_video)
    if not src.exists():
        raise FileNotFoundError(f"Source video not found: {src}")
    total, findings = _scan_slides(src, slides, ignore_boxes_by_slide or {}, None, min_leak_pixels)
    return {"passed": not findings, "total_frames_scanned": total, "leak_findings": findings}


def audit_overlay_video_all_frames(
    rendered_video: str | Path,
    slides: Sequence[SlideMaskSpec],
    ignore_boxes_by_slide: Optional[Dict[str, Sequence[Box]]] = None,
    border_px: Optional[int] = None,
    min_leak_pixels: int = 12,
    check_flicker: bool = True,
) -> Dict[str, object]:
    """
    Full-frame audit of a rendered localized video across 100% of frames:
    1. Runs `VideoBuilder.detect_video_flicker` across the full timeline.
    2. Decodes every slide window `[start, end]` at 1080p and checks every frame for
       foreign-text pixels outside each slide's `mask_boxes`. Default `border_px=None`
       audits the whole frame (not just a ring), so text at the far frame edges is caught.

    Returns a summary dict with `passed: bool`, `flickers`, and `leak_findings`.
    """
    v_path = Path(rendered_video)
    if not v_path.exists():
        raise FileNotFoundError(f"Rendered video not found: {v_path}")

    flickers = VideoBuilder.detect_video_flicker(v_path) if check_flicker else []
    total, leak_findings = _scan_slides(
        v_path, slides, ignore_boxes_by_slide or {}, border_px, min_leak_pixels
    )
    return {
        "passed": (len(flickers) == 0 and len(leak_findings) == 0),
        "total_frames_scanned": total,
        "flickers": flickers,
        "leak_findings": leak_findings,
    }


def summarize_leaks(findings: Sequence[FrameLeakFinding]) -> List[str]:
    """Collapse per-frame findings into one line per (slide, contiguous time run)."""
    lines: List[str] = []
    runs: Dict[str, List[FrameLeakFinding]] = {}
    for f in findings:
        runs.setdefault(f"{f.slide_id} [{f.detail.split(' ')[0]}]", []).append(f)
    for sid, fs in runs.items():
        fs.sort(key=lambda f: f.frame_idx)
        start = prev = fs[0]
        for f in fs[1:] + [None]:  # type: ignore[list-item]
            if f is not None and f.frame_idx == prev.frame_idx + 1:
                prev = f
                continue
            lines.append(
                f"{sid}: {start.time_sec:.2f}s-{prev.time_sec:.2f}s "
                f"({prev.frame_idx - start.frame_idx + 1} frames, side={start.side}, {start.detail})"
            )
            if f is not None:
                start = prev = f
    return lines
