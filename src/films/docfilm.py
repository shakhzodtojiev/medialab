"""DocFilm pipeline: one shots.json -> voiced, timed, QA'd documentary in the premium gold DocFilm style.

A film is ONLY `data/jobs/<job>/shots.json` (+ SSENARIY.md / RESEARCH.md for people). Everything else is
this module and the Remotion kit in studio/src/docfilm/ (object catalogue: studio/src/docfilm/CATALOG.md).
Python never draws: it checks, times, voices, mixes and QA-gates; Remotion renders.

    uv run python -m src.films.docfilm check  <job>            # kinds exist, no digits / hard words in speech
    uv run python -m src.films.docfilm timing <job>            # estimated timing -> props.json (silent preview)
    uv run python -m src.films.docfilm stills <job> [--k 0.5,0.9] [--only k1,k2]   # contact sheet(s)
    uv run python -m src.films.docfilm tts    <job> [--engine E --voice V | --speaker S]   # show / pin the voice
    uv run python -m src.films.docfilm voice  <job> [--redo id,id]   # 1 take per line (credit saving)
    uv run python -m src.films.docfilm mix    <job>            # vocals + clinic card -> audio.m4a, real timing
    uv run python -m src.films.docfilm render <job> [--final --title "<publish title>"]
    uv run python -m src.films.docfilm description <job>       # YouTube text: chapters, sources, clinic
    uv run python -m src.films.docfilm cover  <job>            # the ONE cover -> data/output/<title>.jpg (+ embed)

`<job>` is the folder name under data/jobs/. shots.json keys: name, title, fps, chapters, timeline, shots
and optionally `public` (studio/public/jobs/<public>/, default = name) and `tts`, the film's own voice:
{"engine": "elevenlabs", "voice": "farruh"} (default), {"engine": "voicelab", "voice": "amir"} or
{"engine": "navoiy", "speaker": "<profile>"} (see src/voice/tts/choice.py; older films: `voice` = ElevenLabs id).
--engine / --voice / --model / --speaker override it for one command; `tts` with them saves it in shots.json.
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
OUTPUT = ROOT / "data" / "output"

SYL_RATE = 5.75      # the films' even tempo
LEAD = 0.35          # picture settles before the voice starts
BREATH = 0.55        # pause after each sentence
CHAPTER_HOLD = 1.0   # chapter cards breathe a little longer
MIN_SHOT = 2.6
FARRUH = "9TwIsobDB8LwfbmaVTlt"  # ElevenLabs "Farruh - Confident", the documentaries' voice
DEFAULT_TTS = {"engine": "elevenlabs", "voice": FARRUH}
RENDER_FLAGS = ["--concurrency=7", "--timeout=90000", "--gl=angle", "--disable-shared-memory-capture"]


class Job:
    def __init__(self, name: str, **tts: str | None):
        """`tts` = one-command overrides of the film's voice: engine, voice, model, speaker."""
        from src.voice.tts.choice import VoiceChoice

        self.dir = ROOT / "data" / "jobs" / name
        self.spec = self.dir / "shots.json"
        self.data = json.loads(self.spec.read_text(encoding="utf-8"))
        self.public_name = self.data.get("public", self.data["name"])
        self.public = STUDIO / "public" / "jobs" / self.public_name
        self.props = self.public / "props.json"
        self.props_rel = f"jobs/{self.public_name}/props.json"
        self.tts = VoiceChoice.from_spec(self.data, DEFAULT_TTS, **tts)
        self.voice_id = self.tts.voice_id
        self.audio = self.dir / "audio" / self.tts.folder
        # clinic end card in the film's own voice, shared by every film in that voice (no re-voicing)
        self.card = ROOT / "data" / "jobs" / "clinic_card" / "audio" / self.audio.name
        self.takes = self.dir / "takes.json"
        self.work = WORK / self.public_name

    @property
    def shots(self) -> list:
        return self.data["shots"]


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


