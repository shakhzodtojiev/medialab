"""DocFilm pipeline: one shots.json -> a checked, timed, voiced and QA'd video, long (YouTube, 1920 x 1080) or a Short
(1080 x 1920). Python never draws: it checks, times, voices, mixes and QA-gates; the kit in studio/src/docfilm/ draws
(scenes: SCENES.md, objects: CATALOG.md) in any of the 12 styles of studio/styles.json.

    uv run python -m src.films.docfilm check  <job>              # names, parameters, script, titles, clinic rules, craft rules, voice text
    uv run python -m src.films.docfilm timing <job>              # silent version: timing estimated from the syllables
    uv run python -m src.films.docfilm stills <job> [--k 0.5,0.9] [--only id,id]   # contact sheets
    uv run python -m src.films.docfilm render <job> [--final]    # 1080p draft / 4K final with its cover and text
    uv run python -m src.films.docfilm voice  <job> [--redo id,id]   # one take per line (credits), silent review comes first
    uv run python -m src.films.docfilm mix    <job>              # real timing from the takes, voice track
    uv run python -m src.films.docfilm cover  <job>              # the cover alone: a preview, later (again) in the finished video
    uv run python -m src.films.docfilm description <job>         # the upload's text alone (again)
    uv run python -m src.films.docfilm subtitles <job>           # a long video's subtitle file alone (again)
    uv run python -m src.films.docfilm clean  <job> [--finished] # drafts, stills, mix wavs; --finished: the whole job

Finished files: ~/Downloads/medialab/<project>/<title>/ for a film, <project>/shorts/<title>/ for a Short: video, cover
(<title>.jpg, embedded too) and text (<title>.txt); a film also gets its subtitles as a file for YouTube (<title>.srt),
never in its picture.

A video is ONLY `data/jobs/<job>/shots.json` (+ SCRIPT.md / RESEARCH.md for people); a new one starts as a copy of the
worked example in its style, templates/<youtube|shorts>/<style>/<style>.json. Its keys: name (= the folder), format
("youtube" default, or "short"), project (one of projects/: it decides the script and the clinic's branding), title,
style, shots, cover, description, tags, sources, chapters; optional fps (30), music ("score" = the channel's own score,
default of films; "style" = the style's track, default of Shorts; a file in studio/public; false), sfx (false = no
sounds), engine ("elevenlabs" default, or "voicelab"), voice (that engine's voice id; the clinic's projects default to
Farruh), endPill (a clinic Short's last line), timeline, logo. Each shot: id, kind, title, p, narration (Latin, numbers
in words), chapter, era; the rest is in SCENES.md. A line said by the same speaker on another service names its own
`engine` (and `voice`), e.g. to use up credits.

A filmed person may say a sentence themself: `live` {from, to, clip} in a shot = these seconds of the clip (its own `p.clip`
unless named) are heard instead of the narrator, `narration` = the very words, `who` = who speaks, named on the footage
when they begin. Their voice is cleaned on this computer (src/media/live_voice.py), costs nothing and is already heard in
the draft.

A film may bring Shorts cut from it: `shorts` [{name, title, shots: [ids], lines: [its own sentences], style, cover,
letters (default: the film's style), description, tags, endPill, zoom, override: {id: {zoom, dx, dy}}}]. `--short <name>[,<name>]` or `--short all` makes a
command work on them instead of the film; their film lines are not voiced twice.

Credit saving: every line is voiced once; unchanged lines are reused free, from any job; only lines the Uzbek ASR really
flags are re-voiced with --redo, and the better take is kept.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LETTERS = Path(__file__).with_name("captions.py")
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

STUDIO = ROOT / "studio"
WORK = ROOT / "data" / "jobs" / "remotion"
BRAND = STUDIO / "src" / "medkit" / "brand.ts"  # the clinic's contact text
from src.core.config import OUTPUT_DIR as OUTPUT, shown  # noqa: E402  ~/Downloads/medialab
from src.core.media_utils import AAC  # noqa: E402
from src.core.projects import get_project  # noqa: E402
from src.films import kit  # noqa: E402
from src.films.captions import aligned_words, estimated_words, latin_screen, pages, to_cyr  # noqa: E402
from src.qa.craft_check import SYL_RATE, craft_problems  # noqa: E402
from src.qa.spec_check import (  # noqa: E402
    HEADINGS, abbreviation_problems, description_problems, screen_texts, script_problems, spelling_problems, title_problems,
)

MIN_SHOT = 2.6
CHAPTER_HOLD = 1.0   # chapter cards breathe a little longer
LAST_HOLD = 1.2      # the last picture stays after the last word
CARD_HOLD = 2.6      # a Short's clinic card: time to read the phone number
COVER_SEC = 0.5      # a Short opens with its cover this long, so YouTube's and Instagram's cover pickers can find it
FARRUH = "9TwIsobDB8LwfbmaVTlt"  # ElevenLabs "Farruh - Confident", the clinic's voice
RENDER_FLAGS = ["--timeout=90000", "--gl=angle", "--disable-shared-memory-capture"]
TABS = {"draft": 4, "final": 3}  # measured on 8 GB: more tabs are slower, and at 4K a filmed picture may stay behind or be missing
# JPEG frames make a draft almost twice as quick (measured 2026-12-27: 39 ms a frame instead of 71). A final keeps PNG: JPEG dulls
# thin coloured lines (the red in the clinic's logo 238 -> 225).
FRAMES = {"draft": ["--image-format=jpeg", "--jpeg-quality=95"], "final": ["--image-format=png"]}
RESERVE = 300  # ElevenLabs credits `voice` keeps back for second takes
NAMED = 4.0  # seconds a filmed speaker's name stays at least


def pace(short: bool, first: bool) -> tuple[float, float]:
    """Seconds before and after a line: a film's picture settles before the voice, a Short speaks at once and runs tighter."""
    return (0.1 if first else 0.25, 0.3) if short else (0.35, 0.55)


def style_name(name: str) -> str:
    """A style of studio/styles.json; anything else stops with the list."""
    from src.remotion.styles import load_styles

    names = [st["name"] for st in load_styles()]
    if name not in names:
        raise SystemExit(f"[docfilm] unknown style {name!r}. Styles: {', '.join(names)}")
    return name


class Cut:
    """One finished video of a job: the job itself (a film or a Short), or a Short cut from the film's lines."""

    def __init__(self, job: Job, spec: dict, short: bool, name: str = ""):
        self.job, self.spec, self.short, self.name = job, spec, short, name
        self.title = spec["title"]  # the topic in a few words: names the folder, the files and the upload
        self.style = style_name(spec["style"]) if spec.get("style") else job.style
        # the titles of a film's Shorts are set in the film's typeface; captions, pages, colours and motion are their own (owner, 2026-12-25)
        self.letters = style_name(spec["letters"]) if spec.get("letters") else job.style if name else None
        self.comp, self.cover_comp = ("DocShort", "DocShortCover") if short else ("DocFilm", "DocCover")
        stem = f"short_{name}_" if name else ""
        self.props = job.public / f"{stem}props.json"
        self.props_rel = f"jobs/{job.name}/{stem}props.json"
        self.audio_rel = f"jobs/{job.name}/{stem}audio.m4a"
        self.work = job.work / "shorts" / name if name else job.work
        self.master = self.work / "final.mp4"  # a Short without its opening cover, kept until `clean`
        self.folder = (job.project.short_dir if short else job.project.film_dir)(self.title, OUTPUT)
        self.text = job.dir / "shorts" / f"{self.title}.txt"  # a Short's text written by hand (else made from its keys)

    def __str__(self) -> str:
        return f"{self.job.name}{f' / {self.name}' if self.name else ''}"

    def get(self, key: str, default=None):
        """A Short cut from a film falls back to the film for what the whole job shares."""
        return self.spec.get(key, self.job.data.get(key, default))

    @property
    def shots(self) -> list[dict]:
        """The shots in playing order, each framed for this video."""
        if not self.name:
            return [{k: v for k, v in s.items() if k != "shortOverride"} for s in self.job.shots]
        lines = {str(s["id"]): s for s in self.job.lines}
        return [{**{k: v for k, v in s.items() if k != "shortOverride"}, **self._framing(s)} for s in (lines[str(x)] for x in self.spec["shots"] if str(x) in lines)]

    def _framing(self, s: dict) -> dict:
        """What a film's line gets in one Short: the Short's `zoom` (film objects are 1600 px wide; never on the clinic
        card), then the line's own `shortOverride`, then the Short's `override` for it (later ones win)."""
        out = {"zoom": self.spec["zoom"]} if "zoom" in self.spec and s["kind"] != "clinicCall" else {}
        return {**out, **s.get("shortOverride", {}), **self.spec.get("override", {}).get(str(s["id"]), {})}


