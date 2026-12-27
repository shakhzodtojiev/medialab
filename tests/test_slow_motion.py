"""Slow motion: a second of footage stretched with pictures drawn between the filmed ones."""
import subprocess

import numpy as np
import pytest

from src.media.slow_motion import slow
from src.media.video_analyzer import VideoAnalyzer

W, H = 320, 180


def _ball(path, fps=30):
    """A soft ball rolls to the right, 120 px a second, for two seconds."""
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=0x305060:s={W}x{H}:r={fps}:d=2", "-vf",
                    "format=gray,geq=lum='60+150*exp(-(pow(X-40-120*T,2)+pow(Y-90,2))/500)+8*sin(X/5)*sin(Y/7)',format=yuv420p",
                    "-c:v", "libx264", "-crf", "10", str(path)], check=True)
    return path


def _places(path):
    """Where the ball's middle is in every picture."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(float)
    w = np.clip(a - 110, 0, None)
    return (w * np.arange(W)).sum((1, 2)) / w.sum((1, 2))


def test_a_second_is_stretched_with_pictures_in_between(tmp_path):
    out = slow(_ball(tmp_path / "ball.mp4"), 0.5, 1.0, 2.0)
    assert out == tmp_path / "ball_0.5.mp4"
    m = VideoAnalyzer.probe(out)
    assert (m.width, m.height, m.fps) == (W, H, 30)
    x = _places(out)
    assert len(x) == 60  # exactly the two seconds asked for
    assert x[0] == pytest.approx(100, abs=2) and x[-1] == pytest.approx(160, abs=2.5)
    step = np.diff(x)  # 60 px in 60 pictures: every one has moved on a little, none stands, none leaps
    assert step.min() > 0.2 and step.max() < 2.2


def test_it_never_looks_past_the_moment_it_may_show(tmp_path):
    """`to` can be the last picture before the phone changes its lens: the slow clip ends on it and takes nothing later."""
    out = slow(_ball(tmp_path / "ball.mp4"), 0.5, 0.7, 1.5, name="ball_stop")
    assert out.name == "ball_stop.mp4"
    x = _places(out)
    assert len(x) == 45
    assert x.max() <= 40 + 120 * 0.7 + 1.5


def test_a_clip_that_is_too_short_stops(tmp_path):
    with pytest.raises(SystemExit, match="only 2"):
        slow(_ball(tmp_path / "ball.mp4"), 1.5, 2.4, 4)