def check(job: Job) -> bool:
    known, ok = kinds(), True
    for s in job.shots:
        if s["kind"] not in known:
            print(f"[check] shot {s['id']}: unknown kind '{s['kind']}' (see studio/src/docfilm/CATALOG.md)")
            ok = False
        if re.search(r"\d", s["narration"]):
            print(f"[check] shot {s['id']}: digits in narration (write numbers as words)")
            ok = False
    for sid, msg in chapter_number_mismatches(job.shots):
        print(f"[check] shot {sid}: {msg}")
        ok = False
    ids = [str(s["id"]) for s in job.shots]
    if len(ids) != len(set(ids)):
        print("[check] duplicate shot ids")
        ok = False
    from src.voice.tts_lexicon import warn_hard_words

    for s in job.shots:
        if warn_hard_words(s["narration"], f"shot {s['id']}: "):
            ok = False
    print(f"[check] {len(job.shots)} shots, {sum(len(s['narration']) for s in job.shots)} chars of narration -> {'OK' if ok else 'FIX ABOVE'}")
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
             "logo": job.data.get("logo", "brand/logo_kirill.png"),  # clinic logo, 3D coin top right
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
    items = [(str(s["id"]), s["narration"], job.audio / f"{s['id']}.wav") for s in job.shots]
    cc = _card(job)
    items += [(f"card_{ln['id']}", ln["text"], cc.take_path(i)) for i, ln in enumerate(cc.LINES)]
    return items


def _flag(report: Path) -> str:
    d = json.loads(report.read_text(encoding="utf-8"))
    if not d.get("takes"):
        return ""
    tk = min(d["takes"], key=lambda x: x.get("penalty", 0))  # local engines' reports may lack some fields
    bad = []
    if tk.get("missing_words"):
        bad.append("missing " + ",".join(tk["missing_words"]))
    if (tk.get("cer") or 0) > 0.12:
        bad.append(f"cer {tk['cer']:.2f}")
    if tk.get("unnatural_pauses") or tk.get("internal_gaps"):
        bad.append("pause")
    return "; ".join(bad) + (f"  | heard: {tk.get('uz_transcript', '')}" if bad else "")


def _reuse_takes(job: Job, missing: list) -> list[str]:
    """Copy an existing take (wav + qc.json) of the very same sentence in the same voice from any job (this one too,
    under another shot id):
    films share lines (clinic phone, method facts), and a reused take costs no credits.
    Only the same engine + voice folder is searched, so another speaker's clone is never reused."""
    if not missing:
        return []
    index: dict[str, Path] = {}
    for qc in (ROOT / "data" / "jobs").glob(f"*/audio/{job.audio.name}/*.qc.json"):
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
        if qc and qc != out.with_suffix(".qc.json") and job.tts.take_ok(qc.with_name(qc.name.replace(".qc.json", ".wav")), txt):
            out.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(qc.with_name(qc.name.replace(".qc.json", ".wav")), out)
            shutil.copy(qc, out.with_suffix(".qc.json"))
            done.append(k)
    return done


