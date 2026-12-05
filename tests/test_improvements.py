import json
import subprocess
import sys
import tempfile
import unittest
from argparse import Namespace
from pathlib import Path
from unittest.mock import MagicMock, patch

import numpy as np
import soundfile as sf
import torch

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from src.ai_inpaint import AIWatermarkRemover, _align_crop_and_mask
from src.animation import AnimationProject, AnimationScene, RemotionStudioBridge
from src.audio_engine import AudioEngine
from src.audio_mixer import AudioMixer
from src.cli import cmd_subtitles
from src.manifest import JobManifest, SpeechSegment
from src.media_utils import (
    build_h264_encode_args,
    detect_h264_encoder,
    load_truetype_font,
    resolve_realesrgan_binary,
    run_checked,
)
from src.pipeline import _resolve_thumbnail_params, run_pipeline
from src.speaker_manager import SpeakerManager
from src.thumbnail_generator import ThumbnailGenerator
from src.tts import NavoiyTTSEngine


class TestMedialabImprovements(unittest.TestCase):
    def test_media_utils_run_checked_and_encoder_and_fonts(self):
        with self.assertRaises(RuntimeError) as ctx:
            run_checked(
                [sys.executable, "-c", "import sys; sys.stderr.write('boom-err'); sys.exit(2)"],
                label="test-fail",
            )
        self.assertIn("boom-err", str(ctx.exception))
        self.assertIn("exit 2", str(ctx.exception))

        enc, flags = detect_h264_encoder()
        self.assertIn(enc, ("h264_videotoolbox", "h264_nvenc", "libx264"))
        self.assertIn("-pix_fmt", flags)
        args_4k = build_h264_encode_args("38000k", is_4k=True)
        self.assertIn("-c:v", args_4k)
        self.assertIn("38000k", args_4k)

        font = load_truetype_font(32, preferred="/nonexistent/font.ttf", style="bold")
        self.assertIsNotNone(font)

    def test_cli_subtitles_export_without_cards(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            manifest_path = tmp / "job.json"
            srt_out = tmp / "out.srt"
            vtt_out = tmp / "out.vtt"

            manifest = JobManifest(
                name="sub_test",
                input_video="data/input/missing.mp4",
                speech_segments=[
                    SpeechSegment(start=0.5, end=2.5, text="Assalomu alaykum."),
                    SpeechSegment(start=3.0, end=5.0, text="Ikkinchi gap."),
                ],
                subtitle_cards=[],
            )
            manifest.save(manifest_path)

            cmd_subtitles(Namespace(subtitles_cmd="export-srt", manifest=str(manifest_path), output=str(srt_out)))
            cmd_subtitles(Namespace(subtitles_cmd="export-vtt", manifest=str(manifest_path), output=str(vtt_out)))

            self.assertIn("Assalomu alaykum.", srt_out.read_text(encoding="utf-8"))
            self.assertIn("Ikkinchi gap.", vtt_out.read_text(encoding="utf-8"))

    def test_audio_engine_tts_caching(self):
        AudioEngine.unload_tts_engine()
        mock_engine = MagicMock()
        with patch.dict("os.environ", {"MEDIALAB_TTS_ENGINE": "navoiy"}), \
             patch("src.audio_engine.create_tts_engine", return_value=mock_engine) as factory:
            e1 = AudioEngine.get_tts_engine()
            e2 = AudioEngine.get_tts_engine()
            self.assertIs(e1, e2)
            self.assertEqual(factory.call_count, 1)  # weights loaded once
            AudioEngine.get_tts_engine("elevenlabs")  # switching model builds the other engine
            self.assertEqual(factory.call_count, 2)
        AudioEngine.unload_tts_engine()

    def test_speaker_manager_preserves_custom_default_and_prompt_text(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            reg_file = tmp / "voices.json"
            sample1 = tmp / "s1.wav"
            sample2 = tmp / "s2.wav"
            sr = 24000
            tone = (0.3 * np.sin(2 * np.pi * 220 * np.linspace(0, 2.0, sr * 2))).astype(np.float32)
            sf.write(str(sample1), tone, sr)
            sf.write(str(sample2), tone, sr)

            with patch.object(SpeakerManager, "VOICES_DIR", tmp), \
                 patch.object(SpeakerManager, "REGISTRY_FILE", reg_file):
                p1 = SpeakerManager.register_speaker(
                    name="Birinchi",
                    audio_path=sample1,
                    speaker_id="birinchi",
                    prompt_text="Salom birinchi matn.",
                )
                self.assertEqual(p1.prompt_text, "Salom birinchi matn.")
                SpeakerManager.set_default_speaker("birinchi")

                p2 = SpeakerManager.register_speaker(
                    name="Ikkinchi",
                    audio_path=sample2,
                    speaker_id="ikkinchi",
                    prompt_text="Salom ikkinchi matn.",
                )
                self.assertEqual(p2.prompt_text, "Salom ikkinchi matn.")

                # Custom default_speaker must survive adding another speaker
                data = json.loads(reg_file.read_text(encoding="utf-8"))
                self.assertEqual(data["default_speaker"], "birinchi")
                self.assertEqual(SpeakerManager.get_speaker(None).id, "birinchi")

                with self.assertRaises(FileExistsError):
                    SpeakerManager.register_speaker(
                        name="Ikkinchi",
                        audio_path=sample2,
                        speaker_id="ikkinchi",
                        overwrite=False,
                    )

    def test_ai_inpaint_custom_bbox_alignment_and_clamping(self):
        box, mask = _align_crop_and_mask((100, 50, 420, 140))
        x0, y0, x1, y1 = box
        self.assertEqual((x1 - x0) % 32, 0)
        self.assertEqual((y1 - y0) % 32, 0)
        self.assertEqual(mask.shape, (y1 - y0, x1 - x0))
        self.assertTrue(np.any(mask))
        self.assertTrue(np.any(~mask))

        dummy = AIWatermarkRemover.__new__(AIWatermarkRemover)
        dummy.crop_width = 768
        dummy.crop_height = 160
        dummy.x0, dummy.y0 = 500, 1800
        fitted = dummy._fit_box_to_frame(640, 480)
        self.assertEqual(fitted, (0, 320, 640, 480))

    def test_audio_mixer_detailed_and_sfx_mix(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            sr = 24000
            t = np.linspace(0, 1.2, int(sr * 1.2), dtype=np.float32)
            seg_wav = tmp / "seg.wav"
            sf.write(str(seg_wav), 0.25 * np.sin(2 * np.pi * 220 * t), sr)

            bg_wav = tmp / "bg.wav"
            sfx_wav = tmp / "sfx.wav"
            out_vox = tmp / "vox.wav"
            out_mix = tmp / "mix.wav"

            sf.write(str(bg_wav), np.zeros((48000 * 3, 2), dtype=np.float32), 48000)
            sf.write(str(sfx_wav), np.zeros((48000 * 3, 2), dtype=np.float32), 48000)

            path, placements = AudioMixer.assemble_vocal_track_detailed(
                [(0.2, 1.5, seg_wav), (1.8, 3.0, seg_wav)],
                total_duration=3.5,
                output_path=out_vox,
                min_gap=0.18,
                sequential=False,
            )
            self.assertTrue(path.exists())
            self.assertEqual(len(placements), 2)
            self.assertGreater(placements[1][1], placements[0][2])

            mixed = AudioMixer.mix(bg_wav, out_vox, out_mix, sfx_track_path=sfx_wav)
            self.assertTrue(mixed.exists())
            info = sf.info(str(mixed))
            self.assertEqual(info.samplerate, 48000)
            self.assertEqual(info.channels, 2)

    def test_navoiy_synthesize_with_qc_retries_bad_seed(self):
        entries, lookup = NavoiyTTSEngine._load_emotions(ROOT_DIR / "navoiy-tts" / "emotions_40h.json")
        engine = NavoiyTTSEngine.__new__(NavoiyTTSEngine)
        engine.emotions = entries
        engine.emotion_lookup = lookup
        engine.seed = 2026
        engine.model = MagicMock()
        engine.model.sample_rate = 24000

        sr = 24000
        good_speech = torch.sin(torch.linspace(0, 80, int(sr * 0.6))).unsqueeze(0) * 0.3
        # Seed 1986 produces a long internal gap; seed 2024 leaks CJK; seed 42 succeeds cleanly
        seeds_seen = []

        def fake_synth(text, speaker_wav, output_path, emotion="calm", speed=1.0, seed=None, prompt_text=None):
            seeds_seen.append(seed)
            out = Path(output_path)
            if seed == 1986:
                gappy = torch.cat([good_speech, torch.zeros((1, int(sr * 0.65))), good_speech], dim=1)
                sf.write(str(out), gappy.squeeze(0).numpy(), sr)
            else:
                sf.write(str(out), good_speech.squeeze(0).numpy(), sr)
            return out

        def fake_align(audio_path, canonical_text, segment_start, segment_end, use_whisper=True):
            if len(seeds_seen) == 2:
                return [], "Salom 世界"
            return [], "Salom dunyo"

        with tempfile.TemporaryDirectory() as tmpdir:
            out_wav = Path(tmpdir) / "seg.wav"
            with patch.object(engine, "synthesize", side_effect=fake_synth), \
                 patch("src.animation.word_aligner.WordAligner.align_segment", side_effect=fake_align):
                _, _, transcript, dur = engine.synthesize_with_qc(
                    text="Salom dunyo",
                    speaker_wav=Path(tmpdir) / "ref.wav",
                    output_path=out_wav,
                    seed=1986,
                    seeds=[1986, 2024, 42],
                    use_uzbek_asr=False,
                )
            self.assertEqual(seeds_seen, [1986, 2024, 42])
            self.assertEqual(transcript, "Salom dunyo")
            self.assertGreater(dur, 0.4)

    def test_pipeline_rejects_empty_custom_manifest_and_forwards_bbox_qc_and_thumb(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            vid = tmp / "my_custom_clip.mp4"
            subprocess.run(
                [
                    "ffmpeg", "-y", "-f", "lavfi", "-i", "color=c=blue:s=320x240:d=1",
                    "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-t", "1",
                    "-c:v", "libx264", "-c:a", "aac", str(vid),
                ],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )

            empty_manifest = tmp / "empty.json"
            JobManifest(name="empty_custom", input_video=str(vid), speech_segments=[]).save(empty_manifest)
            with self.assertRaises(ValueError):
                run_pipeline(manifest_path=empty_manifest, job_dir=tmp / "job_empty")

            # Custom manifest thumbnail derives manifest-specific headline (no Al-Xorazmiy hardcode)
            custom_m = JobManifest(
                name="suniy_intellekt_asoslari",
                input_video=str(vid),
                clean_watermark=True,
                watermark_bbox=[10, 20, 210, 90],
                speech_segments=[SpeechSegment(start=0.1, end=0.9, text="Salom.")],
            )
            thumb_src, t1, t2, t3, *_ = _resolve_thumbnail_params(
                custom_m, is_default_short=False, visual_video=vid
            )
            self.assertEqual(thumb_src, vid)
            self.assertNotIn("XORAZM", f"{t1} {t2} {t3}")

            full_manifest = tmp / "full.json"
            custom_m.save(full_manifest)
            out_mp4 = tmp / "custom_out.mp4"
            mock_remover = MagicMock()
            mock_remover.inpaint_video.side_effect = lambda src, dst, **kw: Path(src)
            mock_tts = MagicMock()

            def fake_gen_all(segs, ref, out_dir, **kwargs):
                seg_p = Path(out_dir) / "navoiy_seg_0.wav"
                sf.write(str(seg_p), np.zeros(12000, dtype=np.float32), 24000)
                return [(0.1, 0.9, seg_p)]

            mock_tts.generate_all_segments.side_effect = fake_gen_all
            mock_tts.name = "navoiy"  # engine chosen through the registry (create_tts_engine)

            def fake_sep(src, out_dir):
                nv = Path(out_dir) / "no_vocals.wav"
                vx = Path(out_dir) / "vocals.wav"
                sf.write(str(nv), np.zeros((24000, 2), dtype=np.float32), 24000)
                sf.write(str(vx), np.zeros((24000, 2), dtype=np.float32), 24000)
                return nv, vx

            with patch("src.pipeline.AIWatermarkRemover", return_value=mock_remover) as rem_cls, \
                 patch("src.pipeline.VocalSeparator.separate", side_effect=fake_sep), \
                 patch("src.pipeline.VocalSeparator.extract_reference_clip"), \
                 patch("src.pipeline.create_tts_engine", return_value=mock_tts), \
                 patch("src.pipeline.WordAligner.unload") as unload_mock, \
                 patch("src.pipeline.VideoBuilder.build_dubbed", side_effect=lambda v, a, o, **kw: Path(o).write_bytes(b"mp4") or Path(o)), \
                 patch.object(ThumbnailGenerator, "render_uzbek_thumbnail", side_effect=lambda **kw: Path(kw["output_path"]).write_bytes(b"jpg") or Path(kw["output_path"])), \
                 patch("src.pipeline.VideoBuilder.embed_cover_art"):
                res = run_pipeline(
                    manifest_path=full_manifest,
                    job_dir=tmp / "job_full",
                    output_path=out_mp4,
                    resolution="4k",
                    qc_check=True,
                )

            self.assertEqual(res, out_mp4)
            self.assertEqual(rem_cls.call_args.kwargs["bbox"], [10, 20, 210, 90])
            self.assertTrue(mock_tts.generate_all_segments.call_args.kwargs["qc_check"])
            self.assertEqual(unload_mock.call_count, 1)

    def test_remotion_bridge_build_uses_isolated_props(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            proj = AnimationProject(
                name="_test_isolated_props",
                title="Test Isolation",
                fps=30,
                scenes=[
                    AnimationScene(id="s0", scene_type="title", narration="Salom.", min_duration=2.0),
                ],
            )
            out_mp4 = tmp / "out.mp4"
            out_jpg = tmp / "out.jpg"
            render_cmds = []

            def fake_sub_run(cmd, cwd=None, check=True):
                render_cmds.append(cmd)
                target = Path(cmd[5])
                target.write_bytes(b"ok")

            job_dir = ROOT_DIR / "data" / "jobs" / proj.name
            try:
                with patch("src.animation.remotion_bridge.subprocess.run", side_effect=fake_sub_run), \
                     patch("src.animation.remotion_bridge.VideoBuilder.detect_video_flicker", return_value=[]), \
                     patch("src.animation.remotion_bridge.VideoBuilder.embed_cover_art"):
                    RemotionStudioBridge.build(
                        proj,
                        output_path=out_mp4,
                        thumbnail_path=out_jpg,
                        use_tts=False,
                        use_whisper=False,
                    )
                self.assertEqual(len(render_cmds), 2)
                self.assertIn("--props", render_cmds[0])
                self.assertIn("--props", render_cmds[1])
                props_idx = render_cmds[0].index("--props")
                props_data = json.loads(Path(render_cmds[0][props_idx + 1]).read_text(encoding="utf-8"))
                self.assertEqual(props_data["timeline"]["name"], "_test_isolated_props")
                self.assertFalse(props_data["showCaptions"])
                # Job audio staged into studio/public/audio/<name>_master.wav must be cleaned after build
                self.assertFalse((ROOT_DIR / "studio" / "public" / "audio" / f"{proj.name}_master.wav").exists())
            finally:
                import shutil
                shutil.rmtree(job_dir, ignore_errors=True)

    def test_ai_inpaint_edge_mask_reprojection_padding_and_shot_cut(self):
        from PIL import Image

        remover = AIWatermarkRemover.__new__(AIWatermarkRemover)
        remover.device = torch.device("cpu")
        remover.use_default_bbox = False
        remover.raw_bbox = (590, 410, 635, 460)
        (remover.x0, remover.y0, remover.x1, remover.y1), remover.mask_np = _align_crop_and_mask(
            remover.raw_bbox
        )
        remover.crop_width = remover.x1 - remover.x0
        remover.crop_height = remover.y1 - remover.y0
        remover._has_explicit_mask = False
        remover.mask_t = torch.from_numpy(remover.mask_np.astype(np.float32)).unsqueeze(0).unsqueeze(0)
        remover.alpha = remover.mask_np.astype(np.float32)[..., None]

        # On a 640x480 frame, crop shifts left/up to stay inside bounds; mask must track raw_bbox!
        box = remover._fit_box_to_frame(640, 480)
        m_slice, _, _ = remover._resolve_mask_for_box(box)
        bx0, by0, bx1, by1 = remover.raw_bbox
        self.assertTrue(m_slice[by0 - box[1] : by1 - box[1], bx0 - box[0] : bx1 - box[0]].all())
        self.assertFalse(m_slice[0, 0])

        # Small 200x150 frame forces non-multiple-of-32 crop; _run_lama must pad cleanly
        seen_shapes = []

        def fake_lama(img_in, mask_in):
            seen_shapes.append(tuple(img_in.shape))
            self.assertEqual(img_in.shape[-2] % 32, 0)
            self.assertEqual(img_in.shape[-1] % 32, 0)
            return torch.full_like(img_in, 0.5)

        remover.model = fake_lama
        small_img = Image.new("RGB", (200, 150), color=(40, 40, 40))
        out_img = remover.inpaint_frame(small_img)
        self.assertEqual(out_img.size, (200, 150))
        self.assertEqual(len(seen_shapes), 1)

        # Global shot-cut detection resets temporal_history even if crop pixels stayed constant
        remover.x0, remover.y0, remover.x1, remover.y1 = (0, 0, 64, 64)
        remover.crop_width, remover.crop_height = 64, 64
        remover.raw_bbox = (16, 16, 48, 48)
        remover.mask_np = np.zeros((64, 64), dtype=bool)
        remover.mask_np[16:48, 16:48] = True
        remover.mask_t = torch.from_numpy(remover.mask_np.astype(np.float32)).unsqueeze(0).unsqueeze(0)
        remover.alpha = remover.mask_np.astype(np.float32)[..., None]

        f0 = np.zeros((128, 128, 3), dtype=np.uint8)
        f1 = np.full((128, 128, 3), 200, dtype=np.uint8)
        f1[:64, :64] = 0  # crop itself identical, rest of frame hard-cut to bright white
        mock_proc = MagicMock()
        mock_proc.stdin = MagicMock()
        hist0 = np.full((64, 64, 3), 10.0, dtype=np.float32)
        prev_crop = np.zeros((64, 64, 3), dtype=np.float32)
        prev_sub = f0[::8, ::8].astype(np.float32)

        hist1, _, _ = remover._process_batch_with_temporal_filter(
            [f1],
            hist0,
            prev_crop,
            mock_proc,
            start_frame_idx=1,
            box=(0, 0, 64, 64),
            prev_frame_sub=prev_sub,
        )
        # Model returned 0.5 -> 127.5; cut reset gamma=1.0 -> hist1 == ~127.5 (not blended toward 10.0)
        self.assertGreater(float(hist1.mean()), 120.0)

    def test_audio_mixer_prevents_unnecessary_cascade_drift_and_supports_strict_anchor(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            sr = 24000
            t = np.linspace(0, 1.2, int(sr * 1.2), dtype=np.float32)
            wav_12 = tmp / "seg12.wav"
            sf.write(str(wav_12), 0.25 * np.sin(2 * np.pi * 220 * t), sr)

            # Gap between 1.40s and 1.50s is 0.10s (< min_gap=0.22s, >= 0.04s): Seg 1 stays anchored at 1.50s
            _, pl_no_drift = AudioMixer.assemble_vocal_track_detailed(
                [(0.2, 1.45, wav_12), (1.5, 2.8, wav_12), (4.0, 5.5, wav_12)],
                total_duration=6.0,
                output_path=tmp / "vox1.wav",
                min_gap=0.22,
                sequential=False,
            )
            self.assertAlmostEqual(pl_no_drift[1][1], 1.5, delta=0.02)
            self.assertAlmostEqual(pl_no_drift[2][1], 4.0, delta=0.02)

            # strict_anchor=True locks seg 1 to 1.0 even when seg 0 ran until 1.4
            _, pl_strict = AudioMixer.assemble_vocal_track_detailed(
                [(0.2, 1.0, wav_12), (1.0, 2.5, wav_12)],
                total_duration=4.0,
                output_path=tmp / "vox2.wav",
                min_gap=0.22,
                sequential=False,
                strict_anchor=True,
            )
            self.assertAlmostEqual(pl_strict[1][1], 1.0, delta=0.02)

    def test_remotion_bridge_reconciles_shifted_audio_with_frames_and_words(self):
        import shutil
        from src.animation.word_aligner import WordTiming

        proj = AnimationProject(
            name="_test_reconcile_sync",
            title="Sync Test",
            fps=30,
            scenes=[
                AnimationScene(id="s0", scene_type="title", narration="Birinchi sahna.", min_duration=1.0, pause_after=0.1),
                AnimationScene(id="s1", scene_type="outro", narration="Ikkinchi sahna.", min_duration=1.0, pause_after=0.3),
            ],
        )
        job_dir = ROOT_DIR / "data" / "jobs" / proj.name
        try:
            with tempfile.TemporaryDirectory() as tmpdir:
                tmp = Path(tmpdir)
                out_tl = tmp / "timeline.json"
                out_aud = tmp / "master.wav"

                def fake_synth_qc(text, speaker_wav, output_path, **kwargs):
                    seg_p = Path(output_path)
                    sr = 24000
                    # Write 1.7s actual audio while reporting speech_dur=1.0s to trigger AudioMixer push on s1
                    actual_dur = 1.7 if "scene_00" in seg_p.name else 1.0
                    t = np.linspace(0, actual_dur, int(sr * actual_dur), dtype=np.float32)
                    sf.write(str(seg_p), 0.25 * np.sin(2 * np.pi * 220 * t), sr)
                    t0 = float(kwargs.get("segment_start", 0.0))
                    words = [
                        WordTiming(word="Salom", start=round(t0, 3), end=round(t0 + 0.5, 3)),
                        WordTiming(word="dunyo", start=round(t0 + 0.5, 3), end=round(t0 + 1.0, 3)),
                    ]
                    return seg_p, words, text, 1.0

                mock_tts = MagicMock()
                mock_tts.synthesize_with_qc.side_effect = fake_synth_qc
                mock_spk = MagicMock()
                mock_spk.resolved_audio_path = tmp / "ref.wav"
                mock_spk.prompt_text = ""

                with patch("src.tts.registry.create_tts_engine", return_value=mock_tts), \
                     patch("src.animation.remotion_bridge.SpeakerManager.get_speaker", return_value=mock_spk):
                    _, payload = RemotionStudioBridge.prepare_timeline(
                        proj,
                        use_tts=True,
                        use_whisper=False,
                        timeline_output_path=out_tl,
                        studio_audio_path=out_aud,
                    )

                s0, s1 = payload["scenes"]
                self.assertEqual(s0["startFrame"], 0)
                self.assertEqual(s1["startFrame"], s0["durationFrames"])
                self.assertAlmostEqual(s1["startSec"], s1["startFrame"] / 30.0, delta=0.04)
                # s1 words must have shifted forward past 2.0s to follow s0's 1.7s actual audio
                self.assertGreater(s1["words"][0]["start"], 1.95)
                self.assertEqual(s0["durationFrames"] + s1["durationFrames"], payload["totalFrames"])
        finally:
            shutil.rmtree(job_dir, ignore_errors=True)

    def test_pipeline_rejects_untranslated_empty_text_segments(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            vid = tmp / "sample.mp4"
            subprocess.run(
                [
                    "ffmpeg", "-y", "-f", "lavfi", "-i", "color=c=black:s=320x240:d=1",
                    "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-t", "1",
                    "-c:v", "libx264", "-c:a", "aac", str(vid),
                ],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            m_path = tmp / "untranslated.json"
            JobManifest(
                name="untranslated",
                input_video=str(vid),
                speech_segments=[SpeechSegment(start=0.1, end=0.9, text="", source_text="Hello world")],
            ).save(m_path)
            with self.assertRaises(ValueError) as ctx:
                run_pipeline(manifest_path=m_path, job_dir=tmp / "job")
            self.assertIn("empty", str(ctx.exception).lower())

    def test_resolve_realesrgan_binary_checks_compatibility_and_env(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            bad_bin = tmp / "realesrgan-ncnn-vulkan"
            bad_bin.write_bytes(b"\x00\x01\x02\x03invalid")
            bad_bin.chmod(0o755)

            with patch.dict("os.environ", {"MEDIALAB_REALESRGAN_BIN": str(bad_bin)}), \
                 patch("src.media_utils.shutil.which", return_value=None):
                with self.assertRaises(FileNotFoundError):
                    resolve_realesrgan_binary(tmp)

            good_bin = tmp / "realesrgan-wrapper"
            good_bin.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
            good_bin.chmod(0o755)
            (tmp / "models").mkdir()
            with patch.dict("os.environ", {"MEDIALAB_REALESRGAN_BIN": str(good_bin)}):
                resolved_bin, resolved_models = resolve_realesrgan_binary(tmp)
                self.assertEqual(resolved_bin, good_bin)
                self.assertEqual(resolved_models, tmp / "models")

    def test_speaker_manager_auto_transcribe_prompt_text_and_studio_decoupling(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            reg_file = tmp / "voices.json"
            sample = tmp / "s.wav"
            sr = 24000
            sf.write(str(sample), (0.3 * np.sin(2 * np.pi * 220 * np.linspace(0, 2.0, sr * 2))).astype(np.float32), sr)

            with patch.object(SpeakerManager, "VOICES_DIR", tmp), \
                 patch.object(SpeakerManager, "REGISTRY_FILE", reg_file), \
                 patch.object(SpeakerManager, "transcribe_prompt", return_value="Avto matn."):
                prof = SpeakerManager.register_speaker(
                    name="Auto Speaker",
                    audio_path=sample,
                    speaker_id="auto_spk",
                    auto_transcribe=True,
                )
                self.assertEqual(prof.prompt_text, "Avto matn.")

        root_tsx = (ROOT_DIR / "studio" / "src" / "Root.tsx").read_text(encoding="utf-8")
        self.assertIn("calculateMetadata", root_tsx)
        thumb_tsx = (ROOT_DIR / "studio" / "src" / "compositions" / "ViralThumbnail.tsx").read_text(encoding="utf-8")
        self.assertIn("isAlgorithmCover ?", thumb_tsx)


if __name__ == "__main__":
    unittest.main()
