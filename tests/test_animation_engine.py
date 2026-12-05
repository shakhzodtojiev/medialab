import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image
import soundfile as sf

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

import medialab as ml
from src.animation import (
    AmbientScoreGenerator,
    AnimationEngine,
    AnimationProject,
    AnimationScene,
    StoryboardBuilder,
    validate_storyboard,
)
from src.animation.scenes import SCENE_RENDERERS


class TestAnimationEngine(unittest.TestCase):
    def test_sdk_and_cli_exposure(self):
        self.assertIs(ml.animation, AnimationEngine)
        res = subprocess.run(
            [sys.executable, "-m", "src", "animate", "--help"],
            capture_output=True,
            text=True,
            cwd=str(ROOT_DIR),
        )
        self.assertEqual(res.returncode, 0)
        self.assertIn("storyboard", res.stdout)

    def test_all_scene_types_render_both_orientations(self):
        sample_visuals = {
            "title": {"badge": "TEST", "title": "ALGORITM", "subtitle": "Kirish"},
            "etymology": {
                "badge": "ETIMOLOGIYA",
                "heading": "Evolyutsiya",
                "steps": [
                    {"era": "IX", "term": "Al-Xorazmiy", "note": "Olim"},
                    {"era": "XII", "term": "Algoritmi", "note": "Lotincha"},
                ],
            },
            "timeline": {
                "badge": "TARIX",
                "heading": "Xronologiya",
                "milestones": [
                    {"year": "780", "title": "Xorazm", "desc": "Boshlanish"},
                    {"year": "1936", "title": "Tyuring", "desc": "Kompyuter"},
                ],
            },
            "comparison": {
                "badge": "TAQQOSLASH",
                "heading": "Sanoq tizimi",
                "left": {"tag": "ESKI", "title": "Rim", "hero": "MCM", "desc": "Murakkab"},
                "right": {"tag": "YANGI", "title": "O'nlik", "hero": "1900", "desc": "Qulay"},
            },
            "flowchart": {
                "badge": "JARAYON",
                "heading": "Qadamlar",
                "nodes": [
                    {"title": "Kirish", "desc": "Ma'lumot"},
                    {"title": "Natija", "desc": "Yechim"},
                ],
            },
            "grid": {
                "badge": "QO'LLANILISHI",
                "heading": "Bugun",
                "items": [
                    {"tag": "GPS", "title": "Xarita", "desc": "Yo'nalish"},
                    {"tag": "AI", "title": "Intellekt", "desc": "Tahlil"},
                ],
            },
            "stat_chart": {
                "badge": "STATISTIKA",
                "heading": "O'sish sur'ati",
                "bars": [
                    {"label": "Tezlik", "value": 85, "max": 100, "suffix": "%"},
                    {"label": "Aniqlik", "value": 94, "max": 100, "suffix": "%"},
                ],
            },
            "code_demo": {
                "badge": "KOD",
                "heading": "Bosqichlar",
                "filename": "algo.py",
                "lines": [{"code": "def solve(n): return n * 2", "highlight": True}],
                "output": "42",
            },
            "outro": {
                "badge": "XULOSA",
                "title": "Mantiq",
                "subtitle": "Yakun",
                "takeaways": ["Ilm", "Kelajak"],
                "takeaway_icons": ["shield_check", "calendar"],
            },
            "illustrated": {
                "badge": "ANATOMIYA",
                "heading": "Prostata",
                "art": {"name": "anatomy", "growth_from": 0.0, "growth": 1.0, "labels": {"bladder": "Qovuq"}},
                "bullets": [
                    {"icon": "weak_stream", "title": "Sust oqim", "desc": "Zaif", "at": 0.2},
                    {"icon": "moon_night", "title": "Tunda", "at": 0.5},
                ],
            },
        }
        # pictogram paths of the card scenes
        sample_visuals["grid"]["items"][0]["icon"] = "pills"
        sample_visuals["flowchart"]["nodes"][0]["icon"] = "lab_tubes"
        sample_visuals["timeline"]["milestones"][0]["icon"] = "catheter"
        sample_visuals["stat_chart"]["bars"][0].update(icon="drip", at=0.3)
        sample_visuals["comparison"]["right"]["art"] = {"name": "prostate_section", "mode": "holep"}
        sample_visuals["comparison"]["right"]["facts"] = [{"icon": "less_blood", "text": "Kam qon"}]

        self.assertEqual(set(sample_visuals.keys()), set(SCENE_RENDERERS.keys()))
        for res_name, expected_size in [("720p", (1280, 720)), ("reels", (1080, 1920))]:
            w, h = AnimationEngine.resolve_dimensions(res_name)
            self.assertEqual((w, h), expected_size)
            for sc_type, vis in sample_visuals.items():
                scene = AnimationScene(id=sc_type, scene_type=sc_type, narration="Sinov matni.", visual=vis)
                img = AnimationEngine.render_scene_frame(scene, w, h, progress=0.65, time_sec=1.2)
                self.assertEqual(img.size, expected_size)
                self.assertEqual(img.mode, "RGBA")

    def test_ambient_score_generation(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            wav = Path(tmpdir) / "score.wav"
            out = AmbientScoreGenerator.generate(duration_sec=2.0, output_path=wav)
            self.assertTrue(out.exists())
            info = sf.info(str(out))
            self.assertEqual(info.channels, 2)
            self.assertEqual(info.samplerate, 48000)
            self.assertGreaterEqual(info.duration, 1.9)

    def test_storyboard_load_and_dry_render_mp4(self):
        storyboard = ROOT_DIR / "templates" / "example_storyboard.json"
        self.assertTrue(storyboard.exists(), "Fresh storyboard.json missing")
        proj = AnimationProject.load(storyboard)
        self.assertEqual(proj.name, "algoritmlar_tarixi")
        self.assertGreaterEqual(len(proj.scenes), 5)

        # Render a fast 2-scene 720p dry-run MP4 with cover art in a temp directory
        mini_proj = AnimationProject(
            name="test_mini_anim",
            title="Mini Test",
            fps=15,
            resolution="720p",
            scenes=proj.scenes[:2],
        )
        for s in mini_proj.scenes:
            s.min_duration = 1.2
            s.pause_after = 0.2

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            score_path = tmp / "score.wav"
            AmbientScoreGenerator.generate(2.8, score_path)
            mini_proj.scenes[0].start = 0.0
            mini_proj.scenes[0].end = 1.4
            mini_proj.scenes[1].start = 1.4
            mini_proj.scenes[1].end = 2.8

            out_mp4 = tmp / "mini.mp4"
            out_jpg = tmp / "mini.jpg"
            AnimationEngine.render_video(
                mini_proj,
                audio_path=score_path,
                output_path=out_mp4,
                total_duration=2.8,
                resolution="720p",
            )
            AnimationEngine.render_thumbnail(mini_proj, out_jpg, resolution="720p")
            self.assertTrue(out_mp4.exists() and out_mp4.stat().st_size > 10000)
            self.assertTrue(out_jpg.exists())
            with Image.open(out_jpg) as im:
                self.assertEqual(im.size, (1280, 720))

    def test_storyboard_builder_and_theme_validation(self):
        proj = (
            StoryboardBuilder("demo_builder", "Demo Video", theme="emerald")
            .add_title("intro", "Salom, bugun algoritmlar haqida gaplashamiz.", title="ALGORITM", subtitle="Kirish")
            .add_stat_chart(
                "stats",
                "Tezlik va aniqlik keskin oshdi.",
                heading="Natijalar",
                bars=[{"label": "Tezlik", "value": 92, "max": 100, "suffix": "%"}],
            )
            .add_code_demo(
                "code",
                "Oddiy funksiya bilan muammoni hal qilamiz.",
                heading="Kod namunasi",
                lines=[{"code": "return a + b", "highlight": True}],
                output="10",
            )
            .add_outro("end", "Mantiq va bilim kelajak poydevoridir.", title="Xulosa", takeaways=["Aniq", "Tez"])
            .build()
        )
        self.assertEqual(ml.StoryboardBuilder, StoryboardBuilder)
        self.assertEqual(proj.scenes[-1].visual.get("cta", ""), "")
        for sc in proj.scenes:
            self.assertNotIn("sfx_offsets", sc.visual)
        self.assertEqual(validate_storyboard(proj), [])
        frame_img = AnimationEngine.render_scene_frame(proj.scenes[1], 1280, 720, 0.7, 1.0, theme_name="emerald")
        self.assertEqual(frame_img.size, (1280, 720))

        # Invalid sfx_events caught cleanly
        proj.scenes[0].visual["sfx_events"] = [{"p": 1.5, "kind": "laser_gun"}]
        sfx_errs = validate_storyboard(proj)
        self.assertTrue(any("sfx_events" in e for e in sfx_errs))
        proj.scenes[0].visual.pop("sfx_events", None)

        # Invalid theme caught cleanly
        proj.theme = "unknown_theme"
        self.assertTrue(len(validate_storyboard(proj)) > 0)


if __name__ == "__main__":
    unittest.main()
