"""A patient's face and private parts are unreadable in the copy a video uses; the cloth and everything outside stay sharp."""
import json
import subprocess

import numpy as np
import pytest

from src.media import privacy_blur as pb

KEYS = [[1.0, 100, 200, 40, 50], [3.0, 200, 100, 60, 30]]


def _checks(colour_a, colour_b, size=240, cell=6) -> np.ndarray:
    """A fine chequerboard: whatever is blurred loses its contrast."""
    y, x = np.mgrid[0:size, 0:size] // cell
    return np.where(((x + y) % 2)[..., None], np.uint8(colour_a), np.uint8(colour_b)).astype(np.uint8)


def _contrast(frame, x, y, r=18) -> float:
    return float(frame[y - r:y + r, x - r:x + r].astype(float).std(axis=(0, 1)).max())


def test_a_region_glides_between_its_keys_and_is_off_outside_them():
    assert pb.region_at(KEYS, 0.9) is None and pb.region_at(KEYS, 3.1) is None and pb.region_at([], 1) is None
    assert pb.region_at(KEYS, 1.0) == (100, 200, 40, 50)
    assert pb.region_at(KEYS, 2.0) == pytest.approx((150, 150, 50, 40))


def test_skin_is_blurred_the_rest_of_the_frame_is_untouched():
    skin = _checks((230, 170, 140), (120, 70, 50))
    frame = skin.copy()
    pb.blur_region(frame, (120, 120, 50, 50), sigma=12)
    assert _contrast(frame, 120, 120) < 0.1 * _contrast(skin, 120, 120)
    outside = np.hypot(*(np.mgrid[0:240, 0:240] - 120)) > 51
    assert np.array_equal(frame[outside], skin[outside])


def test_blue_cloth_stays_sharp_unless_everything_is_asked_for():
    cloth = _checks((60, 120, 220), (30, 70, 160))
    frame, whole = cloth.copy(), cloth.copy()
    pb.blur_region(frame, (120, 120, 50, 50), sigma=12)
    pb.blur_region(whole, (120, 120, 50, 50), sigma=12, everything=True)
    assert np.array_equal(frame, cloth)
    assert _contrast(whole, 120, 120) < 0.1 * _contrast(cloth, 120, 120)


def test_a_name_on_blue_cloth_melts_into_the_cloth_and_the_wall_stays():
    frame = np.full((240, 240, 3), (25, 60, 170), np.uint8)
    frame[:, :90] = (228, 224, 216)  # the wall
    frame[110:130, 100:180:10] = frame[110:130, 101:180:10] = frame[110:130, 102:180:10] = (200, 200, 205)  # letters
    before = frame.copy()
    pb.blur_region(frame, (140, 120, 80, 50), sigma=10, cloth=True)
    assert np.abs(frame[108:132, 100:180].astype(int) - (25, 60, 170)).max() <= 12
    assert np.abs(frame[:, :86].astype(int) - before[:, :86]).max() <= 1


def test_a_region_over_the_edge_of_the_frame_is_blurred_there_too():
    skin = _checks((230, 170, 140), (120, 70, 50))
    frame = skin.copy()
    pb.blur_region(frame, (0, 0, 80, 80), sigma=12)
    assert _contrast(frame, 20, 20) < 0.15 * _contrast(skin, 20, 20)
    pb.blur_region(frame, (-400, -400, 20, 20), sigma=12)  # wholly outside: nothing to do


def test_a_clip_keeps_its_size_frames_and_sound(tmp_path):
    src, out = tmp_path / "a.mp4", tmp_path / "safe" / "a.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=s=160x120:r=30:d=1", "-f", "lavfi", "-i", "sine=d=1", "-pix_fmt", "yuv420p", "-shortest", str(src)], check=True)
    pb.blur_clip(src, [{"name": "face", "sigma": 10, "all": True, "keys": [[0, 80, 60, 30, 30], [1, 80, 60, 30, 30]]}], out)

    def facts(p):
        s = json.loads(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-show_entries", "stream=codec_type,width,height,nb_read_frames", "-of", "json", str(p)], capture_output=True, check=True).stdout)["streams"]
        return [(x.get("width"), x.get("height"), x["nb_read_frames"]) for x in s if x["codec_type"] == "video"], len(s)

    assert facts(out) == facts(src)
    assert not list(out.parent.glob("*.part.mp4"))
    tags = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=color_range,color_space,color_transfer,color_primaries", "-of", "csv=p=0", str(out)], capture_output=True, text=True, check=True).stdout.strip()
    assert tags == "tv,bt709,bt709,bt709"  # all four: a player guesses the ones that are missing
