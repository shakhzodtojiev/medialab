"""
Voicing a long dub with the local voice: takes first, judging after, weak lines again, all by itself.

    uv run python -m src.dubbing.voice_lines data/jobs/<job>/manifest.json [--lines 0-9]
    ./medialab run data/jobs/<job>/manifest.json --resolution 4k --no-qc      # then mixes the chosen takes

On an 8 GB computer the voice model alone makes a take in 10-20 s, with the judges beside it in 100 s and more.
So each round is two processes, one after the other: `takes` (only the voice model in memory) and `judge` (one
recogniser for the words, one for the letters, pitch, pauses). The best take of a line goes to audio/navoiy/, where
the pipeline finds it. A line of several sentences without a clean take is joined from its best sentences (`joined`).
What is still weak gets new seeds in the next round; what stays weak is named at the end and needs a new wording. A take is kept as long as the text the model read (`<line>_<seed>.txt`) is the
same, so a run can be stopped any time.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any, Callable, Dict, List, Sequence, Tuple

import numpy as np
import soundfile as sf

from src.core.manifest import JobManifest
from src.voice.spoken_words import as_spoken

# one take first: most lines are clean at once, only the weak ones cost more
ROUNDS: Tuple[Tuple[int, ...], ...] = ((1986,), (42, 2024), (100, 777, 314), (7, 555, 4096))
WEAK = 8.0  # a take above this penalty has something the ear notices


def model_text(text: str) -> str:
    """What the model reads: loanwords as they are said, and no "!", which lifts a clone to a child's voice."""
    return as_spoken(text.replace("!", "."))


def penalty(report: Dict[str, Any], slot_sec: float, own_median_hz: float) -> Dict[str, float]:
    """What is wrong with a take, in points: the words, a voice too high for the speaker, the flow and the length."""
    words = (100 * report["cer"] + 4 * len(report["missing"]) + 2 * len(report["extra"])
             + 60 * max(0.0, report["letters"] - 0.04) + 12 * report["loan_letters"]  # the letter judge's own noise: 0.04
             + 30 * report.get("leaked", 0)
             # one swallowed r drowns in the line's average of letters, the ear hears it (owner, 2026-12-28)
             + sum(3 * min(4.0, 2.0 - gain) for _word, gain in report.get("faint_r", [])))
    child = (10 * max(0.0, report["high_run_sec"] - 0.5)
             + 0.4 * max(0.0, report["first_second"] - 1.12 * own_median_hz)
             + 0.3 * max(0.0, abs(report["median"] - own_median_hz) - 20))
    slow = 6 * max(0.0, 4.4 - report["rate"]) if report["sec"] > 1.2 else 0.0  # one word has no pace
    flow = (25 * report["pauses"] + 20 * report["orphans"] + slow + 6 * max(0.0, report["rate"] - 7.2)
            + 7 * max(0.0, report["sec"] - slot_sec - 0.3))  # what is over pushes the next line off its picture
    return {"words": round(words, 1), "child": round(child, 1), "flow": round(flow, 1),
            "total": round(words + child + flow, 1)}


def loan_letters(text: str, said: str) -> int:
    """Wrong letters in the line's loanwords, the first of each left out: the letter judge misses one in a good word too
    ("algaritim"). A film's key word has to sound the same everywhere, so a garbled one costs more than another word."""
    from src.voice.word_base import word_errors, words_of

    wrong = 0
    for word in words_of(text):
        if (spoken := as_spoken(word)) != word:
            wrong += max(0, min(round(word_errors(said, w) * len(w.replace("'", ""))) for w in (word, spoken)) - 1)
    return wrong


def leaked_ha(text: str, *heard: str) -> int:
    """"Ha" said where the text has none: the engine puts "... Ha." after a sentence (ZERO_SHOT_TAIL) and cuts it off
    again, in some takes not quite. Either recogniser hearing it is enough."""
    own = re.findall(r"\w+", text.lower()).count("ha")
    return max(0, *(sum(w in ("ha", "haa", "haha") for w in h.split()) - own for h in heard))


def closest_reading(text: str, heard: str, names: Dict[str, str], errors: Callable[[str, str], float]) -> str:
    """The line as `heard` has it. A recogniser writes a name as it is spelled («google») where the line has it as it is
    said («Gugl»), and a loanword now as it is spelled, now as it is said («kampyutir»): word by word the closer reading
    counts."""
    from src.dubbing.pipeline import written

    best = text
    loans = {w: as_spoken(w) for w in re.findall(r"[\w'’‘-]+", text) if as_spoken(w) != w}
    for here, there in {**names, **loans}.items():
        other = written(best, {here: there})
        if other != best and errors(other, heard) < errors(best, heard):
            best = other
    return best


