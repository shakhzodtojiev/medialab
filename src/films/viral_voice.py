"""Viral Shorts: voice, captions synced to the voice word by word, mix, render.

A Short is one spec, data/jobs/viral_<name>/short.json: `project` (one of projects/: it decides the script and the
clinic's branding), `style`, `title`, `beats` (every beat's `say` is its spoken line, Latin Uzbek) and `cover`
(studio/src/viral/TEMPLATES.md, types.ts). The voice comes LAST (silent first, credits): review the silent cut, then
voice, then mix and render.

    uv run python -m src.films.viral_voice check   <name>              # title, script, clinic rules, voice text
    uv run python -m src.films.viral_voice preview <name> [--render]   # silent: estimated timing + captions
    uv run python -m src.films.viral_voice voice   <name> [--redo 2,5] # ElevenLabs, one take per beat
    uv run python -m src.films.viral_voice mix     <name>              # real timing + word-synced captions
    uv run python -m src.films.viral_voice render  <name> [--final]    # 1080p / 4K, -14 LUFS, QA
    uv run python -m src.films.viral_voice deliver <name>              # the text changed: copy it beside the final again
    uv run python -m src.films.viral_voice cover   <name>              # 4K thumbnail beside it + embedded
    uv run python -m src.films.viral_voice clean   <name> [--finished] # master + render leftovers; --finished: the whole job

`voice` reuses any QC'd take of the very same sentence in the same voice from other jobs (0 credits) and stops
before it would overdraw the account. `mix` times every beat from its take (picture first, voice after LEAD,
then GAP), finds each word's own start and end in the take by ElevenLabs forced alignment of the known text
(src/voice/forced_align.py, a few credits a video, cached beside the take) and writes the voiced spec with the captions:
the project's script, 2-3 words a page, the word being said in the video's key colour (studio/src/viral/captions.tsx).

Files, all in data/jobs/viral_<name>/: short.json, <title>.txt (its one description for YouTube and Instagram alike, no
hashtags, written by hand), takes in audio/elevenlabs_<voice>/<beat>.wav (+ .qc.json) and drafts; the voiced or preview
spec and the voice track in studio/public/jobs/viral_<name>/. The final goes to
~/Downloads/medialab/<project>/shorts/<title>/ with its thumbnail <title>.jpg (also the video's first 0.5 s and its
embedded cover art) and <title>.txt; the title names every file.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

from src.core.config import OUTPUT_DIR as OUTPUT, shown  # ~/Downloads/medialab
from src.core.projects import get_project
from src.films.docfilm import FARRUH, ROOT, STUDIO, SYL_RATE, _flag, _reuse_takes, _size, deliver_text, kinds, latin_screen, qa, to_cyr
from src.qa.spec_check import description_problems, screen_texts, script_problems, title_problems

FIRST_LEAD = 0.1   # the hook speaks at once: the first second decides
LEAD = 0.3         # the next beat's picture lands, then the voice
GAP = 0.3          # breath after a line
CTA_TAIL = 1.4     # the clinic card holds after its line (phone number)
# a beat never runs shorter than its picture needs (the quiz timer, chat bubbles, versus rows, a slider sweep)
MIN_SEC = {"quiz": 3.6, "stat": 3.4, "result": 3.4, "slider": 5.0, "split": 5.0, "cta": 4.5, "chat": 3.0}
MAX_WORDS, MAX_CHARS = 3, 20  # one caption page (58 px Inter in a 840 px band)
_CYR_FIX = [(re.compile(r"\bХолеп"), "ХОЛЕП"), (re.compile(r"\bМилеп"), "МИЛЕП")]


def _rel(p: Path) -> str:
    return str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p)


class Short:
    def __init__(self, name: str):
        self.name = name
        self.dir = ROOT / "data" / "jobs" / f"viral_{name}"
        self.src = self.dir / "short.json"
        if not self.src.exists():
            raise SystemExit(f"[viral] no spec {shown(self.src)}")
        self.spec = json.loads(self.src.read_text(encoding="utf-8"))
        self.project = get_project(self.spec.get("project"), shown(self.src))
        self.title = self.spec["title"]  # the topic in a few words: names the folder, the files and the upload
        self.text = self.dir / f"{self.title}.txt"
        self.folder = self.project.short_dir(self.title, OUTPUT)
        self.fps = int(self.spec.get("fps", 30))
        self.engine = "elevenlabs"
        # Farruh speaks for the clinic only; any other project names its voice before `voice`
        self.voice_id = self.spec.get("voice", FARRUH if self.project.clinic else None)
        self.audio = self.dir / "audio" / ("elevenlabs_farruh" if self.voice_id == FARRUH else f"elevenlabs_{(self.voice_id or 'unset')[:8]}")
        self.takes = self.dir / "takes.json"
        self.public = STUDIO / "public" / "jobs" / f"viral_{name}"
        self.out_spec = self.public / "spec.json"

    def drawn(self, **timed) -> dict:
        """The spec as Remotion gets it, for the video and the cover. `brand` is always there: a missing one is filled
        from the template's sample, which names the clinic."""
        return {"brand": None, **self.spec, "script": self.project.script, "clinic": self.project.clinic, **timed}

    @property
    def lines(self) -> list[tuple[str, str, Path]]:
        """(beat number, spoken line, take) for every beat that speaks"""
        return [(str(i + 1), b["say"], self.audio / f"{i + 1:02d}.wav") for i, b in enumerate(self.spec["beats"]) if b.get("say")]


