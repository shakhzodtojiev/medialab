"""
Viral templates: voice every beat's `say` in the video's own voice and time the beats to it.

    uv run python -m src.films.viral_voice <name|spec.json> [--engine E --voice V | --speaker S] [--redo 0,3] [--dry]

`<name>` is studio/public/viral/<name>.json (a ViralSpec, see studio/src/viral/types.ts). Its `tts` block picks
the voice exactly as a DocFilm's does (src/voice/tts/choice.py; default ElevenLabs Farruh); the flags override it
and are then saved in the spec. Takes go to data/jobs/viral_<name>/audio/<engine_voice>/, one per beat, voiced
once and reused for free while the text is unchanged (--redo <beat numbers> re-voices). Then:

* each voiced beat gets `dur` = lead + its take + a breath, never shorter than the look needs
  (the same estimate as studio/src/viral/timing.ts), and every other beat gets its estimate written out;
* the takes are placed on those beats in one voice track -> studio/public/viral/audio/<name>.m4a = spec `audio`.

Rule 0 holds: Python only voices and times; Remotion draws every frame. `--dry` shows the plan and the
credits it would cost, and voices nothing.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

STUDIO = ROOT / "studio"
VIRAL = STUDIO / "public" / "viral"
SYL_RATE = 5.75   # same even tempo as the films
LEAD = 0.3        # the beat's headline lands, then the voice starts
BREATH = 0.35     # pause after each beat's line


def _words(s: Optional[str]) -> int:
    return len([w for w in str(s or "").split() if w])


def estimate(b: Dict[str, Any]) -> float:
    """Seconds a beat needs on screen without a voice: studio/src/viral/timing.ts `beatSec` (keep in step)."""
    t = b.get("type")
    if t == "chat":
        return 1.5 + sum(1 + _words(m.get("text")) * 0.32 for m in b.get("messages") or [])
    if t == "versus":
        return 3 + len(b.get("rows") or []) * 1.8
    fixed = {"split": 7, "quiz": 4.5, "result": 5, "cta": 6, "stat": 5}
    if t in fixed:
        return float(fixed[t])
    return max(2.8, 1.2 + _words(b.get("say") or b.get("text")) * 0.36)


def plan(beats: List[Dict[str, Any]], takes: Dict[int, float], fps: int = 30) -> List[Dict[str, float]]:
    """Per beat: dur (s) and start (s, on the frame grid Remotion's `layout` uses)."""
    out, frames = [], 0
    for i, b in enumerate(beats):
        need = estimate({k: v for k, v in b.items() if k != "dur"})
        dur = max(need, LEAD + takes[i] + BREATH) if i in takes else float(b.get("dur") or need)
        dur = round(dur, 2)
        out.append({"start": frames / fps, "dur": dur})
        frames += round(dur * fps)
    return out


def spec_path(name: str) -> Path:
    p = Path(name)
    return p if p.suffix == ".json" else VIRAL / f"{name}.json"


def take_path(folder: Path, i: int, b: Dict[str, Any]) -> Path:
    return folder / f"{i:02d}_{b.get('type', 'beat')}.wav"


def voice_track(segs: List[tuple[float, Path]], out: Path) -> None:
    """Every take at its start time on one track (no level change: amix normalize=0)."""
    out.parent.mkdir(parents=True, exist_ok=True)
    cmd = ["ffmpeg", "-y", "-v", "error"]
    for _, wav in segs:
        cmd += ["-i", str(wav)]
    chains = [f"[{k}:a]aresample=48000,adelay={int(round(t * 1000))}:all=1[a{k}]" for k, (t, _) in enumerate(segs)]
    mix = "".join(f"[a{k}]" for k in range(len(segs))) + f"amix=inputs={len(segs)}:normalize=0:dropout_transition=0[out]"
    cmd += ["-filter_complex", ";".join(chains + [mix]), "-map", "[out]", "-c:a", "aac", "-b:a", "320k", "-ar", "48000", str(out)]
    subprocess.run(cmd, check=True)


def run(name: str, redo: set[int], dry: bool = False, **tts: Optional[str]) -> Dict[str, Any]:
    from src.films.docfilm import DEFAULT_TTS
    from src.voice.tts.choice import VoiceChoice

    path = spec_path(name)
    spec = json.loads(path.read_text(encoding="utf-8"))
    stem = path.stem
    ch = VoiceChoice.from_spec(spec, DEFAULT_TTS, **tts)
    folder = ROOT / "data" / "jobs" / f"viral_{stem}" / "audio" / ch.folder
    beats = spec["beats"]
    lines = {i: str(b["say"]).strip() for i, b in enumerate(beats) if str(b.get("say") or "").strip()}
    todo = [i for i, txt in lines.items() if i in redo or not ch.take_ok(take_path(folder, i, beats[i]), txt)]
    print(f"[viral] {stem}: {ch.label()} -> {folder.relative_to(ROOT)}: {len(todo)}/{len(lines)} beats to voice")
    if dry:
        need = sum(len(lines[i]) for i in todo) if ch.kind == "cloud" else 0
        print(f"[viral] dry run: ~{need} characters" + (" (local, no credits)" if ch.kind != "cloud" else ""))
        return {"todo": todo, "folder": folder, "choice": ch}

    if todo:
        os.environ.setdefault("MEDIALAB_TARGET_SYL_RATE", str(SYL_RATE))
        left = ch.credits_left()
        eng = ch.make_engine(max_takes=1, char_budget=(left - 300) if left else None)
        need = sum(ch.cost(eng, lines[i]) for i in todo)
        if left is not None and need > left - 300:
            raise SystemExit(f"[viral] not enough credits ({need} needed, {left} left): nothing voiced")
        ref = ch.reference()
        if ch.kind == "local" and not (ref[0] and Path(ref[0]).exists()):
            raise SystemExit(f"[viral] speaker '{ch.speaker}' has no reference audio: ./medialab voices list")
        order = sorted(lines)
        for i in todo:
            out = take_path(folder, i, beats[i])
            out.parent.mkdir(parents=True, exist_ok=True)
            pos = order.index(i)
            ch.synthesize(eng, lines[i], out, ref=ref,
                          previous_text=lines[order[pos - 1]] if pos > 0 else None,
                          next_text=lines[order[pos + 1]] if pos + 1 < len(order) else None)

    import soundfile as sf

    takes = {i: float(sf.info(str(take_path(folder, i, beats[i]))).duration) for i in lines}
    timing = plan(beats, takes, int(spec.get("fps") or 30))
    for b, t in zip(beats, timing):
        b["dur"] = t["dur"]
    rel = f"viral/audio/{stem}.m4a"
    if takes:
        voice_track([(timing[i]["start"] + LEAD, take_path(folder, i, beats[i])) for i in sorted(takes)], STUDIO / "public" / rel)
        spec["audio"] = rel
    if any(tts.values()):
        spec["tts"] = ch.block()
        spec.pop("voice", None)
    backup = path.with_suffix(".json.bak")
    if not backup.exists():
        shutil.copy(path, backup)  # the hand-written spec, once
    path.write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")
    total = sum(t["dur"] for t in timing)
    print(f"[viral] {len(takes)} beats voiced, {total:.1f} s; durations + audio -> {path.relative_to(ROOT) if path.is_relative_to(ROOT) else path}")
    return {"todo": todo, "folder": folder, "choice": ch, "timing": timing, "seconds": math.fsum(t["dur"] for t in timing)}


def main() -> None:
    from src.films.docfilm import add_tts_flags

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec", help="studio/public/viral/<name>.json name, or a path to a spec .json")
    ap.add_argument("--redo", default="", help="comma-separated beat numbers (from 0) to re-voice")
    ap.add_argument("--dry", action="store_true", help="show what would be voiced and the cost; voice nothing")
    add_tts_flags(ap)
    a = ap.parse_args()
    run(a.spec, {int(x) for x in a.redo.split(",") if x.strip()}, a.dry,
        **{k: getattr(a, k) for k in ("engine", "voice", "model", "speaker")})


if __name__ == "__main__":
    main()
