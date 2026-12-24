"""The part of the video skills a program can watch (src/qa/craft_check.py): it runs on every video before its voice."""
import json
from pathlib import Path

import pytest

from src.qa.craft_check import craft_problems

ROOT = Path(__file__).resolve().parents[1]
SPECS = sorted((ROOT / "templates").glob("*/*/*.json"))
SAY = "Suv har kuni kerak."


def shot(kind: str, i: int = 0, **keys) -> dict:
    return {"id": f"s{i}", "kind": kind, "narration": SAY, **keys}


HOOK = shot("open", 0, title="Qancha *suv* kerak?", p={"art": "glasses"})


def problems(*shots, short=False, sources=True) -> str:
    return "\n".join(craft_problems([{**s, "id": f"s{i}"} for i, s in enumerate(shots)], short, sources))


@pytest.mark.parametrize("path", SPECS, ids=lambda p: f"{p.parent.parent.name}/{p.stem}")
def test_every_worked_example_keeps_the_rules_it_teaches(path):
    d = json.loads(path.read_text(encoding="utf-8"))
    assert craft_problems(d["shots"], d["format"] == "short", bool(d["sources"])) == []


def test_the_first_frame_shows_an_object():
    """The first second decides: words alone are weak."""
    assert "first" in problems(shot("say", title="Suv *kerak*"))
    assert "first" in problems(shot("open", title="Suv kerakmi?"))
    for good in (HOOK, shot("waterDay"), shot("duel", p={"a": {"icon": "cup"}, "b": {}}), shot("map", p={"geo": "aral"}), shot("mistake", p={"art": "lock"})):
        assert problems(good) == ""


def test_words_do_not_follow_words():
    words = [shot("say"), shot("myth"), shot("recap"), shot("outro")]
    assert problems(HOOK, *words[:3]) == "" and "in a row" in problems(HOOK, *words)
    assert "in a row" in problems(HOOK, *words[:3], short=True), "a Short allows two"
    assert problems(HOOK, *words[:2], shot("picture", p={"art": "ship"}), *words[2:], short=True) == ""


def test_a_video_is_not_one_scene_repeated():
    assert "kinds" in problems(HOOK, *[shot("waterDay")] * 9)
    assert "kinds" in problems(HOOK, *[shot("waterDay")] * 5, short=True)
    assert problems(HOOK, shot("waterDay"), shot("quiz"), shot("waterDay"), shot("quiz"), short=True) == ""


def test_a_number_on_the_screen_has_a_source():
    for s in (shot("big", p={"n": 8, "unit": "stakan"}), shot("say", title="Kuniga *2 litr*"), shot("bars", p={"items": [{"label": "Choy", "v": 3}]})):
        assert "sources" in problems(HOOK, s, sources=False) and problems(HOOK, s) == ""
    assert problems(HOOK, shot("part", p={"num": "2"}), shot("mistake", p={"num": 1, "art": "lock"}), sources=False) == "", "a counter is not a claim"


def test_one_sentence_one_scene():
    long = "Suv kam ichilsa siydik quyuqlashadi, undagi tuzlar esa bir-biriga yopishib, asta-sekin mayda kristallarga, keyin esa yillar davomida kattalashib boradigan toshga aylanadi."
    assert "seconds" in problems(HOOK, shot("say", narration=long, title="Tosh"), short=True)
    assert problems(HOOK, shot("say", title="Tosh")) == ""


def test_what_is_on_the_screen_can_be_read():
    assert "characters" in problems(HOOK, shot("say", title="Suv kam ichilsa siydik *quyuqlashadi* va tosh boshlanadi"), short=True)
    crowded = {"items": [{"t": "Kuniga kamida olti stakan suv iching"}] * 4}
    assert "words" in problems(HOOK, shot("recap", p=crowded))
    assert problems(HOOK, shot("recap", p={"items": ["Suv iching", {"t": "Tuzni kamaytiring", "icon": "leaf"}]})) == ""


def test_the_last_part_stays_long_enough_to_be_read():
    """What lands last is what the viewer should take away: it stands about a second before the cut."""
    items = ["Suv iching", "Tuz kam", "Yuring"]
    late = shot("recap", narration="Suv iching, tuzni kamaytiring, yuring.", p={"items": items, "at": [0.1, 0.4, 0.8]})
    assert "before the cut" in problems(HOOK, late) and "before the cut" in problems(HOOK, late, short=True)
    assert "before the cut" not in problems(HOOK, {**late, "p": {"items": items, "at": [0.1, 0.25, 0.4]}})
    many = shot("recap", narration="Suv iching.", p={"items": items * 3})
    assert "before the cut" in problems(HOOK, many), "without `at` the engine spreads the parts over the scene"
    assert "before the cut" not in problems(HOOK, shot("line", narration="Suv iching.", p={"points": [1, 2, 3, 4, 5, 6, 7, 8, 9]})), "points of one line are one part"


def test_no_emoji():
    assert "emoji" in problems(HOOK, shot("say", title="Suv iching 💧"))
    assert problems(HOOK, shot("say", title="38 °C → ×40 ✓")) == ""


def test_a_short_stays_short():
    talk = [shot("waterDay", narration="Suv kam ichilsa siydik quyuqlashadi, tosh boshlanadi."), shot("quiz", narration="Shuning uchun kuniga sakkiz stakan suv iching.")]
    assert "60" in problems(HOOK, *talk * 9, short=True)
    assert "60" not in problems(HOOK, *talk * 9)


@pytest.mark.parametrize("say", ["Bugungi kunda ko'p odam suv ichmaydi.", "Suv muhim ahamiyatga ega.", "Tekshiruv amalga oshiriladi.",
                                 "Shuni ta'kidlash joizki, suv kerak.", "Mutaxassislarning fikricha, suv kerak.", "Suv katta rol o'ynaydi."])
def test_empty_phrases_are_named(say):
    assert "empty phrase" in problems(HOOK, shot("quote", 1, narration=say, title="Suv", p={"art": "glasses"}))


def test_plain_words_are_left_alone():
    said = "Bugun ko'p odam kam suv ichadi, shifokor buni tekshiradi."
    assert "empty phrase" not in problems(HOOK, shot("quote", 1, narration=said, title="Suv", p={"art": "glasses"}))
