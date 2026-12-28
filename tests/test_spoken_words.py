"""Loanwords reach the local voice as they are read aloud (owner, 2026-12-28); everything else keeps its spelling."""

from unittest.mock import MagicMock

import pytest
import torch

from src.voice import spoken_words
from src.voice.spoken_words import as_spoken, spoken_stems
from src.voice.tts import NavoiyTTSEngine


@pytest.fixture
def small_list(monkeypatch):
    """The real list changes with every dub, the rules do not."""
    stems = {"kompyuter": "kampyuter", "protsessor": "pratsessor", "robot": "ro'bot", "robototexnika": "robatatexnika"}
    monkeypatch.setattr(spoken_words, "spoken_stems", lambda: stems)


def test_suffixes_and_capitals_stay(small_list):
    assert as_spoken("Kompyuterning ichida protsessor bor.") == "Kampyuterning ichida pratsessor bor."
    assert as_spoken("Robotlarni, robotga") == "Ro'botlarni, ro'botga"


def test_the_longest_stem_wins(small_list):
    assert as_spoken("robototexnika va robot") == "robatatexnika va ro'bot"


def test_the_owners_words_are_said_with_an_a():
    assert as_spoken("Kompyuterlar algoritmni biladi.") == "Kampyutirlar algaritmni biladi."


def test_uzbek_words_are_left_alone():
    for text in ("Bobom hozir oshxonada non yeyapti.", "Bu muammoni qanday yechamiz?", "Ko'proq o'qing, do'stim."):
        assert as_spoken(text) == text


def test_a_stem_counts_only_at_the_start_of_a_word():
    assert as_spoken("barkod o'kod") == "barkod o'kod"


def test_a_second_pass_changes_nothing():
    said = as_spoken(" ".join(spoken_stems()))
    assert as_spoken(said) == said


def test_the_local_voice_reads_the_spoken_form(tmp_path, small_list):
    engine = NavoiyTTSEngine.__new__(NavoiyTTSEngine)
    engine.seed, engine.model = 1, MagicMock(sample_rate=24000)
    engine.model.inference_zero_shot.return_value = [{"tts_speech": torch.ones((1, 2400)) * 0.2}]
    reference = tmp_path / "reference.wav"
    reference.write_bytes(b"")
    engine.synthesize("Kompyuter nima?", reference, tmp_path / "out.wav", emotion="clone", prompt_text="Kompyuter bor.")
    read = engine.model.inference_zero_shot.call_args.kwargs
    assert read["tts_text"].startswith("Kampyuter nima?")
    assert read["prompt_text"] == "Kompyuter bor."  # what the reference really says is not respelled