class Job:
    def __init__(self, name: str):
        self.name, self.dir = name, ROOT / "data" / "jobs" / name
        spec = self.dir / "shots.json"
        self.data = json.loads(spec.read_text(encoding="utf-8"))
        if self.data["name"] != name:
            raise SystemExit(f"[docfilm] {shown(spec)}: `name` is {self.data['name']!r}, its folder is {name!r}: make them the same")
        if self.data.get("format", "youtube") not in ("youtube", "short"):
            raise SystemExit(f"[docfilm] {shown(spec)}: `format` is \"youtube\" (a long video) or \"short\"")
        self.project = get_project(self.data.get("project"), shown(spec))
        if self.data.get("script", self.project.script) != self.project.script:
            raise SystemExit(f"[docfilm] {shown(spec)}: remove `script`, {self.project.name} is always {self.project.script}")
        self.latin, self.clinic = self.project.latin, self.project.clinic
        self.public = STUDIO / "public" / "jobs" / name
        self.work = WORK / name
        self.style = style_name(self.data.get("style", "golden"))
        self.engine = self.data.get("engine", "elevenlabs")
        # Farruh speaks for the clinic only; any other project (or engine) names its voice before `voice`
        self.voice_id = self.data.get("voice", FARRUH if self.clinic and self.engine == "elevenlabs" else None)
        self.audio = self._voice_dir(self.engine, self.voice_id)
        self.live = self.dir / "live"  # filmed people's own sentences (src/media/live_voice.py)
        # clinic end card in the film's own voice, shared by every film in that voice (no re-voicing)
        self.card = ROOT / "data" / "jobs" / "clinic_card" / "audio" / self.audio.name
        self.takes = self.dir / "takes.json"
        self.main = Cut(self, {"title": name, **self.data}, self.data.get("format") == "short")
        self.shorts = {r["name"]: Cut(self, r, True, r["name"]) for r in self.data.get("shorts", [])}

    @property
    def shots(self) -> list[dict]:
        return self.data["shots"]

    @property
    def lines(self) -> list[dict]:
        """Every voiced sentence: the video's shots, then its Shorts' own lines (a hook the film does not say)."""
        return self.shots + [ln for c in self.shorts.values() for ln in c.spec.get("lines", [])]

    def _voice_dir(self, engine: str, voice_id: str | None) -> Path:
        slug = "farruh" if voice_id == FARRUH else (voice_id or "unset").removeprefix("voice_")[:8]
        return self.dir / "audio" / f"{engine}_{slug}"

    def voice_of(self, sid: str) -> tuple[str, str | None]:
        """Who says a line: the job's engine and voice, unless the line names its own (`engine`, `voice`): the same speaker
        on another service, to use up its credits. The end card speaks as the job does."""
        line = next((s for s in self.lines if str(s["id"]) == sid), {})
        engine = line.get("engine", self.engine)
        if "voice" in line or engine == self.engine:
            return engine, line.get("voice", self.voice_id)
        return engine, FARRUH if self.clinic and engine == "elevenlabs" else None

    def take(self, sid: str) -> Path:
        """Where the voiced take of a line lies: each voice has its own folder."""
        return self._voice_dir(*self.voice_of(sid)) / f"{sid}.wav"

    @property
    def has_sources(self) -> bool:
        return bool(self.data.get("sources")) or (self.dir / "RESEARCH.md").exists()

    def cuts(self, names: str | None) -> list[Cut]:
        """What a command works on: the video itself, or its Shorts by name (`--short a,b` / `--short all`)."""
        if not names:
            return [self.main]
        if names == "all":
            return list(self.shorts.values())
        if missing := [n for n in names.split(",") if n not in self.shorts]:
            raise SystemExit(f"[docfilm] no Short {', '.join(missing)} in `shorts`: {', '.join(self.shorts) or 'none'}")
        return [self.shorts[n] for n in names.split(",")]


# ------------------------------------------------------------------ check

ORDINALS = {"birinchi": "I", "ikkinchi": "II", "uchinchi": "III", "to'rtinchi": "IV", "beshinchi": "V",
            "oltinchi": "VI", "yettinchi": "VII", "sakkizinchi": "VIII"}


def chapter_number_mismatches(shots: list) -> list:
    """A chapter card's numeral must equal the ordinal its narration says ("Birinchi usul…" -> "I").
    An intro chapter that is not one of the counted items gets no `num`."""
    bad = []
    for s in shots:
        if s["kind"] != "chapter":
            continue
        first = re.split(r"[\s,—:-]+", s["narration"].strip().lower(), maxsplit=1)[0]
        said, shown = ORDINALS.get(first), (s.get("p") or {}).get("num")
        if said and shown != said:
            bad.append((str(s["id"]), f"narration says '{first}' but the card shows '{shown}' (use num \"{said}\")"))
        elif not said and shown:
            bad.append((str(s["id"]), f"card shows '{shown}' but the narration counts nothing: drop num or start with an ordinal"))
    return bad


def _screen(job: Job):
    """Every text the viewer reads, with its place: titles (they also name the files), scenes, covers. A Latin project's
    upload text is published as written; a Cyrillic project's is converted by to_cyr."""
    for s in job.lines:
        yield from screen_texts({"title": s.get("title"), "p": s.get("p")}, f"shot {s['id']}")
    yield from screen_texts({"chapters": [c.get("label") for c in job.data.get("chapters", [])], "timeline": job.data.get("timeline")}, "video")
    for c in [job.main, *job.shorts.values()]:
        place = f"Short {c.name}" if c.name else "video"
        for sid, own in c.spec.get("override", {}).items():
            yield from screen_texts({"title": own.get("title"), "p": own.get("p")}, f"{place} shot {sid}")
        yield from screen_texts({k: c.spec.get(k) for k in ("title", "endPill")}, place)
        cover = c.spec.get("cover") or {}
        yield from screen_texts({k: cover.get(k) for k in ("title", "brand", "lines", "answer", "tag")}, f"{place} cover")
        yield from screen_texts((cover.get("art") or {}).get("p"), f"{place} cover art")
        if job.latin:
            yield from screen_texts({k: c.spec.get(k) for k in ("description", "tags")}, f"{place} text")
    if job.latin:
        yield from screen_texts([c.get("yt") for c in job.data.get("chapters", [])], "chapters in the text")


# typed with a plain apostrophe if one likes: `description` (latin_screen, to_cyr) and Finder take it
_TYPED = re.compile(r"(?:video|Short \S+)(?:\.title$| text\.)|chapters in the text")


def _cut_problems(c: Cut) -> list[str]:
    """One finished video: its title, its order of shots, the clinic's rules for Shorts, its text."""
    job, shots = c.job, c.shots
    bad = [f"title {c.title!r}: {m}" for m in title_problems(c.title)]
    if c.name and (missing := [x for x in map(str, c.spec["shots"]) if x not in {str(s["id"]) for s in job.lines}]):
        bad.append(f"unknown shot ids {missing}")
    photo = (c.spec.get("cover") or {}).get("photo")
    for name, pic in (("photo", photo), ("photo.front", (photo or {}).get("front"))):
        if pic is not None and not (pic.get("src") and (STUDIO / "public" / pic["src"]).is_file()):
            bad.append(f"cover: no `{name}` {shown(STUDIO / 'public' / (pic.get('src') or ''))}")
    bad += _standing_problems(shots)
    if c.short:
        if job.clinic and (not shots or shots[-1]["kind"] != "clinicCall" or not c.spec.get("endPill")):
            bad.append("a clinic Short ends on a clinicCall line (the vertical clinic card) with its own `endPill` line")
        if job.clinic:  # calm and kind: no operating room comparison in fifty seconds
            bad += [f"{place}: no open-surgery comparison ({v!r})" for s in shots
                    for place, v in screen_texts([s.get("title"), s.get("p")], f"shot {s['id']}") if re.search("очиқ|ochiq", v, re.I)]
        frame = lambda s: (s.get("zoom"), s.get("dx", 0), s.get("dy", 0))  # noqa: E731
        for a, b in zip(shots, shots[1:]):  # the same object stays on the stage: one framing, or it shows twice
            if a["kind"] == b["kind"] != "clinicCall" and a["kind"] not in kit.scenes() and frame(a) != frame(b):
                bad.append(f"{a['id']} -> {b['id']} show the same {a['kind']} framed differently (zoom, dx, dy) {frame(a)} vs {frame(b)}: "
                           "give both the same, or the object shows twice")
        if c.text.exists():
            bad += [f"{shown(c.text)}: {m}" for m in description_problems(c.text.read_text(encoding="utf-8"), c.title, job.project)]
    return bad


