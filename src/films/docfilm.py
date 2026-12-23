"""DocFilm pipeline: one shots.json -> voiced, timed, QA'd documentary in the premium gold DocFilm style.

A film is ONLY `data/jobs/<job>/shots.json` (+ SCRIPT.md / RESEARCH.md for people). Everything else is
this module and the Remotion kit in studio/src/docfilm/ (object catalogue: studio/src/docfilm/CATALOG.md).
Python never draws: it checks, times, voices, mixes and QA-gates; Remotion renders.

    uv run python -m src.films.docfilm check  <job>            # kinds exist, no digits / hard words in speech
    uv run python -m src.films.docfilm timing <job>            # estimated timing -> props.json (silent preview)
    uv run python -m src.films.docfilm stills <job> [--k 0.5,0.9] [--only k1,k2]   # contact sheet(s)
    uv run python -m src.films.docfilm voice  <job> [--redo id,id]   # 1 take per line (credit saving)
    uv run python -m src.films.docfilm mix    <job>            # vocals + clinic card -> audio.m4a, real timing
    uv run python -m src.films.docfilm render <job> [--final --title "<publish title>"]
    uv run python -m src.films.docfilm description <job>       # YouTube text: chapters, sources, clinic
    uv run python -m src.films.docfilm cover  <job>            # the ONE cover -> ~/Downloads/medialab/<title>.jpg (+ embed)
    uv run python -m src.films.docfilm reel   <job> [--reel <name>|all] [--silent|--stills|--final]   # Shorts from the film
    uv run python -m src.films.docfilm clean  <job>            # project done: delete drafts, stills, mix wavs

`<job>` is the folder name under data/jobs/. shots.json keys: name, title, fps, chapters, timeline, shots
and optionally `public` (studio/public/jobs/<public>/, default = name), `engine` ("elevenlabs" default, or
"voicelab") and `voice` (that engine's voice id; default ElevenLabs Farruh).
Each shot: id, chapter, era ("archive" | "modern"), narration (Latin, numbers in words), kind, title
(Cyrillic headline), p (object params), optional lottie / lottiePos / src / check.
Credit saving: every line is voiced once; unchanged lines are reused free; only lines the
Uzbek ASR really flags are re-voiced with --redo, and the better take is kept.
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

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

STUDIO = ROOT / "studio"
KIT = STUDIO / "src" / "docfilm"
WORK = ROOT / "data" / "jobs" / "remotion"
from src.core.config import OUTPUT_DIR as OUTPUT, shown  # noqa: E402  ~/Downloads/medialab

SYL_RATE = 5.75      # the films' even tempo
LEAD = 0.35          # picture settles before the voice starts
BREATH = 0.55        # pause after each sentence
CHAPTER_HOLD = 1.0   # chapter cards breathe a little longer
MIN_SHOT = 2.6
FARRUH = "9TwIsobDB8LwfbmaVTlt"  # ElevenLabs "Farruh - Confident", the documentaries' voice
RENDER_FLAGS = ["--concurrency=7", "--timeout=90000", "--gl=angle", "--disable-shared-memory-capture"]


def docfilm_style(name: str) -> str:
    """A DocFilm style name from studio/styles.json (system "docfilm"); anything else stops with the list."""
    from src.remotion.styles import load_styles

    names = [st["name"] for st in load_styles() if st["system"] == "docfilm"]
    if name not in names:
        raise SystemExit(f"[docfilm] unknown style {name!r}. DocFilm styles: {', '.join(names)}")
    return name


class Job:
    def __init__(self, name: str):
        self.dir = ROOT / "data" / "jobs" / name
        self.data = json.loads((self.dir / "shots.json").read_text(encoding="utf-8"))
        self.public_name = self.data.get("public", self.data["name"])
        self.public = STUDIO / "public" / "jobs" / self.public_name
        self.props = self.public / "props.json"
        self.props_rel = f"jobs/{self.public_name}/props.json"
        # on-screen script = the channel: "cyrillic" (Prostatanoma, default) or "latin" (Yangi Zamon urologiya)
        self.latin = self.data.get("script", "cyrillic") == "latin"
        self.reel_dir = REEL_DIR
        self.logo = "brand/logo_latin.png" if self.latin else "brand/logo_cyrillic.png"
        # look: golden (default) | lumen | notebook | atlas | editorial (studio/styles.json, templates/youtube/)
        self.style = docfilm_style(self.data.get("style", "golden"))
        self.engine = self.data.get("engine", "elevenlabs")
        self.voice_id = self.data.get("voice", FARRUH if self.engine == "elevenlabs" else None)
        if not self.voice_id:
            raise SystemExit(f"[docfilm] engine {self.engine} needs a `voice` id in shots.json")
        slug = "farruh" if self.voice_id == FARRUH else self.voice_id.removeprefix("voice_")[:8]
        self.audio = self.dir / "audio" / f"{self.engine}_{slug}"
        # clinic end card in the film's own voice, shared by every film in that voice (no re-voicing)
        self.card = ROOT / "data" / "jobs" / "clinic_card" / "audio" / self.audio.name
        self.takes = self.dir / "takes.json"
        self.work = WORK / self.public_name
        # several Shorts per film: `reels` [{name, title, shots, lines?, endPill, override, cover}] (the old single
        # `reel` block stays the film's own reel, named by the film title)
        self.reels = {r["name"]: r for r in self.data.get("reels", [])}

    @property
    def shots(self) -> list:
        return self.data["shots"]

    @property
    def lines(self) -> list:
        """Every voiced sentence: the film's shots, then the Shorts' own lines (a hook the film does not say);
        those are voiced with the film's takes but never appear in the film."""
        return self.shots + [ln for r in self.reels.values() for ln in r.get("lines", [])]


# ------------------------------------------------------------------ check

