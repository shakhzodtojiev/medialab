"""Soft privacy blur on real footage: a patient's face and private parts are made unreadable, the rest stays sharp.

The places come from a JSON file (kept in the job's folder), in pixels of the clip, by hand from the review sheets:

    {"clip_1": [{"name": "face", "sigma": 24, "all": true, "keys": [[0, 320, 1290, 115, 105], [3.2, -120, 1310, 115, 105]]}]}

A key is `[seconds, centre x, centre y, half width, half height]`; the ellipse glides between the keys and is off before the
first and after the last one. Inside it everything that is not surgical-blue cloth is blurred (`"all": true`: everything), with
a soft edge, so the blur hardly shows and never ends in a hard shape. `"cloth": true` is for a name sewn on blue cloth: the letters
melt into the cloth's own blue, the wall behind it stays as it was.

    uv run python -m src.media.privacy_blur <clip> <regions.json> <out.mp4>
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from typing import Any, Iterable

import numpy as np
from PIL import Image, ImageFilter

from src.core.media_utils import AAC

EDGE = 0.72      # inside this share of the ellipse the blur is full
CLOTH = 14       # blue stronger than red by this much = drape or gown, stays sharp
SPREAD = 9       # px: the blurred area reaches this far over the edge of the cloth
LETTERS = 21     # px: gaps in the cloth up to this wide are letters on it, not the end of it


def region_at(keys: list[list[float]], t: float) -> tuple[float, float, float, float] | None:
    """Centre and half axes of the ellipse at `t` seconds, None when it is off."""
    if not keys or t < keys[0][0] or t > keys[-1][0]:
        return None
    ts = [k[0] for k in keys]
    x, y, rx, ry = (float(np.interp(t, ts, [k[i] for k in keys])) for i in range(1, 5))
    return x, y, rx, ry


def _soft(a: np.ndarray, sigma: float) -> np.ndarray:
    return np.asarray(Image.fromarray(a).filter(ImageFilter.GaussianBlur(sigma)))


def _is_cloth(part: np.ndarray) -> np.ndarray:
    return part[..., 2].astype(np.int16) >= part[..., 0].astype(np.int16) + CLOTH


def _sewn(part: np.ndarray, sigma: float) -> tuple[np.ndarray, np.ndarray]:
    """The cloth without what is sewn on it, and where the cloth is (0 to 1)."""
    blue = _is_cloth(part).astype(np.uint8) * 255
    whole = Image.fromarray(blue).filter(ImageFilter.MaxFilter(LETTERS)).filter(ImageFilter.MinFilter(LETTERS))
    # the edge of a letter is half thread: only blue well inside the blue gives its colour
    pure = np.asarray(Image.fromarray(blue).filter(ImageFilter.MinFilter(5))).astype(np.float32) / 255
    much = np.maximum(_soft((pure * 255).astype(np.uint8), sigma).astype(np.float32) / 255, 1 / 255)
    seen = np.stack([_soft((part[..., i] * pure).astype(np.uint8), sigma).astype(np.float32) for i in range(3)], axis=-1)
    return np.clip(seen / much[..., None], 0, 255), np.asarray(whole.filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32) / 255


def blur_region(frame: np.ndarray, at: tuple[float, float, float, float], sigma: float = 24, everything: bool = False, cloth: bool = False) -> None:
    """Blur one ellipse of an RGB frame in place."""
    H, W = frame.shape[:2]
    cx, cy, rx, ry = at
    pad = int(sigma * 2.5)
    x0, x1 = max(0, int(cx - rx) - pad), min(W, int(cx + rx) + pad)
    y0, y1 = max(0, int(cy - ry) - pad), min(H, int(cy + ry) + pad)
    if x1 - x0 < 2 or y1 - y0 < 2:
        return
    part = frame[y0:y1, x0:x1]
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    d = np.sqrt(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2)
    w = np.clip((1 - d) / (1 - EDGE), 0, 1)
    w = w * w * (3 - 2 * w)
    if cloth:
        far, on = _sewn(np.ascontiguousarray(part), sigma)
        w = w * on
    else:
        if not everything:
            bare = (~_is_cloth(part)).astype(np.uint8) * 255
            w = w * np.clip(_soft(bare, SPREAD).astype(np.float32) / 255 * 3.2, 0, 1)
        far = _soft(np.ascontiguousarray(part), sigma).astype(np.float32)
    w = w[..., None]
    frame[y0:y1, x0:x1] = np.clip(part * (1 - w) + far * w + 0.5, 0, 255).astype(np.uint8)


def blur_frame(frame: np.ndarray, regions: Iterable[dict[str, Any]], t: float) -> None:
    for r in regions:
        at = region_at(r["keys"], t)
        if at:
            blur_region(frame, at, float(r.get("sigma", 24)), bool(r.get("all")), bool(r.get("cloth")))


def blur_clip(clip: Path, regions: list[dict[str, Any]], out: Path) -> Path:
    """Write `out` with the regions blurred; same size, frames and sound."""
    probe = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate",
                                       "-of", "json", str(clip)], capture_output=True, check=True).stdout)["streams"][0]
    w, h, rate = probe["width"], probe["height"], probe["r_frame_rate"]
    num, den = map(int, rate.split("/"))
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_name(out.stem + ".part.mp4")
    rd = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(clip), "-map", "0:v:0", "-vf", "scale=in_color_matrix=bt709", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    wr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", rate, "-i", "-", "-i", str(clip),
                           "-map", "0:v:0", "-map", "1:a:0?", "-vf", "scale=out_color_matrix=bt709:out_range=tv,setparams=range=tv:colorspace=bt709:color_primaries=bt709:color_trc=bt709", "-c:v", "libx264", "-preset", "medium", "-crf", "15", "-pix_fmt", "yuv420p",
                           "-g", "30", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
                           *AAC, "-b:a", "192k", "-movflags", "+faststart", str(tmp)], stdin=subprocess.PIPE)
    assert rd.stdout and wr.stdin
    n, size = 0, w * h * 3
    while len(raw := rd.stdout.read(size)) == size:
        frame = np.frombuffer(raw, np.uint8).reshape(h, w, 3).copy()
        blur_frame(frame, regions, n * den / num)
        wr.stdin.write(frame.tobytes())
        n += 1
    wr.stdin.close()
    if rd.wait() or wr.wait() or not n:
        tmp.unlink(missing_ok=True)
        raise RuntimeError(f"privacy blur failed for {clip.name}")
    tmp.replace(out)
    return out


if __name__ == "__main__":
    src, spec, dst = map(Path, sys.argv[1:4])
    blur_clip(src, json.loads(spec.read_text(encoding="utf-8"))[src.stem], dst)
    print(dst)
