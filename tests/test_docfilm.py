"""DocFilm kit stays reusable: every object kind is catalogued, every job uses only real kinds."""
import json
import re
import unittest
from pathlib import Path

from src.animation.docfilm import KIT, Job, kinds

ROOT = Path(__file__).resolve().parents[1]


class DocFilmKitTest(unittest.TestCase):
    def test_catalogue_lists_every_kind(self):
        cat = (KIT / "CATALOG.md").read_text(encoding="utf-8")
        listed = set(re.findall(r"^\| (\w+) \|", cat, re.M)) - {"kind"}
        self.assertEqual(kinds(), listed)

    def test_jobs_use_known_kinds_and_spoken_numbers(self):
        known = kinds()
        for shots in (ROOT / "data" / "jobs").glob("*/shots.json"):
            job = Job(shots.parent.name)
            for s in job.shots:
                self.assertIn(s["kind"], known, f"{shots.parent.name}: {s['id']}")
                self.assertNotRegex(s["narration"], r"\d", f"{shots.parent.name}: {s['id']}")

    def test_composition_registered(self):
        self.assertIn('id="DocFilm"', (ROOT / "studio/src/Root.tsx").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()


def test_chapter_numeral_matches_spoken_ordinal():
    from src.animation.docfilm import chapter_number_mismatches

    good = [{"id": "k0", "kind": "chapter", "narration": "Bu videoda avval kasallik.", "p": {"name": "X"}},
            {"id": 4, "kind": "chapter", "narration": "Birinchi usul — ochiq operatsiya.", "p": {"num": "I"}}]
    assert chapter_number_mismatches(good) == []
    bad = [{"id": "k0", "kind": "chapter", "narration": "Bu videoda avval kasallik.", "p": {"num": "I"}},
           {"id": 4, "kind": "chapter", "narration": "Birinchi usul — ochiq operatsiya.", "p": {"num": "II"}}]
    assert [b[0] for b in chapter_number_mismatches(bad)] == ["k0", "4"]


def test_to_cyr_keeps_urls_numerals_and_maps_brands():
    """Owner 2026-12-11: titles, names and YouTube texts in Cyrillic; links, phones and chapter numerals stay."""
    from src.animation.docfilm import to_cyr

    assert to_cyr("III · Xolep (HoLEP)") == "III · ХОЛЕП"
    assert to_cyr("Qo'ng'iroq qiling va konsultatsiyaga yoziling.") == "Қўнғироқ қилинг ва консультацияга ёзилинг."
    assert to_cyr("Veb sahifamiz: https://yangizamon.uz") == "Веб саҳифамиз: https://yangizamon.uz"
    assert to_cyr("📱 +99899 504 03 03") == "📱 +99899 504 03 03"
    assert to_cyr("MiLEP Navoiy") == "МИЛЕП Навоий"
    assert to_cyr("простата аденомаси") == "простата аденомаси"


def test_caption_chunks_cover_the_take_in_order():
    """Reel captions (owner 2026-12-11): Cyrillic, ≤ 3 words, inside the speech span, in time order."""
    from src.animation.docfilm import _caption_chunks

    chunks = _caption_chunks("Kechasi uyqudan turib, yana hojatga borasizmi?", 1.0, 4.0)
    words = [w["w"] for c in chunks for w in c["words"]]
    assert words == ["Кечаси", "уйқудан", "туриб,", "яна", "ҳожатга", "борасизми?"]
    assert all(len(c["words"]) <= 3 for c in chunks)
    assert chunks[0]["start"] == 1.0 and abs(chunks[-1]["end"] - 4.0) < 1e-6
    starts = [w["s"] for c in chunks for w in c["words"]]
    assert starts == sorted(starts)