def kinds() -> set[str]:
    """Object kinds registered in the Remotion kit (OBJECTS / LIFE_OBJECTS maps)."""
    out: set[str] = set()
    for f in KIT.glob("*.tsx"):
        for block in re.findall(r"export const [A-Z_]*OBJECTS[^=\n]*=\s*\{\n(.*?)\n\};", f.read_text(encoding="utf-8"), re.S):
            out |= set(re.findall(r"^\s*(\w+)\s*[:,]", block, re.M))
    return out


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


def _reel_framing(spec: dict, s: dict) -> dict:
    """What a line gets in one Short beyond its film shot: the Short's `zoom` (film objects are 1600 px wide; never on
    the clinic card), then the line's own `reelOverride`, then the Short's `override` for it (later ones win)."""
    out = {"zoom": spec["zoom"]} if "zoom" in spec and s["kind"] != "clinicCall" else {}
    out.update(s.get("reelOverride", {}))
    out.update(spec.get("override", {}).get(str(s["id"]), {}))
    return out


def _frame_key(spec: dict, s: dict) -> tuple:
    f = _reel_framing(spec, s)
    return f.get("zoom"), f.get("dx", 0), f.get("dy", 0)


def check(job: Job) -> bool:
    known, ok = kinds(), True
    for s in job.lines:
        if s["kind"] not in known:
            print(f"[check] shot {s['id']}: unknown kind '{s['kind']}' (see studio/src/docfilm/CATALOG.md)")
            ok = False
        if re.search(r"\d", s["narration"]):
            print(f"[check] shot {s['id']}: digits in narration (write numbers as words)")
            ok = False
    for sid, msg in chapter_number_mismatches(job.shots):
        print(f"[check] shot {sid}: {msg}")
        ok = False
    ids = [str(s["id"]) for s in job.lines]
    if len(ids) != len(set(ids)):
        print("[check] duplicate shot ids")
        ok = False
    for name, r in job.reels.items():
        if missing := [x for x in map(str, r["shots"]) if x not in ids]:
            print(f"[check] reel {name}: unknown shot ids {missing}")
            ok = False
        if not r.get("title") or ":" in r["title"]:
            print(f"[check] reel {name}: needs a `title` without ':' (file names)")
            ok = False
        if r["shots"] and next(s for s in job.lines if str(s["id"]) == str(r["shots"][-1]))["kind"] != "clinicCall":
            print(f"[check] reel {name}: must end on a clinicCall line (the vertical clinic card)")
            ok = False
        seq = [next(s for s in job.lines if str(s["id"]) == x) for x in map(str, r["shots"]) if x in ids]
        for a, b in zip(seq, seq[1:]):  # the same object dissolves into itself: one framing, or it shows twice
            if a["kind"] == b["kind"] != "clinicCall" and _frame_key(r, a) != _frame_key(r, b):
                print(f"[check] reel {name}: {a['id']} -> {b['id']} show the same {a['kind']} framed differently "
                      f"(zoom, dx, dy) {_frame_key(r, a)} vs {_frame_key(r, b)}: give both the same, or the dissolve doubles it")
                ok = False
    from src.voice.tts_lexicon import warn_hard_words

    for s in job.lines:
        if warn_hard_words(s["narration"], f"shot {s['id']}: "):
            ok = False
    extra = len(job.lines) - len(job.shots)
    print(f"[check] {len(job.shots)} shots{f' + {extra} Shorts lines' if extra else ''}, "
          f"{sum(len(s['narration']) for s in job.lines)} chars of narration -> {'OK' if ok else 'FIX ABOVE'}")
    return ok


# ------------------------------------------------------------------ timing

