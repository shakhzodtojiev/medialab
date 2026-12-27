"""A 4K render beside the draft it was approved from. In a heavy render the browser's screenshot may come before a filmed picture
is on the screen: the frame then shows an old picture, or none. The flicker check saw 7 of 16 such frames (2026-12-25)."""
import shutil
import subprocess
from pathlib import Path

import numpy as np
import pytest

from src.media.video_builder import VideoBuilder

pytestmark = pytest.mark.skipif(not shutil.which("ffmpeg"), reason="needs ffmpeg")
N = 70


def frames(w: int, h: int) -> np.ndarray:
    """On the left a filmed side in which something moves, on the right a drawn side that stands."""
    x, y = np.meshgrid(np.arange(w), np.arange(h))
    out = np.stack([np.where(x < w // 2, 90 + 60 * np.sin((x + 5 * i) / 14) + 30 * np.cos(y / 11), 40 + y * 60 / h) for i in range(N)])
    return out.clip(0, 255).astype(np.uint8)


def write(path: Path, pictures: np.ndarray, scale: int = 1, crf: int = 18) -> Path:
    n, h, w = pictures.shape
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{w}x{h}", "-r", "30", "-i", "-", "-vf", f"scale={w * scale}:{h * scale}",
                    "-c:v", "libx264", "-crf", str(crf), "-pix_fmt", "yuv420p", str(path)], input=pictures.tobytes(), check=True)
    return path


@pytest.mark.parametrize("w,h", [(480, 270), (270, 480)], ids=["film", "short"])
def test_an_old_and_a_missing_picture_are_found(tmp_path, w, h):
    good = frames(w, h)
    bad = good.copy()
    bad[30, :, : w // 2] = good[23, :, : w // 2]
    bad[45:47, :, : w // 2] = 20
    draft = write(tmp_path / "draft.mp4", good, crf=22)
    assert VideoBuilder.stray_frames(write(tmp_path / "good.mp4", good, 2), draft) == []
    assert VideoBuilder.stray_frames(write(tmp_path / "bad.mp4", bad, 2), draft) == [30, 45, 46]


def test_a_difference_that_lasts_is_not_a_stray_frame(tmp_path):
    """A line that breaks elsewhere at 4K, or a word changed after the draft."""
    good = frames(480, 270)
    other = good.copy()
    other[20:60, 100:130, 300:420] = 230
    assert VideoBuilder.stray_frames(write(tmp_path / "a.mp4", other, 2), write(tmp_path / "b.mp4", good)) == []


def test_a_video_of_another_length_is_not_compared(tmp_path):
    good = frames(480, 270)
    assert VideoBuilder.stray_frames(write(tmp_path / "longer.mp4", np.concatenate([good, good[:5]])), write(tmp_path / "draft.mp4", good)) is None


@pytest.mark.parametrize("at", [0, N - 1], ids=["first", "last"])
def test_an_empty_page_at_either_end_is_found(tmp_path, at):
    """The clinic's card, then one frame of bare ground: the player stops on it (found in 5 of 17 finished videos, 2026-12-27).
    Nothing comes back after it, so it was no flicker to the check."""
    good = frames(480, 270)
    bad = good.copy()
    bad[at] = 235
    assert VideoBuilder.detect_video_flicker(write(tmp_path / "good.mp4", good)) == []
    assert [i for i, *_ in VideoBuilder.detect_video_flicker(write(tmp_path / "bad.mp4", bad))] == [at]