def _standing_problems(shots: list[dict]) -> list[str]:
    """`keep`: the drawing of the shot before stands on while the words change, so both draw the same thing in the same place."""
    def stands(s: dict) -> tuple:
        p = s.get("p") or {}
        art = p.get("art")
        art = art if isinstance(art, dict) else {"kind": art}
        return (s["kind"], art.get("kind"), art.get("s", 1), art.get("x", 0), art.get("y", 0), p.get("clip") if p.get("view") else None,
                p.get("side", "left"), *(bool(p.get(k)) for k in ("wide", "kicker")))

    bad = []
    for a, b in zip([None, *shots], shots):
        if not (b.get("p") or {}).get("keep"):
            continue
        if a is None or stands(a) != stands(b) or stands(b)[1] is stands(b)[5] is None:
            bad.append(f"{b['id']}: `keep` goes on with the drawing of the shot before it: same scene, `art` (kind, s, x, y) or `view` clip, side, wide, kicker")
        elif b.get("cut") or any(a.get(k) != b.get(k) for k in ("chapter", "era")):
            bad.append(f"{b['id']}: `keep` over a new chapter, a new page or a `cut`: the whole scene changes there, leave it out")
    return bad


def spec_problems(job: Job) -> list[str]:
    """What would stop, spoil or misplace the video: names, script, titles, the clinic's rules, the voice's text."""
    from src.voice.tts_lexicon import warn_hard_words

    cuts = [job.main, *job.shorts.values()]
    texts = list(_screen(job))
    said = [t for t in texts if _TYPED.match(t[0])] + [(f"shot {s['id']} narration", s["narration"]) for s in job.lines]
    bad = script_problems(texts, job.project)
    bad += spelling_problems([t for t in texts if not _TYPED.match(t[0])]) + spelling_problems(said, screen=False)
    bad += abbreviation_problems(texts, [(f"shot {s['id']} narration", s["narration"]) for s in job.lines])
    reframed = [s for c in cuts for s in c.shots if str(s["id"]) in c.spec.get("override", {})]
    bad += [f"shot {m}" for m in kit.unknown_names([*job.lines, *reframed], {f"{c} cover": c.spec.get("cover") for c in cuts})]
    for s in job.lines:
        if re.search(r"[\u0400-\u04FF]", s["narration"]):  # in every project: a voice reads Cyrillic wrong (owner, 2026-12-27)
            bad.append(f"shot {s['id']}: Cyrillic in the narration (the voice's text is Latin in every project)")
        if s["kind"].startswith("clinic") and not job.clinic:
            bad.append(f"shot {s['id']}: '{s['kind']}' shows the clinic, {job.project.name} is not a clinic project")
        if s["kind"] == "chat" and not (s.get("p") or {}).get("name"):
            bad.append(f"shot {s['id']}: a chat needs the `name` of the one who writes")
        if s.get("live"):  # said by a person in front of the camera, not read by the voice
            bad += [f"shot {s['id']}: {m}" for m in _live_problems(s)]
            continue
        if re.search(r"\d", s["narration"]):
            bad.append(f"shot {s['id']}: digits in narration (write numbers as words)")
        if warn_hard_words(s["narration"], f"shot {s['id']}: "):
            bad.append(f"shot {s['id']}: words the voice gets wrong (above)")
    bad += [f"shot {sid}: {msg}" for sid, msg in chapter_number_mismatches(job.shots)]
    ids = [str(s["id"]) for s in job.lines]
    bad += [f"shot id {x!r} is used twice" for x in sorted({x for x in ids if ids.count(x) > 1})]
    return bad + _per_cut(job, _cut_problems)


def _live_problems(s: dict) -> list[str]:
    """A shot whose sentence is the clip's own sound."""
    cut, p = s["live"], s.get("p") or {}
    if not isinstance(cut, dict) or not all(isinstance(cut.get(k), (int, float)) for k in ("from", "to")) or cut["from"] >= cut["to"]:
        return ["`live` is {\"from\": s, \"to\": s} of the clip"]
    bad = [] if s.get("who") else ["`live` needs `who` speaks"]
    if not (cut.get("clip") or p.get("clip")):
        bad.append("`live` needs a `clip` when the scene shows none")
    if s["kind"] == "footage" and cut.get("clip", p.get("clip")) == p.get("clip"):  # seen while speaking: lips and words together
        bad += [f"a speaking clip keeps its own {k}: leave `{k}` out" for k in ("rate", "from") if k in p]
    return bad


def _per_cut(job: Job, problems) -> list[str]:
    return [f"{f'Short {c.name}: ' if c.name else ''}{m}" for c in [job.main, *job.shorts.values()] for m in problems(c)]


def check(job: Job) -> bool:
    """Before voice credits are spent or anything is rendered in full or published: the spec's faults, and the craft
    rules of the video skills (src/qa/craft_check.py)."""
    bad = spec_problems(job)
    for msg in bad:
        print(f"[check] {msg}")
    if not any("unknown" in m for m in bad):  # the craft of a scene that does not exist says nothing
        craft = _per_cut(job, lambda c: craft_problems(c.shots, c.short, job.has_sources))
        for msg in craft:
            print(f"[craft] {msg}")
        bad += craft
    print(f"[check] {job.name}: {'Short' if job.main.short else 'film'}, {len(job.shots)} shots{f', {len(job.shorts)} Shorts' if job.shorts else ''}, "
          f"{sum(len(s['narration']) for s in job.lines if not s.get('live'))} characters of narration -> {'FIX ABOVE' if bad else 'OK'}")
    return not bad


# ------------------------------------------------------------------ timing

def _music(c: Cut) -> str | None:
    """The track Remotion plays: a file in studio/public, or None (no music, or the channel's score that `mix` lays under
    the voice)."""
    want = c.get("music", "style" if c.short else "score")
    if want in (False, None, "score", True):
        return None
    track = kit.style_music(c.style) if want == "style" else want
    if (STUDIO / "public" / track).exists():
        return track
    print(f"[music] studio/public/{track} is not on this computer: no music (uv run python -m src.audio.keynote_sfx --music {re.sub(r'[^0-9]', '', track)})")
    return None


def _sounds(c: Cut) -> bool:
    """The kit's sound moments: played unless the video says `sfx: false` or the pack is not on this computer."""
    if c.get("sfx", True) is False:
        return False
    if any((STUDIO / "public" / "sfx" / "keynote").glob("*.wav")):
        return True
    print("[sounds] studio/public/sfx/keynote/ is empty: no sounds (uv run python -m src.audio.keynote_sfx)")
    return False


def _made_from(c: Cut) -> str:
    """Fingerprint of everything a video's props come from: a changed spec or take makes them again."""
    said = json.loads(c.job.takes.read_text(encoding="utf-8")) if c.job.takes.exists() else {}
    letters = LETTERS.read_text(encoding="utf-8")  # a corrected letter reaches the captions, too
    seen = [c.spec, c.shots, c.style, c.letters, c.get("music"), _sounds(c), c.job.data.get("chapters"), c.job.data.get("timeline"), said, _music(c), letters]
    return hashlib.sha1(json.dumps(seen, ensure_ascii=False, sort_keys=True).encode()).hexdigest()


