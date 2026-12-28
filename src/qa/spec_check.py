"""Checks on a video's texts before voice credits are spent or anything is published.

Titles are short and exact, and a project publishes in one script only (projects/<project>/project.json). These functions
look at what the viewer reads: titles, on-screen texts, covers and a Short's description. The voice text (always Latin),
ids and sources are not passed in.
"""
from __future__ import annotations

import re
from typing import Iterable, Iterator

from src.core.projects import Project

_CYRILLIC = re.compile(r"[\u0400-\u04FF]")
_LATIN_WORD = re.compile(r"[A-Za-z]{2,}")
_MIXED = re.compile(r"[A-Za-z][\u0400-\u04FF]|[\u0400-\u04FF][A-Za-z]")  # a look-alike letter inside a word
_SIGN = re.compile(r"[IVXLC]+|VS")  # Roman numerals and the versus sign are read in both scripts
_LINK = re.compile(r"https?://\S+|\S+@\S+|\b[\w-]+\.uz\b")
_SETTING = re.compile(r"[#a-z][\w./#%-]*", re.A)  # a parameter's value, not a text: left, artLeft, #c9a96e, x.json

HEADINGS = {True: ("SARLAVHA", "TAVSIF", "TEGLAR"), False: ("САРЛАВҲА", "ТАВСИФ", "ТЕГЛАР")}
TITLE_MAX = 50  # one line in Finder and on YouTube
DUB_TITLE_MAX = 100  # a dub carries the original's title, translated in full (owner, 2026-12-28); YouTube's own limit


def title_problems(title: str, limit: int = TITLE_MAX) -> list[str]:
    """A title is the topic alone (owner, 2026-12-24: «Buyrak toshi va siydik rangi», never « — qancha suv ichish kerak»
    after it). The same title names the folder, the files and the upload."""
    if not title:
        return ["needs a title"]
    bad = []
    if re.search(r"[:/|]|\s[—–-]\s", title):
        bad.append("write the topic alone: no ':', '/' or '|', nothing added after a dash")
    if len(title) > limit:
        bad.append(f"{len(title)} characters, at most {limit}")
    return bad


def screen_texts(value: object, place: str) -> Iterator[tuple[str, str]]:
    """Every string inside `value` (nested params) with its place, for script_problems."""
    if isinstance(value, str):
        yield place, value
    elif isinstance(value, dict):
        for k, v in value.items():
            yield from screen_texts(v, f"{place}.{k}")
    elif isinstance(value, list):
        for i, v in enumerate(value):
            yield from screen_texts(v, f"{place}[{i}]")


def script_problems(texts: Iterable[tuple[str, str]], project: Project) -> list[str]:
    """Texts in the wrong script. Latin project: any Cyrillic letter. Cyrillic project: a Latin word (Roman numerals,
    VS, links and one-word settings are fine) or a Latin look-alike inside a Cyrillic word."""
    bad = []
    for place, text in texts:
        if project.latin:
            wrong = _CYRILLIC.search(text)
        elif _SETTING.fullmatch(text):
            wrong = None
        else:
            seen = _LINK.sub(" ", text)
            wrong = _MIXED.search(seen) or any(not _SIGN.fullmatch(w) for w in _LATIN_WORD.findall(seen))
        if wrong:
            bad.append(f"{place}: {text!r} is not in {project.name}'s script ({project.script})")
    return bad


# The state's spelling rules (Cabinet of Ministers, 24.08.1995 No. 339, https://lex.uz/docs/1625271), where a program can be sure
_MARKS = ((re.compile(r"[oOgG]['ʻʼ’`´]"), "o‘ and g‘ are written with ‘ (U+2018)"),
          (re.compile(r"(?<![oOgG])(?<=[A-Za-z])['ʻʼ‘`´](?=[a-z])"), "the tutuq is ’ (U+2019)"))
_SPELLING = (
    (re.compile(r"[a-z‘’']kg(?:a|acha|an|ach|uncha|ina|udek)\b"), "after k the suffix is -ka, -kacha, -kan (rule 37)"),
    (re.compile(r"[a-z‘’']qg(?:a|acha|an|ach|uncha|ina|udek)\b"), "after q the suffix is -qa, -qacha, -qan (rule 37)"),
    (re.compile(r"[а-яўқғҳё]кг(?:а|ача|ан|ач|унча|ина|удек)\b"), "after к the suffix is -ка, -кача, -кан (rule 37)"),
    (re.compile(r"[а-яўқғҳё]қг(?:а|ача|ан|ач|унча|ина|удек)\b"), "after қ the suffix is -қа, -қача, -қан (rule 37)"),
    (re.compile(r"\b(?:1[5-9]|20)\d\d (?:yil|йил)"), "a year takes a hyphen: 2024-yil, 2024-йил (rule 56)"),
    (re.compile(r"\b[IVXLC]+-(?:asr|sinf|bob|аср|синф|боб)"), "no hyphen after a Roman numeral: XX asr (rule 56)"),
    (re.compile(r"\w (?:mi|ми)\b(?! )", re.I), "-mi is joined to its word: zararlimi (rule 55)"),
)


def spelling_problems(texts: Iterable[tuple[str, str]], screen: bool = True) -> list[str]:
    """Spelling mistakes that cannot be anything else. `screen=False`: the voice text, where any apostrophe will do."""
    rules = (*_MARKS, *_SPELLING) if screen else _SPELLING
    return [f"{place}: {text!r}: {why}" for place, text in texts for rule, why in rules if rule.search(_LINK.sub(" ", text))]


_NAME = re.compile(r"(?<![\w-])[A-ZА-ЯЎҚҒҲЁ]{3,5}(?![\w-])")  # an abbreviation read as a word: ТУР, TUR, УЗИ


def abbreviation_problems(shown: Iterable[tuple[str, str]], said: Iterable[tuple[str, str]]) -> list[str]:
    """An abbreviation of the screen (ТУР) written small in the narration: the voice says the same, but the subtitles take
    their words from there and showed «тур», which is another word (2026-12-29). A text all in capitals names nothing."""
    from src.films.captions import to_cyr  # Milep and HoLEP come out right by themselves
    from src.voice.uzbek_normalizer import cyrillic_to_latin

    names = {cyrillic_to_latin(n) for _, text in shown if re.search(r"[a-zа-яўқғҳё]", text) for n in _NAME.findall(text) if not _SIGN.fullmatch(n)}
    bad = []
    for place, text in said:
        words = [w.strip(".,?!:;«»\"") for w in text.split()]
        for before, w in zip(["", *words], words):
            if w.upper() in names and not to_cyr(w).isupper() and not before.endswith("ib"):  # «turib tur» is a verb
                bad.append(f"{place}: {w!r} is {w.upper()} on the screen: write it in capitals here too, the subtitles show it as it stands")
    return bad


def description_problems(text: str, title: str, project: Project) -> list[str]:
    """A Short's one description (YouTube and Instagram alike): its title, text and tags, no hashtags, one script."""
    head, body, tags = HEADINGS[project.latin]
    bad = []
    if not (text.startswith(f"{head}:\n") and f"\n{body}:\n" in text and f"\n{tags}:\n" in text):
        bad.append(f"needs the headings {head}:, {body}: and {tags}: in this order")
    elif text.split("\n")[1] != title:
        bad.append(f"its title must be {title!r}, the name of the folder and the files")
    if "#" in text:
        bad.append("no hashtags")
    return bad
