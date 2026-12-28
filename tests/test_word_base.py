"""The word base: a word is worked on once, new videos only bring their new words."""

import json

import pytest

from src.voice import spoken_words, word_base


@pytest.fixture
def base(tmp_path, monkeypatch):
    path = tmp_path / "spoken.json"
    path.write_text(json.dumps({"about": "", "stems": {"kompyuter": "kampyuter"}}), encoding="utf-8")
    monkeypatch.setattr(spoken_words, "LEXICON_PATH", path)
    monkeypatch.setattr(word_base, "LEXICON_PATH", path)
    monkeypatch.setattr(word_base, "PROVEN_PATH", tmp_path / "proven.json")
    spoken_words.spoken_stems.cache_clear()
    yield
    spoken_words.spoken_stems.cache_clear()


def test_names_inside_a_sentence_are_not_words():
    assert word_base.words_of("Salom! Men Jon bilan ko‘p ishlayman.") == ["salom", "men", "bilan", "ko'p", "ishlayman"]


def test_only_words_never_voiced_are_new(base):
    text = ["Kompyuterda yangi dastur bor."]
    assert word_base.new_words(text) == ["bor", "dastur", "yangi"]
    assert word_base.add_proven(["bor", "yangi"]) == 2
    assert word_base.add_proven(["bor"]) == 0
    assert word_base.new_words(text) == ["dastur"]


def test_a_learned_spelling_is_used_at_once(base):
    word_base.save({"kontent": "kantent"})
    assert spoken_words.as_spoken("Kontentni kompyuterda") == "Kantentni kampyuterda"


def test_a_known_word_is_not_tried_again(base, monkeypatch):
    monkeypatch.setattr(word_base.subprocess, "run", lambda *a, **k: pytest.fail("voiced again"))
    assert word_base.learn(["kompyuter"], "najot_nur") == {}


def test_candidates_start_with_the_official_spelling_and_leave_o_with_its_sign():
    assert word_base.candidates("kod") == ["kod", "kad", "ko'd"]
    assert word_base.candidates("yo'l") == ["yo'l"]
    assert len(word_base.candidates("robototexnika")) == 3


def test_a_respelling_must_be_clearly_better():
    assert word_base.choose("kod", {"kod": -0.20, "ko'd": -0.19}) == "kod"
    assert word_base.choose("kod", {"kod": -0.60, "ko'd": -0.18}) == "ko'd"


def test_wrong_letters_are_counted_where_the_word_stands():
    assert word_base.word_errors("bugun algoritm haqida gaplashamiz", "algoritm") == 0
    assert word_base.word_errors("bugun algaritm haqida", "algoritm") == 1 / 8
    assert word_base.word_errors("men ko'mpyuterlar bilan", "kompyuter") == 0
