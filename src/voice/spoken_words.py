"""
Loanwords as they are read aloud, for the local voice model only.

The model reads Uzbek letter by letter, so a loanword in its official spelling gets the wrong vowels
("informatika", "professor"). `as_spoken` writes such words the way an Uzbek speaker says them. The words
come from data/lexicon/uz_spoken_words.json. A name of one video is spelled for the voice in the manifest itself and
turned back for the subtitles by its `written` map (docs/DUBBING.md).

Only what the model reads goes through here: the screen, the subtitles and the ASR judge keep the spelling.
"""

from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path
from typing import Dict

LEXICON_PATH = Path(__file__).resolve().parents[2] / "data" / "lexicon" / "uz_spoken_words.json"


@lru_cache(maxsize=1)
def spoken_stems() -> Dict[str, str]:
    return json.loads(LEXICON_PATH.read_text(encoding="utf-8"))["stems"]


def as_spoken(text: str) -> str:
    """`text` with every listed stem at the start of a word replaced; its suffixes and capital stay."""
    stems = spoken_stems()
    longest_first = "|".join(re.escape(s) for s in sorted(stems, key=len, reverse=True))

    def say(m: "re.Match[str]") -> str:
        said = stems[m.group(0).lower()]
        return said[0].upper() + said[1:] if m.group(0)[0].isupper() else said

    return re.sub(rf"(?<![\w'’‘-])(?:{longest_first})", say, text, flags=re.IGNORECASE)