def heard_words(text: str, heard: str, names: Dict[str, str]) -> Dict[str, Any]:
    """The word recogniser's transcript beside the line."""
    from src.voice.uzbek_asr import error_rates, word_diff

    best = closest_reading(text, heard, names, lambda t, h: error_rates(t, h)[0])
    missing, extra = word_diff(best, heard)
    return {"cer": error_rates(best, heard)[0], "missing": missing, "extra": extra}


def pitch(audio: np.ndarray, sr: int, own_median_hz: float = 0.0) -> Dict[str, float]:
    """Median pitch, the first second's, and the longest stretch far above the speaker's own median."""
    import librosa

    y = librosa.resample(audio.astype(np.float32), orig_sr=sr, target_sr=16000)
    f0, _, _ = librosa.pyin(y, fmin=60, fmax=400, sr=16000, frame_length=1024, hop_length=160)
    longest = run = 0
    for k in range(0, len(f0), 25):
        part = f0[k:k + 25]
        if np.isfinite(part).sum() <= 5:
            continue
        run = run + 1 if own_median_hz and np.nanmedian(part) > 1.42 * own_median_hz else 0
        longest = max(longest, run)
    voiced, first = f0[np.isfinite(f0)], f0[:100][np.isfinite(f0[:100])]
    return {"median": int(np.median(voiced)) if len(voiced) else 0,
            "first_second": int(np.median(first)) if len(first) > 5 else 0, "high_run_sec": round(longest * 0.25, 2)}


def _mono(path: Path) -> Tuple[np.ndarray, int]:
    y, sr = sf.read(str(path))
    return (y if y.ndim == 1 else y.mean(axis=1)), sr


def _speaker(manifest: JobManifest):
    from src.voice.speaker_manager import SpeakerManager

    return SpeakerManager().get_speaker(manifest.speaker)


def make_takes(manifest_path: Path, wanted: Sequence[Tuple[int, int]]) -> None:
    manifest, folder = JobManifest.load(manifest_path), manifest_path.parent / "voice" / "takes"
    folder.mkdir(parents=True, exist_ok=True)
    todo = []
    for line, seed in wanted:
        note = folder / f"{line}_{seed}.txt"
        text = model_text(manifest.speech_segments[line].text)
        if not (note.exists() and note.read_text(encoding="utf-8") == text):
            todo.append((line, seed, text))
    print(f"[Voice] {len(todo)} takes to make", flush=True)
    if not todo:
        return
    from src.voice.tts import create_tts_engine

    speaker = _speaker(manifest)
    engine = create_tts_engine("navoiy", speaker=manifest.speaker)
    start = time.time()
    for n, (line, seed, text) in enumerate(todo, 1):
        engine.synthesize(text=text, speaker_wav=speaker.resolved_audio_path, output_path=folder / f"{line}_{seed}.wav",
                          emotion="clone", seed=seed, prompt_text=speaker.prompt_text)
        (folder / f"{line}_{seed}.txt").write_text(text, encoding="utf-8")
        print(f"[Voice] take {line}_{seed}: {n}/{len(todo)} in {time.time() - start:.0f} s", flush=True)


def sentences(text: str) -> List[str]:
    return re.split(r"(?<=[.!?:…])\s+", text.strip())


def joined(takes: Sequence[Tuple[np.ndarray, int]], text: str, score: Callable[[np.ndarray, int, str], float]) -> np.ndarray | None:
    """A line made of its best sentences: each from the take that says it best, cut in the pauses between them. A long line
    is seldom clean from end to end in one take; every sentence of it is, in one of them."""
    from src.dubbing.sync import cue_pauses

    parts, best = sentences(text), {}
    for y, sr in takes:
        kept, pauses = cue_pauses(y, sr, parts)
        if len(kept) < len(parts) - 1:
            continue  # it ran two sentences together
        edges = [0, *(round((at + sec / 2) * sr) for at, sec in pauses), len(y)]
        for k, part in enumerate(parts):
            sound = y[edges[k]:edges[k + 1]]
            points = score(sound, sr, part)
            if k not in best or points < best[k][0]:
                best[k] = (points, sound)
    if len(parts) < 2 or not best:
        return None
    level = [float(np.sqrt(np.mean(sound ** 2))) for _p, sound in best.values()]
    return np.concatenate([best[k][1] * np.clip(np.median(level) / best_level, 0.7, 1.4) for k, best_level in zip(sorted(best), level)])


