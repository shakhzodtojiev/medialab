"""
The word base of the local voice: every word is worked on once, for all videos to come.

    uv run python -m src.voice.word_base new data/jobs/<job>/manifest.json     # words no video has voiced yet
    uv run python -m src.voice.word_base set kompyuter=kampyutir               # a loanword as Uzbeks say it
    uv run python -m src.voice.word_base learn neyron ...                      # a doubtful one: try the spellings

* data/lexicon/uz_spoken_words.json `stems`: loanwords -> how the model has to read them. A word whose official
  spelling sounded best is kept too (written -> the same), so that it is not tried again.
* data/lexicon/uz_proven_words.json: words the Uzbek ASR heard right in a chosen take. `src.dubbing.voice_lines`
  adds them after every dub; names (a capital inside a sentence) are left out.

`learn` voices each candidate spelling in one short sentence with two seeds and keeps the one in which the letter-level
judge (src/voice/letter_judge.py) hears the fewest wrong letters. That judge leans to the official o, while Uzbeks say an
unstressed o as a (owner, 2026-12-28): `set` such words. Read `new` before a dub, `set` its loanwords, then voice.
"""

from __future__ import annotations

import argparse
import itertools
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Dict, Iterable, List, Sequence

import numpy as np

from src.voice.spoken_words import LEXICON_PATH, spoken_stems

PROVEN_PATH = LEXICON_PATH.with_name("uz_proven_words.json")
SEEDS = (1986, 42)
MARGIN = 0.02  # a respelling has to be clearly better than the official spelling


def words_of(text: str) -> List[str]:
    """Words in small letters; a capital inside a sentence is a name and is left out."""
    out = []
    for sentence in re.split(r"[.!?:]+\s*", re.sub(r"[ʻʼ‘’`´]", "'", text)):
        for n, word in enumerate(re.findall(r"[^\W\d_]+(?:'[^\W\d_]*)*(?:-[^\W\d_]+)*", sentence)):
            if n == 0 or word[0].islower():
                out.append(word.lower())
    return out


def proven_words() -> List[str]:
    return json.loads(PROVEN_PATH.read_text(encoding="utf-8"))["words"] if PROVEN_PATH.exists() else []


def add_proven(words: Iterable[str]) -> int:
    old = set(proven_words())
    every = sorted(old | set(words))
    if len(every) > len(old):
        PROVEN_PATH.write_text(json.dumps({"about": "Words the local voice has said right (src/voice/word_base.py)",
                                           "words": every}, ensure_ascii=False, indent=0) + "\n", encoding="utf-8")
    return len(every) - len(old)


def new_words(texts: Iterable[str]) -> List[str]:
    known, stems = set(proven_words()), tuple(spoken_stems())
    return sorted({w for t in texts for w in words_of(t) if w not in known and not w.startswith(stems)})


def candidates(word: str) -> List[str]:
    """The official spelling, then each plain o as it is, as a and as o'; with many o's only one kind at a time."""
    spots = [m.start() for m in re.finditer(r"o(?!')", word)]
    kinds: Iterable[Sequence[str]] = itertools.product(("o", "a", "o'"), repeat=len(spots))
    if len(spots) > 2:
        kinds = [("o",) * len(spots), ("a",) * len(spots), ("o'",) * len(spots)]
    out = []
    for kind in kinds:
        letters = list(word)
        for spot, letter in zip(spots, kind):
            letters[spot] = letter
        out.append("".join(letters))
    return out


def choose(official: str, scores: Dict[str, float]) -> str:
    best = max(scores, key=lambda k: scores[k])
    return best if scores[best] > scores[official] + MARGIN else official


def save(stems: Dict[str, str]) -> None:
    data = json.loads(LEXICON_PATH.read_text(encoding="utf-8"))
    data["stems"] = dict(sorted({**data["stems"], **stems}.items()))
    LEXICON_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    spoken_stems.cache_clear()


def word_errors(heard: str, word: str) -> float:
    """Share of the word's letters that differ in the place of `heard` that is most like it (o' and o count as one)."""
    from src.voice.uzbek_asr import error_rates, normalize_for_scoring

    letters, want = (re.sub(r"\s", "", normalize_for_scoring(t)) for t in (heard, word))
    spans = (letters[i:i + n] for n in range(max(1, len(want) - 2), len(want) + 3) for i in range(max(1, len(letters) - n + 1)))
    return min(error_rates(want, s)[0] for s in spans)


def rate(word: str, takes: Dict[str, List[Path]]) -> Dict[str, float]:
    """How right the word sounds in each spelling: minus its share of wrong letters, and a little for the fit."""
    from src.voice.letter_judge import LetterJudge

    judge, out = LetterJudge(), {}
    for spelling, files in takes.items():
        seen = [judge.compare(f, f"Bugun {word} haqida gaplashamiz.") for f in files]
        out[spelling] = float(np.mean([-word_errors(said, word) + 0.02 * max(fit, -2.0) for said, _, fit in seen]))
    return out


def _voice(plan: Dict[str, List[str]], folder: Path, speaker_id: str) -> None:
    import src.voice.tts.navoiy_engine as navoiy
    from src.voice.speaker_manager import SpeakerManager
    from src.voice.tts import create_tts_engine

    navoiy.as_spoken = lambda text: text  # the spelling under test reaches the model untouched
    engine, speaker = create_tts_engine("navoiy"), SpeakerManager.get_speaker(speaker_id)
    for spelling in dict.fromkeys(s for row in plan.values() for s in row):
        for seed in SEEDS:
            engine.synthesize(text=f"Bugun {spelling} haqida gaplashamiz.", speaker_wav=speaker.resolved_audio_path,
                              output_path=folder / f"{spelling}_{seed}.wav", emotion="clone", seed=seed,
                              prompt_text=speaker.prompt_text)


def learn(words: Sequence[str], speaker: str) -> Dict[str, str]:
    known = tuple(spoken_stems())
    plan = {w: candidates(w) for w in words if not w.startswith(known)}
    if not plan:
        print("[Words] all of them are in the base already")
        return {}
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp) / "plan.json").write_text(json.dumps(plan), encoding="utf-8")
        # its own process: the voice model leaves the memory before the ASR comes in
        subprocess.run([sys.executable, "-m", "src.voice.word_base", "voice", tmp, "--speaker", speaker], check=True)
        chosen = {}
        for word, row in plan.items():
            scores = rate(word, {s: [Path(tmp) / f"{s}_{seed}.wav" for seed in SEEDS] for s in row})
            chosen[word] = choose(word, scores)
            print(f"[Words] {word} -> {chosen[word]}  {({k: round(v, 2) for k, v in scores.items()})}", flush=True)
    save(chosen)
    return chosen


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("action", choices=("new", "learn", "set", "voice"))
    ap.add_argument("items", nargs="+")
    ap.add_argument("--speaker", default="najot_nur")
    a = ap.parse_args(argv)
    if a.action == "new":
        data = json.loads(Path(a.items[0]).read_text(encoding="utf-8"))
        found = new_words(s["text"] for s in data["speech_segments"])
        print(f"{len(found)} words no video has voiced yet:\n{' '.join(found)}")
    elif a.action == "learn":
        learn([w.lower() for w in a.items], a.speaker)
    elif a.action == "set":
        save(dict(item.split("=", 1) for item in a.items))
    else:
        folder = Path(a.items[0])
        _voice(json.loads((folder / "plan.json").read_text(encoding="utf-8")), folder, a.speaker)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
