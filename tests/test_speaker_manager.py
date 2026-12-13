import unittest
import tempfile
from pathlib import Path
import sys
import numpy as np
import soundfile as sf

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from src.voice.speaker_manager import SpeakerManager, slugify_speaker_id
from src.core.config import DEFAULT_SPEAKER


class TestSpeakerManager(unittest.TestCase):
    def setUp(self):
        SpeakerManager._ensure_initialized()

    def test_slugify(self):
        self.assertEqual(slugify_speaker_id("Najot Nur"), "najot_nur")
        self.assertEqual(slugify_speaker_id("  Alisher  Navoiy-123! "), "alisher_navoiy_123")
        self.assertEqual(slugify_speaker_id("john_doe"), "john_doe")

    def test_default_speaker_and_four_voices_exist(self):
        speakers = SpeakerManager.list_speakers()
        self.assertEqual(len(speakers), 4)

        speaker_ids = [s.id for s in speakers]
        self.assertIn("donolik_sari", speaker_ids)
        self.assertIn("najot_nur", speaker_ids)
        self.assertIn("nurli_media", speaker_ids)
        self.assertIn("afzal_rafiqov", speaker_ids)
        self.assertEqual(DEFAULT_SPEAKER, "donolik_sari")

        # Verify all 4 voices have valid existing reference audio
        for sid in ["donolik_sari", "najot_nur", "nurli_media", "afzal_rafiqov"]:
            sp = SpeakerManager.get_speaker(sid)
            self.assertTrue(sp.exists(), f"Reference wav missing for {sid} at {sp.resolved_audio_path}")
            self.assertEqual(sp.sample_rate, 24000)
            self.assertGreater(sp.duration, 0.0)

    def test_speaker_name_resolution(self):
        # Case insensitive and slug matching
        p1 = SpeakerManager.get_speaker("najot_nur")
        p2 = SpeakerManager.get_speaker("Najot Nur")
        p3 = SpeakerManager.get_speaker("NAJOT_NUR")
        p4 = SpeakerManager.get_speaker("najot-nur")

        self.assertEqual(p1.id, p2.id)
        self.assertEqual(p2.id, p3.id)
        self.assertEqual(p3.id, p4.id)

        # Resolution for Donolik Sari
        ds1 = SpeakerManager.get_speaker("donolik_sari")
        ds2 = SpeakerManager.get_speaker("Donolik Sari")
        self.assertEqual(ds1.id, ds2.id)

        # Resolution for Nurli Media
        nm1 = SpeakerManager.get_speaker("nurli_media")
        nm2 = SpeakerManager.get_speaker("Nurli Media")
        self.assertEqual(nm1.id, nm2.id)

    def test_unknown_speaker_raises_key_error(self):
        with self.assertRaises(KeyError) as ctx:
            SpeakerManager.get_speaker("unknown_speaker_xyz_999")
        self.assertIn("not found", str(ctx.exception))
        self.assertIn("Najot Nur", str(ctx.exception))

    def test_register_and_remove_speaker(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            test_wav = Path(tmpdir) / "sample_voice.wav"
            # Create a 3-second synthetic mono tone at 44100Hz
            sr = 44100
            t = np.linspace(0, 3.0, int(sr * 3.0), endpoint=False)
            audio = 0.5 * np.sin(2 * np.pi * 440.0 * t)
            sf.write(str(test_wav), audio, sr)

            test_id = "test_alisher"
            test_name = "Alisher Valiyev"
            profile = SpeakerManager.register_speaker(
                name=test_name,
                audio_path=test_wav,
                speaker_id=test_id,
                description="Test voice profile",
                default_emotion="calm",
            )

            self.assertEqual(profile.id, test_id)
            self.assertEqual(profile.name, test_name)
            self.assertEqual(profile.sample_rate, 24000)  # Converted to 24000Hz
            self.assertTrue(profile.exists())

            # Retrieve by name
            fetched = SpeakerManager.get_speaker(test_name)
            self.assertEqual(fetched.id, test_id)

            # Cleanup / remove
            removed = SpeakerManager.remove_speaker(test_id, delete_files=True)
            self.assertTrue(removed)

            # Verify it no longer exists
            with self.assertRaises(KeyError):
                SpeakerManager.get_speaker(test_id)


if __name__ == "__main__":
    unittest.main()