def voice(job: Job, redo: set[str]) -> None:
    import soundfile as sf

    os.environ.setdefault("MEDIALAB_TARGET_SYL_RATE", str(SYL_RATE))  # even tempo by atempo, no credits
    ch = job.tts
    left = ch.credits_left()
    eng = ch.make_engine(max_takes=1, char_budget=(left - 300) if left else None)
    ref = ch.reference()
    if ch.kind == "local" and not (ref[0] and Path(ref[0]).exists()):
        raise SystemExit(f"[voice] speaker '{ch.speaker}' has no reference audio: ./medialab voices list")
    items = _items(job)
    ok = ch.take_ok
    reused = _reuse_takes(job, [(k, txt, out) for k, txt, out in items if k not in redo and not ok(out, txt)])
    if reused:
        print(f"[voice] reused {len(reused)} QC'd takes of the same text from other jobs (0 credits): {', '.join(reused)}")
    todo = [i for i, (k, txt, out) in enumerate(items) if k in redo or not ok(out, txt)]
    need = sum(ch.cost(eng, items[i][1]) for i in todo)
    print(f"[voice] {ch.label()} -> audio/{job.audio.name}: {len(todo)}/{len(items)} lines to voice, "
          + (f"{need} credits; account has {left}" if ch.kind == "cloud" else "local, no credits"))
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
        ch.synthesize(eng, txt, out, ref=ref,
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
    if ch.kind == "cloud":
        print(f"[voice] credits used this run: {getattr(eng, 'chars_used', 0)}; left ≈ {ch.credits_left()}")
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

    dst = default_video_output(job.data["name"], title or job.data.get("title"), OUTPUT)  # data/output/<title>/<title>.mp4
    dst.parent.mkdir(parents=True, exist_ok=True)
    out.replace(dst)
    print(f"[render] final -> {dst.relative_to(ROOT)}")
    return dst


def cover(job: Job, title: str | None) -> Path:
    """The film's ONE cover from `cover` in shots.json -> data/output/<title>.jpg, embedded if the film exists."""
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
    print(f"[cover] {jpg.relative_to(ROOT)} ({jpg.stat().st_size / 1e6:.2f} MB){' embedded in ' + film.name if film.exists() else ''}")
    # the reel's own vertical cover, same spec laid out 2160x3840, embedded into the reel if it exists
    vpng = job.work / "reel_cover.png"
    subprocess.run(["npx", "remotion", "still", "src/index.ts", "DocReelCover", str(vpng), f"--frame={round(k * 99)}", "--scale=2",
                    f"--props={json.dumps({'propsFile': job.props_rel})}", "--timeout=90000"], cwd=STUDIO, check=True)
    (folder / REEL_DIR).mkdir(parents=True, exist_ok=True)
    vjpg = folder / REEL_DIR / f"{name}.jpg"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(vpng), "-q:v", "3", str(vjpg)], check=True)
    reel_mp4 = folder / REEL_DIR / f"{name}.mp4"
    if reel_mp4.exists():
        VideoBuilder.embed_cover_art(reel_mp4, vjpg)
    print(f"[cover] {vjpg.relative_to(ROOT)}{' embedded in ' + reel_mp4.name if reel_mp4.exists() else ''}")
    return jpg


