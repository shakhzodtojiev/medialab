"""The endoscope's round picture on the operating room's screen is found while the phone that films it moves."""
import subprocess

import numpy as np
import pytest

from src.media import screen_view

W, H, FPS = 360, 640, 30


def _clip(path, picture=True, sec=1.5, colour=(240, 110, 120), mark=False):
    """A light wall, a dark screen on it that glides to the right, a round pink picture on the screen, with its `mark` for up."""
    y, x = np.mgrid[0:H, 0:W]
    frames = []
    for n in range(int(sec * FPS)):
        dx = n * 0.8
        f = np.full((H, W, 3), (205, 200, 190), np.uint8)
        f[(abs(x - 150 - dx) < 110) & (abs(y - 300) < 90)] = (25, 25, 40)
        if picture:
            f[((x - 140 - dx) / 50) ** 2 + ((y - 305) / 56) ** 2 < 1] = colour
        if mark:
            f[(y < 252) & (y > 240) & (abs(x - 140 - dx) < (y - 240) / 2.4)] = colour
        frames.append(f)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-crf", "12", "-pix_fmt", "yuv420p", str(path)],
                   input=np.stack(frames).tobytes(), check=True)
    return path


def test_the_picture_is_followed_ten_times_a_second(tmp_path):
    keys = np.array(screen_view.track(_clip(tmp_path / "a.mp4")))
    assert np.allclose(np.diff(keys[:, 0]), 0.1, atol=0.011) and keys[-1, 0] == pytest.approx(1.4, abs=0.11)
    mid = keys[len(keys) // 2]
    assert mid[1] == pytest.approx((140 + mid[0] * FPS * 0.8) / W * 100, abs=0.6) and mid[2] == pytest.approx(305 / H * 100, abs=0.5)
    assert mid[3] == pytest.approx(50 / W * 100, abs=0.8) and mid[4] == pytest.approx(56 / H * 100, abs=0.6)
    assert keys[-1, 1] > keys[0, 1] + 5, "it moves with the hand that films"


def test_a_clip_without_such_a_picture_stops(tmp_path):
    with pytest.raises(SystemExit, match="no round picture"):
        screen_view.track(_clip(tmp_path / "a.mp4", picture=False))


def test_a_picture_bleached_by_its_light_is_found_a_white_lamp_is_not(tmp_path):
    keys = screen_view.track(_clip(tmp_path / "a.mp4", colour=(214, 207, 212)))
    assert keys[0][3] == pytest.approx(50 / W * 100, abs=0.8)
    with pytest.raises(SystemExit, match="no round picture"):
        screen_view.track(_clip(tmp_path / "b.mp4", colour=(222, 222, 218)))


def test_the_small_mark_on_the_edge_is_not_part_of_the_circle(tmp_path):
    keys = screen_view.track(_clip(tmp_path / "a.mp4", mark=True))
    assert keys[5][2] == pytest.approx(305 / H * 100, abs=0.4) and keys[5][4] == pytest.approx(56 / H * 100, abs=0.4)


def test_a_phone_held_near_the_screen_still_finds_the_picture():
    y, x = np.mgrid[0:H, 0:W]
    frame = np.full((H, W, 3), (205, 200, 190), int)
    frame[abs(y - 300) < 200] = (25, 25, 40)
    frame[((x - 185) / 135) ** 2 + ((y - 305) / 169) ** 2 < 1] = (240, 110, 120)  # taller than four fifths of the frame's width
    assert screen_view._round_picture(frame, None) == pytest.approx((185, 305, 135, 169), abs=2)


def test_a_leaning_circle_is_cut_inside_its_edge():
    y, x = np.mgrid[0:H, 0:W]
    frame = np.full((H, W, 3), (25, 25, 40), int)
    u, v = (x - 180 + y - 300) / 2 ** 0.5, (y - 300 - x + 180) / 2 ** 0.5  # turned by 45 degrees
    inside = (u / 60) ** 2 + (v / 50) ** 2 < 1
    frame[inside] = (240, 110, 120)
    cx, cy, rx, ry = screen_view._round_picture(frame, None)
    a = np.linspace(0, 2 * np.pi, 72, endpoint=False)

    def at(k):
        return inside[(cy + k * ry * np.sin(a)).round().astype(int), (cx + k * rx * np.cos(a)).round().astype(int)].all()

    assert at(1 / 1.08) and not at(1.08), "what the film shows (1.08 closer) has no dark edge, and it is not cut more than needed"