def timing(job: Job, takes: dict | None = None) -> dict:
    from src.voice.uzbek_asr import count_syllables

    t, shots = 0.0, []
    for s in job.shots:
        speech = takes.get(str(s["id"])) if takes else None
        if speech is None:
            speech = count_syllables(s["narration"]) / SYL_RATE
        dur = max(MIN_SHOT, LEAD + speech + BREATH + (CHAPTER_HOLD if s["kind"] == "chapter" else 0.0))
        shot = {k: v for k, v in s.items() if k not in ("narration", "sub")}
        shot.update({"start": round(t, 3), "end": round(t + dur, 3),
                     "speech": [round(LEAD / dur, 4), round((LEAD + speech) / dur, 4)]})
        shots.append(shot)
        t += dur
    old = json.loads(job.props.read_text(encoding="utf-8")) if job.props.exists() else {}
    props = {"name": job.data["name"], "title": job.data.get("title"), "cover": job.data.get("cover"), "fps": job.data["fps"], "width": 1920, "height": 1080, "durationSec": round(t, 3),
             "chapters": job.data["chapters"], "timeline": job.data.get("timeline", []),
             "logo": job.data.get("logo", job.logo),  # clinic logo, 3D coin top right
             "script": job.data.get("script", "cyrillic"), "style": job.style,
             "audio": old.get("audio") if takes else None, "estimated": takes is None, "shots": shots}
    if takes and old.get("clinicTiming"):
        props["clinicTiming"] = old["clinicTiming"]
    job.public.mkdir(parents=True, exist_ok=True)
    job.props.write_text(json.dumps(props, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[timing] {len(shots)} shots, {t:.1f} s ({t / 60:.1f} min) -> {job.props.relative_to(ROOT)}")
    return props


# ------------------------------------------------------------------ voice + mix

def _card(job: Job):
    import src.films.clinic_card as cc

    cc.TAKES_DIR = job.card
    return cc


def _items(job: Job) -> list[tuple[str, str, Path]]:
    items = [(str(s["id"]), s["narration"], job.audio / f"{s['id']}.wav") for s in job.lines]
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
    index: dict[str, Path] = {}
    for qc in (ROOT / "data" / "jobs").glob("*/audio/*/*.qc.json"):
        if qc.name.endswith(".old.json"):
            continue
        try:
            text = json.loads(qc.read_text(encoding="utf-8")).get("text")
        except (OSError, ValueError):
            continue
        if text and qc.with_name(qc.name.replace(".qc.json", ".wav")).exists():
            index.setdefault(text.strip(), qc)
    done = []
    for k, txt, out in missing:
        qc = index.get(txt.strip())
        if qc and qc != out.with_suffix(".qc.json") and take_matches(qc, txt, job.engine, job.voice_id):
            out.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(qc.with_name(qc.name.replace(".qc.json", ".wav")), out)
            shutil.copy(qc, out.with_suffix(".qc.json"))
            done.append(k)
    return done


def voice(job: Job, redo: set[str]) -> None:
    import soundfile as sf

    from src.voice.tts.base import take_matches
    from src.voice.tts.elevenlabs_engine import ElevenLabsTTSEngine
    from src.voice.tts.registry import create_tts_engine

    os.environ.setdefault("MEDIALAB_TARGET_SYL_RATE", str(SYL_RATE))  # even tempo by atempo, no credits
    credits_left = ElevenLabsTTSEngine.credits_left if job.engine == "elevenlabs" else (lambda: None)  # VoiceLab: no balance API
    left = credits_left()
    eng = create_tts_engine(job.engine, voice=job.voice_id, max_takes=1, char_budget=(left - 300) if left else None)
    items = _items(job)
    ok = lambda out, txt: out.exists() and take_matches(out.with_suffix(".qc.json"), txt, job.engine, job.voice_id)  # noqa: E731
    reused = _reuse_takes(job, [(k, txt, out) for k, txt, out in items if k not in redo and not ok(out, txt)])
    if reused:
        print(f"[voice] reused {len(reused)} QC'd takes of the same text from other jobs (0 credits): {', '.join(reused)}")
    todo = [i for i, (k, txt, out) in enumerate(items) if k in redo or not ok(out, txt)]
    need = round(sum(len(items[i][1]) for i in todo) * getattr(eng, "credits_per_char", 1.0))
    print(f"[voice] {job.engine}: {len(todo)}/{len(items)} lines to voice, ≈ {need} credits; account has {left if left is not None else '?'}")
    if left is not None and need > left - 300:
        raise SystemExit("[voice] not enough credits: nothing voiced")
    for i in todo:
        k, txt, out = items[i]
        out.parent.mkdir(parents=True, exist_ok=True)
        old = None
        if k in redo and out.exists():  # keep the old take until the new one proves better
            old = (out.with_suffix(".old.wav"), out.with_suffix(".old.json"))
            shutil.copy(out, old[0])
            shutil.copy(out.with_suffix(".qc.json"), old[1])
        group = [j for j in range(len(items)) if items[j][0].startswith("card_") == k.startswith("card_")]
        pos = group.index(i)
        eng.synthesize_with_qc(txt, None, out, overwrite=True,
                               previous_text=items[group[pos - 1]][1] if pos > 0 else None,
                               next_text=items[group[pos + 1]][1] if pos + 1 < len(group) else None)
        if old:
            new_pen = json.loads(out.with_suffix(".qc.json").read_text())["chosen_penalty"]
            old_pen = json.loads(old[1].read_text())["chosen_penalty"]
            if old_pen <= new_pen:
                shutil.move(old[0], out)
                shutil.move(old[1], out.with_suffix(".qc.json"))
                print(f"[voice] {k}: new take not better ({new_pen} vs {old_pen}), old kept")
            else:
                old[0].unlink()
                old[1].unlink()
    takes = {k: round(float(sf.info(str(out)).duration), 3) for k, _, out in items if not k.startswith("card_")}
    job.takes.write_text(json.dumps(takes, indent=1), encoding="utf-8")
    flagged = {k: f for k, _, out in items if (f := _flag(out.with_suffix(".qc.json")))}
    print(f"[voice] characters voiced this run: {eng.chars_used}; left ≈ {credits_left() if credits_left() is not None else '?'}")
    print(f"[voice] flagged by Uzbek ASR ({len(flagged)}); names/abbreviations are usually ASR limits, "
          "re-voice only real slips:\n" + "\n".join(f"  {k}: {f}" for k, f in flagged.items()))


def mix(job: Job) -> None:
    takes = json.loads(job.takes.read_text())
    props = timing(job, takes)
    cc = _card(job)
    segs = [(s["start"] + LEAD, s["start"] + LEAD + takes[str(s["id"])] + 0.3, job.audio / f"{s['id']}.wav") for s in props["shots"]]
    wav = job.audio / "vocals.wav"
    total = cc.extend_vocals(None, props["durationSec"], wav, film_segments=segs)
    src = wav
    if job.data.get("music", True):  # the channel's own procedural score (copyright-free), same as the HoLEP film
        from src.audio.audio_score import AmbientScoreGenerator
        from src.audio.audio_mixer import AudioMixer

        score = AmbientScoreGenerator.generate(total + 0.5, job.audio / "score.wav", seed=int(job.data.get("musicSeed", 42)))
        src = job.audio / "master.wav"
        AudioMixer.mix(score, wav, src, bg_volume=0.24, vocal_volume=1.55, target_duration=total)
    rel = f"jobs/{job.public_name}/audio.m4a"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(src), "-c:a", "aac", "-b:a", "320k", "-ar", "48000",
                    str(STUDIO / "public" / rel)], check=True)
    props["audio"] = rel
    props["clinicTiming"] = cc.timeline()
    job.props.write_text(json.dumps(props, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[mix] {total:.1f} s with the clinic card{' + music' if src != wav else ''} -> studio/public/{rel}; props updated")


# ------------------------------------------------------------------ picture

def stills(job: Job, ks: list[float], only: str | None) -> list[Path]:
    sheets = []
    for k in ks:
        out = job.work / f"stills_{k:g}"
        if out.exists():
            shutil.rmtree(out)
        out.mkdir(parents=True)
        env = dict(os.environ, K=str(k), PROPS=job.props_rel, OUT=str(out), **({"ONLY": only} if only else {}))
        subprocess.run(["node", "scripts/docfilm-stills.cjs"], cwd=STUDIO, env=env, check=True)
        n = len(list(out.glob("s*.png")))
        cols = 4
        sheet = job.work / f"sheet_{k:g}.png"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-pattern_type", "glob", "-i", str(out / "s*.png"), "-vf",
                        f"scale=480:270,tile={cols}x{max(1, -(-n // cols))}:padding=6:color=gray", "-frames:v", "1", str(sheet)], check=True)
        sheets.append(sheet)
        print(f"[stills] {n} shots at {k:g} -> {sheet.relative_to(ROOT)}")
    return sheets