# ------------------------------------------------------------------ check

def _screen(sh: Short):
    """Every text the viewer reads, with its place (`say` is the voice, always Latin; `src` a note for the writer)."""
    yield from screen_texts({k: sh.spec.get(k) for k in ("title", "brand", "cover")}, "short")
    for i, b in enumerate(sh.spec["beats"], 1):
        yield from screen_texts({k: v for k, v in b.items() if k not in ("type", "say", "src")}, f"beat {i}")


def check(sh: Short) -> bool:
    """Before voice credits are spent or anything is published."""
    from src.remotion.styles import load_styles
    from src.voice.tts_lexicon import warn_hard_words

    spec, beats, screen = sh.spec, sh.spec["beats"], list(_screen(sh))
    styles, known = [st["name"] for st in load_styles() if st["system"] == "viral"], kinds()
    bad = [f"title {sh.title!r}: {m}" for m in title_problems(sh.title)] + script_problems(screen, sh.project)
    if spec.get("style") not in styles:
        bad.append(f"unknown style {spec.get('style')!r}, choose one of {', '.join(styles)}")
    bad += [f"{place}: {v!r} is not in studio/src/docfilm/CATALOG.md" for place, v in screen if place.endswith("art.kind") and v not in known]
    if beats[0]["type"] != "hook" or not beats[0].get("art"):
        bad.append("beat 1: a `hook` with an `art` object (the first frame decides, text alone is weak)")
    if any("sticker" in b for b in beats):
        bad.append("no emoji stickers")
    if spec.get("safeZones"):
        bad.append("`safeZones` is a test overlay, remove it")
    if sh.project.clinic:
        if beats[-1]["type"] != "cta" or not beats[-1].get("share"):
            bad.append("the last beat: the clinic card (`cta`) with one `share` line")
        if spec.get("fx") is not False:
            bad.append('the clinic\'s Shorts are calm: "fx": false')
        bad += [f"{place}: no open-surgery comparison ({v!r})" for place, v in screen if re.search("очиқ|ochiq", v, re.I)]
    for i, b in enumerate(beats, 1):
        if re.search(r"\d", b.get("say", "")):
            bad.append(f"beat {i}: digits in `say` (write numbers as words)")
        if warn_hard_words(b.get("say", ""), f"beat {i}: "):
            bad.append(f"beat {i}: words the voice gets wrong (above)")
        if b["type"] == "chat" and not sh.project.clinic and not (b.get("name") and b.get("icon")):
            bad.append(f"beat {i}: a `chat` is answered by a urologist unless it has its own `name` and `icon`")
    if sh.text.exists():
        bad += [f"{shown(sh.text)}: {m}" for m in description_problems(sh.text.read_text(encoding="utf-8"), sh.title, sh.project)]
    for msg in bad:
        print(f"[check] {msg}")
    print(f"[check] {sh.name}: {len(beats)} beats, {sum(len(b.get('say', '')) for b in beats)} chars of voice -> {'FIX ABOVE' if bad else 'OK'}")
    return not bad


