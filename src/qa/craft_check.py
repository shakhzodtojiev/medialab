"""The craft rules of the video skills that a program can watch, on every video before credits or render time are spent.

The skills (motion design, Remotion's markup, captions, sound and map guides, short-form research; the whole list and
what a person still looks at is in .claude/skills/medialab-video/SKILL.md) ask for a first frame with an object, one
thing at a time, pictures that change, exact numbers with sources and text that can be read. The engine keeps most of
the rest by itself (easing, entrances, cuts, sound, safe areas, fitted type). The limits come from the worked examples
in templates/ and the approved kidney film.
"""
from __future__ import annotations

import re
from typing import Iterator

SYL_RATE = 5.75              # the narration's tempo, syllables a second (src/films/docfilm.py)
MAX_SPEECH = {False: 10.0, True: 8.0}   # seconds of one sentence: YouTube video, Short
MAX_TITLE = {False: 60, True: 45}       # characters of a scene's title
MAX_WORD_SCENES = {False: 3, True: 2}   # scenes in a row that only say something
MAX_READ = 6.0               # words on the screen a second
MAX_SHORT = 60.0             # seconds
MIN_HOLD = {False: 0.9, True: 0.7}      # seconds the last part of a scene stands before the cut (about a second)
LANDS = 0.6                  # seconds a part needs to come in (useBeat.go, studio/src/docfilm/scenes/ui.tsx)

WORD_SCENES = {"say", "myth", "recap", "part", "outro", "question", "chapter", "titleTimeline", "laserWrite"}
NEEDS_ART = {"open", "big", "mistake"}  # at the start these show an object only when they are given one
_EMOJI = re.compile("[\U0001F000-\U0001FAFF\u2600-\u26FF\uFE0F]")
_NOT_READ = {"kind", "icon", "tone", "c", "color", "id", "win", "geo", "at", "k", "mode", "stage", "time", "status", "num", "hiColor", "layer", "who", "clip", "side", "to", "wall",
             "art"}  # an illustration is looked at, not read

_PATIENT = {"Bemor", "Бемор"}


def _texts(value: object, key: str = "") -> Iterator[str]:
    """What the viewer reads in a scene: its texts without names of icons, colours, tones."""
    if key in _NOT_READ:
        return
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for k, v in value.items():
            yield from _texts(v, k)
    elif isinstance(value, list):
        for v in value:
            yield from _texts(v)


def _measures(value: object, key: str = "") -> bool:
    """A number drawn as an amount (n, v, value), outside an illustration."""
    if isinstance(value, dict):
        return any(_measures(v, k) for k, v in value.items() if k != "art")
    if isinstance(value, list):
        return any(_measures(v) for v in value)
    return key in ("n", "v", "value") and isinstance(value, (int, float))


def _last_part(p: dict) -> float:
    """When the last part of a scene appears, as a share of the scene: `at`, else spread as `itemAt` does (scenes/ui.tsx)."""
    if isinstance(p.get("at"), list) and p["at"]:
        return max(p["at"])
    n = max((len(v) for v in p.values() if isinstance(v, list) and v and isinstance(v[0], (str, dict))), default=0)
    return 0.12 + (0.56 * (n - 1) / n if n > 1 else 0)


def _shows_object(s: dict) -> bool:
    p = s.get("p") or {}
    if s["kind"] == "duel":
        return any((p.get(side) or {}).get(k) for side in "ab" for k in ("art", "icon"))
    return bool(p.get("art")) or s["kind"] not in WORD_SCENES | NEEDS_ART


# What a machine or a translation writes and nobody says; more of them, and what to say instead, in the `uzbek-writing` skill
_EMPTY = re.compile(r"bugungi kunda|zamonaviy dunyoda|tasavvur qiling|muhim ahamiyat|rol o['‘]ynaydi|shuni ta['’]kidlash|"
                    r"mutaxassislarning fikricha|xulosa qilib aytganda|amalga oshiril", re.I)


def craft_problems(shots: list[dict], short: bool, sources: bool) -> list[str]:
    """What to fix in one video's shots, in the order they play; `sources`: the video names where its numbers come from."""
    from src.voice.uzbek_asr import count_syllables

    bad: list[str] = []
    if shots and not _shows_object(shots[0]):
        bad.append(f"{shots[0]['id']}: the first frame has no object: words alone do not stop anyone (give it `art`)")
    run, total = 0, 0.0
    for s in shots:
        p, sid, title = s.get("p") or {}, s["id"], (s.get("title") or "").replace("*", "")
        live = s.get("live")  # said by a filmed person: as long as they took
        speech = live["to"] - live["from"] if live else count_syllables(s.get("narration", "")) / SYL_RATE
        total += max(2.6, speech + 0.55)
        read = [title, *_texts(p)]
        run = run + 1 if s["kind"] in WORD_SCENES and not p.get("art") else 0
        if run == MAX_WORD_SCENES[short] + 1:
            bad.append(f"{sid}: {run} scenes of words in a row: show something in one of them")
        if speech > MAX_SPEECH[short]:
            bad.append(f"{sid}: {speech:.1f} seconds of speech on one scene, at most {MAX_SPEECH[short]:g}: split the sentence")
        if len(title) > MAX_TITLE[short]:
            bad.append(f"{sid}: a title of {len(title)} characters, at most {MAX_TITLE[short]}")
        words = sum(len(re.findall(r"\w+", t)) for t in read)
        if words > MAX_READ * max(2.6, speech + 0.8):
            bad.append(f"{sid}: {words} words on the screen for {max(2.6, speech + 0.8):.1f} seconds: nobody can read them")
        length = max(2.6, speech + (0.55 if short else 0.9))
        hold = length * (1 - _last_part(p)) - LANDS
        if hold < MIN_HOLD[short]:
            bad.append(f"{sid}: its last part stands {max(0, hold):.1f} s before the cut, at least {MIN_HOLD[short]:g}: fewer parts, or an earlier `at`")
        if m := _EMPTY.search(s.get("narration", "")):
            bad.append(f"{sid}: an empty phrase, «{m.group(0)}»: say the thing itself")
        if any(_EMOJI.search(t) for t in read):
            bad.append(f"{sid}: no emoji, use an icon or a drawing")
        own = live and s.get("who") in _PATIENT  # a patient tells about themself: nobody else is the source
        if not sources and not own and not s["kind"].startswith("clinic") and (any(re.search(r"\d", t) for t in read) or _measures(p)):
            bad.append(f"{sid}: a number on the screen, but the video names no sources (`sources`, or RESEARCH.md)")
    # a Short of real pictures alone (`full` footage): another clip, another person who speaks, or the endoscope's picture large, is another scene
    seen = lambda s, p: (s["kind"], p.get("clip"), s.get("who"), bool(p.get("view"))) if p.get("full") else s["kind"]  # noqa: E731
    kinds, want = {seen(s, s.get("p") or {}) for s in shots}, min(3 if short else 7, (len(shots) + 1) // 2)
    if len(kinds) < want:
        bad.append(f"{len(kinds)} kinds of scene in {len(shots)}, at least {want}: vary what the viewer sees")
    if short and total > MAX_SHORT:
        bad.append(f"{total:.0f} seconds, a Short is at most {MAX_SHORT:g}")
    return bad