def _lay_footage(shots: list[dict]) -> None:
    """Real footage on the video's clock: a clip runs on from shot to shot until one gives its own `from`. A clip that is
    not there, or ends before its sentences do (its last picture would stand still), stops here."""
    from src.media.video_analyzer import VideoAnalyzer

    bad, seen, taken, last, spoken = [], {}, {}, None, 0.0
    for before, s in zip([{}, *shots], shots):
        if s["kind"] != "footage":
            last = None
            continue
        p = s["p"] = dict(s.get("p") or {})
        who = s.get("who")
        spoken = 0.0 if not who or who != before.get("who") else spoken + before["end"] - before["start"]
        if who and spoken < NAMED:
            p["who"] = who  # named when they begin to speak, long enough to be read
        clip, rate = p.get("clip"), p.get("rate", 1)
        file = STUDIO / "public" / str(clip)
        if not clip or not file.exists():
            bad.append(f"{s['id']}: no footage `clip` {shown(file)}")
            last = None
            continue
        if "from" not in p:
            p["from"] = round(last[1], 3) if last and last[0] == clip else 0
        end = p["from"] + (s["end"] - s["start"]) * rate
        m = seen[clip] = seen.get(clip) or VideoAnalyzer.probe(file)
        p["ratio"] = round(m.width / m.height, 5)
        other = isinstance(p.get("view"), dict) and p["view"].get("clip")
        if rate < 1 or (p.get("view") and not other):  # the moment of each picture it shows, and of the second in which it dissolves
            taken[clip] = taken.get(clip) or VideoAnalyzer.frame_times(file)
            p["pictures"] = [round(t, 4) for t in taken[clip] if p["from"] - 0.1 <= t <= end + rate + 0.1]
        if end + 0.5 * rate > m.duration:  # half a second more: it dissolves into the next clip
            bad.append(f"{s['id']}: {clip} is {m.duration:.1f} s long, its sentences need it until {end + 0.5 * rate:.1f} s: an earlier `from`, a slower `rate` or another clip")
        last = (clip, end)
        if p.get("view"):  # what the surgeon sees, large beside the clip; or another screen, out of a clip of its own
            v = p["view"] = dict(p["view"]) if isinstance(p["view"], dict) else {}
            start = p["from"]
            if v.get("clip"):
                file, start, rate = STUDIO / "public" / v["clip"], v.get("from", 0), v.get("rate", 1)
                end = start + (s["end"] - s["start"]) * rate
                if not file.exists():
                    bad.append(f"{s['id']}: no `view` clip {shown(file)}")
                    continue
                if end > (long := VideoAnalyzer.probe(file).duration):
                    bad.append(f"{s['id']}: the `view` clip is {long:.1f} s long, its sentences need it until {end:.1f} s")
                v["pictures"] = [round(t, 4) for t in VideoAnalyzer.frame_times(file) if start - 0.1 <= t <= end + rate + 0.1]
            place = file.with_suffix(".view.json")
            if not place.exists():
                bad.append(f"{s['id']}: `view` needs {shown(place)}: uv run python -m src.media.screen_view {shown(file)}")
                continue
            v["keys"] = [k for k in json.loads(place.read_text(encoding="utf-8")) if start - 0.2 <= k[0] <= end + rate]
    if bad:
        raise SystemExit("\n".join(f"[timing] {m}" for m in bad))


def _live(c: Cut) -> dict[str, float]:
    """The sentences filmed people say themselves in this video: cut from their clips, each one's length."""
    from src.media import live_voice

    out = {}
    for s in c.shots:
        if not (cut := s.get("live")):
            continue
        clip = STUDIO / "public" / str(_speaks(s))
        if not clip.exists():
            raise SystemExit(f"[live] {s['id']}: no clip {shown(clip)}")
        voice = live_voice.clean(clip, c.job.live / f"{clip.stem}.clean.wav")
        out[str(s["id"])] = live_voice.take(voice, cut["from"], cut["to"], c.job.live / f"{s['id']}.wav")
    return out


def _speaks(s: dict) -> str | None:
    """The clip whose sound a `live` shot is."""
    return (s.get("live") or {}).get("clip") or (s.get("p") or {}).get("clip")


def _pause(a: dict, b: dict) -> float | None:
    """Between two sentences somebody says one after the other in one clip: their own pause, kept as it was."""
    if not (a.get("live") and b.get("live")) or _speaks(a) != _speaks(b):
        return None
    gap = b["live"]["from"] - a["live"]["to"]
    return gap if 0 <= gap <= 1.5 else None


def timing(c: Cut, takes: dict | None = None) -> dict:
    """Every shot's start and end, from the takes or (silent version) from the syllables, a Short's captions -> props."""
    from src.voice.uzbek_asr import count_syllables

    job, t, shots, order = c.job, 0.0, [], c.shots
    live, last = _live(c), len(order) - 1
    said = {**(takes or {}), **live}
    for i, s in enumerate(order):
        lead, tail = pace(c.short, i == 0)
        sid = str(s["id"])
        speech = said[sid] if sid in said else count_syllables(s["narration"]) / SYL_RATE
        if i and (gap := _pause(order[i - 1], s)) is not None:
            lead = gap / 2
        if i < last and (gap := _pause(s, order[i + 1])) is not None:
            tail = gap / 2
        if sid in live and s["kind"] == "footage" and _speaks(s) == s["p"]["clip"]:  # the lips move with the words
            lead = min(lead, s["live"]["from"])
            s = {**s, "p": {**s["p"], "from": round(s["live"]["from"] - lead, 3)}}
        if i == last:
            tail = CARD_HOLD if c.short and s["kind"] == "clinicCall" else tail + (0 if job.clinic and not c.short else LAST_HOLD)
        tail += s.get("hold", 0)  # a picture worth a longer look after its sentence
        dur = max(MIN_SHOT, lead + speech + tail + (CHAPTER_HOLD if s["kind"] == "chapter" else 0.0))
        shot = {k: v for k, v in s.items() if k not in ("narration", "src", "check", "hold", "live", "engine", "voice")}
        shot.update(start=round(t, 3), end=round(t + dur, 3), speech=[round(lead / dur, 4), round((lead + speech) / dur, 4)])
        if c.short:  # a long video has no subtitles (owner, 2026-12-24)
            wav = (job.live / f"{sid}.wav" if sid in live else job.take(sid)) if sid in said else None
            shot["captions"] = [] if s["kind"] == "clinicCall" else pages(_words(job, wav, s["narration"], t + lead, speech, sid in live))
        shots.append(shot)
        t += dur
    _lay_footage(shots)
    props = {"name": job.name, "fps": job.data.get("fps", 30), "durationSec": round(t, 3), "style": c.style, "letters": c.letters, "script": job.project.script,
             "clinic": job.clinic, "logo": job.data.get("logo", f"brand/logo_{job.project.script}.png" if job.clinic else None),
             "chapters": [] if c.short else job.data.get("chapters", []), "timeline": job.data.get("timeline", []),
             "music": _music(c), "sfx": _sounds(c), "audio": None, "estimated": takes is None,
             "cover": c.spec.get("cover"), "endPill": c.spec.get("endPill"), "madeFrom": _made_from(c), "shots": shots}
    _write(c, props)
    print(f"[timing] {c}: {len(shots)} shots, {t:.1f} s ({t / 60:.1f} min){' (silent, estimated)' if takes is None else ''} -> {shown(c.props)}")
    return props


def _write(c: Cut, props: dict) -> None:
    c.props.parent.mkdir(parents=True, exist_ok=True)
    c.props.write_text(json.dumps(props, ensure_ascii=False, indent=1), encoding="utf-8")


def _words(job: Job, wav: Path | None, text: str, at: float, speech: float, local: bool) -> list[dict]:
    """A line's caption words on the video's clock. With its take: at the very moments the voice says them (ElevenLabs
    forced alignment of the known text, a few credits per sentence once, cached beside the take; `local`: timed on this
    computer, a filmed person's words and a long video's subtitles). If the service fails (no credits left) this computer
    finds them, to a tenth of a second; if that fails too, and in a silent version, they are spread by syllables, so
    captions never stop a video."""
    if wav:
        from src.voice import forced_align

        for here in (True,) if local else (False, True):
            try:
                return aligned_words(forced_align.align(wav, text, **({"local": True} if here else {})), at, job.latin)
            except Exception as e:  # noqa: BLE001  network, credits, a word-count mismatch
                print(f"[captions] {wav.stem}: word timing {'estimated' if here else 'found on this computer'} ({str(e)[:120]})")
    return estimated_words(text, at, at + speech, job.latin)


