"""Voicing a dub by itself: what a take is marked down for, and which lines are tried again."""

import json

import pytest

from src.core.manifest import SpeechSegment
from src.dubbing import voice_lines
from src.dubbing.voice_lines import WEAK, heard_words, leaked_ha, model_text, penalty
from src.voice.letter_judge import without

CLEAN = {"cer": 0.0, "letters": 0.03, "loan_letters": 0, "missing": [], "extra": [], "median": 118, "first_second": 120, "high_run_sec": 0.0,
         "rate": 5.6, "sec": 4.0, "pauses": 0.0, "orphans": 0}


def points(**changes):
    return penalty({**CLEAN, **changes}, 5.0, 116)


def test_a_clean_take_has_no_points():
    assert points()["total"] == 0


def test_a_missing_word_a_child_and_a_long_take_are_weak():
    assert points(cer=0.06, missing=["ham"])["total"] > WEAK
    assert points(first_second=190)["child"] > WEAK
    assert points(sec=9.0)["flow"] > WEAK
    assert points(sec=5.3)["flow"] == 0 < points(sec=6.0)["flow"], "what is over its place pushes the next line off its picture"


def test_a_loanword_said_with_a_wrong_letter_loses_to_a_clean_one():
    assert points(loan_letters=1)["total"] > WEAK > points()["total"]
    assert points(letters=0.2)["total"] > WEAK


def test_a_swallowed_r_is_weak_and_a_soft_one_only_loses_to_a_clear_one():
    assert points(faint_r=[("buyruqlarga", -6.3)])["total"] > WEAK
    assert WEAK > points(faint_r=[("yigirma", 0.7)])["total"] > points()["total"]


def test_each_r_is_left_out_once_and_a_double_one_as_a_pair():
    assert without("bir marra buyruqlarga", "r") == [
        ("bir", "bi marra buyruqlarga"), ("marra", "bir maa buyruqlarga"),
        ("buyruqlarga", "bir marra buyuqlarga"), ("buyruqlarga", "bir marra buyruqlaga")]


def test_a_garbled_loanword_is_counted_letter_by_letter(monkeypatch):
    monkeypatch.setattr(voice_lines, "as_spoken", lambda t: t.replace("lgoritm", "lgaritm"))
    text = "Bu algoritmni tashlash kerakmi?"
    for right in ("bu algoritmni tashlash kerakmi", "bu algaritmni tashlash kerakmi", "bu algaritimni tashlash kerakmi"):
        assert voice_lines.loan_letters(text, right) == 0
    assert voice_lines.loan_letters(text, "bu allaginimni tashlash kerakmi") >= 2
    assert voice_lines.loan_letters("Bu usulni tashlash kerakmi?", "bu xusni tashlash") == 0


def test_a_leaked_tail_word_is_weak():
    assert leaked_ha("Eshitganmisan?", "eshitganmisan ha", "eshitganmisan") == 1
    assert leaked_ha("Ha, tayyor.", "ha tayyor", "ha tayyor") == 0
    assert points(leaked=1)["total"] > WEAK


def test_a_name_heard_in_its_own_spelling_is_no_mistake():
    names = {"Gugl": "Google", "Epl": "Apple"}
    assert heard_words("Buni Gugl yozadi.", "buni google yozadi", names) == {"cer": 0.0, "missing": [], "extra": []}
    assert heard_words("Buni Gugl yozadi.", "buni gugl yozadi", names)["cer"] == 0
    assert heard_words("Buni Gugl yozadi.", "buni bugun yozadi", names)["cer"] > 0
    assert heard_words("Epl va Gugl.", "epl va google", names)["cer"] == 0



def test_a_loanword_may_be_written_as_it_is_said(monkeypatch):
    monkeypatch.setattr(voice_lines, "as_spoken", lambda t: t.replace("ompyuter", "ampyutir"))
    for heard in ("kompyuterlar tez", "kampyutirlar tez"):
        assert heard_words("Kompyuterlar tez.", heard, {}) == {"cer": 0.0, "missing": [], "extra": []}
    assert heard_words("Kompyuterlar tez.", "kitoblar tez", {})["cer"] > 0

def test_one_word_has_no_pace():
    assert points(sec=0.5, rate=2.8)["total"] == 0


