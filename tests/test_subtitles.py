"""The subtitle file of a long video: cues a viewer can read, at the moment the words are said, in the project's script."""
import re

import pytest

from src.films.captions import estimated_words
from src.films.subtitles import CPS, EARLY, GAP, MAX_LINE, MAX_SEC, MIN_SEC, cues

FILM = [
    "Siydik yo'liga tiqilib qolgan toshni kesmasdan qanday olishadi?",
    "Uretero degani siydik nayi. Lito degani tosh. Ekstraksiya esa chiqarish. Ya'ni toshni naydan chiqarish.",
    "Uyda isitma chiqsa, og'riq kuchaysa, siydik kelmay qolsa yoki qon ko'paysa, kutmang, darrov shifokorga boring.",
    "Mana bu yerda, mana, torayib qolgan.",
    "Ha.",
]


def told(texts, latin=True, rate=6.0, pause=0.9, who=None) -> list[dict]:
    """Sentences one after the other, as the film says them."""
    t, out = 0.35, []
    for i, text in enumerate(texts):
        sec = max(0.3, len(text) / (rate * 2.4))
        out.append({"words": estimated_words(text, t, t + sec, latin), "who": who[i] if who else None})
        t += sec + pause
    return out


@pytest.mark.parametrize("latin", [True, False])
def test_cues_can_be_read(latin):
    lines = told(FILM, latin)
    out = cues(lines, 60.0)
    assert " ".join(c["text"].replace("\n", " ") for c in out) == " ".join(w["w"] for ln in lines for w in ln["words"]), "every word, once, in order"
    for c, after in zip(out, [*out[1:], None]):
        rows = c["text"].split("\n")
        assert len(rows) <= 2 and all(0 < len(r) <= MAX_LINE for r in rows)
        assert 0 < c["end"] - c["start"] <= MAX_SEC + 0.5
        assert after is None or after["start"] - c["end"] >= GAP - 0.002, "never two at once"


def test_a_cue_is_on_the_screen_while_its_words_are_said():
    lines = told(FILM)
    out, words = cues(lines, 60.0), [w for ln in lines for w in ln["words"]]
    for c in out:
        said, words = words[:len(c["text"].split())], words[len(c["text"].split()):]
        assert 0 <= said[0]["s"] - c["start"] <= 0.1 and c["end"] >= said[-1]["e"] - EARLY - GAP
    assert out[-1]["end"] - out[-1]["start"] >= MIN_SEC - 0.002, "a short word stays long enough to be read"


def test_cues_end_where_the_thought_ends():
    out = [c["text"] for c in cues(told(FILM[1:3]), 60.0)]
    assert out[0] == "Uretero degani siydik nayi.\nLito degani tosh." and out[1] == "Ekstraksiya esa chiqarish.\nYa’ni toshni naydan chiqarish."
    assert all(re.search(r"[.,?!:;]$", t) for t in out)


@pytest.mark.parametrize("latin", [True, False])
def test_words_that_belong_together_stay_together(latin):
    """A number is never cut in two, nor from what it counts; `bilan` keeps its word; `va` begins the next line."""
    out = "\n".join(c["text"] for c in cues(told([
        "Toshi nayning pastki qismida bo'lgan yuz bemordan to'qson to'rttasi toshdan to'liq qutulgan.",
        "Shifokorlar steril xalat va qo'lqop kiyadi, bemorning ustiga toza choyshab yopiladi.",
        "Maydalari qum donasidek bo'ladi va keyin siydik bilan o'zi chiqib ketadi.",
        "Bugungi bemorimiz siydik yo'li pastki uchligida tiqilib qolgan olti millimetrlik tosh."], latin), 60.0))
    for torn in ("siydik\n", "tiqilib\n", "сийдик\n", "тиқилиб\n", "to‘qson\n", "yuz\n", "\nbilan", "va\n", "тўқсон\n", "юз\n", "\nбилан", "ва\n"):
        assert torn not in out, out


def test_a_sentence_begins_a_line():
    out = [c["text"] for c in cues(told(["Birinchi bosqich: tayyorgarlik. Oyoqlarga bint o'ralib, maxsus tayanchga qo'yiladi."]), 60.0)]
    assert out == ["Birinchi bosqich: tayyorgarlik.", "Oyoqlarga bint o‘ralib,\nmaxsus tayanchga qo‘yiladi."]


def test_the_speaker_is_named_when_they_begin():
    out = cues(told(["Toshni ko'ramiz.", "Mana, tosh.", "Mana, lazer.", "Tosh maydalandi.", "Bo'ldi, ketdik."], who=[None, "Shifokor", "Shifokor", None, "Shifokor"]), 60.0)
    assert [c["text"].startswith("Shifokor: ") for c in out] == [False, True, False, False, True]


def test_the_last_cue_ends_with_the_video():
    lines = told(["Izohda yozing."])
    end = lines[0]["words"][-1]["e"] + 0.1
    assert cues(lines, end)[-1]["end"] <= end


def test_fast_speech_leaves_what_time_there_is():
    out = cues(told(["Tosh kichik bo'lsa, u ko'pincha o'zi tushadi."], pause=0), 60.0)
    assert len(out[0]["text"]) / (out[0]["end"] - out[0]["start"]) <= CPS + 0.5, "alone on the screen it stays until it is read"