def judge(manifest_path: Path, lines: Sequence[int]) -> List[int]:
    """Copies the best take of every line to audio/navoiy/ and returns the lines that are still weak or have none."""
    from src.audio.audio_mixer import AudioMixer
    from src.media.video_builder import VideoBuilder
    from src.voice.letter_judge import LetterJudge, letter_errors
    from src.voice.uzbek_asr import UzbekASR, articulation_rate, find_unnatural_pauses

    manifest, job = JobManifest.load(manifest_path), manifest_path.parent
    takes, out, cache_file = job / "voice" / "takes", job / "audio" / "navoiy", job / "voice" / "scores.json"
    out.mkdir(parents=True, exist_ok=True)
    cache = json.loads(cache_file.read_text(encoding="utf-8")) if cache_file.exists() else {}
    own = pitch(*_mono(_speaker(manifest).resolved_audio_path))["median"]
    segs, asr, letters, weak = manifest.speech_segments, UzbekASR(), LetterJudge(), []

    def report(key: str, y: np.ndarray, sr: int, text: str) -> Dict[str, Any]:
        if "faint_r" not in cache.get(key, {}):
            y = AudioMixer.trim_silence(y, sr)
            heard = asr.score(y, text, sr=sr)
            said = letters.heard(y, sr)
            wrong = letter_errors(closest_reading(text, said, {}, letter_errors), said)
            cache[key] = {
                "sec": round(len(y) / sr, 2), "cer": heard.cer, "missing": heard.missing_words,
                "extra": heard.extra_words, "heard": heard.transcript, "said": said, "letters": round(wrong, 3),
                "faint_r": letters.faint(y, model_text(text), sr),
                "rate": round(articulation_rate(y, sr, text), 2),
                "pauses": round(sum(p.dur_sec for p in find_unnatural_pauses(y, sr, text)), 2),
                "orphans": len(AudioMixer.find_orphan_fragments(y, sr)), **pitch(y, sr, own),
            }
        cache[key].update(heard_words(text, cache[key]["heard"], manifest.written))
        cache[key]["loan_letters"] = loan_letters(text, cache[key]["said"])
        cache[key]["leaked"] = leaked_ha(text, cache[key]["heard"], cache[key]["said"])
        return cache[key]

    for i in lines:
        text = segs[i].text
        end = segs[i + 1].start if i + 1 < len(segs) else VideoBuilder._get_video_duration(manifest.resolved_input_video)

        def row(wav: Path):
            found = report(f"{wav.stem}:{wav.stat().st_mtime_ns}", *_mono(wav), text)
            return penalty(found, end - segs[i].start, own), wav, found

        made = [wav for wav in sorted(takes.glob(f"{i}_*.wav")) if wav.stem != f"{i}_joined" and wav.with_suffix(".txt").exists()
                and wav.with_suffix(".txt").read_text(encoding="utf-8") == model_text(text)]
        rows = [row(wav) for wav in made]
        if not rows:
            weak.append(i)
            continue
        if len(made) > 1 and min(r[0]["total"] for r in rows) > WEAK:
            def part(y: np.ndarray, sr: int, sentence: str) -> float:
                key = f"part:{hashlib.sha1(y.tobytes()).hexdigest()[:16]}"
                return penalty(report(key, y, sr, sentence), float("inf"), own)["total"]

            if (whole := joined([_mono(wav) for wav in made], text, part)) is not None:
                sf.write(str(takes / f"{i}_joined.wav"), whole, _mono(made[0])[1], subtype="FLOAT")
                rows.append(row(takes / f"{i}_joined.wav"))
        points, wav, best = min(rows, key=lambda r: r[0]["total"])
        y, sr = _mono(wav)
        sf.write(str(out / f"navoiy_seg_{i}.wav"), AudioMixer.trim_silence(y, sr).astype(np.float32), sr)
        (out / f"navoiy_seg_{i}.qc.json").write_text(
            json.dumps({"text": text, "take": wav.stem, "penalty": points, **best}, ensure_ascii=False, indent=1),
            encoding="utf-8")
        cache_file.write_text(json.dumps(cache, ensure_ascii=False), encoding="utf-8")
        if points["total"] > WEAK:
            weak.append(i)
            print(f"[Voice] weak {i}: {points} | {text} | said: {best['said']}", flush=True)
    return weak


def hear_cues(manifest_path: Path) -> None:
    """Where each line with `cues` is cut, told by the word recogniser and written into the chosen take's report."""
    from src.dubbing.sync import heard_cuts, phrases
    from src.voice.uzbek_asr import UzbekASR

    manifest, asr = JobManifest.load(manifest_path), None
    for i, seg in enumerate(manifest.speech_segments):
        wav = manifest_path.parent / "audio" / "navoiy" / f"navoiy_seg_{i}.wav"
        if not (seg.cues and wav.exists()):
            continue
        note, wanted = wav.with_suffix(".qc.json"), [phrase for phrase, _sec in seg.cues]
        found = json.loads(note.read_text(encoding="utf-8"))
        if found.get("cuts", [None])[0] == wanted:
            continue
        asr = asr or UzbekASR()
        y, sr = _mono(wav)
        cuts = heard_cuts(y, sr, phrases(seg), lambda sound, text: heard_words(text, asr.score(sound, text, sr=sr).transcript, manifest.written)["cer"])
        note.write_text(json.dumps({**found, "cuts": [wanted, cuts]}, ensure_ascii=False, indent=1), encoding="utf-8")
        if None in cuts:
            print(f"[Voice] line {i}: no pause before " + ", ".join(repr(w) for w, c in zip(wanted, cuts) if c is None), flush=True)


