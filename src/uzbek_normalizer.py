#!/usr/bin/env python3
"""
Uzbek Language Normalizer & Orthoepy Adaptation Engine.
Provides comprehensive text normalization, context-aware Cyrillic-to-Latin transliteration,
currency/percentage/numeral expansion, abbreviation handling, and phonetic anti-reduction
for authentic, pure Uzbek speech synthesis with Navoiy-TTS / CosyVoice2.
"""

from __future__ import annotations

import re
import unicodedata
from typing import Dict, List, Optional, Set, Tuple

APOSTROPHE = "'"  # Canonical U+0027

# All Unicode apostrophe and quotation variants mapped to canonical straight quote
_APOS_VARIANTS: Dict[int, str] = dict.fromkeys(
    [
        0x02BB,  # ʻ Modifier Letter Turned Comma (official Uzbek oʻ, gʻ)
        0x02BC,  # ʼ Modifier Letter Apostrophe
        0x2018,  # ‘ Left Single Quotation Mark
        0x2019,  # ’ Right Single Quotation Mark
        0x0060,  # ` Grave Accent
        0x00B4,  # ´ Acute Accent
        0x2032,  # ′ Prime
        0x2035,  # ‵ Reversed Prime
        0x055A,  # ՚ Armenian Apostrophe
        0xFF07,  # ＇ Fullwidth Apostrophe
        0x02BD,  # ʽ Modifier Letter Reversed Glottal Stop
    ],
    APOSTROPHE,
)

# Cyrillic vowels in Uzbek
_CYR_VOWELS: Set[str] = set("аоуиэеёюяўАОУИЭЕЁЮЯЎ")

# Single numbers 0-9
_ONES = ["", "bir", "ikki", "uch", "to'rt", "besh", "olti", "yetti", "sakkiz", "to'qqiz"]
# Tens 10-90
_TENS = ["", "o'n", "yigirma", "o'ttiz", "qirq", "ellik", "oltmish", "yetmish", "sakson", "to'qson"]
# Scales
_SCALES = [
    (10**12, "trillion"),
    (10**9, "milliard"),
    (10**6, "million"),
    (10**3, "ming"),
    (100, "yuz"),
]

# Ordinal endings for base numerals
_ORDINAL_MAP = {
    "nol": "nolinchi",
    "bir": "birinchi",
    "ikki": "ikkinchi",
    "uch": "uchinchi",
    "to'rt": "to'rtinchi",
    "besh": "beshinchi",
    "olti": "oltinchi",
    "yetti": "yettinchi",
    "sakkiz": "sakkizinchi",
    "to'qqiz": "to'qqizinchi",
    "o'n": "o'ninchi",
    "yigirma": "yigirmanchi",
    "o'ttiz": "o'ttizinchi",
    "qirq": "qirqinchi",
    "ellik": "ellikinchi",
    "oltmish": "oltmishinchi",
    "yetmish": "yetmishinchi",
    "sakson": "saksoninchi",
    "to'qson": "to'qsoninchi",
    "yuz": "yuzinchi",
    "ming": "minginchi",
    "million": "millioninchi",
    "milliard": "milliardinchi",
    "trillion": "trillioninchi",
}

# Month names in Uzbek
_MONTHS = [
    "", "yanvar", "fevral", "mart", "aprel", "may", "iyun",
    "iyul", "avgust", "sentabr", "oktabr", "noyabr", "dekabr"
]

# Abbreviations and acronyms expansion
_ABBREVIATIONS = {
    "aqsh": "Amerika Qo'shma Shtatlari",
    "bmt": "Birlashgan Millatlar Tashkiloti",
    "otm": "oliy ta'lim muassasasi",
    "dxx": "Davlat xavfsizlik xizmati",
    "iiv": "Ichki ishlar vazirligi",
    "fvv": "Favqulodda vaziyatlar vazirligi",
    "mdh": "Mustaqil Davlatlar Hamdo'stligi",
    "yth": "yo'l-transport hodisasi",
    "km": "kilometr",
    "kg": "kilogramm",
    "sm": "santimetr",
    "mm": "millimetr",
    "mln": "million",
    "mlrd": "milliard",
    "prof": "professor",
    "dots": "dotsent",
    "akad": "akademik",
    "soat": "soat",
    "yil": "yil",
    "dona": "dona",
}