def ready(c: Cut) -> dict:
    """The video's props as its spec and takes are now: read, or made again when something changed."""
    old = json.loads(c.props.read_text(encoding="utf-8")) if c.props.exists() else {}
    voiced = _takes(c) is not None
    heard = voiced or any(s.get("live") for s in c.shots)  # a filmed person speaks already in the draft
    if old.get("madeFrom") == _made_from(c) and old["estimated"] != voiced and bool(old["audio"]) == heard and (not heard or (STUDIO / "public" / old["audio"]).exists()):
        return old
    return mix(c) if heard else timing(c)


def _takes(c: Cut) -> dict | None:
    """The takes' lengths, once every line of this video is voiced (or said by a filmed person)."""
    takes = json.loads(c.job.takes.read_text(encoding="utf-8")) if c.job.takes.exists() else {}
    takes = {**takes, **_live(c)}
    return takes if c.shots and all(str(s["id"]) in takes for s in c.shots) else None


# ------------------------------------------------------------------ voice + mix

def _card(job: Job):
    import src.films.clinic_card as cc

    cc.TAKES_DIR = job.card
    return cc


def _items(job: Job) -> list[tuple[str, str, Path]]:
    items = [(str(s["id"]), s["narration"], job.take(str(s["id"]))) for s in job.lines if not s.get("live")]
    if job.clinic and not job.main.short:  # a film's end card; a Short ends on its clinicCall line
        cc = _card(job)
        items += [(f"card_{ln['id']}", ln["text"], cc.take_path(i)) for i, ln in enumerate(cc.LINES)]
    return items


def _flag(report: Path) -> str:
    d = json.loads(report.read_text(encoding="utf-8"))
    tk = min(d["takes"], key=lambda x: x["penalty"])
    bad = []
    if tk["missing_words"]:
        bad.append("missing " + ",".join(tk["missing_words"]))
    if tk["cer"] > 0.12:
        bad.append(f"cer {tk['cer']:.2f}")
    if tk["unnatural_pauses"] or tk["internal_gaps"]:
        bad.append("pause")
    return "; ".join(bad) + (f"  | heard: {tk['uz_transcript']}" if bad else "")


def _reuse_takes(job: Job, missing: list) -> list[str]:
    """Copy an existing take (wav + qc.json) of the very same sentence in the same voice from any job (this one too,
    under another shot id):
    films share lines (clinic phone, method facts), and a reused take costs no credits."""
    from src.voice.tts.base import take_matches

    if not missing:
        return []
    index: dict[str, list[Path]] = {}
    for qc in (ROOT / "data" / "jobs").glob("*/audio/*/*.qc.json"):
        if qc.name.endswith(".old.json"):
            continue
        try:
            text = json.loads(qc.read_text(encoding="utf-8")).get("text")
        except (OSError, ValueError):
            continue
        if text and qc.with_name(qc.name.replace(".qc.json", ".wav")).exists():
            index.setdefault(text.strip(), []).append(qc)
    done = []
    for k, txt, out in missing:
        same = (q for q in index.get(txt.strip(), []) if q != out.with_suffix(".qc.json") and take_matches(q, txt, *job.voice_of(k)))
        if qc := next(same, None):
            out.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(qc.with_name(qc.name.replace(".qc.json", ".wav")), out)
            shutil.copy(qc, out.with_suffix(".qc.json"))
            done.append(k)
    return done


def voice(job: Job, redo: set[str], reserve: int = RESERVE) -> None:
    items = _items(job)
    voices = list(dict.fromkeys(job.voice_of(k) for k, _, _ in items))
    if not all(voice_id for _, voice_id in voices):
        raise SystemExit(f"[voice] name the `voice` (and `engine`) in {shown(job.dir / 'shots.json')}: Farruh on ElevenLabs is "
                         "the default of the clinic's projects only")
    import soundfile as sf

    from src.voice.tts.base import take_matches
    from src.voice.tts.elevenlabs_engine import ElevenLabsTTSEngine
    from src.voice.tts.registry import create_tts_engine

    os.environ.setdefault("MEDIALAB_TARGET_SYL_RATE", str(SYL_RATE))  # even tempo by atempo, no credits
    ok = lambda k, txt, out: out.exists() and take_matches(out.with_suffix(".qc.json"), txt, *job.voice_of(k))  # noqa: E731
    reused = _reuse_takes(job, [it for it in items if it[0] not in redo and not ok(*it)])
    if reused:
        print(f"[voice] reused {len(reused)} QC'd takes of the same text from other jobs (0 credits): {', '.join(reused)}")
    todo, engines = [i for i, it in enumerate(items) if it[0] in redo or not ok(*it)], {}
    for who in voices:
        mine = [i for i in todo if job.voice_of(items[i][0]) == who]
        left = ElevenLabsTTSEngine.credits_left() if who[0] == "elevenlabs" else None  # VoiceLab: no balance API
        eng = engines[who] = create_tts_engine(who[0], voice=who[1], max_takes=1, char_budget=(left - reserve) if left else None)
        need = round(sum(len(items[i][1]) for i in mine) * getattr(eng, "credits_per_char", 1.0))
        print(f"[voice] {who[0]}: {len(mine)}/{len(items)} lines to voice, ≈ {need} credits; account has {left if left is not None else '?'}")
        if mine and left is not None and need > left - reserve:
            raise SystemExit(f"[voice] not enough credits on {who[0]} ({reserve} are kept back): nothing voiced")
    for i in todo:
        k, txt, out = items[i]
        out.parent.mkdir(parents=True, exist_ok=True)
        old = None
        if k in redo and ok(k, txt, out):  # keep the old take of this very sentence until the new one proves better
            old = (out.with_suffix(".old.wav"), out.with_suffix(".old.json"))
            shutil.copy(out, old[0])
            shutil.copy(out.with_suffix(".qc.json"), old[1])
        group = [j for j in range(len(items)) if items[j][0].startswith("card_") == k.startswith("card_")]
        pos = group.index(i)
        engines[job.voice_of(k)].synthesize_with_qc(txt, None, out, overwrite=True,
                               previous_text=items[group[pos - 1]][1] if pos > 0 else None,
                               next_text=items[group[pos + 1]][1] if pos + 1 < len(group) else None)
        if old:
            new_pen = json.loads(out.with_suffix(".qc.json").read_text())["chosen_penalty"]
            old_pen = json.loads(old[1].read_text())["chosen_penalty"]
            pair, spare = (out, out.with_suffix(".qc.json")), (out.with_suffix(".spare.wav"), out.with_suffix(".spare.json"))
            stays = old_pen <= new_pen
            for one, was, other in zip(pair, old, spare):  # the other one was paid for too, and the judge may be wrong
                shutil.move(one if stays else was, other)
                if stays:
                    shutil.move(was, one)
            print(f"[voice] {k}: {'old' if stays else 'new'} take kept ({new_pen} new, {old_pen} old), the other one beside it: {spare[0].name}")
    takes = {k: round(float(sf.info(str(out)).duration), 3) for k, _, out in items if not k.startswith("card_")}
    job.takes.write_text(json.dumps(takes, indent=1), encoding="utf-8")
    flagged = {k: f for k, _, out in items if (f := _flag(out.with_suffix(".qc.json")))}
    for (name, _), eng in engines.items():
        left = ElevenLabsTTSEngine.credits_left() if name == "elevenlabs" else None
        print(f"[voice] {name}: credits used this run ≈ {eng.chars_used}; left ≈ {left if left is not None else '?'}")
    print(f"[voice] flagged by Uzbek ASR ({len(flagged)}); names/abbreviations are usually ASR limits, "
          "re-voice only real slips:\n" + "\n".join(f"  {k}: {f}" for k, f in flagged.items()))