# titles, file/folder names and the YouTube/to-do texts are all in Cyrillic (like the screen text).
YT_SUFFIX, TODO_SUFFIX = " — Ютуб.txt", " — текшириш.txt"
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
    """YouTube description -> data/jobs/<job>/YOUTUBE.txt and data/output/<title> — YouTube.txt (+ — tekshirish.txt).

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
    # sources stay as published (author, journal, PMID, URL); everything else in Cyrillic
    text = "\n\n".join(x for x in [
        to_cyr(job.data.get("description", job.data.get("title", ""))),
        "Мундарижа:\n" + to_cyr(chapters),
        to_cyr(clinic),
        "Манбалар:\n" + "\n".join(f"{i}. {s}" for i, s in enumerate(sources, 1)) if sources else "",
        to_cyr("Video umumiy ma'lumot uchun. Sizga qaysi davolash usuli mos ekanini urolog shifokor tekshiruvdan so'ng aytadi."),
    ] if x)
    out = job.dir / "YOUTUBE.txt"
    out.write_text(text + "\n", encoding="utf-8")
    title = job.data.get("title", job.data["name"])
    tags = ", ".join(dict.fromkeys(to_cyr(t) for t in job.data.get("tags", [])))
    folder = OUTPUT / title
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f"{title}{YT_SUFFIX}").write_text(
        f"САРЛАВҲА:\n{to_cyr(job.data.get('ytTitle', title))}\n\nТАВСИФ:\n{text}\n"
        + (f"\nТЕГЛАР:\n{tags}\n" if tags else ""), encoding="utf-8")
    todo = _todo(job, props)
    (folder / f"{title}{TODO_SUFFIX}").write_text(todo, encoding="utf-8")
    print(f"[description] {len(marks)} chapters, {len(sources)} sources -> {out.relative_to(ROOT)} + data/output/{title}/ "
          f"(Ютуб.txt, текшириш.txt)")
    return out


def _todo(job: Job, props: dict) -> str:
    """What the owner still has to do before publishing: approve `check` claims, listen to `listen` lines."""
    narr = {str(s["id"]): s["narration"] for s in job.shots}
    at = {str(s["id"]): int(s["start"]) for s in props["shots"]}
    ts = lambda i: f"{at[i] // 60}:{at[i] % 60:02d}"  # noqa: E731
    checks = [str(s["id"]) for s in job.shots if s.get("check")]
    listen = sorted((str(i) for i in job.data.get("listen", [])), key=lambda i: at[i])
    lines = [f"{job.data.get('title', job.data['name'])} — жойлашдан олдин", ""]
    if checks:
        lines += ["1. Азиз ака тасдиқлаши керак (тўғрими, шундай айтилсинми?):"]
        lines += [f"   [ ] {ts(i)}  {to_cyr(narr[i])}" for i in checks] + [""]
    if listen:
        lines += [f"{2 if checks else 1}. Қулоқ билан текширинг (овоз текширувчи дастур шубҳа қилган сўзлар; хато бўлса фақат шу гап қайта ўқитилади):"]
        lines += [f"   [ ] {ts(i)}  {to_cyr(narr[i])}" for i in listen] + [""]
    lines += [f"Кейин: Ютубга юклаш, сарлавҳа/тавсиф/теглар — \"{YT_SUFFIX.strip(' —')}\" файлидан, муқова — .jpg файл."]
    return "\n".join(lines) + "\n"


# ------------------------------------------------------------------ Instagram reel
REEL_GAP = 0.3    # pause between sentences: reels run tighter than the film
REEL_TAIL = 2.6   # the end card holds after the last line
# video files carry ONLY the title (no "рилс" etc.), so the reel lives in its own subfolder
REEL_DIR = "Инстаграм"


def _caption_chunks(text: str, t0: float, t1: float, max_words: int = 3, max_chars: int = 20) -> list:
    """Cyrillic caption chunks for one take: words timed in proportion to their length inside the speech span
    [t0, t1] (the takes are one even tempo, so this stays within a syllable or two)."""
    words = to_cyr(text).replace("—", " — ").split()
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


def reel(job: Job, final: bool, stills: bool = False) -> Path:
    """Instagram reel (1080 x 1920) from the film's own voiced lines: `reel.shots` in shots.json picks the sentences,
    the takes are reused (no new voice credits), the channel score runs under them, Cyrillic captions follow the
    voice, and a vertical clinic card closes it (the clinicCall line). Draft -> data/jobs/remotion/<name>/reel.mp4;
    --final -> 4K (2160 x 3840) data/output/<title>/Инстаграм/<title>.mp4 (QA-gated)."""
    import numpy as np
    import soundfile as sf

    spec = job.data.get("reel")
    if not spec:
        raise SystemExit("[reel] add a `reel` block to shots.json: {\"shots\": [ids], \"hook\": \"…\"}")
    takes = json.loads(job.takes.read_text())
    by_id = {str(s["id"]): s for s in job.shots}
    t, shots, segs = 0.0, [], []
    for sid in map(str, spec["shots"]):
        s, speech = by_id[sid], takes[sid]
        clinic = s["kind"] == "clinicCall"
        dur = LEAD + speech + (REEL_TAIL if clinic and sid == str(spec["shots"][-1]) else REEL_GAP)
        shot = {k: v for k, v in s.items() if k not in ("narration", "sub")}
        shot.update(s.get("reelOverride", {}))
        shot.update(spec.get("override", {}).get(sid, {}))
        shot.update({"start": round(t, 3), "end": round(t + dur, 3), "speech": [round(LEAD / dur, 4), round((LEAD + speech) / dur, 4)],
                     "captions": [] if clinic else _caption_chunks(s["narration"], t + LEAD, t + LEAD + speech)})
        shots.append(shot)
        segs.append((t + LEAD, job.audio / f"{sid}.wav"))
        t += dur
    # vocals: the approved takes on the reel's own timeline
    sr = sf.info(str(segs[0][1])).samplerate
    vox = np.zeros(int((t + 0.5) * sr), dtype=np.float32)
    for at, wav in segs:
        a, r = sf.read(str(wav), dtype="float32")
        if a.ndim > 1:
            a = a.mean(axis=1)
        i = int(at * sr)
        vox[i:i + len(a)] += a[: len(vox) - i]
    job.work.mkdir(parents=True, exist_ok=True)
    vwav, mwav = job.work / "reel_vocals.wav", job.work / "reel_master.wav"
    sf.write(str(vwav), vox, sr)
    from src.audio.audio_score import AmbientScoreGenerator
    from src.audio.audio_mixer import AudioMixer

    score = AmbientScoreGenerator.generate(t + 0.5, job.work / "reel_score.wav", seed=int(job.data.get("musicSeed", 42)) + 7)
    AudioMixer.mix(score, vwav, mwav, bg_volume=0.24, vocal_volume=1.55, target_duration=t)
    rel = f"jobs/{job.public_name}/reel_audio.m4a"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(mwav), "-c:a", "aac", "-b:a", "256k", "-ar", "48000", str(STUDIO / "public" / rel)], check=True)
    props = {"name": job.data["name"], "fps": job.data["fps"], "width": 1080, "height": 1920, "durationSec": round(t, 3),
             "chapters": [], "timeline": job.data.get("timeline", []), "logo": job.data.get("logo", "brand/logo_kirill.png"),
             "audio": rel, "shots": shots, "endPill": spec.get("endPill")}
    rprops = job.public / "reel_props.json"
    rprops.write_text(json.dumps(props, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[reel] {len(shots)} lines, {t:.1f} s -> {rprops.relative_to(ROOT)}")
    if stills:  # one frame per line at 60 % of it, tiled, before any render
        d = job.work / "reel_stills"
        shutil.rmtree(d, ignore_errors=True)
        d.mkdir(parents=True)
        for i, s in enumerate(shots):
            fr = int((s["start"] + 0.6 * (s["end"] - s["start"])) * props["fps"])
            subprocess.run(["npx", "remotion", "still", "src/index.ts", "DocReel", str(d / f"s{i:02d}.png"), f"--frame={fr}", "--scale=0.5",
                            f"--props={json.dumps({'propsFile': f'jobs/{job.public_name}/reel_props.json'})}", "--timeout=90000"],
                           cwd=STUDIO, check=True, capture_output=True)
        sheet = job.work / "reel_sheet.png"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-pattern_type", "glob", "-i", str(d / "s*.png"), "-vf",
                        f"scale=360:640,tile=5x{-(-len(shots) // 5)}:padding=6:color=gray", "-frames:v", "1", str(sheet)], check=True)
        print(f"[reel] stills -> {sheet.relative_to(ROOT)}")
        return sheet
    out = job.work / ("reel.pending.mp4" if final else "reel.mp4")
    subprocess.run(["npx", "remotion", "render", "src/index.ts", "DocReel", str(out),
                    f"--props={json.dumps({'propsFile': f'jobs/{job.public_name}/reel_props.json'})}", *RENDER_FLAGS, "--crf=18",
                    f"--scale={2 if final else 1}"],  # final = 4K vertical (2160 x 3840)
                   cwd=STUDIO, check=True)
    if not qa(out):
        rej = out.with_name("reel.REJECTED.mp4")
        out.replace(rej)
        raise SystemExit(f"[reel] QA failed -> {rej.relative_to(ROOT)}")
    if not final:
        print(f"[reel] draft OK -> {out.relative_to(ROOT)}")
        return out
    title = job.data.get("title", job.data["name"])
    dst = OUTPUT / title / REEL_DIR / f"{title}.mp4"
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.exists():
        dst = dst.with_name(f"{title} (янги).mp4")
    vpng, vjpg = job.work / "reel_cover.png", OUTPUT / title / REEL_DIR / f"{title}.jpg"  # made by `cover` (run it first)
    if vpng.exists():
        prepend_cover(out, vpng, dst)  # Instagram picks the first frame as the cover
        out.unlink()
    else:
        print("[reel] no reel cover yet: run `cover` first, then `reel --final` again to put it at the start")
        out.replace(dst)
    if vjpg.exists():
        from src.media.video_builder import VideoBuilder
        VideoBuilder.embed_cover_art(dst, vjpg)
    print(f"[reel] final -> {dst.relative_to(ROOT)}{' (cover embedded)' if vjpg.exists() else ''}")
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


def add_tts_flags(ap: argparse.ArgumentParser) -> None:
    g = ap.add_argument_group("voice of this video (overrides shots.json `tts` for this command; `tts` saves it)")
    g.add_argument("--engine", default=None, help="TTS method: elevenlabs | voicelab | navoiy")
    g.add_argument("--voice", default=None, help="cloud voice: alias from data/config/models.json (farruh, amir…) or a raw id")
    g.add_argument("--model", default=None, help="engine model (cloud model id, or a Navoiy .pt checkpoint)")
    g.add_argument("--speaker", default=None, help="navoiy: speaker profile to clone (./medialab voices list)")


def tts(job: Job, save: bool) -> None:
    """Show the film's voice; with flags, pin it in shots.json (only the `tts` key changes)."""
    from src.voice.tts.registry import engine_settings, list_engines

    if save:
        job.data["tts"] = job.tts.block()
        job.data.pop("voice", None)  # the older ElevenLabs-only key is replaced by `tts`
        job.spec.write_text(json.dumps(job.data, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"[tts] saved in {job.spec.relative_to(ROOT)}: {json.dumps(job.data['tts'], ensure_ascii=False)}")
    print(f"[tts] {job.data['name']}: {job.tts.label()}  takes -> {job.audio.relative_to(ROOT)}")
    for sp in list_engines():
        voices = ", ".join(sorted((engine_settings(sp.name).get("voices") or {}))) or "speaker profiles: ./medialab voices list"
        print(f"  {sp.name:<11} {sp.kind:<6} {voices}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["check", "tts", "timing", "stills", "voice", "mix", "render", "cover", "description", "reel"])
    ap.add_argument("job", help="folder name under data/jobs/")
    ap.add_argument("--redo", default="", help="voice: comma-separated line ids to re-voice (better take kept)")
    ap.add_argument("--k", default="0.5,0.9", help="stills: shot progress points")
    ap.add_argument("--only", default=None, help="stills: comma-separated shot ids")
    ap.add_argument("--final", action="store_true", help="render: 4K master to data/output after QA")
    ap.add_argument("--stills", action="store_true", help="reel: props + audio + one still per line, no render")
    ap.add_argument("--title", default=None, help="render --final: publish title (file name)")
    add_tts_flags(ap)
    a = ap.parse_args()
    over = {k: getattr(a, k) for k in ("engine", "voice", "model", "speaker")}
    job = Job(a.job, **over)
    if a.cmd == "tts":
        tts(job, save=any(over.values()))
    elif a.cmd == "check":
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
        reel(job, a.final, a.stills)
    elif a.cmd == "cover":
        cover(job, a.title)
    else:
        render(job, a.final, a.title)


if __name__ == "__main__":
    main()