def qa(path: Path) -> bool:
    from src.films.remotion_medkit import freeze_spans
    from src.media.video_builder import VideoBuilder

    flick, frz = VideoBuilder.detect_video_flicker(str(path)), freeze_spans(str(path))
    print(f"[qa] flicker {flick}  freeze {frz}")
    return not flick and not frz


def render(job: Job, final: bool, title: str | None) -> Path:
    job.work.mkdir(parents=True, exist_ok=True)
    out = job.work / ("final_4k.pending.mp4" if final else "draft_1080p.mp4")
    cmd = ["npx", "remotion", "render", "src/index.ts", "DocFilm", str(out), f"--props={json.dumps({'propsFile': job.props_rel})}",
           *RENDER_FLAGS, "--crf=18" if final else "--crf=20", f"--scale={2 if final else 1}"]
    subprocess.run(cmd, cwd=STUDIO, check=True)
    if not qa(out):
        rej = out.with_name(out.stem.replace(".pending", "") + ".REJECTED.mp4")
        out.replace(rej)
        raise SystemExit(f"[render] QA failed -> {rej.relative_to(ROOT)}")
    if not final:
        print(f"[render] draft OK -> {out.relative_to(ROOT)}")
        return out
    from src.films.remotion_medkit import default_video_output

    dst = default_video_output(job.data["name"], title or job.data.get("title"), OUTPUT)  # ~/Downloads/medialab/<title>/<title>.mp4
    dst.parent.mkdir(parents=True, exist_ok=True)
    out.replace(dst)
    print(f"[render] final -> {shown(dst)}")
    return dst


def cover(job: Job, title: str | None) -> Path:
    """The film's ONE cover from `cover` in shots.json -> ~/Downloads/medialab/<title>.jpg, embedded if the film exists."""
    from src.media.video_builder import VideoBuilder

    if not job.data.get("cover"):
        raise SystemExit("[cover] add a `cover` block to shots.json (see studio/src/docfilm/Cover.tsx)")
    timing(job, json.loads(job.takes.read_text())) if job.takes.exists() else timing(job)
    job.work.mkdir(parents=True, exist_ok=True)
    png = job.work / "cover.png"
    k = float(job.data["cover"].get("art", {}).get("k", 0.9))
    subprocess.run(["npx", "remotion", "still", "src/index.ts", "DocCover", str(png), f"--frame={round(k * 99)}", "--scale=2",
                    f"--props={json.dumps({'propsFile': job.props_rel})}", "--timeout=90000"], cwd=STUDIO, check=True)
    name = title or job.data.get("title", job.data["name"])
    folder = OUTPUT / name  # one folder per film
    jpg = folder / f"{name}.jpg"
    folder.mkdir(parents=True, exist_ok=True)
    for q in (2, 3, 4, 6):  # YouTube: < 2 MB
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(png), "-q:v", str(q), str(jpg)], check=True)
        if jpg.stat().st_size < 2_000_000:
            break
    film = folder / f"{name}.mp4"
    if film.exists():
        VideoBuilder.embed_cover_art(film, jpg)
    print(f"[cover] {shown(jpg)} ({jpg.stat().st_size / 1e6:.2f} MB){' embedded in ' + film.name if film.exists() else ''}")
    # the reel's own vertical cover, same spec laid out 2160x3840, embedded into the reel if it exists
    vpng = job.work / "reel_cover.png"
    subprocess.run(["npx", "remotion", "still", "src/index.ts", "DocReelCover", str(vpng), f"--frame={round(k * 99)}", "--scale=2",
                    f"--props={json.dumps({'propsFile': job.props_rel})}", "--timeout=90000"], cwd=STUDIO, check=True)
    (folder / name).mkdir(parents=True, exist_ok=True)  # the film's reel: its own folder titled like the film
    vjpg = folder / name / f"{name}.jpg"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(vpng), "-q:v", "3", str(vjpg)], check=True)
    reel_mp4 = folder / name / f"{name}.mp4"
    if reel_mp4.exists():
        VideoBuilder.embed_cover_art(reel_mp4, vjpg)
    print(f"[cover] {shown(vjpg)}{' embedded in ' + reel_mp4.name if reel_mp4.exists() else ''}")
    return jpg


# every file is named by the title only (owner, 2026-12-16): the YouTube text is <title>.txt, in Cyrillic.
YT_SUFFIX = ".txt"
_KEEP = re.compile(r"https?://\S+|\S+@\S+|\b[\w-]+\.uz\b|\b[IVX]+\b(?= ·)|\+?\d[\d -]{6,}\d")
_BRANDS = [
    (re.compile(r"\b(?:Xolep|HoLEP)\s*\((?:HoLEP|Xolep)\)"), "ХОЛЕП"), (re.compile(r"\b(?:Milep|MiLEP)\s*\((?:MiLEP|Milep)\)"), "МИЛЕП"),
    (re.compile(r"\b(?:HoLEP|Xolep)\b"), "ХОЛЕП"), (re.compile(r"\b(?:MiLEP|Milep)\b"), "МИЛЕП"),
    (re.compile(r"\bYouTube(?:'ga)?\b"), "Ютуб"), (re.compile(r"\bUzbekistan\b"), "Ўзбекистон"),
]
_FIX = [("онсултац", "онсультац"), ("ОНСУЛТАЦ", "ОНСУЛЬТАЦ"), ("Ютубга", "Ютубга")]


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


