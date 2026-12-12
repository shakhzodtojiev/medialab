#!/usr/bin/env python3
"""
Hard-word lexicon for Uzbek TTS (Navoiy-TTS + Uzbek-ASR QC).

Some words fail again and again no matter the seed ("rezektoskop", "kateteri", "qovuqda",
"laxtalari"...). Respelling does not help; rewording does. Catching them while
the script is written saves the many minutes the QC loop otherwise burns on them.

    data/lexicon/uz_tts_hard_words.json   word -> fail rate, attempts, what ASR heard, suggestion

    python -m src.voice.tts_lexicon check <manifest.json | storyboard.json | text...>
    python -m src.voice.tts_lexicon update          # recompute fail rates from every *.qc.json report
"""

from __future__ import annotations

import json
import re
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Dict, Iterable, List, Optional

ROOT = Path(__file__).resolve().parents[2]
LEXICON_PATH = ROOT / "data" / "lexicon" / "uz_tts_hard_words.json"
_APOS = re.compile(r"[ʻʼ‘’`´']")


def _norm_word(w: str) -> str:
    return re.sub(r"[^a-z]", "", _APOS.sub("", w.lower()))


def _words(text: str) -> List[str]:
    return [w for w in (_norm_word(t) for t in re.split(r"[\s\-–—,.!?;:()\"«»]+", text or "")) if w]


@dataclass
class HardWord:
    word: str
    fail_rate: float
    attempts: int
    suggestion: str
    heard: List[str]


@lru_cache(maxsize=1)
def load_lexicon(path: str = str(LEXICON_PATH)) -> Dict[str, Dict]:
    p = Path(path)
    if not p.exists():
        return {}
    return json.loads(p.read_text(encoding="utf-8")).get("words", {})


def find_hard_words(text: str, min_fail_rate: float = 0.4) -> List[HardWord]:
    """Words of `text` that the TTS is known to garble, with a rewording suggestion."""
    lex = load_lexicon()
    out: List[HardWord] = []
    seen = set()
    for w in _words(text):
        e = lex.get(w)
        if not e or w in seen or e.get("fail_rate", 0.0) < min_fail_rate:
            continue
        seen.add(w)
        out.append(HardWord(w, e["fail_rate"], e.get("attempts", 0), e.get("suggestion", ""), e.get("heard", [])))
    return out


def warn_hard_words(text: str, where: str = "") -> List[HardWord]:
    hits = find_hard_words(text)
    for h in hits:
        tip = f" -> {h.suggestion}" if h.suggestion else ""
        print(f"[Lexicon] {where}'{h.word}' fails {h.fail_rate:.0%} of TTS takes "
              f"(heard as {', '.join(h.heard[:2]) or '?'}){tip}")
    return hits


def _texts_from_file(path: Path) -> Iterable[tuple]:
    data = json.loads(path.read_text(encoding="utf-8"))
    for i, seg in enumerate(data.get("speech_segments", [])):
        yield f"seg {seg.get('id', seg.get('index', i))}: ", seg.get("text", "")
    for sc in data.get("scenes", []):
        yield f"scene {sc.get('id', '?')}: ", sc.get("narration", "")


def update_from_reports(report_glob: str = "data/jobs/**/*.qc.json", min_attempts: int = 8) -> Dict[str, Dict]:
    """Recompute fail rates from every QC report (only fresh synthesized takes count)."""
    import difflib

    tries: Counter = Counter()
    fails: Counter = Counter()
    heard: Dict[str, Counter] = defaultdict(Counter)
    for f in ROOT.glob(report_glob):
        try:
            d = json.loads(f.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        words = set(_words(d.get("text", "")))
        for t in d.get("takes", []):
            if t.get("seed") is None:
                continue
            for w in words:
                tries[w] += 1
            hyp = _words(t.get("uz_transcript") or "")
            for w in t.get("missing_words", []):
                w = _norm_word(w)
                fails[w] += 1
                m = difflib.get_close_matches(w, hyp, n=1, cutoff=0.5)
                if m and m[0] != w:
                    heard[w][m[0]] += 1
    old = load_lexicon()
    words: Dict[str, Dict] = {}
    for w, n in tries.items():
        if n < min_attempts or w not in fails:
            continue
        rate = fails[w] / n
        if rate < 0.25 and w not in old:
            continue
        words[w] = {
            "fail_rate": round(rate, 3),
            "attempts": n,
            "heard": [h for h, _ in heard[w].most_common(3)],
            "suggestion": old.get(w, {}).get("suggestion", ""),
        }
    for w, e in old.items():  # keep curated entries even if no new data
        words.setdefault(w, e)
    LEXICON_PATH.parent.mkdir(parents=True, exist_ok=True)
    LEXICON_PATH.write_text(json.dumps({
        "about": "Uzbek words Navoiy-TTS often garbles (Uzbek-ASR QC fail rate per synthesized take). "
                 "Reword the script instead of respelling. Regenerate: python -m src.voice.tts_lexicon update",
        "words": dict(sorted(words.items(), key=lambda kv: -kv[1]["fail_rate"])),
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    load_lexicon.cache_clear()
    return words


def main(argv: Optional[List[str]] = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] not in ("check", "update"):
        print(__doc__)
        return 2
    if argv[0] == "update":
        words = update_from_reports()
        print(f"[Lexicon] {len(words)} words -> {LEXICON_PATH}")
        return 0
    total = 0
    for arg in argv[1:]:
        p = Path(arg)
        items = list(_texts_from_file(p)) if p.suffix == ".json" and p.exists() else [("", arg)]
        for where, text in items:
            total += len(warn_hard_words(text, where))
    print(f"[Lexicon] {total} hard word(s) found")
    return 1 if total else 0


if __name__ == "__main__":
    raise SystemExit(main())
