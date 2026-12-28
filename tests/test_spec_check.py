"""Titles are short and exact; what the viewer reads is in the project's script (the voice text, ids, settings and sources
are not on the screen); a Short's one description is complete."""
import pytest

from src.core.projects import get_project
from src.qa.spec_check import abbreviation_problems, description_problems, screen_texts, script_problems, spelling_problems, title_problems

LATIN, CYRILLIC = get_project("yangizamonurologiya"), get_project("prostataadenomasi")


@pytest.mark.parametrize("title", ["Buyrak toshi va siydik rangi", "Buyrak toshi o'zi tushadimi?", "Қадам-бақадам даволаш"])
def test_a_short_exact_title_passes(title):
    assert title_problems(title) == []


@pytest.mark.parametrize("title", ["", "Buyrak toshi — qancha suv ichish kerak", "Buyrak toshi – suv", "Buyrak toshi - suv", "Algoritm | Al-Xorazmiy",
                                   "Tosh: davolash", "Tosh/davolash", "T" * 51])
def test_a_title_is_the_topic_alone(title):
    """Owner, 2026-12-24: names are short and exact, never stretched with a dash. They also name the folder and files."""
    assert len(title_problems(title)) == 1


def problems(text, project):
    return script_problems([("shot a", text)], project)


@pytest.mark.parametrize("text", ["TOSH O‘ZI TUSHADIMI?", "4 MM — 81%", "", "—"])
def test_latin_project_accepts_latin(text):
    assert problems(text, LATIN) == []


@pytest.mark.parametrize("text", ["ТОШ", "Tosh ўзи", "SIYDIК"])  # the last К is a Cyrillic look-alike
def test_latin_project_stops_on_any_cyrillic_letter(text):
    assert len(problems(text, LATIN)) == 1 and "shot a" in problems(text, LATIN)[0]


@pytest.mark.parametrize("text", ["ТОШ ЎЗИ ТУШАДИМИ?", "III", "II · ЛАЗЕР", "VS", "5 000", "https://yangizamon.uz", "yangizamon.uz"])
def test_cyrillic_project_accepts_cyrillic_numerals_and_links(text):
    assert problems(text, CYRILLIC) == []


@pytest.mark.parametrize("value", ["left", "artLeft", "good", "#c9a96e", "brand/x.png", "aziza"])
def test_settings_are_not_screen_text(value):
    assert problems(value, CYRILLIC) == []


@pytest.mark.parametrize("text", ["LAZER", "HoLEP амалиёти", "МИЛЕP"])  # the last P is a Latin look-alike
def test_cyrillic_project_stops_on_latin_words_and_look_alikes(text):
    assert len(problems(text, CYRILLIC)) == 1


def test_screen_texts_walks_nested_params_with_their_place():
    p = {"items": [{"label": "ТОШ", "tone": "bad"}], "n": 3, "on": True}
    assert dict(screen_texts(p, "a.p")) == {"a.p.items[0].label": "ТОШ", "a.p.items[0].tone": "bad"}


GOOD = {True: "SARLAVHA:\nTosh o'zi tushadimi?\n\nTAVSIF:\nMatn.\n\nTEGLAR:\ntosh, buyrak\n",
        False: "САРЛАВҲА:\nТош ўзи тушадими?\n\nТАВСИФ:\nМатн.\n\nТЕГЛАР:\nтош, буйрак\n"}


@pytest.mark.parametrize("project,title", [(LATIN, "Tosh o'zi tushadimi?"), (CYRILLIC, "Тош ўзи тушадими?")])
def test_a_short_has_one_description_with_title_text_and_tags(project, title):
    text = GOOD[project.latin]
    assert description_problems(text, title, project) == []
    assert description_problems(GOOD[not project.latin], title, project), "headings in the other script"
    assert description_problems(text + "#tosh\n", title, project), "no hashtags (owner, 2026-12-18)"
    assert description_problems(text, "Tosh", project), "one title everywhere: the folder, the files and the text"


@pytest.mark.parametrize("text, says", [
    ("So'g'lom buyrak", "U+2018"),
    ("Soʻgʻlom buyrak", "U+2018"),
    ("sog’lom", "U+2018"),
    ("ma'lumot", "U+2019"),
    ("ma‘lumot", "U+2019"),
    ("buyrakga bosim", "-ka"),
    ("tikgan", "-ka"),
    ("sovuqga chidaydi", "-qa"),
    ("2024 yil", "2024-yil"),
    ("XX-asr", "XX asr"),
    ("Kofe zararli mi?", "mi"),
    ("буйракга босим", "-ка"),
    ("2024 йилда", "2024-йил"),
])
def test_a_spelling_mistake_is_named(text, says):
    assert says in "\n".join(spelling_problems([("shot a", text)]))


@pytest.mark.parametrize("text", [
    "Sog‘lom buyrak, ma’lumot, mo‘jiza, she’r, san’at", "buyrakka, qishloqqa, tog‘ga, bargga", "2024-yilda, 5 yil, 15 yil ichida",
    "XX asr", "Kofe zararlimi?", "Is’hoq", "буйракка босим, қишлоққа", "5 kg, 10 kGy", "John’s", "do‘st-u dushman", "",
])
def test_right_spelling_passes(text):
    assert spelling_problems([("shot a", text)]) == []


def test_the_voice_text_may_use_any_apostrophe():
    """The normalizer makes them one; its suffixes still have to be right."""
    assert spelling_problems([("shot a", "Sog'lom ma'lumot")], screen=False) == []
    assert spelling_problems([("shot a", "buyrakga")], screen=False)


def test_an_abbreviation_of_the_screen_is_in_capitals_in_the_narration_too():
    """The subtitles take their words from the narration: «тур» for ТУР is another word."""
    shown = [("shot a", "ТУР ёки МИЛЕП"), ("shot b", "VS"), ("cover", "ЯНГИ УСУЛ")]
    found = abbreviation_problems(shown, [("a", "Menga tur usuli kerakmi?"), ("b", "Tur va lazer."), ("c", "TUR usuli va yangi usul."),
                                          ("d", "Shu yerda turib tur. MiLEP usuli.")])
    assert [f.split(":")[0] for f in found] == ["a", "b"]
    assert abbreviation_problems([("shot a", "TUR yoki lazer")], [("a", "tur usuli")])