# ------------------------------------------------------------------ voice

def voice(sh: Short, redo: set[str]) -> None:
    if not sh.voice_id:
        raise SystemExit(f"[voice] name the `voice` (an ElevenLabs voice id) in {shown(sh.src)}: Farruh is the default of the "
                         "clinic's projects only")
    import soundfile as sf

    from src.voice.tts.base import take_matches
    from src.voice.tts.elevenlabs_engine import ElevenLabsTTSEngine
    from src.voice.tts.registry import create_tts_engine

    os.environ.setdefault("MEDIALAB_TARGET_SYL_RATE", str(SYL_RATE))  # the films' even tempo, by atempo
    items = sh.lines
    ok = lambda out, txt: out.exists() and take_matches(out.with_suffix(".qc.json"), txt, "elevenlabs", sh.voice_id)  # noqa: E731
    reused = _reuse_takes(sh, [(k, txt, out) for k, txt, out in items if k not in redo and not ok(out, txt)])
    if reused:
        print(f"[voice] reused {len(reused)} QC'd takes of the same text (0 credits): beats {', '.join(reused)}")
    todo = [i for i, (k, txt, out) in enumerate(items) if k in redo or not ok(out, txt)]
    need = sum(len(items[i][1]) for i in todo)
    left = ElevenLabsTTSEngine.credits_left()
    print(f"[voice] {sh.name}: {len(todo)}/{len(items)} lines to voice, {need} credits; account has {left}")
    if left is not None and need > left - 300:
        raise SystemExit("[voice] not enough credits: nothing voiced")
    if todo:
        eng = create_tts_engine("elevenlabs", voice=sh.voice_id, max_takes=1, char_budget=(left - 300) if left else None)
        for i in todo:
            k, txt, out = items[i]
            out.parent.mkdir(parents=True, exist_ok=True)
            old = None
            if k in redo and out.exists():  # keep the old take until the new one proves better
                old = (out.with_suffix(".old.wav"), out.with_suffix(".old.json"))
                shutil.copy(out, old[0])
                shutil.copy(out.with_suffix(".qc.json"), old[1])
            eng.synthesize_with_qc(txt, None, out, overwrite=True, previous_text=items[i - 1][1] if i > 0 else None,
                                   next_text=items[i + 1][1] if i + 1 < len(items) else None)
            if old:
                new_pen = json.loads(out.with_suffix(".qc.json").read_text())["chosen_penalty"]
                old_pen = json.loads(old[1].read_text())["chosen_penalty"]
                if old_pen <= new_pen:
                    shutil.move(old[0], out)
                    shutil.move(old[1], out.with_suffix(".qc.json"))
                    print(f"[voice] beat {k}: new take not better ({new_pen} vs {old_pen}), old kept")
                else:
                    old[0].unlink()
                    old[1].unlink()
        print(f"[voice] credits used: {eng.chars_used}; left ≈ {ElevenLabsTTSEngine.credits_left()}")
    sh.dir.mkdir(parents=True, exist_ok=True)
    sh.takes.write_text(json.dumps({k: round(float(sf.info(str(out)).duration), 3) for k, _, out in items}, indent=1), encoding="utf-8")
    flagged = {k: f for k, _, out in items if (f := _flag(out.with_suffix(".qc.json")))}
    print(f"[voice] flagged by the Uzbek ASR ({len(flagged)}); names and numbers are usually ASR limits, "
          "re-voice only real slips with --redo:\n" + "\n".join(f"  beat {k}: {f}" for k, f in flagged.items()))