# Colloquial spoken Uzbek contractions -> literary Uzbek
_COLLOQUIAL_MAP = [
    (r"\bketvotti\b", "ketyapti"),
    (r"\bbo'votti\b", "bo'lyapti"),
    (r"\bkelvotti\b", "kelyapti"),
    (r"\bborvotti\b", "boryapti"),
    (r"\bqivotti\b", "qilyapti"),
    (r"\bkemadi\b", "kelmadi"),
    (r"\bqimadi\b", "qilmadi"),
    (r"\bobkel\b", "olib kel"),
    (r"\bobket\b", "olib ket"),
    (r"\bbervordi\b", "berib yubordi"),
    (r"\bqivordi\b", "qilib yubordi"),
    (r"\bketvordi\b", "ketib qoldi"),
]

# Orthoepic adaptation for loanwords and specific pronunciation corrections
_ORTHOEPY_ANTI_REDUCTION = [
    (r"\bal\s+geb\s+ra\b", "algebra"),
    (r"\balgorismus\b", "algorizmus"),
    (r"\bdokumentatsiya([a-z']*)", r"dokumentatsiya\1"),
    (r"\bkompyuter([a-z']*)", r"kompyuter\1"),
]

# Regressive nasal & voice assimilation in authentic Uzbek speech
_ASSIMILATIONS = [
    (r"\bshanba\b", "shamba"),
    (r"\bmanba\b", "mamba"),
    (r"\btanbur\b", "tambur"),
    (r"\byonbosh\b", "yombosh"),
    (r"\btuzsiz\b", "tussiz"),
    (r"\byuzsiz\b", "yussiz"),
    (r"\baytgan\b", "aytkan"),
    (r"\bketgan\b", "ketkan"),
    (r"\bochgan\b", "ochkan"),
    (r"\byutgan\b", "yutkan"),
    (r"\bkechgan\b", "kechkan"),
]


def _match_case(template: str, text: str) -> str:
    """Preserves capitalization pattern of template in replacement text."""
    if not template or not text:
        return text
    if template.isupper():
        return text.upper()
    if template[0].isupper():
        return text[0].upper() + text[1:]
    return text.lower()