def description(job: Job) -> Path:
    """YouTube description -> data/jobs/<job>/YOUTUBE.txt and ~/Downloads/medialab/<title>/<title>.txt.

    Intro = `description` in shots.json (Latin). Chapter names = `yt` of each chapter, else its label in Latin
    (hook -> "Sizda ham shundaymi?", first unlabelled chapter -> "Kirish"). Sources = last column of RESEARCH.md's
    fact table (rows marked "not voiced"/"Not used" are skipped). Timestamps come from props.json (run `mix` first)."""
    from src.voice.uzbek_normalizer import cyrillic_to_latin

    props = json.loads(job.props.read_text(encoding="utf-8"))
    names = {c["id"]: c.get("yt") or (cyrillic_to_latin(c["label"]).title().replace(" · ", " · ") if c["label"] else "")
             for c in job.data["chapters"]}
    names.setdefault("hook", "Sizda ham shundaymi?")
    if not names.get("hook"):
        names["hook"] = "Sizda ham shundaymi?"
    seen, marks = set(), []
    for s in props["shots"]:
        ch = s["chapter"]
        if ch in seen:
            continue
        seen.add(ch)
        name = names.get(ch) or ("Kirish" if not marks or marks[-1][1] == names.get("hook") else "Xulosa")
        t0 = 0 if not marks else int(s["start"])
        marks.append((t0, name))
    chapters = "\n".join(f"{t // 60}:{t % 60:02d} {n}" for t, n in marks)
    sources, research = [], job.dir / "RESEARCH.md"
    if research.exists():
        for row in research.read_text(encoding="utf-8").splitlines():
            cells = [c.strip() for c in row.strip().strip("|").split("|")]
            if len(cells) < 3 or not re.match(r"F\d", cells[0]) or re.search(r"not voiced|not used", row, re.I):
                continue
            src = re.sub(r"\*\*", "", cells[-1])
            pmids = set(re.findall(r"PMID (\d+)", src))
            known = {p for s in sources for p in re.findall(r"PMID (\d+)", s)}
            if src not in sources and not (pmids and pmids <= known):
                sources.append(src)
    brand = (STUDIO / "src" / "medkit" / "brand.ts").read_text(encoding="utf-8")
    clinic = re.search(r"CLINIC_DESCRIPTION = `(.*?)`", brand, re.S).group(1)
    # sources stay as published (author, journal, PMID, URL); everything else in the channel's script
    conv = (lambda x: x) if job.latin else to_cyr
    head = ("Mundarija", "Manbalar", "SARLAVHA", "TAVSIF", "TEGLAR") if job.latin else ("Мундарижа", "Манбалар", "САРЛАВҲА", "ТАВСИФ", "ТЕГЛАР")
    text = "\n\n".join(x for x in [
        conv(job.data.get("description", job.data.get("title", ""))),
        f"{head[0]}:\n" + conv(chapters),
        conv(clinic),
        f"{head[1]}:\n" + "\n".join(f"{i}. {s}" for i, s in enumerate(sources, 1)) if sources else "",
        conv("Video umumiy ma'lumot uchun. Sizga qaysi davolash usuli mos ekanini urolog shifokor tekshiruvdan so'ng aytadi."),
    ] if x)
    out = job.dir / "YOUTUBE.txt"
    out.write_text(text + "\n", encoding="utf-8")
    title = job.data.get("title", job.data["name"])
    tags = ", ".join(dict.fromkeys(conv(t) for t in job.data.get("tags", [])))
    folder = OUTPUT / title
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f"{title}{YT_SUFFIX}").write_text(
        f"{head[2]}:\n{conv(job.data.get('ytTitle', title))}\n\n{head[3]}:\n{text}\n"
        + (f"\n{head[4]}:\n{tags}\n" if tags else ""), encoding="utf-8")
    print(f"[description] {len(marks)} chapters, {len(sources)} sources -> {out.relative_to(ROOT)} + {shown(folder)}/ "
          f"({title}.txt)")
    return out


# ------------------------------------------------------------------ Instagram reel
REEL_GAP = 0.3    # pause between sentences: reels run tighter than the film
REEL_TAIL = 2.6   # the end card holds after the last line
# video files carry ONLY the title (no "рилс" etc.). In Downloads every reel/Short has its own folder named by its title
# right inside the film folder, the film's own reel titled like the film (owner, 2026-12-23: no `shorts/` level there);
# the hand-written Short texts stay in projects/<film>/shorts/ (repo)
REEL_DIR = "shorts"


def latin_screen(text: str) -> str:
    """Narration Latin -> on-screen Latin: o‘ g‘ with U+2018, the tutuq belgisi as ’."""
    return re.sub(r"(?<=[oOgG])'", "‘", text).replace("'", "’")