# ------------------------------------------------------------------ timing + captions

def _beat_sec_estimate(b: dict) -> float:
    """studio/src/viral/timing.ts beatSec for a beat that does not speak"""
    words = lambda s: len((s or "").split())  # noqa: E731
    t = b["type"]
    if t == "chat":
        return 1.5 + sum(1 + words(m["text"]) * 0.32 for m in b.get("messages", []))
    if t == "versus":
        return 3 + len(b.get("rows", [])) * 1.8
    return {"split": 7, "slider": 7, "quiz": 4.5, "result": 5, "cta": 4.5, "stat": 5}.get(t, max(2.8, 1.2 + words(b.get("text")) * 0.36))


def _visual_min(b: dict) -> float:
    if b["type"] == "chat":  # the bubbles must be readable: half the silent estimate, at least 3 s
        return max(MIN_SEC["chat"], 0.5 * _beat_sec_estimate(b))
    if b["type"] == "versus":
        return 3 + len(b.get("rows", [])) * 1.1
    return MIN_SEC.get(b["type"], 2.4)


def _caption(word: str, latin: bool) -> str:
    """A spoken word as the caption shows it, in the project's script."""
    if latin:
        return latin_screen(word)
    w = to_cyr(word)
    for rx, v in _CYR_FIX:
        w = rx.sub(v, w)
    return w


def _pages(words: list[dict]) -> list[dict]:
    """caption pages of up to MAX_WORDS words / MAX_CHARS characters; a sentence or clause end closes a page, and a
    clause is split evenly (2 + 2, not 3 + 1) so no word hangs alone"""
    chars = lambda p: sum(len(x["w"]) + 1 for x in p) - 1  # noqa: E731
    clauses, cur = [], []
    for w in words:
        cur.append(w)
        if w["w"][-1] in ".?!:;,—":
            clauses.append(cur)
            cur = []
    if cur:
        clauses.append(cur)
    pages = []
    for cl in clauses:  # fewest pages, then no lone words, then even pages (a small search: clauses are short)
        n = len(cl)
        best: list[tuple[float, list[int]]] = [(0.0, [])] + [(float("inf"), [])] * n
        for j in range(1, n + 1):
            for i in range(max(0, j - MAX_WORDS), j):
                page = cl[i:j]
                if (len(page) > 1 and chars(page) > MAX_CHARS) or (i and cl[i - 1]["w"] in ("Янги", "Yangi") and cl[i]["w"].startswith(("Замон", "Zamon"))):
                    continue  # too long, or it would split the clinic's name
                cost = best[i][0] + 10 + (6 if len(page) == 1 and n > 1 else 0) + abs(chars(page) - 14) * 0.15
                if cost < best[j][0]:
                    best[j] = (cost, best[i][1] + [i])
        cuts = best[n][1] + [n]
        pages += [cl[cuts[k]:cuts[k + 1]] for k in range(len(cuts) - 1)]
    return [{"start": round(max(0.0, p[0]["s"] - 0.06), 3), "end": p[-1]["e"], "words": p} for p in pages]