class UzbekNormalizer:
    """Complete text normalizer for authentic Uzbek speech synthesis."""

    @staticmethod
    def canonicalize_apostrophes(text: str) -> str:
        """Unifies all apostrophes and single quotes into canonical ASCII apostrophe (')."""
        if not text:
            return ""
        text = text.translate(_APOS_VARIANTS)
        text = re.sub(r"['`′’‘ʻʼ]{2,}", "'", text)
        return text

    @staticmethod
    def cyrillic_to_latin(text: str) -> str:
        """
        Converts Uzbek Cyrillic text to Latin following official state orthography rules.
        Includes context-aware handling of 'Е/е' (Ye/ye vs E/e) and 'Ц/ц' (S/s vs Ts/ts).
        """
        if not text:
            return ""
        res: List[str] = []
        n = len(text)

        simple_map = {
            "а": "a", "б": "b", "в": "v", "г": "g", "д": "d", "ж": "j", "з": "z",
            "и": "i", "й": "y", "к": "k", "қ": "q", "л": "l", "м": "m", "н": "n",
            "о": "o", "п": "p", "р": "r", "с": "s", "т": "t", "у": "u", "ф": "f",
            "х": "x", "ҳ": "h", "э": "e",
        }

        for i, ch in enumerate(text):
            low = ch.lower()
            is_upper = ch.isupper()
            prev_ch = text[i - 1] if i > 0 else ""
            next_ch = text[i + 1] if i + 1 < n else ""

            all_caps_ctx = is_upper and (next_ch.isupper() or (not next_ch.isalpha() and prev_ch.isupper()))

            if low == "е":
                is_word_start = i == 0 or prev_ch.isspace() or prev_ch in "-—_\"'`«»([{‘“"
                is_after_vowel = prev_ch.lower() in _CYR_VOWELS or prev_ch.lower() in set("aeiouo'y")
                if is_word_start or is_after_vowel:
                    rep = "Ye" if is_upper else "ye"
                    if all_caps_ctx:
                        rep = "YE"
                else:
                    rep = "E" if is_upper else "e"
            elif low == "ц":
                is_word_start = i == 0 or prev_ch.isspace() or prev_ch in "-—_\"'`«»([{‘“"
                if is_word_start:
                    rep = "S" if is_upper else "s"
                elif prev_ch.lower() in ("к", "k"):
                    rep = "S" if is_upper else "s"
                else:
                    rep = "Ts" if is_upper else "ts"
                    if all_caps_ctx:
                        rep = "TS"
            elif low == "ё":
                rep = "Yo" if is_upper else "yo"
                if all_caps_ctx:
                    rep = "YO"
            elif low == "ю":
                rep = "Yu" if is_upper else "yu"
                if all_caps_ctx:
                    rep = "YU"
            elif low == "я":
                rep = "Ya" if is_upper else "ya"
                if all_caps_ctx:
                    rep = "YA"
            elif low == "ў":
                rep = "O'" if is_upper else "o'"
            elif low == "ғ":
                rep = "G'" if is_upper else "g'"
            elif low in ("ш", "щ"):
                rep = "Sh" if is_upper else "sh"
                if all_caps_ctx:
                    rep = "SH"
            elif low == "ч":
                rep = "Ch" if is_upper else "ch"
                if all_caps_ctx:
                    rep = "CH"
            elif low == "ъ":
                if prev_ch.lower() in ("ў", "ғ"):
                    rep = ""
                else:
                    rep = APOSTROPHE
            elif low == "ь":
                rep = ""
            elif low in simple_map:
                mapped = simple_map[low]
                rep = mapped.upper() if is_upper else mapped
            else:
                rep = ch
            res.append(rep)

        return "".join(res)

    @staticmethod
    def int_to_words(n: int) -> str:
        """Converts an integer to full Uzbek spoken words."""
        if n == 0:
            return "nol"
        if n < 0:
            return "minus " + UzbekNormalizer.int_to_words(-n)

        parts: List[str] = []
        for val, name in _SCALES:
            if n >= val:
                count = n // val
                n %= val
                if val == 100:
                    if count == 1:
                        parts.append("bir yuz")
                    else:
                        parts.append(UzbekNormalizer.int_to_words(count) + " yuz")
                elif val == 1000:
                    if count == 1:
                        parts.append("ming")
                    else:
                        parts.append(UzbekNormalizer.int_to_words(count) + " ming")
                else:
                    lead = UzbekNormalizer.int_to_words(count)
                    parts.append(lead + " " + name)

        if n >= 20:
            parts.append(_TENS[n // 10])
            n %= 10
        elif n >= 10:
            parts.append(_TENS[1])
            n -= 10

        if 0 < n < 10:
            parts.append(_ONES[n])

        return " ".join(p for p in parts if p).strip()

    @staticmethod
    def ordinal_words(n: int) -> str:
        """Converts an integer to an ordinal numeral in Uzbek (e.g., 1 -> birinchi)."""
        w = UzbekNormalizer.int_to_words(n).split()
        if not w:
            return "nolinchi"
        last = w[-1]
        w[-1] = _ORDINAL_MAP.get(last, last + "inchi")
        return " ".join(w)

    @staticmethod
    def expand_currencies(text: str) -> str:
        """Expands currency notations ($100, $1 200, 100$, 50€, 1000₽, so'm)."""
        num_pat = r"(?:\d{1,3}(?:[ \u00a0]\d{3})+|\d+)(?:[.,]\d+)?"
        text = re.sub(rf"\$({num_pat})", r"\1 dollar", text)
        text = re.sub(rf"€({num_pat})", r"\1 yevro", text)
        text = re.sub(rf"£({num_pat})", r"\1 funt", text)
        text = re.sub(rf"₽({num_pat})", r"\1 rubl", text)

        text = re.sub(rf"({num_pat})\s*[$]", r"\1 dollar", text)
        text = re.sub(rf"({num_pat})\s*[€]", r"\1 yevro", text)
        text = re.sub(rf"({num_pat})\s*[£]", r"\1 funt", text)
        text = re.sub(rf"({num_pat})\s*[₽]", r"\1 rubl", text)
        return text

    @staticmethod
    def expand_percentages(text: str) -> str:
        """Expands percentage notations (50%, %50, 12.5%)."""
        num_pat = r"(?:\d{1,3}(?:[ \u00a0]\d{3})+|\d+)(?:[.,]\d+)?"
        text = re.sub(
            rf"%({num_pat})",
            lambda m: f"{UzbekNormalizer.number_to_words(m.group(1))} foiz",
            text,
        )
        text = re.sub(
            rf"({num_pat})\s*%",
            lambda m: f"{UzbekNormalizer.number_to_words(m.group(1))} foiz",
            text,
        )
        return text

    @staticmethod
    def expand_fractions(text: str) -> str:
        """Expands common fractions: 1/2 -> yarim, 1/4 -> chorak, 3/4 -> uch taqsim to'rt."""
        text = re.sub(r"\b1/2\b", "yarim", text)
        text = re.sub(r"\b1/4\b", "chorak", text)
        text = re.sub(r"\b3/4\b", "uch taqsim to'rt", text)
        text = re.sub(
            r"\b(\d+)/(\d+)\b",
            lambda m: f"{UzbekNormalizer.int_to_words(int(m.group(1)))} taqsim {UzbekNormalizer.int_to_words(int(m.group(2)))}",
            text,
        )
        return text

    @staticmethod
    def expand_math_symbols(text: str) -> str:
        """Expands math symbols like +, =, x, №."""
        text = re.sub(r"(?<=\d)\s*\+\s*(?=\d)", " plyus ", text)
        text = re.sub(r"(?<=\d)\s*=\s*(?=\d)", " teng ", text)
        text = re.sub(r"(?<=\d)\s*[xX*×]\s*(?=\d)", " ko'paytirilgan ", text)
        text = re.sub(
            r"№\s*(\d+)",
            lambda m: f"{UzbekNormalizer.ordinal_words(int(m.group(1)))} raqamli",
            text,
        )
        text = re.sub(r"\b№\b", "raqamli", text)
        return text

    @staticmethod
    def expand_roman_numerals(text: str) -> str:
        """Expands Roman numerals (e.g., XXI asr -> yigirma birinchi asr)."""
        roman_map = {
            "I": 1, "II": 2, "III": 3, "IV": 4, "V": 5,
            "VI": 6, "VII": 7, "VIII": 8, "IX": 9, "X": 10,
            "XI": 11, "XII": 12, "XIII": 13, "XIV": 14, "XV": 15,
            "XVI": 16, "XVII": 17, "XVIII": 18, "XIX": 19, "XX": 20,
            "XXI": 21, "XXII": 22
        }
        pattern = r"\b(" + "|".join(sorted(roman_map.keys(), key=len, reverse=True)) + r")(?=[- ]?(?:asr|bob|sinf|qavat|mavsum|qism|jild|tartib|o'rin))\b"

        def repl(m):
            val = roman_map[m.group(1).upper()]
            return UzbekNormalizer.ordinal_words(val)

        return re.sub(pattern, repl, text, flags=re.IGNORECASE)

    @staticmethod
    def number_to_words(num_str: str) -> str:
        """Converts any decimal, negative, or integer string into spoken Uzbek words."""
        num_str = num_str.replace(" ", "").replace(" ", "").strip()
        sign = ""
        if num_str.startswith("-"):
            sign = "minus "
            num_str = num_str[1:]

        if re.fullmatch(r"\d+[.,]\d+", num_str):
            intp, frac = re.split(r"[.,]", num_str, 1)
            frac_words = " ".join(UzbekNormalizer.int_to_words(int(d)) for d in frac)
            return sign + UzbekNormalizer.int_to_words(int(intp)) + " butun " + frac_words
        if num_str.isdigit():
            return sign + UzbekNormalizer.int_to_words(int(num_str))
        return sign + num_str

    @staticmethod
    def expand_dates(text: str) -> str:
        """Expands dates in DD.MM.YYYY or DD-Month formats."""
        def repl(m):
            d, mo, y = int(m.group(1)), int(m.group(2)), int(m.group(3))
            mo_name = _MONTHS[mo] if 1 <= mo <= 12 else UzbekNormalizer.int_to_words(mo)
            d_word = UzbekNormalizer.number_to_words(str(d))
            y_word = UzbekNormalizer.number_to_words(str(y))
            return f"{d_word} {mo_name} {y_word}"

        text = re.sub(r"\b(\d{1,2})[.\-/](\d{1,2})[.\-/](\d{4})\b", repl, text)

        # Date with month name: 15-martda -> o'n beshinchi martda
        def repl_named(m):
            d = int(m.group(1))
            sep = m.group(2)
            mo_name = m.group(3)
            suffix = m.group(4) or ""
            d_ord = UzbekNormalizer.ordinal_words(d)
            return f"{d_ord} {mo_name}{suffix}"

        months_pat = "|".join(_MONTHS[1:])
        text = re.sub(
            r"\b(\d{1,2})([- ])(" + months_pat + r")([a-z']*)\b",
            repl_named,
            text,
            flags=re.IGNORECASE,
        )
        return text

    @staticmethod
    def expand_time(text: str) -> str:
        """Expands HH:MM into spoken Uzbek time."""
        def repl(m):
            h, mn = int(m.group(1)), int(m.group(2))
            h_word = UzbekNormalizer.number_to_words(str(h))
            if mn == 0:
                return h_word
            mn_word = ("nol " + UzbekNormalizer.number_to_words(str(mn))) if mn < 10 else UzbekNormalizer.number_to_words(str(mn))
            return f"{h_word} {mn_word}"

        return re.sub(r"\b(\d{1,2}):(\d{2})\b", repl, text)

    @staticmethod
    def expand_ordinals_and_suffixes(text: str) -> str:
        """Expands ordinals and case-suffixed numbers (1-chi, 2024-yilda, 1-o'rin)."""
        text = re.sub(
            r"\b(\d+)[-‐-―]?(?:inchi|nchi|chi)\b",
            lambda m: UzbekNormalizer.ordinal_words(int(m.group(1))),
            text,
            flags=re.IGNORECASE,
        )

        def repl_year_suffix(m):
            num = int(m.group(1))
            suffix = m.group(2)
            return f"{UzbekNormalizer.ordinal_words(num)} {suffix}"

        text = re.sub(
            r"\b(\d{4})[-](yil[a-z']*)\b",
            repl_year_suffix,
            text,
            flags=re.IGNORECASE,
        )

        text = re.sub(
            r"\b(\d+)-(?=[A-Za-zʻ'])",
            lambda m: UzbekNormalizer.ordinal_words(int(m.group(1))) + " ",
            text,
        )

        text = re.sub(r"\b(\d+)\s+ta\b", r"\1ta", text)
        return text

    @staticmethod
    def expand_abbreviations(text: str) -> str:
        """Expands standard abbreviations and unit symbols."""
        text = re.sub(r"\bva\s+h\.?k\.?(?!\w)", "va hokazo", text, flags=re.IGNORECASE)
        text = re.sub(r"\bva\s+b\.?(?!\w)", "va boshqalar", text, flags=re.IGNORECASE)
        text = re.sub(r"\bmas[.:](?!\w)", "masalan", text, flags=re.IGNORECASE)

        keys = sorted((re.escape(k) for k in _ABBREVIATIONS if k.isalnum()), key=len, reverse=True)
        if keys:
            pattern = r"\b(" + "|".join(keys) + r")\b"
            text = re.sub(
                pattern,
                lambda m: _ABBREVIATIONS.get(m.group(0).lower(), m.group(0)),
                text,
                flags=re.IGNORECASE,
            )
        return text

    @staticmethod
    def expand_colloquial(text: str) -> str:
        """Normalizes informal spoken contractions into literary Uzbek."""
        for pattern, replacement in _COLLOQUIAL_MAP:
            text = re.sub(
                pattern,
                lambda m, r=replacement: _match_case(m.group(0), r),
                text,
                flags=re.IGNORECASE,
            )
        return text

    @staticmethod
    def expand_all_numbers(text: str) -> str:
        """Expands any remaining raw digits into Uzbek spoken words."""
        text = re.sub(r"(?<=\d)[  ](?=\d{3}\b)", "", text)
        return re.sub(
            r"\d+[.,]\d+|\d+",
            lambda m: UzbekNormalizer.number_to_words(m.group(0)),
            text,
        )

    @staticmethod
    def apply_orthoepy(text: str) -> str:
        """
        Applies phonetic anti-reduction and assimilation to ensure that
        multilingual neural TTS models (e.g. CosyVoice2 / Navoiy-TTS)
        produce 100% authentic Uzbek pronunciation without Russian akanye/reduction.
        """
        # 1. Anti-reduction for words with 'ov' (e.g., halovat -> halo-vat)
        for pattern, replacement in _ORTHOEPY_ANTI_REDUCTION:
            def repl_anti(m, r=replacement):
                res = m.expand(r)
                return _match_case(m.group(0), res)
            text = re.sub(pattern, repl_anti, text, flags=re.IGNORECASE)

        # 2. Authentic phonetic assimilation
        for pattern, replacement in _ASSIMILATIONS:
            def repl_assim(m, r=replacement):
                return _match_case(m.group(0), r)
            text = re.sub(pattern, repl_assim, text, flags=re.IGNORECASE)

        return text

    @staticmethod
    def sanitize_speech_punctuation(text: str) -> str:
        """
        Cleans speech-disruptive quotes and dashes for neural TTS.
        Removes guillemets and quotation marks that break BPE subword tokenization.
        Converts em-dashes and en-dashes to comma pauses.
        """
        if not text:
            return ""
        # Replace em-dashes and en-dashes with commas or spaces
        text = re.sub(r"[\u2014\u2013—–]+", ", ", text)
        # Remove quotation marks and guillemets
        text = re.sub(r"[«»“”\"„]", "", text)
        return text

    @classmethod
    def normalize(cls, text: str, mode: str = "infer", to_lower: bool = False) -> str:
        """
        Main entrypoint for Uzbek text normalization.
        mode='infer': Full production expansion (dates, times, currencies, numbers, orthoepy).
        mode='train': Conservative normalization (Cyrillic -> Latin, apostrophes, safety).
        """
        if not text:
            return ""

        # Step 0: Sanitize disruptive punctuation (quotes and dashes)
        text = cls.sanitize_speech_punctuation(text)

        # Step 1: Unicode normalization (NFC)
        text = unicodedata.normalize("NFC", text)

        # Step 2: Canonicalize all apostrophes
        text = cls.canonicalize_apostrophes(text)

        # Step 3: Transliterate Cyrillic to Latin with full context
        text = cls.cyrillic_to_latin(text)

        if mode == "infer":
            # Step 4: Expand colloquial forms
            text = cls.expand_colloquial(text)
            # Step 5: Expand currencies, percentages, fractions, symbols
            text = cls.expand_currencies(text)
            text = cls.expand_percentages(text)
            text = cls.expand_fractions(text)
            text = cls.expand_math_symbols(text)
            text = cls.expand_dates(text)
            text = cls.expand_time(text)
            text = cls.expand_roman_numerals(text)
            text = cls.expand_ordinals_and_suffixes(text)
            text = cls.expand_abbreviations(text)
            text = cls.expand_all_numbers(text)

            # Step 6: Apply Uzbek Orthoepy and Anti-Reduction
            text = cls.apply_orthoepy(text)
        else:
            if any(c.isdigit() for c in text):
                text = cls.expand_dates(text)
                text = cls.expand_ordinals_and_suffixes(text)
                text = cls.expand_all_numbers(text)

        # Clean non-printable characters
        text = "".join(c for c in text if unicodedata.category(c)[0] != "C" or c in "\n\t")
        # Clean redundant whitespaces
        text = re.sub(r"[ \t]+", " ", text).strip()

        return text.lower() if to_lower else text


# Module-level alias for drop-in compatibility with uztts.normalize
def normalize(text: str, mode: str = "infer", to_lower: bool = False) -> str:
    return UzbekNormalizer.normalize(text, mode=mode, to_lower=to_lower)


def canonicalize_apostrophes(text: str) -> str:
    return UzbekNormalizer.canonicalize_apostrophes(text)


def cyrillic_to_latin(text: str) -> str:
    return UzbekNormalizer.cyrillic_to_latin(text)


def number_to_words(num_str: str) -> str:
    return UzbekNormalizer.number_to_words(num_str)


# --- Latin -> Cyrillic (on-screen text; TTS keeps reading Latin) ---------------------------
_L2C_SINGLE = {
    "a": "а", "b": "б", "c": "ц", "d": "д", "f": "ф", "g": "г", "h": "ҳ", "i": "и", "j": "ж",
    "k": "к", "l": "л", "m": "м", "n": "н", "o": "о", "p": "п", "q": "қ", "r": "р", "s": "с",
    "t": "т", "u": "у", "v": "в", "w": "в", "x": "х", "y": "й", "z": "з",
}
# Order matters: longest / most specific first. Values are lowercase Cyrillic.
_L2C_MULTI = [
    ("ksiya", "кция"), ("tsiya", "ция"),  # infeksiya -> инфекция, konsultatsiya -> консультация
    ("yo'", "йў"), ("s'h", "сҳ"), ("o'", "ў"), ("g'", "ғ"),
    ("sh", "ш"), ("ch", "ч"),
    ("yo", "ё"), ("yu", "ю"), ("ya", "я"), ("ye", "е"),
]
_L2C_PROTECT = ("°C", "°F")
# Loanwords whose Cyrillic spelling keeps a soft sign the Latin script drops
_L2C_WORDS = {"ultratovush": "ультратовуш", "ultra": "ультра", "film": "фильм", "fevral": "февраль"}
_L2C_VOWELS = set("aeiouAEIOUўЎ")
_L2C_TOKEN_RE = re.compile(
    "|".join(re.escape(k) for k, _ in _L2C_MULTI) + r"|[A-Za-z]|'", re.IGNORECASE
)


def latin_to_cyrillic(text: str) -> str:
    """Uzbek Latin -> Uzbek Cyrillic, case-preserving (Title and ALL CAPS).

    `e` is `э` word-initially and after a vowel, otherwise `е`. The apostrophe between
    letters (tutuq belgisi) becomes `ъ`. `ksiya`/`tsiya` give the standard `кция`/`ция`.
    Unit symbols such as °C are kept as is.
    """
    if not text:
        return text
    t = re.sub(r"[ʻʼ‘’`´]", "'", text)
    keep: Dict[str, str] = {}
    for i, tok in enumerate(_L2C_PROTECT):
        if tok in t:
            key = f"\x00{i}\x00"
            keep[key] = tok
            t = t.replace(tok, key)

    def _word(m: "re.Match[str]") -> str:
        w = m.group(0)
        cyr = _L2C_WORDS[w.lower()]
        return cyr.upper() if w.isupper() and len(w) > 1 else (cyr.capitalize() if w[0].isupper() else cyr)

    t = re.sub(r"\b(" + "|".join(_L2C_WORDS) + r")\b", _word, t, flags=re.IGNORECASE)

    out: List[str] = []
    pos = 0
    multi = {k: v for k, v in _L2C_MULTI}
    for m in _L2C_TOKEN_RE.finditer(t):
        out.append(t[pos : m.start()])
        src = m.group(0)
        low = src.lower()
        prev = t[m.start() - 1] if m.start() > 0 else ""
        nxt = t[m.end()] if m.end() < len(t) else ""
        if src == "'":
            sign = "Ъ" if (prev.isupper() and nxt.isupper()) else "ъ"
            out.append(sign if prev.isalpha() and nxt.isalpha() else "'")
        else:
            if low in multi:
                cyr = multi[low]
            elif low == "e":
                cyr = "э" if (not prev.isalpha() or prev in _L2C_VOWELS) else "е"
            else:
                cyr = _L2C_SINGLE[low]
            # Case: ALL CAPS word -> upper; Capitalised first letter -> capitalise
            if src.isupper() and (len(src) > 1 or (nxt.isupper() or prev.isupper())):
                cyr = cyr.upper()
            elif src[0].isupper():
                cyr = cyr[0].upper() + cyr[1:]
            out.append(cyr)
        pos = m.end()
    out.append(t[pos:])
    res = "".join(out)
    for key, tok in keep.items():
        res = res.replace(key, tok)
    return res


if __name__ == "__main__":
    test_cases = [
        "Rejalaringizni asrang, halovatingizni asrang.",
        "Ер юзи ва Етти карра етти.",
        "16.07.2026 soat 14:30",
        "5.5 km",
        "Manzilgacha 5.5 km qoldi, narxi $100 yoki 1 200 000 so'm.",
        "O'quvchilar soni 50% ga oshdi, XXI asr bo'yicha №1 maktab.",
        "Бухоро шаҳрига xush kelibsiz. Shanba kuni uchrashamiz.",
        "Davomat va mahorat har bir ishda kerak.",
        "U bugun darsga kelvotti, ammo kitobini obkemadi.",
    ]
    print("=" * 60)
    print("🇺🇿 Uzbek Normalizer & Orthoepy Test:")
    print("=" * 60)
    for t in test_cases:
        norm = normalize(t)
        print(f"INPUT : {t}")
        print(f"OUTPUT: {norm}")
        print("-" * 60)