def mix(c: Cut) -> dict:
    """The takes on this video's clock -> its voice track, with the channel's score under it if the video asks for that.
    Before the narrator is recorded: the filmed people's own sentences alone, so the draft is heard as far as it can be."""
    from src.audio.audio_mixer import AudioMixer

    job, takes, live = c.job, _takes(c), _live(c)
    if takes is None and not live:
        raise SystemExit(f"[mix] {c}: not every line is voiced yet, run `voice {job.name}` first")
    props, said = timing(c, takes), takes or live
    segs = []
    for s in props["shots"]:
        if (sid := str(s["id"])) in said:
            wav = job.live / f"{sid}.wav" if sid in live else job.take(sid)
            at = s["start"] + s["speech"][0] * (s["end"] - s["start"])
            segs.append((at if c.short else at + AudioMixer.silent_start(wav), said[sid], wav))
    c.work.mkdir(parents=True, exist_ok=True)
    wav, total = c.work / "vocals.wav", props["durationSec"]
    if c.short:  # exactly where the captions' word times expect each take
        _place(segs, total, wav, guests={f for *_, f in segs if f.parent != job.audio})
    elif job.clinic and (takes is not None or all(_card(job).take_path(i).exists() for i in range(len(_card(job).LINES)))):  # the clinic end card speaks after the film
        cc = _card(job)
        total = cc.extend_vocals(None, total, wav, film_segments=[(a, a + sec + 0.3, f) for a, sec, f in segs])
        props["clinicTiming"] = cc.timeline()
    else:
        AudioMixer.assemble_vocal_track([(a, a + sec + 0.3, f) for a, sec, f in segs], total_duration=total, output_path=wav, min_gap=0.22, sequential=False)
    src = c.work / "master.wav"
    score = c.get("music", "style" if c.short else "score") in ("score", True)
    if score:  # the channel's own procedural score (copyright-free)
        from src.audio.audio_score import AmbientScoreGenerator

        bed = AmbientScoreGenerator.generate(total + 0.5, c.work / "score.wav", seed=int(job.data.get("musicSeed", 42)) + (7 if c.short else 0))
        AudioMixer.mix(bed, wav, src, bg_volume=0.24, vocal_volume=1.55, target_duration=total)
    else:
        _ffmpeg("-i", wav, "-af", AudioMixer.VOCAL_MASTERING_CHAIN, "-ar", "48000", src)
    out = STUDIO / "public" / c.audio_rel
    _ffmpeg("-i", src, *AAC, "-b:a", "320k", "-ar", "48000", out)
    props["audio"] = c.audio_rel
    _write(c, props)
    print(f"[mix] {c}: {total:.1f} s{' with the clinic card' if 'clinicTiming' in props else ''}{' + score' if score else ''}"
          f"{'' if takes else ', only the filmed people speak yet'} -> {shown(out)}")
    return props