def run(manifest_path: Path, lines: Sequence[int]) -> List[int]:
    left, plan = list(lines), manifest_path.parent / "voice" / "round.json"
    plan.parent.mkdir(parents=True, exist_ok=True)
    for n, seeds in enumerate(ROUNDS, 1):
        for step in ("takes", "judge"):  # a process each: the memory of one is free before the other starts
            plan.write_text(json.dumps({"lines": left, "seeds": seeds}), encoding="utf-8")
            subprocess.run([sys.executable, "-m", "src.dubbing.voice_lines", str(manifest_path), "--step", step], check=True)
        left = json.loads(plan.read_text(encoding="utf-8"))["weak"]
        print(f"[Voice] round {n}: {len(left)} weak lines {left}", flush=True)
        if not left:
            break
    subprocess.run([sys.executable, "-m", "src.dubbing.voice_lines", str(manifest_path), "--step", "cues"], check=True)
    return left


def late_lines(manifest_path: Path, limit_sec: float = 0.4) -> List[Tuple[int, float]]:
    """Lines the takes before them push away from their picture, and by how much, as the mix will place them. Under 0.4 s
    is not noticed; the wording to shorten is the long one before it."""
    from src.dubbing.sync import at_their_picture

    segs, takes = JobManifest.load(manifest_path).speech_segments, manifest_path.parent / "audio" / "navoiy"
    voiced = [(s, takes / f"navoiy_seg_{i}.wav", i) for i, s in enumerate(segs) if (takes / f"navoiy_seg_{i}.wav").exists()]
    with tempfile.TemporaryDirectory() as folder:
        pieces = at_their_picture([s for s, _f, _i in voiced], [(s.start, s.end, f) for s, f, _i in voiced], float("inf"), Path(folder))
    begins = {int(p.path.stem.split("_")[1]): p.start for p in reversed(pieces)}
    return [(i, round(begins[n] - s.start, 1)) for n, (s, _f, i) in enumerate(voiced) if begins[n] - s.start > limit_sec]


def remember(manifest_path: Path) -> int:
    """The words heard right in the chosen takes go into the word base (src/voice/word_base.py). A word that has a
    capital inside a sentence of any line is a name, at the start of a line too."""
    from src.voice.word_base import add_proven, words_of

    takes = [json.loads(p.read_text(encoding="utf-8"))
             for p in sorted((manifest_path.parent / "audio" / "navoiy").glob("navoiy_seg_*.qc.json"))]
    names = {w.lower() for take in takes for w in re.findall(r"(?<=[\w,;] )[A-Z][\w']*", take["text"])}
    right = []
    for take in takes:
        wrong = {w for m in [*take.get("missing", []), *(word for word, _gain in take.get("faint_r", []))] for w in words_of(m)}
        right += [w for w in words_of(take["text"]) if w not in wrong and w not in names and w.replace("'", "") not in wrong
                  and as_spoken(w) == w and len(w) > 1 and not any(w.startswith(n) for n in names if len(n) > 3)]
    return add_proven(right)


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("manifest", type=Path)
    ap.add_argument("--lines", help="for example 3,7,10-14 (default: all)")
    ap.add_argument("--step", choices=("takes", "judge", "cues"), help=argparse.SUPPRESS)
    a = ap.parse_args(argv)
    path = a.manifest.resolve()
    if a.step == "cues":
        hear_cues(path)
        return 0
    if a.step:
        plan = path.parent / "voice" / "round.json"
        todo = json.loads(plan.read_text(encoding="utf-8"))
        if a.step == "takes":
            make_takes(path, [(i, s) for i in todo["lines"] for s in todo["seeds"]])
        else:
            plan.write_text(json.dumps({**todo, "weak": judge(path, todo["lines"])}), encoding="utf-8")
        return 0
    lines = range(len(JobManifest.load(path).speech_segments))
    if a.lines:
        spans = [[int(n) for n in part.split("-")] for part in a.lines.split(",")]
        lines = [i for i in lines if any(s[0] <= i <= s[-1] for s in spans)]
    left = run(path, lines)
    print(f"[Voice] {remember(path)} new words in the word base (read them before a commit: no names)")
    if left:
        print(f"[Voice] reword these lines, no take is clean: {left}")
    late = late_lines(path)
    if late:
        print("[Voice] shorten what stands before these lines, they start late: "
              + ", ".join(f"{i} (+{sec} s)" for i, sec in late))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
