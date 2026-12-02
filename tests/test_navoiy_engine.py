import tempfile
import unittest
from pathlib import Path
import sys
from unittest.mock import MagicMock

import torch

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from src.tts import (
    NavoiyTTSEngine,
    apply_stutter_guard,
    polish_speech_chunk,
    prepare_prosody_text,
    sampling_for_stability,
    split_prosody_chunks,
    stitch_speech_chunks,
    unwrap_state_dict,
)
from uztts.normalize import normalize


class TestNavoiyEngine(unittest.TestCase):
    def test_text_normalization(self):
        text = "Soat 14:30 da 2-qavatga keldik."
        norm = normalize(text, mode="infer")
        self.assertIn("o'n to'rt o'ttiz", norm)
        self.assertIn("ikkinchi qavat", norm)

    def test_apostrophe_canonicalization(self):
        text = "oʻzbekiston va gʻalaba"
        norm = normalize(text, mode="infer")
        self.assertIn("o'zbekiston", norm)
        self.assertIn("g'alaba", norm)

    def test_unwrap_state_dict(self):
        nested = {"model": {"llm": {"weight": 123}}}
        unwrapped = unwrap_state_dict(nested)
        self.assertEqual(unwrapped, {"weight": 123})

    def test_emotion_lookup(self):
        emotions_file = ROOT_DIR / "navoiy-tts" / "emotions_40h.json"
        entries, lookup = NavoiyTTSEngine._load_emotions(emotions_file)
        self.assertGreater(len(entries), 0)
        self.assertIn("calm", lookup)
        self.assertIn("xotirjam", lookup)
        self.assertIn("happy", lookup)
        self.assertIn("warm", lookup)

    def test_stability_sampling_range(self):
        p_calm, k_calm = sampling_for_stability(0.55)
        p_exp, k_exp = sampling_for_stability(0.25)
        self.assertLess(p_calm, p_exp)
        self.assertLess(k_calm, k_exp)
        self.assertAlmostEqual(p_calm, 0.68, places=2)
        self.assertAlmostEqual(p_exp, 0.75, places=2)
        self.assertEqual(k_calm, 16)
        self.assertEqual(k_exp, 20)

    def test_stutter_guard_allows_natural_vowels_and_blocks_loops(self):
        # Natural 4-frame vowel sustain (160ms @ 25Hz) must remain unpenalized
        scores_ok = torch.zeros(100, dtype=torch.float32)
        apply_stutter_guard(scores_ok, [7, 42, 42, 42, 42])
        self.assertEqual(float(scores_ok[42].item()), 0.0)

        # True frozen stutter (>=10 consecutive identical frames = 400ms) is blocked
        scores_frozen = torch.zeros(100, dtype=torch.float32)
        apply_stutter_guard(scores_frozen, [42] * 10)
        self.assertTrue(torch.isinf(scores_frozen[42]) and scores_frozen[42] < 0)

        # Oscillating stutter loop (>=14 repeats within last 20 frames) is blocked
        scores_osc = torch.zeros(100, dtype=torch.float32)
        apply_stutter_guard(scores_osc, [42, 42, 42, 99] * 5)
        self.assertTrue(torch.isinf(scores_osc[42]) and scores_osc[42] < 0)

    def test_polish_trims_chunk_boundary_silence(self):
        sr = 24000
        head_sil = torch.zeros((1, int(sr * 0.30)), dtype=torch.float32)
        speech = torch.sin(torch.linspace(0, 200, int(sr * 0.40))).unsqueeze(0) * 0.5
        tail_sil = torch.zeros((1, int(sr * 0.35)), dtype=torch.float32)
        wav = torch.cat([head_sil, speech, tail_sil], dim=1)
        trimmed = polish_speech_chunk(wav, sample_rate=sr, fade_ms=10.0)
        self.assertGreater(trimmed.shape[1], int(sr * 0.35))
        self.assertLess(trimmed.shape[1], int(sr * 0.55))

    def test_prosody_text_and_chunk_splitting(self):
        text = "Qadim Sharqdan chiqqan mantiq — dunyoni o'zgartirdi! Siz ham bilarmidingiz?"
        clean = prepare_prosody_text(text)
        self.assertIn(", dunyoni o'zgartirdi!", clean)
        chunks = split_prosody_chunks(clean)
        self.assertEqual(len(chunks), 2)
        self.assertTrue(chunks[0].endswith("!"))
        self.assertTrue(chunks[1].endswith("?"))

    def test_long_sentence_clause_split(self):
        long_sent = (
            "Har kuni telefon va ilovalardan foydalanasiz, lekin ularning yuragi "
            "bir ming ikki yuz yil oldin Xorazmda tug'ilganini va bugun milliardlab "
            "qurilmalarda uzluksiz ishlayotganini hech o'ylab ko'rganmisiz?"
        )
        chunks = split_prosody_chunks(long_sent, max_chars=95)
        self.assertGreaterEqual(len(chunks), 2)
        self.assertEqual(" ".join(chunks), long_sent)

    def test_polish_and_stitch_speech_chunks(self):
        # Artificial waveform with large DC offset & clipping peak
        c1 = torch.ones((1, 2400), dtype=torch.float32) * 1.5
        c2 = torch.ones((1, 2400), dtype=torch.float32) * -0.5
        polished = polish_speech_chunk(c1, sample_rate=24000, fade_ms=10.0)
        self.assertLess(float(polished.mean().abs()), 1e-4)

        c1_var = torch.sin(torch.linspace(0, 20, 2400)).unsqueeze(0) * 1.4
        c2_var = torch.cos(torch.linspace(0, 20, 2400)).unsqueeze(0) * 0.6
        stitched = stitch_speech_chunks([c1_var, c2_var], sample_rate=24000, pause_sec=0.15)
        self.assertEqual(stitched.shape[1], 2400 + 3600 + 2400)
        self.assertLessEqual(float(stitched.abs().max()), 0.921)

        # Question ending gets extra natural breath time compared to comma pause
        stitched_q = stitch_speech_chunks(
            [c1_var, c2_var],
            sample_rate=24000,
            pause_sec=0.16,
            chunk_texts=["Bilarmidingiz?", "Ha."],
        )
        self.assertGreater(stitched_q.shape[1], stitched.shape[1])

    def test_speaker_feature_cache_avoids_repeat_calls(self):
        from src.tts.navoiy_engine import NavoiyVoice2

        calls = {"tok": 0, "feat": 0, "emb": 0}
        fe = MagicMock()
        fe._extract_speech_token.side_effect = lambda p: (
            calls.__setitem__("tok", calls["tok"] + 1) or (torch.ones((1, 4), dtype=torch.int32), torch.tensor([4], dtype=torch.int32))
        )
        fe._extract_speech_feat.side_effect = lambda p: (
            calls.__setitem__("feat", calls["feat"] + 1) or (torch.ones((1, 8, 80)), torch.tensor([8], dtype=torch.int32))
        )
        fe._extract_spk_embedding.side_effect = lambda p: (
            calls.__setitem__("emb", calls["emb"] + 1) or torch.ones((1, 192))
        )

        nv = NavoiyVoice2.__new__(NavoiyVoice2)
        nv.frontend = fe
        nv._install_speaker_feature_cache()

        with tempfile.TemporaryDirectory() as tmpdir:
            wav = Path(tmpdir) / "ref.wav"
            wav.write_bytes(b"RIFF")
            t1, l1 = fe._extract_speech_token(str(wav))
            l1[:] = 999  # Simulate in-place mutation by frontend_zero_shot
            t2, l2 = fe._extract_speech_token(str(wav))
            fe._extract_speech_feat(str(wav))
            fe._extract_speech_feat(str(wav))
            fe._extract_spk_embedding(str(wav))
            fe._extract_spk_embedding(str(wav))
            self.assertEqual(calls, {"tok": 1, "feat": 1, "emb": 1})
            self.assertEqual(int(l2.item()), 4)

    def test_synthesize_instruct_and_zero_shot_modes(self):
        entries, lookup = NavoiyTTSEngine._load_emotions(ROOT_DIR / "navoiy-tts" / "emotions_40h.json")
        engine = NavoiyTTSEngine.__new__(NavoiyTTSEngine)
        engine.emotions = entries
        engine.emotion_lookup = lookup
        engine.seed = 2026
        engine.model = MagicMock()
        engine.model.sample_rate = 24000
        engine.model.inference_instruct2.return_value = [{"tts_speech": torch.ones((1, 2400)) * 0.2}]
        engine.model.inference_zero_shot.return_value = [{"tts_speech": torch.ones((1, 2400)) * 0.2}]

        instruct, stab, canon = engine.get_emotion_spec("curious")
        self.assertEqual(canon, "surprised")
        self.assertAlmostEqual(stab, 0.34, places=2)
        self.assertTrue(instruct.endswith("<|endofprompt|>"))

        with tempfile.TemporaryDirectory() as tmpdir:
            ref_wav = Path(tmpdir) / "ref.wav"
            ref_wav.write_bytes(b"")
            out1 = Path(tmpdir) / "out_inst.wav"
            out2 = Path(tmpdir) / "out_zs.wav"

            engine.synthesize("Salom! Qalaysiz?", ref_wav, out1, emotion="curious", seed=42)
            self.assertEqual(engine.model.inference_instruct2.call_count, 2)
            self.assertEqual(engine.model.inference_instruct2.call_args.kwargs["text_frontend"], False)
            self.assertGreaterEqual(engine.model.active_top_p, 0.70)
            self.assertLessEqual(engine.model.active_top_p, 0.76)

            engine.synthesize(
                "Salom dunyo",
                ref_wav,
                out2,
                emotion="zero_shot",
                prompt_text="Assalomu alaykum",
                seed=42,
            )
            self.assertEqual(engine.model.inference_zero_shot.call_count, 1)
            self.assertEqual(engine.model.inference_zero_shot.call_args.kwargs["prompt_text"], "Assalomu alaykum")



if __name__ == "__main__":
    unittest.main()
