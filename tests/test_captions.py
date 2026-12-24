"""Captions of a Short: the project's script, two or three words a page, in the time of the voice."""
import pytest

from src.films.captions import MAX_CHARS, MAX_WORDS, aligned_words, estimated_words, latin_screen, pages, to_cyr
from src.voice.forced_align import Word, _keep_dashes

LINE = "Kechasi uyqudan turib, yana hojatga borasizmi?"


def test_to_cyr_keeps_urls_numerals_and_maps_brands():
    """Owner 2026-12-11: titles, names and YouTube texts in Cyrillic; links, phones and chapter numerals stay."""
    assert to_cyr("III · Xolep (HoLEP)") == "III · ХОЛЕП"
    assert to_cyr("Qo'ng'iroq qiling va konsultatsiyaga yoziling.") == "Қўнғироқ қилинг ва консультацияга ёзилинг."
    assert to_cyr("Veb sahifamiz: https://yangizamon.uz") == "Веб саҳифамиз: https://yangizamon.uz"
    assert to_cyr("📱 +99899 504 03 03") == "📱 +99899 504 03 03"
    assert to_cyr("MiLEP Navoiy") == "МИЛЕП Навоий"
    assert to_cyr("простата аденомаси") == "простата аденомаси"


def test_latin_for_the_screen_has_its_own_marks():
    assert latin_screen("O'zbekiston, to'g'ri, a'lo") == "O‘zbekiston, to‘g‘ri, a’lo"


@pytest.mark.parametrize("latin,said", [(False, ["Кечаси", "уйқудан", "туриб,", "яна", "ҳожатга", "борасизми?"]),
                                        (True, ["Kechasi", "uyqudan", "turib,", "yana", "hojatga", "borasizmi?"])])
def test_every_spoken_word_is_shown_once_inside_the_speech(latin, said):
    words = estimated_words(LINE, 1.0, 4.0, latin)
    assert [w["w"] for w in words] == said
    assert words[0]["s"] == 1.0 and 3.8 < words[-1]["e"] <= 4.0
    assert all(a["e"] <= b["s"] + 1e-6 for a, b in zip(words, words[1:]))
    assert words[0]["e"] - words[0]["s"] > words[3]["e"] - words[3]["s"], "a longer word takes longer"


def test_pages_are_short_and_close_with_the_clause():
    got = pages(estimated_words(LINE, 1.0, 4.0, True))
    assert [" ".join(w["w"] for w in p["words"]) for p in got] == ["Kechasi", "uyqudan turib,", "yana hojatga", "borasizmi?"]
    assert all(1 <= len(p["words"]) <= MAX_WORDS and len(" ".join(w["w"] for w in p["words"])) <= MAX_CHARS for p in got)
    assert all(a["end"] <= b["start"] + 0.1 for a, b in zip(got, got[1:]))


@pytest.mark.parametrize("line,first", [("Навоийдаги Янги Замон урология марказига қўнғироқ қилинг.", "Янги"),
                                        ("Navoiydagi Yangi Zamon urologiya markaziga qo‘ng‘iroq qiling.", "Yangi")])
def test_pages_never_split_the_clinic_name_or_leave_a_word_alone(line, first):
    ws = [{"w": w, "s": i * 0.4, "e": i * 0.4 + 0.3} for i, w in enumerate(line.split())]
    got = [" ".join(w["w"] for w in p["words"]) for p in pages(ws)]
    assert not any(p.endswith(first) for p in got)
    assert all(len(p.split()) > 1 for p in got[1:]), got


def test_a_dash_stays_with_the_word_before_it():
    """In the estimate and in the voice's own timing alike: a dash is never a caption word."""
    assert [w.text for w in _keep_dashes([Word("Ellik", 0, 0.3), Word("bir", 0.3, 0.5), Word("—", 0.5, 0.6), Word("oltmish", 0.7, 1.1)])] == ["Ellik", "bir —", "oltmish"]
    assert [w["w"] for w in estimated_words("Og'riq o'tdi — tosh tushdi.", 0, 2, True)] == ["Og‘riq", "o‘tdi —", "tosh", "tushdi."]


def test_a_voiced_word_lights_up_when_the_voice_says_it():
    words = aligned_words([Word("Og'riq", 0.1, 0.5), Word("o'tdi —", 0.6, 1.0)], 10.0, True)
    assert words == [{"w": "Og‘riq", "s": 10.1, "e": 10.5}, {"w": "o‘tdi —", "s": 10.6, "e": 11.0}]
