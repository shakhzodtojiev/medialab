"""The clinic's viral Short specs follow the 2026-12-15 research rules (studio/src/viral/TEMPLATES.md)."""

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPECS = sorted((ROOT / "studio" / "public" / "viral").glob("*.json"))


class ViralSpecRulesTest(unittest.TestCase):
    def test_specs_exist(self):
        self.assertTrue(SPECS)

    def test_rules(self):
        for path in SPECS:
            spec = json.loads(path.read_text(encoding="utf-8"))
            beats = spec["beats"]
            with self.subTest(spec=path.name):
                # a striking first frame: the opening beat carries an object, not text alone
                self.assertEqual(beats[0]["type"], "hook")
                self.assertIn("art", beats[0])
                # ends on the clinic card with one soft share line
                self.assertEqual(beats[-1]["type"], "cta")
                self.assertTrue(beats[-1].get("share"))
                # no emoji stickers (dated loud style), no open-surgery comparison
                self.assertFalse(any("sticker" in b for b in beats))
                self.assertNotIn("Очиқ", json.dumps(spec, ensure_ascii=False))
                # never published with the QC overlay on
                self.assertFalse(spec.get("safeZones"))


if __name__ == "__main__":
    unittest.main()