def _estimated_words(text: str, t0: float, t1: float, latin: bool) -> list[dict]:
    """silent preview: words spread over the estimated speech span by their syllables"""
    from src.voice.uzbek_asr import count_syllables

    toks: list[str] = []
    for t in text.split():  # a dash stays, after the word before it (like forced_align)
        if re.search(r"\w", t) or not toks:
            toks.append(t)
        else:
            toks[-1] += f" {t}"
    wts = [max(1, count_syllables(t)) + 0.4 for t in toks]
    tot, acc, out = sum(wts), 0.0, []
    for t, w in zip(toks, wts):
        a = t0 + (t1 - t0) * acc / tot
        acc += w
        out.append({"w": _caption(t, latin), "s": round(a, 3), "e": round(t0 + (t1 - t0) * acc / tot - 0.04, 3)})
    return out


def build(sh: Short, silent: bool) -> dict:
    """the voiced (or silent preview) spec: every beat's `dur`, the captions, the voice track"""
    from src.voice.uzbek_asr import count_syllables

    if silent:
        takes = {k: count_syllables(txt) / SYL_RATE for k, txt, _ in sh.lines}
    else:
        if not sh.takes.exists():
            raise SystemExit(f"[mix] no takes yet: run `voice {sh.name}` first")
        takes = json.loads(sh.takes.read_text())
    beats, chunks, segs, frame = [], [], [], 0
    n = len(sh.spec["beats"])
    for i, b in enumerate(sh.spec["beats"]):
        k = str(i + 1)
        lead = FIRST_LEAD if i == 0 else LEAD
        if b.get("say"):
            speech = float(takes[k])
            sec = max(_visual_min(b), lead + speech + (CTA_TAIL if i == n - 1 else GAP))
        else:
            speech, sec = 0.0, _beat_sec_estimate(b)
        frames = round(sec * sh.fps)
        t0 = frame / sh.fps  # the beat's start, exactly where Remotion places it
        nb = dict(b, dur=round(frames / sh.fps, 6))
        beats.append(nb)
        if b.get("say"):
            at = t0 + lead
            if silent:
                words = _estimated_words(b["say"], at, at + speech, sh.project.latin)
            else:
                from src.voice.forced_align import align

                wav = sh.audio / f"{i + 1:02d}.wav"
                words = [{"w": _caption(w.text, sh.project.latin), "s": round(at + w.start, 3), "e": round(at + w.end, 3)} for w in align(wav, b["say"])]
                segs.append((at, wav))
            chunks += _pages(words)
        frame += frames
    spec = sh.drawn(beats=beats, captions=chunks, audio=None)
    if segs:
        spec["audio"] = _voice_track(sh, segs, frame / sh.fps)
    sh.public.mkdir(parents=True, exist_ok=True)
    sh.out_spec.write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[{'preview' if silent else 'mix'}] {sh.name}: {n} beats, {frame / sh.fps:.1f} s, {len(chunks)} caption pages"
          f"{' (estimated timing, no voice)' if silent else ''} -> {_rel(sh.out_spec)}")
    return spec


def _voice_track(sh: Short, segs: list, total: float) -> str:
    """the takes on the Short's own timeline -> studio/public/jobs/viral_<name>/voice.m4a (music and sounds are
    mixed by Remotion under it; the render is brought to -14 LUFS afterwards)"""
    import numpy as np
    import soundfile as sf

    sr = sf.info(str(segs[0][1])).samplerate
    vox = np.zeros(int((total + 0.5) * sr), dtype=np.float32)
    for at, wav in segs:
        a, _ = sf.read(str(wav), dtype="float32")
        if a.ndim > 1:
            a = a.mean(axis=1)
        j = int(round(at * sr))
        vox[j:j + len(a)] += a[: max(0, len(vox) - j)]
    sh.dir.mkdir(parents=True, exist_ok=True)
    tmp = sh.dir / "voice.wav"
    sf.write(str(tmp), vox, sr)
    sh.public.mkdir(parents=True, exist_ok=True)
    m4a = sh.public / "voice.m4a"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(tmp), "-c:a", "aac", "-b:a", "256k", "-ar", "48000", str(m4a)], check=True)
    return m4a.relative_to(STUDIO / "public").as_posix() if m4a.is_relative_to(STUDIO / "public") else str(m4a)


