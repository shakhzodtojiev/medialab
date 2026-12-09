import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

import medialab as ml
from src.animation import (
    OverlayProject,
    OverlayScene,
    TranscriptMotionAnalyzer,
    VideoOverlayPipeline,
)
from src.animation.remotion_bridge import STUDIO_DIR
from src.manifest import SpeechSegment


class TestVideoOverlay(unittest.TestCase):
    def test_sdk_and_cli_exposure(self):
        self.assertIs(ml.overlay, VideoOverlayPipeline)
        res = subprocess.run(
            [sys.executable, "-m", "src", "overlay", "--help"],
            capture_output=True,
            text=True,
            cwd=str(ROOT_DIR),
        )
        self.assertEqual(res.returncode, 0)
        for cmd in ("init", "render", "auto"):
            self.assertIn(cmd, res.stdout)

    def test_transcript_motion_analyzer_classifies_and_covers_duration(self):
        segs = [
            SpeechSegment(start=1.2, end=3.8, text="Bugun sun'iy intellekt haqida gaplashamiz.", source_text="Bugun sun'iy intellekt haqida gaplashamiz."),
            SpeechSegment(start=4.0, end=7.5, text="Samaradorlik 85% ga oshdi va xarajatlar 40% kamaydi.", source_text="Samaradorlik 85% ga oshdi va xarajatlar 40% kamaydi."),
            SpeechSegment(start=7.6, end=10.4, text="Avvalgi tizim sekin edi, ammo yangi usul tez ishlaydi.", source_text="Avvalgi tizim sekin edi, ammo yangi usul tez ishlaydi."),
            SpeechSegment(start=10.5, end=13.2, text="Python kod va API server orqali algoritm ishga tushadi.", source_text="Python kod va API server orqali algoritm ishga tushadi."),
            SpeechSegment(start=13.5, end=16.0, text="Natijada tizim barqaror va tezkor ishlaydi.", source_text="Natijada tizim barqaror va tezkor ishlaydi."),
        ]
        scenes = TranscriptMotionAnalyzer.analyze_segments(
            segs, title="AI TAHLIL", total_duration=17.0
        )
        self.assertGreaterEqual(len(scenes), 5)
        self.assertEqual(scenes[0].start_sec, 0.0)
        self.assertEqual(scenes[-1].end_sec, 17.0)
        # Leading 1.2s silent gap should be clean
        self.assertEqual(scenes[0].video_mode, "clean")

        modes_by_type = {(s.video_mode, s.scene_type) for s in scenes}
        self.assertIn(("hud", "title"), modes_by_type)
        self.assertIn(("split", "stat_chart"), modes_by_type)
        self.assertIn(("split", "comparison"), modes_by_type)
        self.assertIn(("cutaway", "code_demo"), modes_by_type)
        self.assertIn(("cutaway", "outro"), modes_by_type)

    @unittest.skipUnless((ROOT_DIR / "studio" / "node_modules").exists(),
                         "studio npm deps not installed (end-to-end Remotion render needs studio/node_modules)")
    def test_init_and_end_to_end_remotion_render_with_offthread_video(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            src_vid = tmp / "speaker_demo.mp4"
            subprocess.run(
                [
                    "ffmpeg", "-y",
                    "-f", "lavfi", "-i", "testsrc=size=640x360:rate=30:duration=4.5",
                    "-f", "lavfi", "-i", "sine=frequency=330:sample_rate=48000:duration=4.5",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac",
                    str(src_vid),
                ],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )

            mock_segs = [
                SpeechSegment(start=0.0, end=1.2, text="", source_text="Salom, bugun natijalarni ko'ramiz."),
                SpeechSegment(start=1.2, end=2.4, text="", source_text="Samaradorlik 92% ga yetdi."),
                SpeechSegment(start=2.4, end=3.5, text="", source_text="Python kod orqali ishga tushadi."),
                SpeechSegment(start=3.5, end=4.5, text="", source_text="Xulosa sifatida bu juda qulay."),
            ]

            proj_name = "_test_video_overlay_e2e"
            sb_path = tmp / "overlay_storyboard.json"
            job_dir = ROOT_DIR / "data" / "jobs" / proj_name
            out_mp4 = tmp / "overlay_out.mp4"
            out_jpg = tmp / "overlay_out.jpg"

            class FakeTranscriber:
                def __init__(self, *a, **kw):
                    pass

                def transcribe(self, *a, **kw):
                    return mock_segs

            try:
                with patch("src.transcriber.AudioTranscriber", FakeTranscriber):
                    init_path = VideoOverlayPipeline.init_from_video(
                        src_vid,
                        design="tech_neon",
                        audio_mode="original",
                        output_path=sb_path,
                        project_name=proj_name,
                    )
                self.assertTrue(init_path.exists())
                proj = OverlayProject.load(init_path)
                self.assertEqual(proj.design, "tech_neon")
                self.assertEqual(proj.audio_mode, "original")

                # Include all 4 modes explicitly and render via real Remotion <OffthreadVideo>
                proj.scenes = [
                    OverlayScene(id="s0", start_sec=0.0, end_sec=1.1, video_mode="hud", scene_type="title", narration="Kirish", visual={"badge": "KIRISH", "title": "Jonli Video + Motion", "metric": "92%"}),
                    OverlayScene(id="s1", start_sec=1.1, end_sec=2.3, video_mode="split", scene_type="stat_chart", narration="Statistika", visual={"badge": "STATISTIKA", "heading": "O'sish", "bars": [{"label": "Aniqlik", "value": 92, "suffix": "%"}]}),
                    OverlayScene(id="s2", start_sec=2.3, end_sec=3.4, video_mode="cutaway", scene_type="code_demo", narration="Kod", visual={"badge": "KOD", "heading": "Pipeline", "lines": [{"code": "run_overlay()", "highlight": True}], "output": "Tayyor"}),
                    OverlayScene(id="s3", start_sec=3.4, end_sec=4.5, video_mode="clean", scene_type="title", narration="", visual={"badge": "DEMO"}),
                ]
                proj.save(sb_path)

                res_mp4 = VideoOverlayPipeline.render(
                    sb_path,
                    design="corporate_clean",
                    resolution="1080p",
                    output_path=out_mp4,
                    thumbnail_path=out_jpg,
                )
                self.assertTrue(res_mp4.exists())
                self.assertTrue(out_jpg.exists())
                self.assertGreater(res_mp4.stat().st_size, 50_000)

                # Staged studio temp assets must be cleaned up automatically
                self.assertFalse((STUDIO_DIR / "public" / "videos" / f"{proj_name}_bg.mp4").exists())
                self.assertFalse((STUDIO_DIR / "public" / "audio" / f"{proj_name}_master.wav").exists())
            finally:
                shutil.rmtree(job_dir, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
