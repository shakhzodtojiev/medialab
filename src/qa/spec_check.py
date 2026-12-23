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


def title_problems(title: str) -> list[str]:
    """A title is the topic alone (owner, 2026-12-24: «Buyrak toshi va siydik rangi», never « — qancha suv ichish kerak»
    after it). The same title names the folder, the files and the upload."""
    if not title:
        return ["needs a title"]
    bad = []
    if re.search(r"[:/|]|\s[—–-]\s", title):
        bad.append("write the topic alone: no ':', '/' or '|', nothing added after a dash")
    if len(title) > TITLE_MAX:
        bad.append(f"{len(title)} characters, at most {TITLE_MAX}")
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