# ------------------------------------------------------------------ render

def render(sh: Short, final: bool) -> Path:
    if not sh.out_spec.exists():
        raise SystemExit(f"[render] run `mix {sh.name}` (or `preview {sh.name}`) first")
    spec = json.loads(sh.out_spec.read_text(encoding="utf-8"))
    silent = not spec.get("audio")
    if final and silent:
        raise SystemExit("[render] --final needs the voice: run `voice` and `mix` first")
    sh.dir.mkdir(parents=True, exist_ok=True)
    raw = sh.dir / ("final.raw.mp4" if final else ("preview.mp4" if silent else "draft.raw.mp4"))
    subprocess.run(["npx", "remotion", "render", "src/index.ts", "neon-reel", str(raw), f"--props={sh.out_spec}",
                    "--concurrency=7", "--timeout=90000", "--log=error", "--crf=18", f"--scale={2 if final else 1}"], cwd=STUDIO, check=True)
    out = raw
    if not silent:  # voice + music + sounds as mixed by Remotion -> -14 LUFS / -1 dBTP with one static gain
        from src.audio.audio_mixer import AudioMixer

        wav = sh.dir / "render_audio.wav"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(raw), "-vn", "-c:a", "pcm_s24le", str(wav)], check=True)
        norm = AudioMixer.two_pass_loudnorm(wav, sh.dir / "render_audio.norm.wav")
        out = raw.with_name(raw.name.replace(".raw", ""))
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(raw), "-i", str(norm), "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy",
                        "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart", str(out)], check=True)
        raw.unlink()
    if not qa(out):
        rej = out.with_name(out.stem + ".REJECTED.mp4")
        out.replace(rej)
        raise SystemExit(f"[render] QA failed -> {_rel(rej)}")
    if not final:
        print(f"[render] {'silent preview' if silent else 'draft'} OK -> {_rel(out)}")
        return out
    cover(sh)  # builds the delivered file from this master, which stays in data/jobs until `clean`
    deliver_text(sh.text, sh.folder, sh.project)
    print(f"[render] final -> {shown(sh.folder)}/")
    return sh.folder / f"{sh.title}.mp4"


COVER_SEC = 0.5  # the thumbnail opens the Short for this long, so it can be picked as a frame of the video


def cover(sh: Short) -> Path:
    """The Short's thumbnail: its style's `<style>-reelcover` still (spec `cover`) at 4K, 2160x3840, saved beside the
    final as <title>.jpg. The delivered <title>.mp4 is rebuilt from the master (data/jobs/viral_<name>/final.mp4) with
    the thumbnail as its first COVER_SEC seconds (silent; the voice follows), so YouTube's "select a frame" and
    Instagram's first-frame cover can show it, and the JPG is embedded as cover art too. Re-running never stacks two
    covers: the master stays clean."""
    from src.media.video_builder import VideoBuilder

    sh.folder.mkdir(parents=True, exist_ok=True)
    jpg, mp4, master = sh.folder / f"{sh.title}.jpg", sh.folder / f"{sh.title}.mp4", sh.dir / "final.mp4"
    sh.public.mkdir(parents=True, exist_ok=True)
    props = sh.public / "cover.json"
    props.write_text(json.dumps(sh.drawn(), ensure_ascii=False), encoding="utf-8")
    subprocess.run(["npx", "remotion", "still", "src/index.ts", f"{sh.spec['style']}-reelcover", str(jpg),
                    f"--props={props}", "--scale=2", "--jpeg-quality=95", "--log=error"], cwd=STUDIO, check=True)
    if master.exists():
        tmp = sh.dir / "final.cover.mp4"
        prepend_cover(master, jpg, tmp, sh.fps)
        tmp.replace(mp4)
    elif mp4.exists():
        print(f"[cover] no master {_rel(master)}: thumbnail embedded only, not opening the video")
    if mp4.exists():
        VideoBuilder.embed_cover_art(mp4, jpg)
    print(f"[cover] {shown(jpg)}{' -> ' + mp4.name if mp4.exists() else ''}")
    return jpg


