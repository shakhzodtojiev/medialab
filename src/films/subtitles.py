"""The subtitle file of a long video (YouTube's CC, `<title>.srt`): the spoken words, cut into cues people can read.

A long video carries no subtitles in its picture; the viewer turns these on. A cue is at most two lines, ends where a
sentence or a clause ends, stays inside one shot, and is on the screen from its first word until it can be read. The
limits are the ones broadcasters and streaming services use: 42 characters a line, about 17 characters a second, 1.2 to 7
seconds, a short gap between two cues.
"""
from __future__ import annotations

import re

from src.films.captions import latin_screen, to_cyr

MAX_LINE = 42                # characters in a line, two lines at most
CPS = 17                     # characters a second a viewer reads at ease
MIN_SEC, MAX_SEC = 1.2, 7.0
GAP = 0.08                   # between two cues, so the change is seen
EARLY, LINGER = 0.05, 0.3    # on the screen just before the first word, and a little after the last
CLOSE = 0.5                  # a shorter blank than this would only flicker: the cue stays until the next one

_ENDS, _PAUSES = ".?!…", ",;:—"


def _both(words: str) -> set[str]:
    """The words as a Latin and as a Cyrillic project writes them."""
    return {screen(w) for w in words.split() for screen in (latin_screen, to_cyr)}


_LEANS = _both("bilan uchun kabi ham esa deb kerak mumkin emas")  # they belong to the word before them
_LINKS = _both("va yoki lekin ammo balki")  # they begin the next part
_HOLDS = _both("siydik bir ikki uch to'rt besh olti yetti sakkiz to'qqiz o'n yigirma o'ttiz qirq ellik oltmish yetmish sakson "
                 "to'qson yuz ming million yarim har")  # «siydik yo'li», a number and what it counts: they belong to the next word
_VERB = re.compile(r"[iaиа][bб] (?:qol|ket|tur|ol|chiq|ber|yubor|o‘t|kel|қол|кет|тур|ол|чиқ|бер|юбор|ўт|кел)")  # one verb in two words
_WHOLE = re.compile(r"(?<!^may)(?:da|dan|ga|ni|ib|lar)$|(?<!^май)(?:да|дан|га|ни|иб|лар)$")  # a noun with its case ends a part


def _tear(before: str, after: str) -> float:
    """How much a break between two words hurts: nothing after a sentence, most inside a number and before a word that
    leans on the last one."""
    if before[-1] in _ENDS:
        return 0.0
    if before[-1] in _PAUSES:
        return 3.0
    a, b = before.lower(), after.strip(_ENDS + _PAUSES).lower()
    if b in _LEANS or a in _LINKS or a in _HOLDS or _VERB.search(f"{a[-2:]} {b}"):
        return 14.0
    return 4.0 if b in _LINKS else 5.5 if _WHOLE.search(a) else 7.5


def _rows(words: list[str]) -> tuple[float, str] | None:
    """The words in one line, or in two of nearly the same length; None when they do not fit."""
    text = " ".join(words)
    if len(text) <= MAX_LINE or len(words) == 1:
        return 0.0, text
    best = None
    for k in range(1, len(words)):
        a, b = " ".join(words[:k]), " ".join(words[k:])
        if max(len(a), len(b)) <= MAX_LINE:
            cost = _tear(words[k - 1], words[k]) + abs(len(a) - len(b)) * 0.2
            if best is None or cost < best[0]:
                best = cost, f"{a}\n{b}"
    return best


def _split(words: list[dict]) -> list[tuple[list[dict], str]]:
    """One line of the script -> its cues: the fewest that read well (a small search, a line is short). A sentence begins
    a line, best of all a cue."""
    n = len(words)
    best: list[tuple[float, list]] = [(0.0, [])] + [(float("inf"), [])] * n
    for j in range(1, n + 1):
        for i in range(j - 1, -1, -1):
            part = words[i:j]
            rows, sec = _rows([w["w"] for w in part]), part[-1]["e"] - part[0]["s"]
            if rows is None or (sec > MAX_SEC and len(part) > 1):
                break
            inside = sum(w["w"][-1] in _ENDS for w in part[:-1]) - (rows[1].split("\n")[0][-1] in _ENDS and "\n" in rows[1])
            silence = max([b["s"] - a["e"] for a, b in zip(part, part[1:])], default=0.0)
            cost = (best[i][0] + 3 + rows[0] * 0.5 + inside * 5 + (_tear(part[-1]["w"], words[j]["w"]) if j < n else 0)
                    + max(0.0, MIN_SEC - sec) * 5 + max(0.0, silence - CLOSE) * 6)  # nothing is read long before it is said
            if cost < best[j][0]:
                best[j] = cost, best[i][1] + [(part, rows[1])]
    return best[n][1]


def cues(lines: list[dict], total: float) -> list[dict]:
    """`lines` = [{"words": [{"w", "s", "e"}, ...] on the video's clock, "who": a filmed speaker's name or None}, ...] in
    playing order -> [{"start", "end", "text"}, ...]. A speaker is named once, when they begin."""
    parts, before = [], None
    for line in lines:
        words, who = [dict(w) for w in line["words"]], line.get("who")
        if words and who and who != before:
            words[0]["w"] = f"{who}: {words[0]['w']}"
        before = who
        parts += _split(words)
    out: list[dict] = []
    for i, (words, text) in enumerate(parts):
        start = max(0.0, words[0]["s"] - EARLY, out[-1]["end"] + GAP if out else 0.0)
        limit = parts[i + 1][0][0]["s"] - EARLY - GAP if i + 1 < len(parts) else total
        end = max(words[-1]["e"] + LINGER, start + max(MIN_SEC, len(text) / CPS))
        end = min(limit if limit - end < CLOSE else end, max(words[-1]["e"], start + MAX_SEC))
        out.append({"start": round(start, 3), "end": round(max(end, start + 0.2), 3), "text": text})
    return out