def _place(segs: list, total: float, out: Path, guests: set | frozenset = frozenset()) -> None:
    """Takes laid on a silent track at their exact times, at one sample rate (a filmed person's take is 48 kHz, a voice
    engine's often 24). `guests`: the files of filmed persons and of a second voice engine, brought to the loudness of the
    narrator beside them."""
    import numpy as np
    import scipy.signal
    import soundfile as sf

    def loud(a) -> float:
        said = a[np.abs(a) > 0.005]
        return float(np.sqrt(np.mean(said ** 2))) if len(said) else 0.0

    takes = []
    for at, _, wav in segs:
        a, rate = sf.read(str(wav), dtype="float32")
        takes.append((at, wav, a.mean(axis=1) if a.ndim > 1 else a, rate))
    sr = max(rate for *_, rate in takes)
    narrator = [x for _, wav, a, _ in takes if wav not in guests and (x := loud(a))]
    vox = np.zeros(int((total + 0.02) * sr), dtype=np.float32)
    for at, wav, a, rate in takes:
        if rate != sr:
            g = math.gcd(sr, rate)
            a = scipy.signal.resample_poly(a, sr // g, rate // g).astype(np.float32)
        if wav in guests and narrator and (own := loud(a)):
            a = a * (float(np.median(narrator)) / own)
            over = np.abs(a) > 0.89  # a loud word is bent, not cut
            a[over] = np.sign(a[over]) * (0.89 + 0.11 * np.tanh((np.abs(a[over]) - 0.89) / 0.11))
        i = int(round(at * sr))
        vox[i:i + len(a)] += a[: max(0, len(vox) - i)]
    sf.write(str(out), vox, sr)


def _ffmpeg(*args) -> None:
    subprocess.run(["ffmpeg", "-y", "-v", "error", *map(str, args)], check=True)


# ------------------------------------------------------------------ picture

def stills(c: Cut, ks: list[float], only: str | None) -> list[Path]:
    """One picture per shot at each share `k` of it, tiled -> contact sheets in the job's work folder."""
    ready(c)
    out = c.work / "stills"
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    env = dict(os.environ, COMP=c.comp, K=",".join(f"{k:g}" for k in ks), PROPS=c.props_rel, OUT=str(out), **({"ONLY": only} if only else {}))
    subprocess.run(["node", "scripts/docfilm-stills.cjs"], cwd=STUDIO, env=env, check=True)
    sheets, (size, cols) = [], (("360:640", 6) if c.short else ("480:270", 4))
    for k in ks:
        n = len(list(out.glob(f"k{k:g}_*.png")))
        sheet = c.work / f"sheet_{k:g}.png"
        _ffmpeg("-pattern_type", "glob", "-i", out / f"k{k:g}_*.png", "-vf", f"scale={size},tile={cols}x{max(1, -(-n // cols))}:padding=6:color=gray", "-frames:v", "1", sheet)
        sheets.append(sheet)
        print(f"[stills] {c}: {n} shots at {k:g} -> {shown(sheet)}")
    return sheets


def qa(path: Path, draft: Path | None = None) -> bool:
    """The gate of every render. `draft`: the same video in 1080p, already looked at; a frame that is not like it is a fault."""
    from src.films.remotion_medkit import freeze_spans, hd_colours, true_peak
    from src.media.video_builder import VideoBuilder

    flick, frz = VideoBuilder.detect_video_flicker(str(path)), freeze_spans(str(path))
    colours, peak = hd_colours(path), true_peak(path)
    print(f"[qa] flicker {flick}  freeze {frz}  colours {'HD' if colours else 'NOT TAGGED bt709'}  sound peak {peak:.1f} dB{'' if peak <= 0 else ' OVER FULL SCALE'}")
    stray = VideoBuilder.stray_frames(path, draft) if draft else []
    if draft:
        print(f"[qa] beside its draft: {'another length' if stray is None else f'frames unlike it {stray}' if stray else 'every frame the same'}")
    return not flick and not frz and colours and peak <= 0 and stray == []


STILL = 1.2  # seconds a filmed picture may stand before it is a fault
FILMED = {"full": (0.15, 0.30, 0.70, 0.32), "short": (0.10, 0.14, 0.80, 0.10), "left": (0.03, 0.2, 0.30, 0.6), "right": (0.67, 0.2, 0.30, 0.6)}  # x, y, w, h: footage only


def _photo(p: dict, sec: float) -> bool:
    """Whether the clip stands by itself for that long from its `from` on."""
    from src.films.remotion_medkit import freeze_spans

    start = p.get("from", 0)
    return any(a <= start + 0.5 and (b != b or b >= start + sec * p.get("rate", 1) - 0.5) for a, b in freeze_spans(STUDIO / "public" / str(p.get("clip")), STILL))


def standing(path: Path, shots: list[dict], short: bool) -> list[str]:
    """Filmed pictures that stand still while words move over them (`freeze_spans` looks at the whole frame and sees the
    words move): a clip the player stopped (2026-12-28, six seconds of a Short). A photo laid as a clip may stand."""
    from src.films.remotion_medkit import freeze_spans

    where: dict[str, list[dict]] = {}
    for s in shots:
        if s.get("kind") == "footage":
            p = s.get("p") or {}
            where.setdefault(("full" if p.get("full") else "short") if short else "right" if p.get("side") == "right" else "left", []).append(s)
    bad = []
    for place, there in where.items():
        x, y, w, h = FILMED[place]
        for a, b in freeze_spans(path, STILL, f"crop=iw*{w}:ih*{h}:iw*{x}:ih*{y},scale=270:-2", 0.002):
            for s in there:
                lo, hi = max(a, s["start"]), min(b if b == b else s["end"], s["end"])
                if hi - lo >= STILL and not _photo(s["p"], hi - lo):
                    bad.append(f"{s['id']} {lo:.1f}-{hi:.1f} s")
    return bad


def level(mp4: Path) -> None:
    """The video's sound (voice, music and sounds as Remotion mixed them) to -14 LUFS / -1 dBTP with one static gain.
    The peak is measured on the encoded file: AAC adds up to half a dB, which is then taken off the mix."""
    from src.audio.audio_mixer import AudioMixer
    from src.films.remotion_medkit import true_peak

    wav, tmp = mp4.with_suffix(".sound.wav"), mp4.with_suffix(".level.mp4")
    _ffmpeg("-i", mp4, "-vn", "-c:a", "pcm_s24le", wav)
    norm = AudioMixer.two_pass_loudnorm(wav, mp4.with_suffix(".norm.wav"))
    gain = 0.0
    for _ in range(4):
        _ffmpeg("-i", mp4, "-i", norm, "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-af", f"volume={gain:.2f}dB", *AAC, "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart", tmp)
        over = true_peak(tmp) - AudioMixer.TARGET_TP
        if over <= 0:
            break
        gain -= over + 0.05
    tmp.replace(mp4)
    wav.unlink()
    norm.unlink()


def _unfinished(c: Cut) -> list[str]:
    """What a final still needs, found before its long render."""
    need = []
    if _takes(c) is None:
        need.append(f"the voice (`voice {c.job.name}`)")
    if not c.spec.get("cover"):
        need.append("a `cover`")
    if not c.spec.get("description") and not (c.short and c.text.exists()):
        need.append("a `description`")
    return need


def render(c: Cut, final: bool = False) -> Path:
    """Draft (1080p, in the job's work folder) or final (4K, delivered with its cover and text), both behind the QA gate."""
    if final and (need := _unfinished(c)):
        raise SystemExit(f"[render] {c} is not ready for its final: it needs {', '.join(need)}")
    props = ready(c)
    c.work.mkdir(parents=True, exist_ok=True)
    out = c.master if final else c.work / ("draft_silent.mp4" if props["estimated"] else "draft.mp4")
    pending = out.with_name(f"{out.stem}.pending.mp4")
    subprocess.run(["npx", "remotion", "render", "src/index.ts", c.comp, str(pending), f"--props={json.dumps({'propsFile': c.props_rel})}", *RENDER_FLAGS, *FRAMES["final" if final else "draft"],
                    f"--concurrency={TABS['final' if final else 'draft']}", "--log=error", f"--crf={18 if final else 19}", f"--scale={2 if final else 1}"], cwd=STUDIO, check=True)
    if props["audio"] or props["music"]:  # a silent draft's music too: it is watched as the finished video will sound
        level(pending)
    draft, shows = c.work / "draft.mp4", c.work / "draft_props.json"
    drawn = json.dumps({k: v for k, v in props.items() if k not in ("cover", "madeFrom")}, ensure_ascii=False)  # all its frames depend on
    same = final and draft.exists() and shows.exists() and shows.read_text(encoding="utf-8") == drawn
    if final and not same:
        print("[qa] no draft of this very version to compare with: look at the film frame by frame")
    still = [] if same else standing(pending, props.get("shots", []), c.short)  # a final like its draft has been looked at
    if still:
        print(f"[qa] the filmed picture stands still: {', '.join(still)}")
    if not (qa(pending, draft) if same else qa(pending)) or still:
        rejected = pending.replace(out.with_name(f"{out.stem}.REJECTED.mp4"))
        raise SystemExit(f"[render] QA failed -> {shown(rejected)}")
    pending.replace(out)
    if not final:
        if out == draft:
            shows.write_text(drawn, encoding="utf-8")
        print(f"[render] {c}: draft OK -> {shown(out)}")
        return out
    video = c.folder / f"{c.title}.mp4"
    c.folder.mkdir(parents=True, exist_ok=True)
    if not c.short:
        from src.films.remotion_medkit import default_video_output

        video = default_video_output(c.folder)  # an existing film is never overwritten
        out.replace(video)
    cover(c, video)
    description(c)
    if not c.short:
        subtitles(c, video)
    print(f"[render] final -> {shown(video)}")
    return video


def cover_jpg(c: Cut, jpg: Path) -> Path:
    """The picture of the `cover` block: 4K, under YouTube's 2 MB."""
    if not c.spec.get("cover"):
        raise SystemExit(f"[cover] {c}: add a `cover` block to shots.json (see studio/src/docfilm/Cover.tsx)")
    ready(c)
    png = c.work / "cover.png"
    c.work.mkdir(parents=True, exist_ok=True)
    jpg.parent.mkdir(parents=True, exist_ok=True)
    k = float((c.spec["cover"].get("art") or {}).get("k", 0.9))
    subprocess.run(["npx", "remotion", "still", "src/index.ts", c.cover_comp, str(png), f"--frame={round(k * 99)}", "--scale=2",
                    f"--props={json.dumps({'propsFile': c.props_rel})}", "--timeout=90000", "--log=error"], cwd=STUDIO, check=True)
    for q in (2, 3, 4, 6):
        _ffmpeg("-i", png, "-q:v", q, jpg)
        if jpg.stat().st_size < 2_000_000:
            break
    return jpg


def cover(c: Cut, video: Path | None = None) -> Path:
    """The video's ONE cover, <title>.jpg beside it and embedded. Until the video is finished: a preview in the job's work
    folder, which the owner sees with the draft. A Short is put together again from its clean master with the cover as its
    first COVER_SEC seconds."""
    from src.media.video_builder import VideoBuilder

    if not (video or c.master.exists() or (c.folder / f"{c.title}.mp4").exists()):
        jpg = cover_jpg(c, c.work / "cover.jpg")
        print(f"[cover] {c}: preview -> {shown(jpg)}")
        return jpg
    jpg, video = cover_jpg(c, c.folder / f"{c.title}.jpg"), video or c.folder / f"{c.title}.mp4"
    if c.short and c.master.exists():
        prepend_cover(c.master, c.work / "cover.png", video)
    if video.exists():
        VideoBuilder.embed_cover_art(video, jpg)
    print(f"[cover] {shown(jpg)} ({jpg.stat().st_size / 1e6:.2f} MB){' embedded in ' + video.name if video.exists() else ''}")
    return jpg


def prepend_cover(src: Path, png: Path, dst: Path, sec: float = COVER_SEC) -> Path:
    """`sec` s of the cover, then the video; the sound starts `sec` later, so voice and picture stay together. One
    re-encode at the video's own size and frame rate (CRF 18)."""
    w, h, rate = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate",
                                 "-of", "csv=p=0", str(src)], capture_output=True, text=True, check=True).stdout.strip().split(",")
    hd = "setparams=range=tv:colorspace=bt709:color_primaries=bt709:color_trc=bt709"
    _ffmpeg("-loop", "1", "-framerate", rate, "-t", sec, "-i", png, "-i", src, "-filter_complex",
            f"[0:v]scale={w}:{h}:flags=lanczos:out_color_matrix=bt709:out_range=tv,format=yuv420p,{hd},setsar=1,fps={rate}[c];"
            f"[1:v:0]{hd},setsar=1,fps={rate}[m];"
            f"[c][m]concat=n=2:v=1:a=0[v];[1:a:0]adelay={round(sec * 1000)}:all=1[a]",
            "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-profile:v", "high", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
            "-r", rate, *AAC, "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart", dst)
    return dst


# ------------------------------------------------------------------ the upload's text

def _sources(job: Job) -> list[str]:
    """`sources` of the spec, else the last column of RESEARCH.md's fact table (rows marked "not voiced"/"not used" are
    skipped, a paper is named once)."""
    found, research = list(job.data.get("sources") or []), job.dir / "RESEARCH.md"
    if found or not research.exists():
        return found
    for row in research.read_text(encoding="utf-8").splitlines():
        cells = [x.strip() for x in row.strip().strip("|").split("|")]
        if len(cells) < 3 or not re.match(r"F\d", cells[0]) or re.search(r"not voiced|not used", row, re.I):
            continue
        src = cells[-1].replace("**", "")
        pmids, known = set(re.findall(r"PMID (\d+)", src)), {p for s in found for p in re.findall(r"PMID (\d+)", s)}
        if src not in found and not (pmids and pmids <= known):
            found.append(src)
    return found


