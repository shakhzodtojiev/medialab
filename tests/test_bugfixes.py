import sys
import tempfile
import subprocess
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np
import soundfile as sf
from PIL import Image

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from src.animation import AnimationEngine, AnimationProject, AnimationScene, RemotionStudioBridge, WordAligner
from src.cli import _build_ytdlp_format, cmd_video
from src.image_engine import ImageEngine
from src.thumbnail_generator import ThumbnailGenerator
from src.uzbek_normalizer import normalize
from src.video_builder import VideoBuilder
from src.vocal_separator import VocalSeparator


class TestBugfixes(unittest.TestCase):
    def test_ytdlp_format_supports_landscape_and_portrait_4k(self):
        from yt_dlp import YoutubeDL

        fmt = _build_ytdlp_format("4k")
        ydl = YoutubeDL({"format": fmt, "quiet": True})
        selector = ydl.build_format_selector(fmt)

        land_formats = [
            {"format_id": "1080", "ext": "mp4", "url": "https://x/1", "width": 1920, "height": 1080, "vcodec": "avc1", "acodec": "none", "aspect_ratio": 1.78},
            {"format_id": "4k", "ext": "webm", "url": "https://x/2", "width": 3840, "height": 2160, "vcodec": "vp9", "acodec": "none", "aspect_ratio": 1.78},
            {"format_id": "8k", "ext": "mp4", "url": "https://x/3", "width": 7680, "height": 4320, "vcodec": "av01", "acodec": "none", "aspect_ratio": 1.78},
            {"format_id": "aud", "ext": "m4a", "url": "https://x/4", "vcodec": "none", "acodec": "aac"},
        ]
        port_formats = [
            {"format_id": "p1080", "ext": "mp4", "url": "https://x/1", "width": 1080, "height": 1920, "vcodec": "avc1", "acodec": "none", "aspect_ratio": 0.56},
            {"format_id": "p4k", "ext": "webm", "url": "https://x/2", "width": 2160, "height": 3840, "vcodec": "vp9", "acodec": "none", "aspect_ratio": 0.56},
            {"format_id": "aud", "ext": "m4a", "url": "https://x/3", "vcodec": "none", "acodec": "aac"},
        ]

        land_pick = list(selector({"formats": land_formats}))[0]["format_id"]
        port_pick = list(selector({"formats": port_formats}))[0]["format_id"]
        self.assertEqual(land_pick, "4k+aud")
        self.assertEqual(port_pick, "p4k+aud")

    def test_cli_video_compress_and_upscale_default_mp4_extension(self):
        import argparse

        with patch("src.video_engine.VideoEngine.compress") as mock_comp:
            args = argparse.Namespace(
                video_cmd="compress",
                video="/tmp/sample_clip.webm",
                output=None,
                quality="medium",
                resolution=None,
            )
            cmd_video(args)
            self.assertEqual(Path(mock_comp.call_args.kwargs["output_path"]).suffix, ".mp4")

        with patch("src.video_engine.VideoEngine.upscale_ai") as mock_up:
            args = argparse.Namespace(
                video_cmd="upscale-ai",
                video="/tmp/sample_clip.webm",
                output=None,
                scale=2,
                model="realesr-animevideov3",
                audio=None,
                bitrate="35000k",
                start=None,
                duration=None,
            )
            cmd_video(args)
            self.assertEqual(Path(mock_up.call_args.kwargs["output_path"]).suffix, ".mp4")

    def test_video_builder_4k_orientation_and_silent_cover_art_and_empty_cards(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            port_vid = tmp / "portrait.mp4"
            land_vid = tmp / "landscape.mp4"
            thumb = tmp / "cover.jpg"
            aud = tmp / "aud.wav"
            out_full = tmp / "out_full.mp4"

            subprocess.run(
                ["ffmpeg", "-y", "-f", "lavfi", "-i", "color=c=navy:s=180x320:d=1", "-c:v", "libx264", str(port_vid)],
                check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
            subprocess.run(
                ["ffmpeg", "-y", "-f", "lavfi", "-i", "color=c=navy:s=320x180:d=1", "-c:v", "libx264", str(land_vid)],
                check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
            Image.new("RGB", (320, 180), color=(255, 140, 1)).save(thumb)
            sf.write(str(aud), np.zeros(24000, dtype=np.float32), 24000)

            self.assertEqual(VideoBuilder._resolve_4k_scale_filter(port_vid), "scale=2160:3840:flags=lanczos")
            self.assertEqual(VideoBuilder._resolve_4k_scale_filter(land_vid), "scale=3840:2160:flags=lanczos")

            # Silent video must embed cover art without failing on missing audio stream
            res_cover = VideoBuilder.embed_cover_art(port_vid, thumb)
            self.assertTrue(res_cover.exists())

            # Explicit empty cards_timing=[] with mask_underlying=False must not fall back to SUBTITLE_CARDS_DATA
            res_full = VideoBuilder.build_full(
                video_path=land_vid,
                audio_path=aud,
                cards_dir=tmp / "cards",
                output_path=out_full,
                cards_timing=[],
                mask_underlying=False,
            )
            self.assertTrue(res_full.exists())

    def test_image_crop_social_rgba_to_jpeg(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            png_in = tmp / "rgba.png"
            jpg_out = tmp / "cropped.jpg"
            Image.new("RGBA", (200, 100), (20, 120, 220, 180)).save(png_in)

            out = ImageEngine.crop_social(png_in, jpg_out, aspect_ratio="1:1")
            self.assertTrue(out.exists())
            with Image.open(out) as im:
                self.assertEqual(im.size, (100, 100))

    def test_thumbnail_extract_best_frame_short_video(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            short_vid = tmp / "short.mp4"
            out_jpg = tmp / "best.jpg"
            subprocess.run(
                ["ffmpeg", "-y", "-f", "lavfi", "-i", "testsrc=size=320x180:rate=25:duration=1.0", "-c:v", "libx264", str(short_vid)],
                check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
            res = ThumbnailGenerator.extract_best_frame(short_vid, output_path=out_jpg)
            self.assertTrue(res.exists())
            self.assertGreater(res.stat().st_size, 0)

    def test_vocal_separator_clamps_short_audio_reference_clip(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            in_wav = tmp / "short_vocals.wav"
            out_wav = tmp / "ref.wav"
            sr = 24000
            t = np.linspace(0, 2.0, sr * 2, endpoint=False, dtype=np.float32)
            sf.write(str(in_wav), 0.3 * np.sin(2 * np.pi * 220 * t), sr)

            res = VocalSeparator.extract_reference_clip(in_wav, start_sec=12.5, duration_sec=6.0, output_path=out_wav)
            self.assertTrue(res.exists())
            self.assertGreater(sf.info(str(res)).duration, 1.5)

    def test_word_aligner_no_double_word_overlap(self):
        class FakeWhisper:
            def transcribe(self, *args, **kwargs):
                return {
                    "text": "Bir ikki uch to'rt",
                    "segments": [
                        {
                            "words": [
                                {"start": 0.0, "end": 0.5},
                                {"start": 0.5, "end": 1.0},
                                {"start": 1.0, "end": 1.5},
                                {"start": 1.5, "end": 2.0},
                            ]
                        }
                    ],
                }

        with tempfile.TemporaryDirectory() as tmpdir:
            wav = Path(tmpdir) / "seg.wav"
            sf.write(str(wav), np.zeros(48000, dtype=np.float32), 24000)
            with patch.object(WordAligner, "_get_whisper", return_value=FakeWhisper()):
                words, _ = WordAligner.align_segment(wav, "Bir ikki uch to'rt", 10.0, 12.0, use_whisper=True)
            self.assertEqual(len(words), 4)
            self.assertAlmostEqual(words[0].start, 10.0, places=3)
            self.assertAlmostEqual(words[0].end, 10.5, places=3)
            self.assertAlmostEqual(words[1].start, 10.5, places=3)
            self.assertAlmostEqual(words[1].end, 11.0, places=3)
            self.assertAlmostEqual(words[2].start, 11.0, places=3)
            self.assertAlmostEqual(words[2].end, 11.5, places=3)
            self.assertAlmostEqual(words[3].start, 11.5, places=3)
            self.assertAlmostEqual(words[3].end, 12.0, places=3)

    def test_remotion_and_animation_custom_output_does_not_clobber_master_thumb(self):
        import shutil

        proj = AnimationProject(
            name="_test_custom_thumb_isolation",
            title="Thumb Isolation",
            fps=30,
            scenes=[AnimationScene(id="s0", scene_type="title", narration="Salom.", min_duration=1.5)],
        )
        job_dir = ROOT_DIR / "data" / "jobs" / proj.name
        try:
            with tempfile.TemporaryDirectory() as tmpdir:
                tmp = Path(tmpdir)
                out_mp4 = tmp / "custom_video.mp4"
                captured_thumbs = []

                with patch.object(RemotionStudioBridge, "prepare_timeline", return_value=(tmp / "t.json", {"name": proj.name, "scenes": [], "words": []})), \
                     patch.object(RemotionStudioBridge, "render_remotion", return_value=out_mp4), \
                     patch.object(RemotionStudioBridge, "render_thumbnail_still", side_effect=lambda **kw: captured_thumbs.append(Path(kw["output_path"])) or Path(kw["output_path"])), \
                     patch("src.animation.remotion_bridge.VideoBuilder.embed_cover_art"):
                    RemotionStudioBridge.build(proj, output_path=out_mp4, use_tts=False, use_whisper=False)
                self.assertEqual(captured_thumbs[0].resolve(), (tmp / "custom_video.jpg").resolve())

                captured_anim_thumbs = []
                with patch.object(AnimationEngine, "prepare_audio_and_timeline", return_value=(tmp / "a.wav", 1.5)), \
                     patch.object(AnimationEngine, "render_video", return_value=out_mp4), \
                     patch.object(AnimationEngine, "render_thumbnail", side_effect=lambda p, out_t, **kw: captured_anim_thumbs.append(Path(out_t)) or Path(out_t)), \
                     patch("src.animation.engine.VideoBuilder.embed_cover_art"):
                    AnimationEngine.build(proj, output_path=out_mp4, use_tts=False)
                self.assertEqual(captured_anim_thumbs[0].resolve(), (tmp / "custom_video.jpg").resolve())
        finally:
            shutil.rmtree(job_dir, ignore_errors=True)

    def test_uzbek_normalizer_abbreviations_currencies_and_caps_digraphs(self):
        self.assertEqual(normalize("kitoblar va h.k. bor", mode="infer"), "kitoblar va hokazo bor")
        self.assertEqual(normalize("kitoblar va b. mavjud", mode="infer"), "kitoblar va boshqalar mavjud")
        self.assertEqual(normalize("mas. kitoblar", mode="infer"), "masalan kitoblar")
        self.assertEqual(normalize("УЧ БОШ", mode="infer"), "UCH BOSH")
        self.assertEqual(normalize("$1 200", mode="infer"), "ming ikki yuz dollar")
        self.assertEqual(normalize("$2 500", mode="infer"), "ikki ming besh yuz dollar")


if __name__ == "__main__":
    unittest.main()
