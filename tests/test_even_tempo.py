"""Evening the pace of a take: a gentle stretch of a whole sentence, never of a single word."""
import pytest

from src.voice.tts.base import tempo_factor


def test_a_sentence_is_brought_to_the_pace():
    assert tempo_factor(5.7, 6.2, 4.0) == pytest.approx(6.2 / 5.7)
    assert tempo_factor(5.7, 6.2, 4.0, 0.5) == pytest.approx((6.2 / 5.7) ** 0.5)


def test_a_one_word_answer_keeps_its_own_pace():
    """«Yo'q.» was squeezed 2.17 times, to 0.2 s: a lone word is always slower than a sentence."""
    assert tempo_factor(2.86, 6.2, 0.41) == 1.0


def test_a_stretch_is_never_audible():
    assert tempo_factor(3.0, 6.2, 3.0) == 1.2
    assert tempo_factor(9.0, 6.2, 3.0) == pytest.approx(1 / 1.2)


def test_without_a_pace_nothing_changes():
    assert tempo_factor(5.0, None, 3.0) == 1.0
    assert tempo_factor(0.0, 6.2, 3.0) == 1.0