def _caption_chunks(text: str, t0: float, t1: float, max_words: int = 3, max_chars: int = 20, latin: bool = False,
                    exact: list | None = None) -> list:
    """Caption chunks (the film's script) for one take: words timed in proportion to their length inside the speech
    span [t0, t1] (the takes are one even tempo, so this stays within a syllable or two), or, with `exact`
    [(word as written, start, end)] from ElevenLabs forced alignment, at the very moment the voice says each word."""
    screen = latin_screen if latin else to_cyr
    if exact:
        timed = [{"w": screen(w.replace(" —", "")), "s": round(a, 3), "e": round(b, 3)} for w, a, b in exact if w != "—"]
    else:
        words = screen(text).replace("—", " — ").split()
        words = [w for w in words if w != "—"]
        weights = [max(2, len(re.sub(r"[^\w]", "", w))) + 1 for w in words]
        total, acc, timed = sum(weights), 0.0, []
        for w, wt in zip(words, weights):
            a = t0 + (t1 - t0) * acc / total
            acc += wt
            timed.append({"w": w, "s": round(a, 3), "e": round(t0 + (t1 - t0) * acc / total, 3)})
    chunks, cur = [], []
    for tw in timed:
        if cur and (len(cur) >= max_words or sum(len(x["w"]) + 1 for x in cur) + len(tw["w"]) > max_chars):
            chunks.append(cur)
            cur = []
        cur.append(tw)
        if tw["w"][-1] in ".?!:;,":
            chunks.append(cur)
            cur = []
    if cur:
        chunks.append(cur)
    return [{"start": c[0]["s"], "end": c[-1]["e"], "words": c} for c in chunks]


class ReelOut:
    """Where one reel lives. The film's own reel (`reel` block): props/work files `reel_*`, the final at
    <film>/<film title>/<film title>.mp4. A named Short (`reels` list): `reel_<name>_*` files, its own folder
    <film>/<title>/ with <title>.mp4, <title>.jpg (cover, embedded) and <title>.txt (the one text for YouTube and
    Instagram, written by hand in projects/<film>/shorts/<title>.txt)."""

    def __init__(self, job: Job, name: str | None):
        film = job.data.get("title", job.data["name"])
        if name:
            if name not in job.reels:
                raise SystemExit(f"[reel] no reel {name!r} in `reels`: {', '.join(job.reels) or 'none'}")
            self.spec = job.reels[name]
            self.title = self.spec["title"]
            self.stem = f"reel_{name}"
            self.folder = OUTPUT / film / self.title
            self.text = ROOT / "projects" / film / job.reel_dir / f"{self.title}.txt"
        else:
            self.spec = job.data.get("reel")
            if not self.spec:
                raise SystemExit("[reel] add a `reel` block to shots.json: {\"shots\": [ids], \"hook\": \"…\"}")
            self.title, self.stem = film, "reel"
            self.folder, self.text = OUTPUT / film / film, None
        self.name = name
        # a Short picks its own look (owner, 2026-12-23: not every Short on the film's background); default = the film's
        self.style = docfilm_style(self.spec["style"]) if self.spec.get("style") else job.style
        self.props = job.public / f"{self.stem}_props.json"
        self.props_rel = f"jobs/{job.public_name}/{self.stem}_props.json"
        self.audio_rel = f"jobs/{job.public_name}/{self.stem}_audio.m4a"
        self.work = job.work / "reels" / name if name else job.work
        self.prefix = "" if name else "reel_"   # file names inside `work`
        self.cover_png = self.work / f"{self.prefix}cover.png"