def _contents(c: Cut) -> list[str]:
    """YouTube chapters: "1:05 Name" where each chapter's first shot starts. Name = `yt` of the chapter, else its label."""
    from src.voice.uzbek_normalizer import cyrillic_to_latin

    names = {ch["id"]: ch.get("yt") or (ch["label"] if c.job.latin else cyrillic_to_latin(ch.get("label", "")).title()) for ch in c.job.data.get("chapters", [])}
    marks: list[tuple[int, str]] = []
    seen = set()
    for s in ready(c)["shots"]:
        if (ch := s.get("chapter", "")) in seen:
            continue
        seen.add(ch)
        marks.append((int(s["start"]) if marks else 0, names.get(ch) or ("Kirish" if not marks else "Xulosa")))
    return [f"{t // 60}:{t % 60:02d} {n}" for t, n in marks]


def description(c: Cut) -> Path | None:
    """The one text of the upload (a Short's serves YouTube and Instagram alike), beside the video as <title>.txt: title,
    `description` with a film's chapters, the clinic's contact, sources, then `tags`; no hashtags. A Short's text written
    by hand (data/jobs/<job>/shorts/<title>.txt) wins. A missing or wrong text is reported, never invented or published.
    Everything but the sources (authors, journals, links) is in the project's script."""
    job, out = c.job, c.folder / f"{c.title}.txt"
    head, body, tags = HEADINGS[job.latin]
    contents, sources = ("Mundarija", "Manbalar") if job.latin else ("Мундарижа", "Манбалар")
    conv = latin_screen if job.latin else to_cyr
    if c.short and c.text.exists():
        text = c.text.read_text(encoding="utf-8")
    elif not c.spec.get("description"):
        print(f"[text] {c}: not written yet: `description` and `tags` in {shown(job.dir / 'shots.json')}")
        return None
    else:
        clinic = re.search(r"CLINIC_DESCRIPTION = `(.*?)`", BRAND.read_text(encoding="utf-8"), re.S).group(1) if job.clinic else ""
        note = "Video umumiy ma'lumot uchun. Sizga qaysi davolash usuli mos ekanini urolog shifokor tekshiruvdan so'ng aytadi." if job.clinic else ""
        found = _sources(job)
        parts = [conv(c.spec["description"]), "" if c.short else f"{contents}:\n" + conv("\n".join(_contents(c))), conv(clinic),
                 f"{sources}:\n" + "\n".join(f"{i}. {s}" for i, s in enumerate(found, 1)) if found else "", conv(note)]
        words = ", ".join(dict.fromkeys(conv(t) for t in c.spec.get("tags", [])))
        text = f"{head}:\n{c.title}\n\n{body}:\n" + "\n\n".join(p for p in parts if p) + f"\n\n{tags}:\n{words}\n"
    if bad := description_problems(text, c.title, job.project):
        print(f"[text] {c}: not published: {'; '.join(bad)}")
        return None
    c.folder.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8")
    print(f"[text] {shown(out)}")
    return out


# ------------------------------------------------------------------ cleaning up

def subtitles(c: Cut, video: Path | None = None) -> Path | None:
    """A long video's subtitles as a file, <title>.srt beside it: the owner uploads it to YouTube, the viewer turns it on
    (owner, 2026-12-25). Every sentence as it is said, a filmed person's too, then the clinic's card; in the project's
    script. The words are timed on this computer, so it costs no credits. The picture carries none of it."""
    from src.films.subtitles import cues
    from src.media.video_analyzer import VideoAnalyzer
    from src.voice.linguistics_engine import LinguisticsEngine

    job = c.job
    if c.short:
        print(f"[subtitles] {c}: a Short's captions are in its picture, it needs no file")
        return None
    if _takes(c) is None:
        raise SystemExit(f"[subtitles] {c}: they follow the voice, and not every line is voiced yet: run `voice {job.name}` first")
    props, lines = ready(c), []
    for s, spec in zip(props["shots"], c.shots):
        live, dur = bool(spec.get("live")), s["end"] - s["start"]
        at, speech = s["start"] + s["speech"][0] * dur, (s["speech"][1] - s["speech"][0]) * dur
        wav = job.live / f"{s['id']}.wav" if live else job.take(str(s["id"]))
        lines.append({"words": _words(job, wav, spec["narration"], at, speech, True), "who": s.get("who") if live else None})
    total = props["durationSec"]
    if card := props.get("clinicTiming"):
        cc = _card(job)
        t0, total = cc.card_start(total), cc.total_sec(total)
        for ln, seg in zip(cc.LINES, card["segments"]):
            lines.append({"words": estimated_words(ln.get("read", ln["text"]), t0 + seg["start"], t0 + seg["end"], job.latin)})
    video = video or c.folder / f"{c.title}.mp4"
    if video.exists() and abs((sec := VideoAnalyzer.probe(video).duration) - total) > 0.5:
        print(f"[subtitles] {c}: not written: {video.name} is {sec:.1f} s long, the script and voice are now {total:.1f} s: render it again")
        return None
    c.folder.mkdir(parents=True, exist_ok=True)
    out = LinguisticsEngine.export_srt(found := cues(lines, total), c.folder / f"{c.title}.srt")
    print(f"[subtitles] {c}: {len(found)} cues for YouTube Studio's Subtitles page (with timing)")
    return out


def _size(p: Path) -> int:
    return p.stat().st_size if p.is_file() else sum(f.stat().st_size for f in p.rglob("*") if f.is_file())


def leftovers(job: Job) -> list[Path]:
    """What a delivered video no longer needs; all of it is rebuilt by stills/render/mix without voice credits. Kept:
    shots.json, SCRIPT/RESEARCH and Shorts texts, the voice takes + QC (they cost credits and feed later Shorts),
    takes.json and studio/public/jobs/<job>/ (props + audio, so a re-render is one command)."""
    found = [job.work] + [job.audio / f for f in ("vocals.wav", "master.wav", "score.wav")] + [job.dir / "voice_test"]
    return [p for p in found if p.exists()]


def clean(job: Job, finished: bool = False) -> int:
    """Delete the leftovers of a delivered video. `finished` (only once the owner says the video and its Shorts are done):
    delete the whole job, spec, texts and voice takes too; the repo keeps nothing of a finished video. The shared clinic
    card and Downloads are never touched."""
    paths = [p for p in (job.work, job.dir, job.public) if p.exists()] if finished else leftovers(job)
    freed = sum(_size(p) for p in paths)
    for p in paths:
        shutil.rmtree(p) if p.is_dir() else p.unlink()
        print(f"[clean] - {shown(p)}")
    print(f"[clean] {job.name}: {len(paths)} items, {freed / 1e6:.0f} MB freed")
    return freed


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["check", "timing", "stills", "voice", "mix", "render", "cover", "description", "subtitles", "clean"])
    ap.add_argument("job", help="folder name under data/jobs/")
    ap.add_argument("--short", default=None, help="work on the film's Shorts instead: names, comma-separated, or all")
    ap.add_argument("--redo", default="", help="voice: comma-separated line ids to re-voice (better take kept)")
    ap.add_argument("--reserve", type=int, default=RESERVE, help="voice: ElevenLabs credits kept back for second takes")
    ap.add_argument("--k", default="0.5,0.9", help="stills: shares of the shot, comma-separated")
    ap.add_argument("--only", default=None, help="stills: comma-separated shot ids")
    ap.add_argument("--final", action="store_true", help="render: 4K to ~/Downloads/medialab/<project>/ after QA, with cover, text and a film's subtitle file")
    ap.add_argument("--finished", action="store_true", help="clean: the owner said the video is done, delete the whole job")
    a = ap.parse_args()
    job = Job(a.job)
    if a.cmd == "check":
        sys.exit(0 if check(job) else 1)
    if (a.cmd == "voice" or a.final) and not check(job):  # before credits are spent or anything is published
        sys.exit(1)
    if a.cmd == "voice":
        return voice(job, {x.strip() for x in a.redo.split(",") if x.strip()}, a.reserve)
    if a.cmd == "clean":
        clean(job, a.finished)
        return
    for c in job.cuts(a.short):
        {"timing": timing, "mix": mix, "cover": cover, "description": description, "subtitles": subtitles, "render": lambda c: render(c, a.final),
         "stills": lambda c: stills(c, [float(x) for x in a.k.split(",")], a.only)}[a.cmd](c)


if __name__ == "__main__":
    main()
