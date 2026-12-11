import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np
import soundfile as sf

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

import medialab as ml
from src.animation import (
    AnimationProject,
    RemotionStudioBridge,
    SFXCue,
    SFXGenerator,
    STUDIO_SCENE_TYPES,
    WordAligner,
    choreograph_scene_sfx,
    choreograph_timeline_sfx,
)
from src.animation.sfx_choreography import (
    RISER_CREST_OFFSET_SEC,
    SLIDE_TRANSITION_FRAMES,
    WHOOSH_PEAK_OFFSET_SEC,
)


class TestRemotionStudio(unittest.TestCase):
    def test_sdk_and_cli_exposure(self):
        self.assertIs(ml.studio, RemotionStudioBridge)
        res = subprocess.run(
            [sys.executable, "-m", "src", "studio", "--help"],
            capture_output=True,
            text=True,
            cwd=str(ROOT_DIR),
        )
        self.assertEqual(res.returncode, 0)
        self.assertIn("--format", res.stdout)
        self.assertIn("youtube", res.stdout)
        self.assertIn("reels", res.stdout)

    def test_sfx_generator_pack_and_assemble(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            pack = SFXGenerator.export_pack(tmp / "sfx")
            self.assertEqual(set(pack.keys()), set(SFXGenerator.SUPPORTED_KINDS))
            for kind, wav in pack.items():
                self.assertTrue(wav.exists(), f"Missing SFX wav: {kind}")
                info = sf.info(str(wav))
                self.assertEqual(info.channels, 2)
                self.assertEqual(info.samplerate, 48000)

            cues = [
                SFXCue(kind="sub_drop", time_sec=0.05, gain=0.9),
                SFXCue(kind="riser", time_sec=0.4, gain=0.6),
                SFXCue(kind="impact", time_sec=1.0, gain=0.8),
                SFXCue(kind="pop", time_sec=1.3, gain=0.6, pan=-0.35),
                SFXCue(kind="whoosh", time_sec=1.6, gain=0.7),
                SFXCue(kind="shimmer", time_sec=1.9, gain=0.6, pan=0.35),
                SFXCue(kind="chime", time_sec=2.1, gain=0.6),
            ]
            mix_wav = SFXGenerator.assemble_sfx_track(cues, total_duration_sec=2.8, output_path=tmp / "sfx_mix.wav")
            self.assertTrue(mix_wav.exists())
            self.assertGreaterEqual(sf.info(str(mix_wav)).duration, 2.7)

    def test_word_aligner_and_uzbek_qc(self):
        words = WordAligner.proportional_align(
            "Har kuni Google ishlatasiz",
            segment_start=1.0,
            segment_end=3.0,
        )
        self.assertEqual(len(words), 4)
        self.assertAlmostEqual(words[0].start, 1.0, places=2)
        self.assertAlmostEqual(words[-1].end, 3.0, places=2)
        for i in range(len(words) - 1):
            self.assertLessEqual(words[i].end, words[i + 1].start + 0.002)

        ok, _ = WordAligner.check_uzbek_qc("Algoritm so'zi Al-Xorazmiy nomidan kelgan.")
        self.assertTrue(ok)
        bad, msg = WordAligner.check_uzbek_qc("Algoritm 世界 test")
        self.assertFalse(bad)
        self.assertIn("Foreign script leak", msg)

        for corrupted in (
            "HarED \ufffd test",
            "ႚ Georgian leak",
            "Ḱ ὁdi ṁd leak",
        ):
            ok_c, _ = WordAligner.check_uzbek_qc(corrupted)
            self.assertFalse(ok_c, msg=f"Should reject corrupted transcript: {corrupted}")

        # Phonetic r/l & /j/ guard specifically when expected text includes 'algebra*'
        ok_alg, _ = WordAligner.check_uzbek_qc(
            "Shu tariqa algebraning asosini yaratdi.",
            expected_text="Shu tariqa algebraning asosini yaratdi.",
        )
        self.assertTrue(ok_alg)
        for bad_alg in ("sublan algieblege joroste", "va algebla faniga", "va aljebra"):
            ok_b, msg_b = WordAligner.check_uzbek_qc(bad_alg, expected_text="va algebraga yo'l ochdi")
            self.assertFalse(ok_b, msg=f"Should reject phonetic corruption: {bad_alg}")
            self.assertIn("algebra", msg_b)

    def test_video_flicker_detector_and_audio_gap_guard(self):
        from src.audio_mixer import AudioMixer
        from src.video_builder import VideoBuilder

        # 1. Smooth ramp frames -> zero flickers; single-frame flash -> flagged cleanly
        smooth = np.stack([np.full((32, 32, 3), val, dtype=np.uint8) for val in range(10, 90, 8)])
        self.assertEqual(VideoBuilder.find_frame_flickers(smooth, fps=30.0), [])

        glitched = smooth.copy()
        glitched[4] = 220  # single-frame white/tile flash at frame 4
        glitches = VideoBuilder.find_frame_flickers(glitched, fps=30.0)
        self.assertEqual(len(glitches), 1)
        self.assertEqual(glitches[0][0], 4)

        # 2. Internal silent gap guard: short comma gap ignored, 0.55s breath/hole flagged
        sr = 24000
        t = np.linspace(0, 0.5, int(sr * 0.5), dtype=np.float32)
        word = 0.25 * np.sin(2 * np.pi * 220 * t)
        clean_audio = np.concatenate([word, np.zeros(int(sr * 0.18), dtype=np.float32), word])
        self.assertEqual(AudioMixer.find_internal_gaps(clean_audio, sr, min_gap_sec=0.45), [])

        gappy_audio = np.concatenate([word, np.zeros(int(sr * 0.60), dtype=np.float32), word])
        gaps = AudioMixer.find_internal_gaps(gappy_audio, sr, min_gap_sec=0.45)
        self.assertEqual(len(gaps), 1)
        self.assertGreaterEqual(gaps[0][1], 0.55)

    def test_render_remotion_disables_shm_and_retries_on_flicker(self):
        from src.video_builder import VideoBuilder

        calls = []

        def fake_run(cmd, cwd=None, check=True):
            calls.append(cmd)
            out_path = Path(cmd[5])
            out_path.write_bytes(b"mp4")

        with tempfile.TemporaryDirectory() as tmpdir:
            out_mp4 = Path(tmpdir) / "out.mp4"
            with patch("src.animation.remotion_bridge.subprocess.run", side_effect=fake_run), \
                 patch.object(VideoBuilder, "detect_video_flicker", side_effect=[[(695, 23.167, 18.2, 17.7)], []]):
                res = RemotionStudioBridge.render_remotion(
                    output_path=out_mp4,
                    scale=2.0,
                    gl="angle",
                )
            self.assertEqual(res, out_mp4.resolve())
            self.assertEqual(len(calls), 2)
            self.assertIn("--disable-shared-memory-capture", calls[0])
            self.assertIn("--gl", calls[0])
            self.assertIn("angle", calls[0])
            self.assertIn("swangle", calls[1])
            self.assertIn("--concurrency", calls[1])
            self.assertIn("1", calls[1])

    def test_single_output_dir_enforcement(self):
        from src.video_builder import VideoBuilder

        with tempfile.TemporaryDirectory() as tmpdir:
            out_dir = Path(tmpdir)
            vid = out_dir / "video.mp4"
            thumb = out_dir / "thumbnail.jpg"
            stray_mp4 = out_dir / "old_test.mp4"
            stray_dir = out_dir / "thumbnails"
            vid.write_bytes(b"mp4")
            thumb.write_bytes(b"jpg")
            stray_mp4.write_bytes(b"stray")
            stray_dir.mkdir()
            (stray_dir / "extra.jpg").write_bytes(b"x")

            VideoBuilder.enforce_single_output_dir(out_dir, vid, thumb)
            # folders are finished films (data/output/<title>/) and stay
            self.assertEqual(sorted(p.name for p in out_dir.iterdir()), ["thumbnail.jpg", "thumbnails", "video.mp4"])

    def test_viral_storyboard_timeline_prepare_dry_run(self):
        import shutil

        sb = ROOT_DIR / "templates" / "example_viral_storyboard.json"
        self.assertTrue(sb.exists(), "Viral storyboard missing")
        proj = AnimationProject.load(sb)
        self.assertEqual(len(proj.scenes), 7)

        # Isolate dry-run job dir and output files so real studio assets are untouched
        proj.name = "_test_remotion_dry_run"
        temp_job_dir = ROOT_DIR / "data" / "jobs" / proj.name
        try:
            with tempfile.TemporaryDirectory() as tmpdir:
                tmp = Path(tmpdir)
                out_tl = tmp / "timeline.json"
                out_aud = tmp / "master_audio.wav"
                timeline_path, payload = RemotionStudioBridge.prepare_timeline(
                    proj,
                    use_tts=False,
                    use_whisper=False,
                    timeline_output_path=out_tl,
                    studio_audio_path=out_aud,
                )
                self.assertTrue(timeline_path.exists())
                self.assertTrue(out_aud.exists())
                self.assertEqual(len(payload["scenes"]), 7)
                self.assertGreater(payload["totalFrames"], 300)
                self.assertGreater(len(payload["words"]), 40)

                # Verify contiguous frame coverage with zero gaps
                running = 0
                for sc in payload["scenes"]:
                    self.assertEqual(sc["startFrame"], running)
                    running += sc["durationFrames"]
                self.assertEqual(running, payload["totalFrames"])

                # Verify sfxCues are exported and aligned to scene 0 frame 0 (no 0.3s lag)
                sfx_cues = payload.get("sfxCues", [])
                self.assertGreaterEqual(len(sfx_cues), 15)
                self.assertLess(sfx_cues[0]["timeSec"], 0.1)
                for cue in sfx_cues:
                    self.assertIn(cue["kind"], SFXGenerator.SUPPORTED_KINDS)
                    self.assertGreaterEqual(cue["timeSec"], 0.0)
                    self.assertLess(cue["timeSec"], payload["totalDurationSec"])
        finally:
            shutil.rmtree(temp_job_dir, ignore_errors=True)

    def test_sfx_choreography_matches_tsx_animations_across_all_scene_types(self):
        fps = 30
        sample_entries = [
            {"id": "s0", "sceneType": "hook", "startFrame": 0, "durationFrames": 270, "visual": {}},
            {"id": "s1", "sceneType": "etymology", "startFrame": 270, "durationFrames": 180, "visual": {"steps": [{}, {}, {}, {}]}},
            {"id": "s2", "sceneType": "numeral_clash", "startFrame": 450, "durationFrames": 300, "visual": {"callout": "ax^2"}},
            {"id": "s3", "sceneType": "comparison", "startFrame": 750, "durationFrames": 180, "visual": {"callout": "ok"}},
            {"id": "s4", "sceneType": "route_map", "startFrame": 930, "durationFrames": 240, "visual": {"stops": [{}, {}, {}, {}]}},
            {"id": "s5", "sceneType": "timeline", "startFrame": 1170, "durationFrames": 240, "visual": {"milestones": [{}, {}, {}]}},
            {"id": "s6", "sceneType": "turing_binary", "startFrame": 1410, "durationFrames": 270, "visual": {"nodes": [{}, {}, {}], "show_tape": True}},
            {"id": "s7", "sceneType": "flowchart", "startFrame": 1680, "durationFrames": 180, "visual": {"nodes": [{}, {}, {}]}},
            {"id": "s8", "sceneType": "modern_apps", "startFrame": 1860, "durationFrames": 300, "visual": {"items": [{}, {}, {}]}},
            {"id": "s9", "sceneType": "grid", "startFrame": 2160, "durationFrames": 180, "visual": {"items": [{}, {}, {}, {}]}},
            {"id": "s10", "sceneType": "title", "startFrame": 2340, "durationFrames": 180, "visual": {"metrics": [{}, {}]}},
            {"id": "s11", "sceneType": "stat_chart", "startFrame": 2520, "durationFrames": 210, "visual": {"metrics": [{}, {}], "bars": [{}, {}], "insight": "ok"}},
            {"id": "s12", "sceneType": "code_demo", "startFrame": 2730, "durationFrames": 210, "visual": {"lines": [{}, {}, {}], "output": "42"}},
            {"id": "s13", "sceneType": "concept", "startFrame": 2940, "durationFrames": 180, "visual": {"object": "mind", "title": "Inson Aqli"}},
            {"id": "s14", "sceneType": "broll", "startFrame": 3120, "durationFrames": 120, "visual": {"broll_mode": "pip", "broll_label": "B-ROLL", "title": "Demo"}},
            {"id": "s15", "sceneType": "outro", "startFrame": 3240, "durationFrames": 180, "visual": {"takeaways": ["A", "B"]}},
        ]
        self.assertEqual({e["sceneType"] for e in sample_entries}, set(STUDIO_SCENE_TYPES))

        total_dur = 3420 / fps
        cues = choreograph_timeline_sfx(sample_entries, fps=fps, total_duration_sec=total_dur)
        self.assertGreater(len(cues), 40)

        # Every single scene type produces animation-matched cues within total_dur
        for idx, entry in enumerate(sample_entries):
            sc_cues = choreograph_scene_sfx(entry, scene_index=idx, fps=fps, total_duration_sec=total_dur)
            self.assertGreater(len(sc_cues), 0, f"Scene type {entry['sceneType']} yielded no SFX cues")

        # Spot-check exact TSX motion alignments (tolerance <= 0.05s)
        hook_cues = choreograph_scene_sfx(sample_entries[0], scene_index=0, fps=fps, total_duration_sec=total_dur)
        self.assertTrue(any(c.kind == "sub_drop" and abs(c.time_sec - 0.02) <= 0.03 for c in hook_cues))
        self.assertTrue(any(c.kind == "chime" and abs(c.time_sec - 0.36 * 9.0) <= 0.05 for c in hook_cues))
        self.assertTrue(any(c.kind == "shimmer" and abs(c.time_sec - 0.68 * 9.0) <= 0.05 for c in hook_cues))

        clash_cues = choreograph_scene_sfx(sample_entries[2], scene_index=2, fps=fps, total_duration_sec=total_dur)
        s2_start, s2_dur = 450 / fps, 300 / fps
        self.assertTrue(any(c.kind == "impact" and abs(c.time_sec - (s2_start + 0.52 * s2_dur)) <= 0.05 for c in clash_cues))
        self.assertTrue(any(c.kind == "shimmer" and abs(c.time_sec - (s2_start + 0.62 * s2_dur)) <= 0.05 for c in clash_cues))

        # Check Turing scrolling tape cell period `76 / (2.2 * fps)`
        turing_cues = choreograph_scene_sfx(sample_entries[6], scene_index=6, fps=fps, total_duration_sec=total_dur)
        tick_times = [c.time_sec for c in turing_cues if c.kind == "tick"]
        self.assertGreaterEqual(len(tick_times), 4)
        expected_period = 76.0 / (2.2 * fps)
        self.assertAlmostEqual(tick_times[1] - tick_times[0], expected_period, places=2)

        # Inter-scene slide whoosh must peak at SLIDE_TRANSITION_FRAMES / 2 after cut; riser crests at cut
        t_cut_1 = 270 / fps
        expected_slide_peak = t_cut_1 + (SLIDE_TRANSITION_FRAMES * 0.5) / fps
        slide_whoosh = [c for c in cues if c.kind == "whoosh" and abs((c.time_sec + WHOOSH_PEAK_OFFSET_SEC) - expected_slide_peak) < 0.04]
        self.assertTrue(slide_whoosh, "Missing inter-scene whoosh peaking at SLIDE_FRAMES/2 midpoint")
        cut_riser = [c for c in cues if c.kind == "riser" and abs((c.time_sec + RISER_CREST_OFFSET_SEC) - t_cut_1) < 0.04]
        self.assertTrue(cut_riser, "Missing inter-scene riser cresting at cut boundary")

        # Explicit normalized `sfx_events` override works reliably
        custom_entry = {
            "id": "custom",
            "sceneType": "outro",
            "startFrame": 0,
            "durationFrames": 150,
            "visual": {"sfx_events": [{"p": 0.5, "kind": "impact", "pan": -0.25}]},
        }
        custom_cues = choreograph_scene_sfx(custom_entry, scene_index=0, fps=30, total_duration_sec=5.0)
        self.assertEqual(len(custom_cues), 1)
        self.assertEqual(custom_cues[0].kind, "impact")
        self.assertAlmostEqual(custom_cues[0].time_sec, 2.5, places=2)
        self.assertAlmostEqual(custom_cues[0].pan, -0.25, places=2)

        # Verify permanent SFX rule documentation exists in PROJECT_RULES.md
        rules_text = (ROOT_DIR / "PROJECT_RULES.md").read_text(encoding="utf-8")
        self.assertIn("Animation-Locked SFX Choreography", rules_text)
        self.assertIn("choreograph_timeline_sfx", rules_text)

    @unittest.skipUnless((ROOT_DIR / "studio" / "node_modules").exists(),
                         "studio npm deps not installed (CI checks TypeScript in the studio-typecheck job)")
    def test_remotion_typescript_typecheck(self):
        root_tsx = (ROOT_DIR / "studio" / "src" / "Root.tsx").read_text(encoding="utf-8")
        self.assertIn("showCaptions: false", root_tsx)
        self.assertNotIn("showCaptions: true", root_tsx)
        viral_tsx = (ROOT_DIR / "studio" / "src" / "scenes" / "ViralScenes.tsx").read_text(encoding="utf-8")
        self.assertNotIn("OBUNA BO'LING", viral_tsx.upper())
        res = subprocess.run(
            ["npm", "run", "typecheck"],
            cwd=str(ROOT_DIR / "studio"),
            capture_output=True,
            text=True,
        )
        self.assertEqual(res.returncode, 0, msg=res.stderr + res.stdout)

    def test_pro_editor_tts_cache_jcut_and_theme_transitions(self):
        import numpy as np
        import soundfile as sf

        themes_ts = (ROOT_DIR / "studio" / "src" / "themes.ts").read_text(encoding="utf-8")
        self.assertIn("transitionStyle:", themes_ts)
        for did in (
            "tech_neon",
            "editorial_gold",
            "corporate_clean",
            "viral_kinetic",
            "apple_keynote",
            "emerald_heritage",
            "editorial_white",
            "brand_story",
            "crimson_collage",
        ):
            self.assertIn(f"{did}:", themes_ts)
        self.assertGreaterEqual(themes_ts.count("transitionStyle:"), 13)

        # Verify J-Cut anticipation cue before incoming concept/stat_chart cuts
        entries = [
            {"id": "s0", "sceneType": "title", "startFrame": 0, "durationFrames": 60, "visual": {}},
            {"id": "s1", "sceneType": "concept", "startFrame": 60, "durationFrames": 60, "visual": {"object": "brain"}},
        ]
        cues = choreograph_timeline_sfx(entries, fps=30, total_duration_sec=4.0)
        self.assertTrue(
            any(c.kind == "shimmer" and 1.65 <= c.time_sec < 2.0 for c in cues),
            "Expected J-Cut pre-roll shimmer right before t_cut=2.0s",
        )

        # Verify custom _prepare_music_bed generates exact stereo WAV and TTS cache key is deterministic
        k1 = RemotionStudioBridge._tts_cache_key("Salom dunyo", "Salom dunyo", "shakhzod", "warm", 1.0, 1986)
        k2 = RemotionStudioBridge._tts_cache_key("Salom dunyo", "Salom dunyo", "shakhzod", "warm", 1.0, 1986)
        self.assertEqual(k1, k2)
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            raw_music = tmp / "loop.wav"
            bed_out = tmp / "bed.wav"
            sf.write(str(raw_music), np.zeros((24000, 1), dtype=np.float32), 24000)
            RemotionStudioBridge._prepare_music_bed(raw_music, 2.5, bed_out)
            self.assertTrue(bed_out.exists())
            info = sf.info(str(bed_out))
            self.assertEqual(info.channels, 2)
            self.assertGreaterEqual(info.duration, 2.4)


if __name__ == "__main__":
    unittest.main()