def reel(job: Job, final: bool, stills: bool = False, silent: bool = False, name: str | None = None) -> Path:
    """Instagram reel / YouTube Short (1080 x 1920) from the film's own voiced lines: `reel.shots` (or one of `reels`)
    picks the sentences, the takes are reused (no new voice credits; a Short's own `lines` are voiced once by `voice`),
    the channel score runs under them, captions (in the film's script) follow the voice, and a vertical clinic card
    closes it (the clinicCall line). Draft -> data/jobs/remotion/<name>/[reels/<reel>/]reel.mp4;
    --final -> 4K (2160 x 3840) in ~/Downloads/medialab/<film title>/<reel title>/ (QA-gated).

    `silent` (also the default while a line of the reel has no take yet): the speech length of every line is
    estimated from its syllables at the films' tempo, there is no audio, and the draft is for reviewing the picture
    before any voice credits are spent. A golden Short is a job whose `reel` lists all of its shots."""
    out = ReelOut(job, name)
    spec = out.spec
    takes = json.loads(job.takes.read_text()) if job.takes.exists() else {}
    silent = silent or any(str(x) not in takes for x in spec["shots"])
    if silent and final:
        raise SystemExit("[reel] --final needs the voice: run `voice` and `mix` first")
    if silent:
        from src.voice.uzbek_asr import count_syllables

        takes = {str(s["id"]): count_syllables(s["narration"]) / SYL_RATE for s in job.lines}
    by_id = {str(s["id"]): s for s in job.lines}
    t, shots, segs = 0.0, [], []
    for sid in map(str, spec["shots"]):
        s, speech = by_id[sid], takes[sid]
        clinic = s["kind"] == "clinicCall"
        dur = LEAD + speech + (REEL_TAIL if clinic and sid == str(spec["shots"][-1]) else REEL_GAP)
        shot = {k: v for k, v in s.items() if k not in ("narration", "sub")}
        shot.update(_reel_framing(spec, s))
        shot.update({"start": round(t, 3), "end": round(t + dur, 3), "speech": [round(LEAD / dur, 4), round((LEAD + speech) / dur, 4)],
                     "captions": [] if clinic else _caption_chunks(s["narration"], t + LEAD, t + LEAD + speech, latin=job.latin,
                                                                   exact=_exact_words(job, sid, s["narration"], t + LEAD) if final and name else None)})
        shots.append(shot)
        segs.append((t + LEAD, job.audio / f"{sid}.wav"))
        t += dur
    rel = None if silent else _reel_audio(job, segs, t, out)
    props = {"name": job.data["name"], "fps": job.data["fps"], "width": 1080, "height": 1920, "durationSec": round(t, 3),
             "chapters": [], "timeline": job.data.get("timeline", []), "logo": job.data.get("logo", job.logo),
             "script": job.data.get("script", "cyrillic"), "style": out.style,
             "audio": rel, "shots": shots, "endPill": spec.get("endPill")}
    job.public.mkdir(parents=True, exist_ok=True)
    out.props.write_text(json.dumps(props, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[reel] {name or 'film reel'} ({out.style}): {len(shots)} lines, {t:.1f} s{' (silent, estimated timing)' if silent else ''} "
          f"-> {out.props.relative_to(ROOT)}")
    return _reel_render(job, props, final, stills, silent, out)


def _exact_words(job: Job, sid: str, text: str, at: float) -> list | None:
    """The take's words at the moments the voice says them (ElevenLabs forced alignment of the known text, a few
    credits per sentence once, cached beside the take as <take>.align.json and shared by every Short); None (timing
    in proportion) if the alignment fails, so a final never stops on it."""
    from src.voice.forced_align import align

    try:
        return [(w.text, at + w.start, at + w.end) for w in align(job.audio / f"{sid}.wav", text)]
    except Exception as e:  # noqa: BLE001  network, credits, a word-count mismatch
        print(f"[reel] {sid}: word timing estimated ({str(e)[:120]})")
        return None


def reel_cover(job: Job, out: ReelOut) -> Path:
    """A named Short's own vertical cover (its `cover` block: question lines, answer, tag, art from the film's
    catalogue) -> <work>/cover.png. The film's own reel takes its cover from `cover` (made by `cover <job>`)."""
    spec = out.spec.get("cover")
    if not spec:
        raise SystemExit(f"[reel] {out.name}: add a `cover` block (lines, answer, tag, art) to the reel")
    cprops = job.public / f"{out.stem}_cover.json"
    cprops.write_text(json.dumps({"name": job.data["name"], "title": latin_screen(out.title) if job.latin else out.title, "cover": spec, "fps": job.data["fps"],
                                  "script": job.data.get("script", "cyrillic"), "style": out.style}, ensure_ascii=False, indent=1),
                      encoding="utf-8")
    out.work.mkdir(parents=True, exist_ok=True)
    k = float(spec.get("art", {}).get("k", 0.9))
    subprocess.run(["npx", "remotion", "still", "src/index.ts", "DocReelCover", str(out.cover_png), f"--frame={round(k * 99)}", "--scale=2",
                    f"--props={json.dumps({'propsFile': f'jobs/{job.public_name}/{out.stem}_cover.json'})}", "--timeout=90000"],
                   cwd=STUDIO, check=True, capture_output=True)
    print(f"[reel] cover -> {out.cover_png.relative_to(ROOT)}")
    return out.cover_png


def _reel_audio(job: Job, segs: list, t: float, out: "ReelOut") -> str:
    """The approved takes on the reel's own timeline over the channel score -> studio/public/jobs/<name>/reel_audio.m4a."""
    import numpy as np
    import soundfile as sf

    # vocals: the approved takes on the reel's own timeline
    sr = sf.info(str(segs[0][1])).samplerate
    vox = np.zeros(int((t + 0.5) * sr), dtype=np.float32)
    for at, wav in segs:
        a, r = sf.read(str(wav), dtype="float32")
        if a.ndim > 1:
            a = a.mean(axis=1)
        i = int(at * sr)
        vox[i:i + len(a)] += a[: len(vox) - i]
    out.work.mkdir(parents=True, exist_ok=True)
    vwav, mwav = out.work / f"{out.prefix}vocals.wav", out.work / f"{out.prefix}master.wav"
    sf.write(str(vwav), vox, sr)
    from src.audio.audio_score import AmbientScoreGenerator
    from src.audio.audio_mixer import AudioMixer

    score = AmbientScoreGenerator.generate(t + 0.5, out.work / f"{out.prefix}score.wav", seed=int(job.data.get("musicSeed", 42)) + 7)
    AudioMixer.mix(score, vwav, mwav, bg_volume=0.24, vocal_volume=1.55, target_duration=t)
    rel = out.audio_rel
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(mwav), "-c:a", "aac", "-b:a", "256k", "-ar", "48000", str(STUDIO / "public" / rel)], check=True)
    return rel


def _reel_render(job: Job, props: dict, final: bool, stills: bool, silent: bool, out: ReelOut | None = None) -> Path:
    out = out or ReelOut(job, None)
    shots, wd, pre = props["shots"], out.work, out.prefix
    pfile = json.dumps({"propsFile": out.props_rel})
    if stills:  # one frame per line at 60 % of it, tiled, before any render (+ a named Short's own cover)
        d = wd / f"{pre}stills"
        shutil.rmtree(d, ignore_errors=True)
        d.mkdir(parents=True)
        for i, s in enumerate(shots):
            fr = int((s["start"] + 0.6 * (s["end"] - s["start"])) * props["fps"])
            subprocess.run(["npx", "remotion", "still", "src/index.ts", "DocReel", str(d / f"s{i:02d}.png"), f"--frame={fr}", "--scale=0.5",
                            f"--props={pfile}", "--timeout=90000"], cwd=STUDIO, check=True, capture_output=True)
        sheet = wd / f"{pre}sheet.png"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-pattern_type", "glob", "-i", str(d / "s*.png"), "-vf",
                        f"scale=360:640,tile=5x{-(-len(shots) // 5)}:padding=6:color=gray", "-frames:v", "1", str(sheet)], check=True)
        print(f"[reel] stills -> {sheet.relative_to(ROOT)}")
        if out.name:
            reel_cover(job, out)
        return sheet
    wd.mkdir(parents=True, exist_ok=True)
    mp4 = wd / ("reel.pending.mp4" if final else ("reel.silent.mp4" if silent else "reel.mp4"))
    subprocess.run(["npx", "remotion", "render", "src/index.ts", "DocReel", str(mp4), f"--props={pfile}", *RENDER_FLAGS, "--crf=18",
                    f"--scale={2 if final else 1}"],  # final = 4K vertical (2160 x 3840)
                   cwd=STUDIO, check=True)
    if not qa(mp4):
        rej = mp4.with_name("reel.REJECTED.mp4")
        mp4.replace(rej)
        raise SystemExit(f"[reel] QA failed -> {rej.relative_to(ROOT)}")
    if not final:
        print(f"[reel] draft OK -> {mp4.relative_to(ROOT)}")
        return mp4
    title = out.title
    dst = out.folder / f"{title}.mp4"
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.exists() and not out.name:
        dst = dst.with_name(f"{title} ({'yangi' if job.latin else 'янги'}).mp4")
    vjpg = out.folder / f"{title}.jpg"
    if out.name:  # a named Short makes its own cover now; the film's reel uses the one `cover` made
        reel_cover(job, out)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(out.cover_png), "-q:v", "3", str(vjpg)], check=True)
    if out.cover_png.exists():
        prepend_cover(mp4, out.cover_png, dst)  # Instagram picks the first frame as the cover
        mp4.unlink()
    else:
        print("[reel] no reel cover yet: run `cover` first, then `reel --final` again to put it at the start")
        mp4.replace(dst)
    if vjpg.exists():
        from src.media.video_builder import VideoBuilder
        VideoBuilder.embed_cover_art(dst, vjpg)
    if out.text:  # the one description, written by hand in the registry; missing = reported, never invented
        if out.text.exists():
            shutil.copyfile(out.text, out.folder / out.text.name)
        else:
            print(f"[reel] no text yet: write {out.text.relative_to(ROOT)} (title, description, tags)")
    print(f"[reel] final -> {shown(dst)}{' (cover embedded)' if vjpg.exists() else ''}")
    return dst