def prepend_cover(src: Path, jpg: Path, dst: Path, fps: int, sec: float = COVER_SEC) -> Path:
    """`sec` s of the cover still, then the video; the audio is delayed by the same `sec` (silence first), so voice and
    picture stay in sync. One re-encode at the source's size and frame rate (CRF 18)."""
    w, h = (int(x) for x in subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0",
         str(src)], capture_output=True, text=True, check=True).stdout.strip().split(","))
    ms = round(sec * 1000)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", str(fps), "-t", str(sec), "-i", str(jpg),
                    "-i", str(src), "-filter_complex",
                    f"[0:v]scale={w}:{h}:flags=lanczos,format=yuv420p,setsar=1,fps={fps}[c];[1:v:0]setsar=1,fps={fps}[m];"
                    f"[c][m]concat=n=2:v=1:a=0[v];[1:a:0]adelay={ms}:all=1[a]",
                    "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-profile:v", "high", "-preset", "medium",
                    "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(fps), "-c:a", "aac", "-b:a", "256k", "-ar", "48000",
                    "-movflags", "+faststart", str(dst)], check=True)
    return dst


LEFTOVERS = ("final.mp4", "final.cover.mp4", "final.raw.mp4", "draft.raw.mp4", "preview.mp4", "voice.wav",
             "render_audio.wav", "render_audio.norm.wav")


def clean(sh: Short, finished: bool = False) -> int:
    """Delete the master and the render leftovers of a delivered Short; the spec, the text, the voice takes, their QC and
    takes.json stay (takes cost credits), and `render` rebuilds the master without credits. `finished` (only once the
    owner says the Short is done): delete the whole job, the repo keeps nothing of a finished video. Downloads is never
    touched."""
    paths = [p for p in ((sh.dir, sh.public) if finished else (sh.dir / f for f in LEFTOVERS)) if p.exists()]
    freed = sum(_size(p) for p in paths)
    for p in paths:
        shutil.rmtree(p) if p.is_dir() else p.unlink()
        print(f"[clean] - {_rel(p)}")
    print(f"[clean] {sh.dir.name}: {len(paths)} items, {freed / 1e6:.0f} MB freed")
    return freed


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["check", "preview", "voice", "mix", "render", "deliver", "cover", "clean"])
    ap.add_argument("name", help="the Short's job: data/jobs/viral_<name>/short.json")
    ap.add_argument("--redo", default="", help="voice: comma-separated beat numbers to re-voice (better take kept)")
    ap.add_argument("--render", action="store_true", help="preview: also render the silent cut")
    ap.add_argument("--final", action="store_true", help="render: 4K to ~/Downloads/medialab/<project>/shorts/<title>/ after QA")
    ap.add_argument("--finished", action="store_true", help="clean: the owner said the Short is done, delete the whole job")
    a = ap.parse_args()
    sh = Short(a.name)
    if a.cmd == "check":
        sys.exit(0 if check(sh) else 1)
    if (a.cmd == "voice" or a.final) and not check(sh):  # before credits are spent or anything is published
        sys.exit(1)
    if a.cmd == "preview":
        build(sh, silent=True)
        if a.render:
            render(sh, final=False)
    elif a.cmd == "voice":
        voice(sh, {x.strip() for x in a.redo.split(",") if x.strip()})
    elif a.cmd == "mix":
        build(sh, silent=False)
    elif a.cmd == "cover":
        cover(sh)
    elif a.cmd == "clean":
        clean(sh, a.finished)
    elif a.cmd == "deliver":
        deliver_text(sh.text, sh.folder, sh.project)
    else:
        render(sh, a.final)


if __name__ == "__main__":
    main()
