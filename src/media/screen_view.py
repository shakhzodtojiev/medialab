"""The round picture of an endoscope on the operating room's screen, found in every frame of a filmed clip.

    uv run python -m src.media.screen_view studio/public/jobs/<job>/<clip>.mp4 [...]    # -> <clip>.view.json beside it

A phone films the room, the screen is small and moves; with its place known, the film can show what the surgeon sees large
and still beside the footage (`view` of the scene `footage`, studio/src/docfilm/SCENES.md). Only found here, drawn by Remotion.
The file: [[second, x %, y %, half width %, half height %], ...] of the clip's picture, ten a second, smoothed.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

W = 360            # the width it looks at: the outline needs no more
LIGHT = 112        # the picture is lighter than this, the screen round it darker
PINK = 4           # its red over its green, on average: 5 where the light bleaches it, 25 and more else; walls, lamps and windows have 2 at most
ROUND = (0.8, 1.45)  # height : width; a screen filmed from the side makes the circle an ellipse


def _frames(clip: Path):
    """Seconds between two pictures looked at (every third one of a 30 fps clip), their height, and the pictures, W wide, one by one:
    a long clip held whole would fill the memory."""
    import numpy as np

    from src.media.video_analyzer import VideoAnalyzer

    m = VideoAnalyzer.probe(clip)
    step, h = max(1, round(m.fps / 10)), round(W * m.height / m.width / 2) * 2

    def pictures():
        cmd = ["ffmpeg", "-v", "error", "-i", str(clip), "-vf", f"select=not(mod(n\\,{step})),scale={W}:{h}:flags=area", "-fps_mode", "passthrough",
               "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
        with subprocess.Popen(cmd, stdout=subprocess.PIPE) as run:
            assert run.stdout
            while len(raw := run.stdout.read(W * h * 3)) == W * h * 3:
                yield np.frombuffer(raw, np.uint8).reshape(h, W, 3).astype(int)
        if run.returncode:
            raise SystemExit(f"[view] {clip.name}: ffmpeg cannot read it")

    return step / m.fps, h, pictures()


def _round_picture(s, was):
    """(x, y, half width, half height) in pixels: a light, reddish, full ellipse with the dark screen round it; near where
    it `was`. None when there is none."""
    import numpy as np
    from scipy import ndimage
    from scipy.spatial import ConvexHull

    h, best = s.shape[0], None
    red = s[..., 0] - s[..., 1]
    parts, _ = ndimage.label(np.maximum(s[..., 0], s[..., 2]) > LIGHT)
    turn = np.linspace(0, 2 * np.pi, 32, endpoint=False)
    for i, box in enumerate(ndimage.find_objects(parts), 1):
        bh, bw = box[0].stop - box[0].start, box[1].stop - box[1].start
        if min(bh, bw) < W * 0.09 or bw > W * 0.8 or not ROUND[0] < bh / bw < ROUND[1]:
            continue
        shape = ndimage.binary_fill_holes(parts[box] == i)
        if shape.sum() / (np.pi * bh * bw / 4) < 0.7 or red[box][shape].mean() < PINK:
            continue
        r = max(2, round(0.07 * bw))  # the small mark on its edge (which way is up) is not part of the circle
        disk = np.hypot(*np.mgrid[-r:r + 1, -r:r + 1]) <= r
        full = ndimage.binary_opening(np.pad(shape, r), disk)
        rows, cols = np.nonzero(full)
        box = (slice(box[0].start + rows.min() - r, box[0].start + rows.max() + 1 - r), slice(box[1].start + cols.min() - r, box[1].start + cols.max() + 1 - r))
        bh, bw = box[0].stop - box[0].start, box[1].stop - box[1].start
        x, y = (box[1].start + box[1].stop) / 2, (box[0].start + box[0].stop) / 2
        ring = s[np.clip(y + 0.61 * bh * np.sin(turn), 0, h - 1).astype(int), np.clip(x + 0.61 * bw * np.cos(turn), 0, W - 1).astype(int)].mean(axis=1)
        dark = float((ring < 100).mean())
        if dark < 0.55:
            continue
        # filmed from the side it leans: only as wide as fits inside; its hull, because dark tissue bites into the edge
        n = ConvexHull(np.stack([rows, cols], 1)).equations
        way = np.stack([bh / 2 * np.sin(turn), bw / 2 * np.cos(turn)])
        gap = -(n[:, :2] @ [(rows.min() + rows.max()) / 2, (cols.min() + cols.max()) / 2] + n[:, 2])
        out = n[:, :2] @ way
        fits = np.clip(np.percentile(np.min(np.where(out > 1e-6, gap[:, None] / np.maximum(out, 1e-6), 9), axis=0), 10), 0.9, 1)
        bw, bh = bw * fits, bh * fits
        good = 2 * dark + bw / 60 - (0 if was is None else np.hypot(x - was[0], y - was[1]) / 40)
        if best is None or good > best[0]:
            best = (good, x, y, bw / 2, bh / 2)
    return best and best[1:]


def track(clip: Path) -> list[list[float]]:
    """Where the round picture is, ten times a second."""
    import numpy as np
    from scipy.ndimage import gaussian_filter1d, median_filter

    every, h, frames = _frames(clip)
    rows, was = [], None
    for n, s in enumerate(frames):
        if found := _round_picture(s, was):
            was = found[:2]
        x, y, rx, ry = found or (np.nan,) * 4
        rows.append([n * every, x / W * 100, y / h * 100, rx / W * 100, ry / h * 100])
    a = np.array(rows)
    seen = ~np.isnan(a[:, 1])
    if seen.mean() < 0.6:
        raise SystemExit(f"[view] {clip.name}: no round picture on a dark screen in {100 - 100 * seen.mean():.0f} % of it")
    for i in range(1, 5):  # a hand moves slowly, a wrong outline of one frame does not count
        a[:, i] = gaussian_filter1d(median_filter(np.interp(a[:, 0], a[seen, 0], a[seen, i]), 5), 1.0 if i < 3 else 2.5)
    return np.round(a, 2).tolist()


def main() -> None:
    for name in sys.argv[1:] or sys.exit(__doc__):
        clip = Path(name)
        keys = track(clip)
        clip.with_suffix(".view.json").write_text(json.dumps(keys), encoding="utf-8")
        print(f"[view] {clip.with_suffix('.view.json')}: {len(keys)} places")


if __name__ == "__main__":
    main()
