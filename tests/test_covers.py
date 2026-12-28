"""Covers and subtitle plates are designed and rendered in Remotion; Python only picks frames."""
import shutil
import subprocess
import unittest
from pathlib import Path
from unittest.mock import patch

from PIL import Image

from src.media.frames import Frames
from src.remotion import bridge, covers, subtitles

ROOT = Path(__file__).resolve().parent.parent
HAS_STUDIO = (ROOT / "studio" / "node_modules").exists()
HAS_FFMPEG = shutil.which("ffmpeg") is not None


def _fake_stills(jobs):
    """Stand-in for Remotion: write a PNG of the composition's size."""
    sizes = {"youtube": (1920, 1080), "instagram": (1080, 1080), "reels": (1080, 1920), "feed": (1080, 1350)}
    out = []
    for j in jobs:
        w, h = sizes[j["props"]["platform"]]
        Image.new("RGB", (w, h), (90, 90, 90)).save(j["output"])
        out.append(Path(j["output"]))
    return out


class CoverPlanTests(unittest.TestCase):
    def test_headlines_come_from_the_title(self):
        self.assertEqual(covers.derive_headline_lines("prostata_lazer"), ("PROSTATA", "LAZER", "O'ZBEK TILIDA"))
        self.assertEqual(len(covers.derive_headline_lines("a b c d e f")), 3)

    def test_platform_aliases(self):
        self.assertEqual(covers.platform_key("shorts"), "reels")
        self.assertEqual(covers.platform_key("square"), "instagram")
        self.assertEqual(covers.platform_key("4:5"), "feed")
        with self.assertRaises(ValueError):
            covers.platform_key("tv")

    def test_render_cover_stages_frame_and_calls_dubcover(self):
        tmp = Path(self._testMethodName + "_tmp").resolve()
        tmp.mkdir(exist_ok=True)
        try:
            frame = tmp / "frame.jpg"
            Image.new("RGB", (1280, 720), (200, 200, 200)).save(frame)
            calls = []
            with patch.object(bridge, "stills", side_effect=lambda jobs: calls.extend(jobs) or _fake_stills(jobs)):
                out = covers.render_cover(frame, tmp / "cover.jpg", "reels", lines=("A", "B", "C"))
            self.assertEqual(calls[0]["composition"], "DubCover")
            self.assertEqual(calls[0]["props"]["platform"], "reels")
            self.assertTrue(calls[0]["props"]["background"].startswith("jobs/_stage/covers/"))
            with Image.open(out) as im:
                self.assertEqual((im.size, im.format), ((1080, 1920), "JPEG"))
            self.assertFalse((bridge.STAGE_DIR / "covers").exists())  # staged frame removed after render
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_the_originals_cover_with_its_words_in_uzbek(self):
        """A dub may keep the original's own cover: its words are drawn over, a clean frame of the video under them."""
        tmp = Path(self._testMethodName + "_tmp").resolve()
        tmp.mkdir(exist_ok=True)
        try:
            original, clean = tmp / "original.jpg", tmp / "clean.png"
            Image.new("RGB", (1280, 720), (200, 200, 200)).save(original)
            Image.new("RGB", (1920, 1080), (20, 20, 20)).save(clean)
            words = [{"text": "ALGORITMLAR", "box": [122, 577, 884, 130], "plate": "#211a07"}]
            pictures = [{"image": str(clean), "circle": [819, 209, 197], "place": [79, -14, 1229]}]
            calls = []
            with patch.object(bridge, "stills", side_effect=lambda jobs: calls.extend(jobs) or _fake_stills(jobs)):
                covers.render_cover(original, tmp / "cover.jpg", lines=(), words=words, pictures=pictures)
            props = calls[0]["props"]
            self.assertEqual(props["words"], words)
            self.assertTrue(props["pictures"][0]["image"].startswith("jobs/_stage/covers/"))
            self.assertEqual(pictures[0]["image"], str(clean))  # the manifest's own block is not changed
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_pack_renders_four_platforms_in_one_batch(self):
        tmp = Path(self._testMethodName + "_tmp").resolve()
        tmp.mkdir(exist_ok=True)
        try:
            frame = tmp / "frame.jpg"
            Image.new("RGB", (1280, 720), (10, 120, 200)).save(frame)
            batches = []
            with patch.object(bridge, "stills", side_effect=lambda jobs: batches.append(jobs) or _fake_stills(jobs)):
                res = covers.render_pack(frame, tmp, ("A", "B", "C"))
            self.assertEqual(len(batches), 1)
            self.assertEqual([j["props"]["platform"] for j in batches[0]], list(covers.PLATFORMS))
            self.assertEqual({p: f.name for p, f in res.items()}, {p: f"thumbnail_{p}.jpg" for p in covers.PLATFORMS})
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


@unittest.skipUnless(HAS_FFMPEG, "ffmpeg required")
class FrameTests(unittest.TestCase):
    def test_best_frame_from_short_video(self):
        tmp = Path(self._testMethodName + "_tmp").resolve()
        tmp.mkdir(exist_ok=True)
        try:
            vid = tmp / "clip.mp4"
            subprocess.run(["ffmpeg", "-y", "-f", "lavfi", "-i", "testsrc=size=320x180:rate=25:duration=2", "-c:v", "libx264", str(vid)],
                           check=True, capture_output=True)
            best = Frames.extract_best_frame(vid, output_path=tmp / "best.jpg")
            with Image.open(best) as im:
                self.assertEqual(im.size, (320, 180))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


@unittest.skipUnless(HAS_STUDIO, "needs studio/node_modules (Remotion)")
class RemotionRenderTests(unittest.TestCase):
    """Real renders: DubCover in two orientations and a transparent SubtitleCard plate."""

    def test_dubcover_and_subtitle_card_render(self):
        tmp = Path(self._testMethodName + "_tmp").resolve()
        tmp.mkdir(exist_ok=True)
        try:
            frame = tmp / "frame.jpg"
            Image.new("RGB", (1280, 720), (30, 90, 160)).save(frame)
            pack = covers.render_pack(frame, tmp, ("ЛАЗЕР", "БИЛАН", "ДАВОЛАШ"))
            with Image.open(pack["youtube"]) as im:
                self.assertEqual(im.size, (1920, 1080))
            with Image.open(pack["reels"]) as im:
                self.assertEqual(im.size, (1080, 1920))
            redrawn = covers.render_cover(frame, tmp / "redrawn.jpg", lines=(), words=[{"text": "SO‘ZLAR", "box": [100, 500, 800, 130], "plate": "#ff0000"}])
            with Image.open(redrawn) as im:
                self.assertGreater(im.getpixel((170, 850))[0], 200)  # the plate, at 1.5 times the original's 1280x720
                self.assertLess(im.getpixel((100, 300))[0], 80)  # and none of the three headline plates
            blank, card = subtitles.render_cards([(0, 1, ["Ассалому алайкум"])], tmp / "cards")
            with Image.open(card) as im:
                self.assertEqual((im.size, im.mode), ((818, 220), "RGBA"))
                self.assertEqual(im.getpixel((0, 0))[3], 0)  # transparent corner outside the rounded plate
                self.assertEqual(im.getpixel((409, 110))[3], 255)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
