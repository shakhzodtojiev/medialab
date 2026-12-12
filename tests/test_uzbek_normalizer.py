import unittest
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from src.voice.uzbek_normalizer import UzbekNormalizer, normalize


class TestUzbekNormalizer(unittest.TestCase):
    def test_apostrophe_canonicalization(self):
        cases = [
            ("oʻzbekiston", "o'zbekiston"),
            ("gʻalaba", "g'alaba"),
            ("taʼlim", "ta'lim"),
            ("ma’no", "ma'no"),
            ("e‘tibor", "e'tibor"),
            ("ko`p", "ko'p"),
            ("bo''ladi", "bo'ladi"),
        ]
        for inp, expected in cases:
            self.assertEqual(UzbekNormalizer.canonicalize_apostrophes(inp), expected)

    def test_cyrillic_context_aware_transliteration(self):
        cases = [
            ("Ер юзи", "Yer yuzi"),
            ("Етти карра етти", "Yetti karra yetti"),
            ("Ечим топилди", "Yechim topildi"),
            ("келди ва кетди", "keldi va ketdi"),
            ("мен ва сен", "men va sen"),
            ("Цирк томошаси", "Sirk tomoshasi"),
            ("Конституция ва акция", "Konstitutsiya va aksiya"),
            ("Ўзбекистон келажаги", "O'zbekiston kelajagi"),
            ("Ғалаба қозонди", "G'alaba qozondi"),
            ("Мўъжиза ва эълон", "Mo'jiza va e'lon"),
            ("Санъат саройи", "San'at saroyi"),
        ]
        for inp, expected in cases:
            self.assertEqual(UzbekNormalizer.cyrillic_to_latin(inp), expected)

    def test_number_and_ordinals_expansion(self):
        self.assertEqual(normalize("0", mode="infer"), "nol")
        self.assertEqual(normalize("15", mode="infer"), "o'n besh")
        self.assertEqual(normalize("100", mode="infer"), "bir yuz")
        self.assertEqual(normalize("2024", mode="infer"), "ikki ming yigirma to'rt")
        self.assertIn("birinchi", normalize("1-chi", mode="infer"))
        self.assertIn("beshinchi", normalize("5-chi", mode="infer"))
        self.assertIn("birinchi o'rin", normalize("1-o'rin", mode="infer"))
        self.assertIn("ikkinchi qavat", normalize("2-qavat", mode="infer"))
        self.assertIn("beshta", normalize("5 ta", mode="infer"))
        self.assertIn("ikki ming yigirma to'rtinchi yilda", normalize("2024-yilda", mode="infer"))

    def test_dates_and_times(self):
        self.assertEqual(
            normalize("16.07.2026 soat 14:30", mode="infer"),
            "o'n olti iyul ikki ming yigirma olti soat o'n to'rt o'ttiz",
        )
        self.assertIn("o'n beshinchi martda", normalize("15-martda", mode="infer"))

    def test_currencies_and_percentages(self):
        self.assertIn("bir yuz dollar", normalize("$100", mode="infer"))
        self.assertIn("bir yuz dollar", normalize("100$", mode="infer"))
        self.assertIn("ellik yevro", normalize("50€", mode="infer"))
        self.assertIn("ming rubl", normalize("1000₽", mode="infer"))
        self.assertIn("ellik foiz", normalize("50%", mode="infer"))
        self.assertIn("ellik foiz", normalize("%50", mode="infer"))

    def test_roman_numerals_and_symbols(self):
        self.assertIn("yigirma birinchi asr", normalize("XXI asr", mode="infer"))
        self.assertIn("uchinchi bob", normalize("III bob", mode="infer"))
        self.assertIn("birinchi raqamli maktab", normalize("№1 maktab", mode="infer"))
        self.assertIn("yarim", normalize("1/2", mode="infer"))
        self.assertIn("chorak", normalize("1/4", mode="infer"))
        norm_math = normalize("2+2=4", mode="infer")
        self.assertIn("plyus", norm_math)
        self.assertIn("teng", norm_math)

    def test_abbreviations_and_colloquial(self):
        self.assertIn("Amerika Qo'shma Shtatlari", normalize("AQSH", mode="infer"))
        self.assertIn("Birlashgan Millatlar Tashkiloti", normalize("BMT", mode="infer"))
        self.assertIn("va hokazo", normalize("va h.k.", mode="infer"))
        self.assertIn("kelyapti", normalize("kelvotti", mode="infer"))
        self.assertIn("bo'lyapti", normalize("bo'votti", mode="infer"))

    def test_uzbek_orthoepy_and_anti_reduction(self):
        # Ensure hyphens are NOT injected into words, which disrupts BPE tokenization
        self.assertEqual("halovat", normalize("halovat", mode="infer"))
        self.assertEqual("halovatingizni asrang", normalize("halovatingizni asrang", mode="infer"))
        self.assertEqual("davomat", normalize("davomat", mode="infer"))
        self.assertEqual("mahorat", normalize("mahorat", mode="infer"))
        self.assertEqual("xavotir", normalize("xavotir", mode="infer"))
        # Assimilations
        self.assertIn("shamba", normalize("shanba", mode="infer"))
        self.assertIn("mamba", normalize("manba", mode="infer"))
        self.assertIn("tussiz", normalize("tuzsiz", mode="infer"))
        self.assertIn("aytkan", normalize("aytgan", mode="infer"))
        # Authentic standard Uzbek loanwords: 'algoritm' stays true to standard Uzbek pronunciation
        self.assertIn("algoritm", normalize("algoritm", mode="infer"))
        self.assertIn("algoritmlar", normalize("algoritmlar", mode="infer"))
        self.assertIn("algorizmus", normalize("algorismus", mode="infer"))
        self.assertEqual("algoritm", normalize("«algoritm»", mode="infer"))
        # Repair accidental space-split pseudo-syllables while preserving natural inflected Uzbek
        self.assertEqual("va algebra faniga", normalize("va al geb ra faniga", mode="infer"))
        self.assertEqual("algebraga", normalize("algebraga", mode="infer"))
        self.assertEqual("al-Xorazmiy", normalize("al-Xorazmiy", mode="infer"))


if __name__ == "__main__":
    unittest.main()
