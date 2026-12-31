"""Uzbek texts for the screen: the narration's Latin in the project's script, and a Short's captions.

The narration is always written in Latin with ' for every mark. On screen a Latin project shows o‘ g‘ and ’, a Cyrillic
one Cyrillic. Captions come in pages of two or three words that end with the clause; each word has its own start and end,
estimated from its syllables (silent draft) or taken from the voice (src/voice/forced_align.py).
"""
from __future__ import annotations

import re

MAX_WORDS, MAX_CHARS = 3, 20  # one caption page
SHOWN_EARLY = 0.06            # a page is on the screen just before its first word
STANDS = 0.5                  # seconds a page should stand; shorter ones only flash

_KEEP = re.compile(r"https?://\S+|\S+@\S+|\b[\w-]+\.uz\b|\b[IVX]+\b(?= ·)|\+?\d[\d -]{6,}\d")
_BRANDS = [
    (re.compile(r"\b(?:Xolep|HoLEP)\s*\((?:HoLEP|Xolep)\)"), "ХОЛЕП"), (re.compile(r"\b(?:Milep|MiLEP)\s*\((?:MiLEP|Milep)\)"), "МИЛЕП"),
    (re.compile(r"\b(?:HoLEP|Xolep|XoLEP)\b"), "ХОЛЕП"), (re.compile(r"\b(?:MiLEP|Milep)\b"), "МИЛЕП"),
    (re.compile(r"\bYouTube(?:'ga)?\b"), "Ютуб"), (re.compile(r"\bUzbekistan\b"), "Ўзбекистон"),
    (re.compile(r"\b[JY]ena\b"), "Йена"), (re.compile(r"\bSurgical\b"), "Сержикал"),  # letter by letter «Жена» is another word
]
_FIX = [("онсултац", "онсультац"), ("ОНСУЛТАЦ", "ОНСУЛЬТАЦ"), ("голмий", "гольмий"), ("Голмий", "Гольмий"), ("пелсин", "пельсин")]


def to_cyr(text: str) -> str:
    """Uzbek Latin -> Cyrillic for the owner's texts. Keeps URLs, e-mails, phone numbers and chapter numerals (I, II…)
    as they are; HoLEP/MiLEP (and "Xolep (HoLEP)") become ХОЛЕП/МИЛЕП like on screen. Text already in Cyrillic is unchanged."""
    from src.voice.uzbek_normalizer import latin_to_cyrillic

    keep: list[str] = []

    def hold(v: str) -> str:
        keep.append(v)
        return f"\x00{len(keep) - 1}\x00"

    t = text
    for rx, cyr in _BRANDS:
        t = rx.sub(lambda m, c=cyr: hold(c + ("га" if m.group(0).endswith("'ga") else "")), t)
    t = _KEEP.sub(lambda m: hold(m.group(0)), t)
    t = latin_to_cyrillic(t)
    for a, b in _FIX:
        t = t.replace(a, b)
    return re.sub("\x00(\\d+)\x00", lambda m: keep[int(m.group(1))], t)


def latin_screen(text: str) -> str:
    """Narration Latin -> on-screen Latin: o‘ g‘ with U+2018, the tutuq belgisi as ’."""
    return re.sub(r"(?<=[oOgG])'", "‘", text).replace("'", "’")


def estimated_words(text: str, t0: float, t1: float, latin: bool) -> list[dict]:
    """A line's words spread over its speech [t0, t1] by their syllables (no voice yet)."""
    from src.voice.uzbek_asr import count_syllables

    screen = latin_screen if latin else to_cyr
    said: list[str] = []
    for w in text.split():  # a dash stays with the word before it, like in forced_align
        if re.search(r"\w", w) or not said:
            said.append(w)
        else:
            said[-1] += f" {w}"
    weights = [max(1, count_syllables(w)) + 0.4 for w in said]
    out, acc = [], 0.0
    for w, weight in zip(said, weights):
        a = t0 + (t1 - t0) * acc / sum(weights)
        acc += weight
        out.append({"w": screen(w), "s": round(a, 3), "e": round(t0 + (t1 - t0) * acc / sum(weights) - 0.04, 3)})
    return out


def aligned_words(words: list, at: float, latin: bool) -> list[dict]:
    """A take's words (forced_align.Word, seconds inside the take) on the video's clock; the take starts at `at`."""
    screen = latin_screen if latin else to_cyr
    return [{"w": screen(w.text), "s": round(at + w.start, 3), "e": round(at + w.end, 3)} for w in words]


def pages(words: list[dict]) -> list[dict]:
    """Caption pages of up to MAX_WORDS words / MAX_CHARS characters; a sentence or clause end closes a page, and a
    clause is split evenly (2 + 2, not 3 + 1) so no word hangs alone."""
    chars = lambda p: sum(len(x["w"]) + 1 for x in p) - 1  # noqa: E731
    clauses, cur = [], []
    for w in words:
        cur.append(w)
        if w["w"][-1] in ".?!:;,—":
            clauses.append(cur)
            cur = []
    if cur:
        clauses.append(cur)
    out = []
    for cl in clauses:  # fewest pages, then no lone words, none that flash by, then even pages (a small search: clauses are short)
        n = len(cl)
        best: list[tuple[float, list[int]]] = [(0.0, [])] + [(float("inf"), [])] * n
        for j in range(1, n + 1):
            for i in range(max(0, j - MAX_WORDS), j):
                page = cl[i:j]
                splits_name = i and cl[i - 1]["w"] in ("Янги", "Yangi") and cl[i]["w"].startswith(("Замон", "Zamon"))
                if (len(page) > 1 and chars(page) > MAX_CHARS) or splits_name:
                    continue
                stands = (cl[j]["s"] if j < n else page[-1]["e"]) - page[0]["s"]
                cost = best[i][0] + 10 + (6 if len(page) == 1 and n > 1 else 0) + abs(chars(page) - 14) * 0.15 + max(0.0, STANDS - stands) * 20
                if cost < best[j][0]:
                    best[j] = (cost, best[i][1] + [i])
        cuts = best[n][1] + [n]
        out += [cl[cuts[k]:cuts[k + 1]] for k in range(len(cuts) - 1)]
    return [{"start": round(max(0.0, p[0]["s"] - SHOWN_EARLY), 3), "end": p[-1]["e"], "words": p} for p in out]