def prepend_cover(src: Path, png: Path, dst: Path, sec: float = 1.0) -> Path:
    """The Remotion cover still held `sec` s (silent) before the reel, so Instagram's default cover = the thumbnail
. Re-encoded once (CRF 18): stream-copy concat of two encodes breaks on some players."""
    fps = 25
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", str(fps), "-t", str(sec), "-i", str(png),
                    "-f", "lavfi", "-t", str(sec), "-i", "anullsrc=r=48000:cl=stereo", "-i", str(src),
                    "-filter_complex", f"[0:v]format=yuv420p,setsar=1,fps={fps}[cv];[2:v:0]setsar=1,fps={fps}[mv];"
                                       "[cv][1:a][mv][2:a:0]concat=n=2:v=1:a=1[v][a]",
                    "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-profile:v", "high", "-preset", "medium", "-crf", "18",
                    "-pix_fmt", "yuv420p", "-r", str(fps), "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                    "-movflags", "+faststart", str(dst)], check=True)
    return dst


def _size(p: Path) -> int:
    return p.stat().st_size if p.is_file() else sum(f.stat().st_size for f in p.rglob("*") if f.is_file())


def leftovers(job: Job) -> list[Path]:
    """What a finished film no longer needs; all of it is rebuilt by stills/render/mix/reel without voice credits.
    Kept: shots.json, SCRIPT/RESEARCH/YOUTUBE text, the voice takes + QC (they cost credits and feed later Shorts),
    takes.json and studio/public/jobs/<job>/ (props + audio, so a re-render is one command). Downloads is never touched."""
    found = [job.work] + [job.audio / f for f in ("vocals.wav", "master.wav", "score.wav")] + [job.dir / "voice_test"]
    return [p for p in found if p.exists()]


def clean(job: Job) -> int:
    """Last step of every project (after the project is registered): delete the leftovers."""
    paths = leftovers(job)
    freed = sum(_size(p) for p in paths)
    for p in paths:
        shutil.rmtree(p) if p.is_dir() else p.unlink()
        print(f"[clean] - {p.relative_to(ROOT)}")
    print(f"[clean] {job.dir.name}: {len(paths)} items, {freed / 1e6:.0f} MB freed")
    return freed


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["check", "timing", "stills", "voice", "mix", "render", "cover", "description", "reel", "clean"])
    ap.add_argument("job", help="folder name under data/jobs/")
    ap.add_argument("--redo", default="", help="voice: comma-separated line ids to re-voice (better take kept)")
    ap.add_argument("--k", default="0.5,0.9", help="stills: shot progress points")
    ap.add_argument("--only", default=None, help="stills: comma-separated shot ids")
    ap.add_argument("--final", action="store_true", help="render: 4K master to ~/Downloads/medialab after QA")
    ap.add_argument("--stills", action="store_true", help="reel: props + audio + one still per line, no render")
    ap.add_argument("--silent", action="store_true", help="reel: estimated timing, no audio (review before voicing)")
    ap.add_argument("--reel", default=None, help="reel: a Short from `reels` by name, a comma list, or all (default: the film's own reel)")
    ap.add_argument("--title", default=None, help="render --final: publish title (file name)")
    a = ap.parse_args()
    job = Job(a.job)
    if a.cmd == "check":
        sys.exit(0 if check(job) else 1)
    elif a.cmd == "timing":
        timing(job)  # estimate; after voicing `mix` re-times from the real takes
    elif a.cmd == "stills":
        stills(job, [float(x) for x in a.k.split(",")], a.only)
    elif a.cmd == "voice":
        voice(job, {x.strip() for x in a.redo.split(",") if x.strip()})
    elif a.cmd == "mix":
        mix(job)
    elif a.cmd == "description":
        description(job)
    elif a.cmd == "reel":
        names = list(job.reels) if a.reel == "all" else (a.reel.split(",") if a.reel else [None])
        for n in names:
            reel(job, a.final, a.stills, a.silent, n)
    elif a.cmd == "cover":
        cover(job, a.title)
    elif a.cmd == "clean":
        clean(job)
    else:
        render(job, a.final, a.title)


if __name__ == "__main__":
    main()
