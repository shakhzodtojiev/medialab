import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

import medialab as ml
from src.animation import StoryboardBuilder, STUDIO_SCENE_TYPES, choreograph_scene_sfx, validate_storyboard
from src.audio_engine import AudioEngine
from src.video_analyzer import VideoAnalyzer
from src.video_editor import _chain_atempo, _has_audio_stream
from src.video_engine import VideoEngine


def _make_test_clip(path: Path, duration: float = 1.2, width: int = 320, height: int = 240, silent: bool = False) -> Path:
    cmd = [
        "ffmpeg",
        "-y",
        "-f",
        "lavfi",
        "-i",
        f"testsrc2=size={width}x{height}:rate=24:duration={duration}",
    ]
    if silent:
        cmd.extend(["-f", "lavfi", "-i", f"anullsrc=r=48000:cl=stereo:d={duration}"])
    else:
        cmd.extend(["-f", "lavfi", "-i", f"sine=frequency=440:sample_rate=48000:duration={duration}"])
    cmd.extend(["-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", str(path)])
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return path


class TestProVideoAndAudioEditor(unittest.TestCase):
    def test_chain_atempo_bounds(self):
        self.assertEqual(_chain_atempo(1.5), "atempo=1.5000")
        self.assertEqual(_chain_atempo(4.0), "atempo=2.0,atempo=2.0000")
        self.assertEqual(_chain_atempo(0.25), "atempo=0.5,atempo=0.5000")
        self.assertIs(ml.editor, ml.editor)

    def test_broll_fullscreen_and_pip_preserve_aroll_audio(self):
        with tempfile.TemporaryDirectory() as tmp:
            tdir = Path(tmp)
            a_roll = _make_test_clip(tdir / "aroll.mp4", duration=1.5)
            b_roll = _make_test_clip(tdir / "broll.mp4", duration=0.8)

            out_full = VideoEngine.insert_broll(a_roll, b_roll, tdir / "out_full.mp4", start_sec=0.3, duration_sec=0.6, mode="fullscreen")
            meta_f = VideoAnalyzer.probe(out_full)
            self.assertEqual((meta_f.width, meta_f.height), (320, 240))
            self.assertTrue(_has_audio_stream(out_full))
            self.assertGreaterEqual(meta_f.duration, 1.3)

            out_pip = VideoEngine.insert_broll(a_roll, b_roll, tdir / "out_pip.mp4", start_sec=0.2, duration_sec=0.7, mode="pip", pip_position="top-right")
            self.assertTrue(out_pip.exists())
            self.assertTrue(_has_audio_stream(out_pip))

    def test_concat_grade_speed_reframe_jumpcut_and_audio_polish(self):
        with tempfile.TemporaryDirectory() as tmp:
            tdir = Path(tmp)
            c1 = _make_test_clip(tdir / "c1.mp4", duration=1.2)
            c2 = _make_test_clip(tdir / "c2.mp4", duration=1.2)

            merged = VideoEngine.concat_clips([c1, c2], tdir / "merged.mp4", transition="fade", transition_sec=0.3)
            m_meta = VideoAnalyzer.probe(merged)
            self.assertAlmostEqual(m_meta.duration, 2.1, delta=0.35)

            graded = VideoEngine.color_grade(c1, tdir / "noir.mp4", preset="noir")
            self.assertTrue(graded.exists())
            self.assertEqual(VideoAnalyzer.probe(graded).width, 320)

            sped = VideoEngine.change_speed(c1, tdir / "fast.mp4", factor=1.5)
            self.assertLess(VideoAnalyzer.probe(sped).duration, 1.0)

            reframed_ig = VideoEngine.reframe(c1, tdir / "ig.mp4", platform="instagram", blur_bg=True)
            ig_meta = VideoAnalyzer.probe(reframed_ig)
            self.assertEqual((ig_meta.width, ig_meta.height), (1080, 1920))

            # Jump-cut: splice tone (0.6s) + silence (0.9s) + tone (0.6s) -> shrinks clearly
            s_tone = _make_test_clip(tdir / "tone.mp4", duration=0.6, silent=False)
            s_gap = _make_test_clip(tdir / "gap.mp4", duration=0.9, silent=True)
            with_gap = VideoEngine.concat_clips([s_tone, s_gap, s_tone], tdir / "with_gap.mp4", transition="cut")
            jumped = VideoEngine.remove_silences(with_gap, tdir / "jumped.mp4", noise_db="-35dB", min_silence_sec=0.45)
            self.assertLess(VideoAnalyzer.probe(jumped).duration, VideoAnalyzer.probe(with_gap).duration - 0.4)

            enh = AudioEngine.enhance_voice(c1, tdir / "enhanced.mp4")
            self.assertTrue(_has_audio_stream(enh))
            faded = AudioEngine.fade_audio(c1, tdir / "faded.mp4", fade_in=0.2, fade_out=0.2)
            self.assertTrue(_has_audio_stream(faded))

    def test_storyboard_broll_scene_and_sfx(self):
        self.assertIn("broll", STUDIO_SCENE_TYPES)
        sb = StoryboardBuilder(name="broll_demo", title="B-Roll Demo", theme="brand_story")
        sb.add_broll(
            scene_id="s_broll",
            narration="Jarayonni jonli kadrlarda ko'ramiz.",
            broll_video="clip.mp4",
            title="Jonli Namuna",
            mode="pip",
            label="STUDIO B-ROLL",
        )
        proj = sb.build()
        self.assertEqual(validate_storyboard(proj), [])
        cues = choreograph_scene_sfx(
            {
                "id": "s_broll",
                "sceneType": "broll",
                "startFrame": 0,
                "durationFrames": 105,
                "visual": proj.scenes[0].visual,
            },
            scene_index=0,
            fps=30,
            total_duration_sec=3.5,
        )
        self.assertGreaterEqual(len(cues), 1)
        self.assertEqual(cues[0].kind, "pop")

    def test_smart_track_reframe_and_auto_broll_matcher(self):
        from src.animation.video_overlay import OverlayScene, VideoOverlayPipeline

        with tempfile.TemporaryDirectory() as tmp:
            tdir = Path(tmp)
            wide_clip = _make_test_clip(tdir / "wide.mp4", duration=1.0, width=640, height=360, silent=False)
            tracked = VideoEngine.reframe(wide_clip, tdir / "tracked_9x16.mp4", platform="instagram", smart_track=True)
            meta = VideoAnalyzer.probe(tracked)
            self.assertEqual((meta.width, meta.height), (1080, 1920))

            broll_dir = tdir / "broll_stock"
            broll_dir.mkdir()
            brain_clip = _make_test_clip(broll_dir / "brain.mp4", duration=0.5, width=320, height=180, silent=True)
            scenes = [
                OverlayScene(id="s0", start_sec=0.0, end_sec=2.0, video_mode="hud", scene_type="title", narration="Kirish qismi"),
                OverlayScene(id="s1", start_sec=2.0, end_sec=4.0, video_mode="hud", scene_type="concept", narration="Inson aqli va ong kuchi", visual={"object": "brain"}),
                OverlayScene(id="s2", start_sec=4.0, end_sec=6.0, video_mode="split", scene_type="title", narration="Inson aqli davomi"),
            ]
            matched = VideoOverlayPipeline.attach_broll_from_dir(scenes, broll_dir)
            self.assertEqual(matched, 1)
            self.assertTrue(scenes[1].visual.get("broll_video", "").endswith("brain.mp4"))
            self.assertFalse(scenes[2].visual.get("broll_video"))


if __name__ == "__main__":
    unittest.main()
