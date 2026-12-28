"""
The words of a dub at their picture.

A line starts with its picture, but its later sentences follow the voice: a translation shorter than the original runs
ahead of what is shown, a longer one pushes the next line away. A line's `cues` say when a phrase of it belongs to the
picture (`[["Va unda", 44.1]]`, the original's time); the take is cut in the pause before that phrase and the rest waits
for its moment. A take too long for its place loses some of its silence. The speech itself is never stretched, squeezed
or cut.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path
from typing import Callable, List, Optional, Sequence, Tuple

import numpy as np
import soundfile as sf

from src.core.manifest import SpeechSegment
from src.voice.uzbek_asr import allowed_pause_count, count_syllables, find_internal_pauses

LINE_GAP_SEC = 0.08  # as the mix keeps between two takes
SHORT_PAUSE_SEC = 0.22  # what a pause keeps when the line has to be shorter
MOVE_SEC = 0.25  # a phrase nearer than this to its picture stays where the voice put it
SEARCH_SEC = 1.3  # how far from its place by syllables a phrase's pause may lie
SYLLABLES_IN_A_PAUSE = 1.6  # a comma or a full stop inside a line takes about as long as this many syllables


@dataclass
class Piece:
    text: str
    start: float
    end: float
    path: Path


def phrases(seg: SpeechSegment) -> List[str]:
    """The line cut before each of its cues."""
    cuts, at = [0], 0
    for phrase, _sec in seg.cues:
        at = seg.text.find(phrase, at + 1)
        if at < 0:
            raise ValueError(f"cue {phrase!r} is not in its line, or not in the line's order: {seg.text!r}")
        cuts.append(at)
    return [seg.text[a:b].strip() for a, b in zip(cuts, [*cuts[1:], len(seg.text)])]


def _weight(text: str) -> float:
    return count_syllables(text) + SYLLABLES_IN_A_PAUSE * allowed_pause_count(text)


def cue_pauses(y: np.ndarray, sr: int, parts: Sequence[str]) -> Tuple[List[int], List[Tuple[float, float]]]:
    """The phrases that begin after a pause of the take, and that pause as (start, length). A voice may run over a comma:
    a phrase without a pause before it stays with the one before."""
    pauses = find_internal_pauses(y, sr, min_pause_sec=0.10)
    weights = [_weight(p) + (SYLLABLES_IN_A_PAUSE if k < len(parts) - 1 else 0) for k, p in enumerate(parts)]
    places = [len(y) / sr * sum(weights[:k]) / sum(weights) for k in range(len(parts))]
    for size in range(len(parts) - 1, 0, -1):
        best, found = -1e9, None
        for kept in combinations(range(1, len(parts)), size):
            for chosen in combinations(pauses, size):
                off = [abs(p.at_sec + p.dur_sec - places[k]) for p, k in zip(chosen, kept)]
                points = sum(2 * min(p.dur_sec, 0.6) - o for p, o in zip(chosen, off))
                if max(off) <= SEARCH_SEC and points > best:
                    best, found = points, (list(kept), [(p.at_sec, p.dur_sec) for p in chosen])
        if found:
            return found
    return [], []


def heard_cuts(y: np.ndarray, sr: int, parts: Sequence[str], off: Callable[[np.ndarray, str], float]) -> List[Optional[float]]:
    """The middle of the pause before every phrase but the first, told by ear: `off(sound, text)` is how far what is heard
    up to a pause is from the words that belong before it. Length and syllables alone took the wrong pause in 7 of 90
    lines. None: no pause stands there."""
    pauses, weights = find_internal_pauses(y, sr, min_pause_sec=0.10), [_weight(p) + SYLLABLES_IN_A_PAUSE for p in parts]
    out: List[Optional[float]] = []
    for k in range(1, len(parts)):
        place, before = len(y) / sr * sum(weights[:k]) / sum(weights), " ".join(parts[:k])
        near = sorted((p for p in pauses if abs(p.at_sec + p.dur_sec - place) <= SEARCH_SEC and p.at_sec > (out[-1] or 0.0 if out else 0.0)),
                      key=lambda p: abs(p.at_sec + p.dur_sec - place) - 2 * min(p.dur_sec, 0.6))[:5]
        best = min(((off(y[:round((p.at_sec + p.dur_sec / 2) * sr)], before), n, p) for n, p in enumerate(near)), default=None)
        one_word = 0.7 * min(len(w) for w in (before.split()[-1], parts[k].split()[0])) / len(before)
        out.append(round(best[2].at_sec + best[2].dur_sec / 2, 3) if best and best[0] < max(0.03, one_word) else None)
    return out


def shorter_pauses(y: np.ndarray, sr: int, over_sec: float) -> Tuple[np.ndarray, List[Tuple[float, float]]]:
    """The take with up to `over_sec` less silence, and what was taken out: its longest pauses first, none under
    SHORT_PAUSE_SEC."""
    cuts = []
    for p in sorted(find_internal_pauses(y, sr, min_pause_sec=SHORT_PAUSE_SEC + 0.04), key=lambda p: -p.dur_sec):
        less = min(over_sec, p.dur_sec - SHORT_PAUSE_SEC)
        if less < 0.02:
            break
        middle = p.at_sec + p.dur_sec / 2
        cuts.append((middle - less / 2, middle + less / 2))
        over_sec -= less
    for a, b in sorted(cuts, reverse=True):
        y = np.concatenate([y[:round(a * sr)], y[round(b * sr):]])
    return y, sorted(cuts)


def known_cuts(path: Path, seg: SpeechSegment) -> Optional[List[Optional[float]]]:
    """The cuts `voice_lines` heard in this take (`cuts` in its .qc.json), if they are for these cues."""
    note = path.with_suffix(".qc.json")
    found = json.loads(note.read_text(encoding="utf-8")).get("cuts") if note.exists() else None
    return found[1] if found and found[0] == [phrase for phrase, _sec in seg.cues] else None


def starts(at: float, slot_end: float, lengths: Sequence[float], gaps: Sequence[float], cues: Sequence[float]) -> List[float]:
    """When each phrase starts: at its picture, never sooner than the voice gets there, and early enough for all that
    follows to end before the next line."""
    out = [at]
    for k, (gap, cue) in enumerate(zip(gaps, cues), 1):
        natural = out[-1] + lengths[k - 1] + gap
        latest = slot_end - LINE_GAP_SEC - sum(lengths[k:]) - sum(gaps[k:])
        moved = min(cue, latest)
        out.append(moved if moved > natural + MOVE_SEC else natural)
    return out


def at_their_picture(segs: Sequence[SpeechSegment], takes: Sequence[Tuple[float, float, Path]], total: float,
                     folder: Path) -> List[Piece]:
    """The takes, cut and placed: what the mixer lays down one after the other. `takes` has one entry for every line
    of `segs`."""
    from src.audio.audio_mixer import AudioMixer

    if len(segs) != len(takes):
        raise ValueError(f"{len(segs)} lines but {len(takes)} takes")
    folder.mkdir(parents=True, exist_ok=True)
    for old in folder.glob("piece_*.wav"):
        old.unlink()
    out, free = [], 0.0
    for i, (seg, (_a, end, path)) in enumerate(zip(segs, takes)):
        y, sr = sf.read(str(path))
        y = AudioMixer.trim_silence(y if y.ndim == 1 else y.mean(axis=1), sr)
        at = max(seg.start, free + LINE_GAP_SEC if out else 0.12)
        gone: List[Tuple[float, float]] = []
        slot_end = segs[i + 1].start if i + 1 < len(segs) else total
        if (over := at + len(y) / sr + LINE_GAP_SEC - slot_end) > 0:
            y, gone = shorter_pauses(y, sr, over)
        whole = phrases(seg)
        if (heard := known_cuts(path, seg)) is None:
            kept, pauses = cue_pauses(y, sr, whole)
        else:
            quiet, kept, pauses = find_internal_pauses(y, sr, min_pause_sec=0.08), [], []
            for k, cut in enumerate(heard, 1):
                if cut is None:
                    continue
                cut -= sum(min(b, cut) - a for a, b in gone if a < cut)
                pause = min(quiet, key=lambda p: abs(p.at_sec + p.dur_sec / 2 - cut), default=None)
                if pause and abs(pause.at_sec + pause.dur_sec / 2 - cut) < 0.15:
                    kept.append(k)
                    pauses.append((pause.at_sec, pause.dur_sec))
        if len(kept) < len(whole) - 1:
            print(f"[Sync] line {i}: no pause before " + ", ".join(repr(seg.cues[k - 1][0]) for k in range(1, len(whole)) if k not in kept))
        first_of = [0, *kept]
        parts = [" ".join(whole[a:b]) for a, b in zip(first_of, [*kept, len(whole)])]
        edges = [0.0, *(p + d / 2 for p, d in pauses), len(y) / sr]
        spoken = [(sum(pauses[k - 1]) if k else 0.0, pauses[k][0] if k < len(pauses) else len(y) / sr) for k in range(len(parts))]
        when = starts(at, slot_end, [b - a for a, b in spoken], [d for _p, d in pauses], [seg.cues[k - 1][1] for k in kept])
        # phrases the voice already brings to their picture stay one piece, pause and all
        first = 0
        for k in range(1, len(parts) + 1):
            if k < len(parts) and when[k] - (when[k - 1] + spoken[k - 1][1] - spoken[k - 1][0]) < pauses[k - 1][1] + 0.01:
                continue
            piece = folder / f"piece_{i:03d}_{first}.wav"
            sound = y[round(edges[first] * sr):round(edges[k] * sr)]
            sf.write(str(piece), sound, sr, subtype="FLOAT")
            free = when[k - 1] + spoken[k - 1][1] - spoken[k - 1][0]
            out.append(Piece(" ".join(parts[first:k]), when[first], free, piece))
            first = k
    return out