def test_the_model_reads_no_exclamation_mark_and_no_official_loanword():
    assert model_text("Zo'r! Kontent bor.") == "Zo'r. " + model_text("Kontent bor.")
    assert "!" not in model_text("Salom, dunyo!")


def test_only_weak_lines_are_tried_again(tmp_path, monkeypatch):
    asked, plan = [], tmp_path / "voice" / "round.json"

    def child(cmd, check):
        todo = json.loads(plan.read_text())
        if cmd[-1] == "takes":
            asked.append((todo["lines"], tuple(todo["seeds"])))
        else:
            plan.write_text(json.dumps({**todo, "weak": [2] if len(asked) == 1 else []}))

    monkeypatch.setattr(voice_lines.subprocess, "run", child)
    assert voice_lines.run(tmp_path / "manifest.json", [0, 1, 2]) == []
    assert asked == [([0, 1, 2], voice_lines.ROUNDS[0]), ([2], voice_lines.ROUNDS[1])]


def test_words_heard_right_are_remembered(tmp_path, monkeypatch):
    folder, kept = tmp_path / "audio" / "navoiy", []
    folder.mkdir(parents=True)
    take = {"text": "Bu ro'yxat uzun, kompyuter.", "missing": ["royxat"]}
    (folder / "navoiy_seg_0.qc.json").write_text(json.dumps(take))
    monkeypatch.setattr("src.voice.word_base.add_proven", lambda words: kept.extend(words) or len(kept))
    voice_lines.remember(tmp_path / "manifest.json")
    assert kept == ["bu", "uzun"]


def test_a_name_at_the_start_of_a_line_is_not_remembered(tmp_path, monkeypatch):
    folder, kept = tmp_path / "audio" / "navoiy", []
    folder.mkdir(parents=True)
    for i, text in enumerate(("Jonni izladim.", "Kitobdan Jonni topdim.")):
        (folder / f"navoiy_seg_{i}.qc.json").write_text(json.dumps({"text": text, "missing": []}))
    monkeypatch.setattr("src.voice.word_base.add_proven", lambda words: kept.extend(words) or len(kept))
    voice_lines.remember(tmp_path / "manifest.json")
    assert sorted(kept) == ["izladim", "kitobdan", "topdim"]


def test_a_long_take_makes_the_next_lines_late(tmp_path, monkeypatch):
    import types

    import numpy as np
    import soundfile as sf

    folder = tmp_path / "audio" / "navoiy"
    folder.mkdir(parents=True)
    for i, sec in enumerate((4.0, 1.0, 1.0)):
        sf.write(str(folder / f"navoiy_seg_{i}.wav"), np.zeros(int(sec * 8000)), 8000)
    segs = [SpeechSegment(start=s, end=s + 1, text="Salom.") for s in (0.0, 2.0, 9.0)]
    monkeypatch.setattr(voice_lines.JobManifest, "load", lambda path: types.SimpleNamespace(speech_segments=segs))
    assert voice_lines.late_lines(tmp_path / "manifest.json") == [(1, 2.2)]


def test_a_long_line_is_joined_from_its_best_sentences():
    import numpy as np

    sr = 16000

    def take(first, second):  # two sentences as two loudnesses, a pause between them
        tone = np.sin(2 * np.pi * 150 * np.arange(sr) / sr)
        return np.concatenate([first * tone, np.zeros(sr // 2), second * tone]), sr

    text = "Birinchi gap shu. Ikkinchisi mana bu."
    clean = {"Birinchi gap shu.": 0.30, "Ikkinchisi mana bu.": 0.20}
    seen = []

    def score(y, _sr, sentence):
        seen.append(sentence)
        return abs(np.abs(y).max() - clean[sentence])

    whole = voice_lines.joined([take(0.30, 0.28), take(0.22, 0.20)], text, score)
    assert len(whole) == int(2.5 * sr) and seen == [*clean, *clean]
    assert np.abs(whole[:sr]).max() == pytest.approx(np.abs(whole[-sr:]).max(), abs=0.03), "both parts at one loudness"
    assert voice_lines.joined([take(0.3, 0.3)], "Bitta gap shu.", lambda *a: 0.0) is None
    run_together = np.concatenate([take(0.3, 0.3)[0][:sr], take(0.3, 0.3)[0][-sr:]])
    assert voice_lines.joined([(run_together, sr)], text, score) is None
