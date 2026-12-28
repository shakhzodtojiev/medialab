"""The words of a dub at their picture: a take cut in its pauses, never in a word, and never stretched."""

import json

import numpy as np
import pytest
import soundfile as sf

from src.core.manifest import JobManifest, SpeechSegment
from src.dubbing.sync import LINE_GAP_SEC, SHORT_PAUSE_SEC, at_their_picture, cue_pauses, heard_cuts, phrases, shorter_pauses, starts

SR = 16000


def said(*lengths):
    """A take: tone, silence, tone, silence, tone … by their seconds."""
    parts = [(0.2 * np.sin(2 * np.pi * 180 * np.arange(round(sec * SR)) / SR)) if k % 2 == 0 else np.zeros(round(sec * SR))
             for k, sec in enumerate(lengths)]
    return np.concatenate(parts)


def line(start, text, *cues):
    return SpeechSegment(start=start, end=start + 1, text=text, cues=list(cues))


def place(tmp_path, segs, takes, total=60.0):
    files = []
    for i, y in enumerate(takes):
        sf.write(str(tmp_path / f"{i}.wav"), y, SR)
        files.append((segs[i].start, segs[i].end, tmp_path / f"{i}.wav"))
    return at_their_picture(segs, files, total, tmp_path / "pieces")


def test_a_later_sentence_waits_for_its_picture(tmp_path):
    seg = line(5.0, "Keling, boshlaylik. Endi kitobni ochaman.", ("Endi", 9.0))
    pieces = place(tmp_path, [seg], [said(1.5, 0.4, 1.5)])
    assert [p.text for p in pieces] == ["Keling, boshlaylik.", "Endi kitobni ochaman."]
    assert [p.start for p in pieces] == [5.0, 9.0]
    assert sum(np.count_nonzero(np.abs(sf.read(str(p.path))[0]) > 0.01) for p in pieces) > 2.9 * SR * 0.9, "no speech is lost"


def test_a_sentence_already_at_its_picture_is_not_cut(tmp_path):
    seg = line(5.0, "Keling, boshlaylik. Endi kitobni ochaman.", ("Endi", 7.0))
    assert [p.text for p in place(tmp_path, [seg], [said(1.5, 0.4, 1.5)])] == [seg.text]


def test_no_wait_pushes_the_next_line_away(tmp_path):
    segs = [line(5.0, "Keling, boshlaylik. Endi kitobni ochaman.", ("Endi", 9.0)), line(9.5, "Tamom.")]
    pieces = place(tmp_path, segs, [said(1.5, 0.4, 1.5), said(0.5)])
    assert pieces[1].start == pytest.approx(9.5 - LINE_GAP_SEC - 1.5, abs=0.06)
    assert pieces[2].start == 9.5


def test_a_take_too_long_loses_silence_before_it_pushes_the_next_line(tmp_path):
    segs = [line(5.0, "Keling, boshlaylik. Endi kitobni ochaman."), line(8.5, "Tamom.")]
    pieces = place(tmp_path, segs, [said(1.5, 0.7, 1.5), said(0.5)])
    assert pieces[-1].start == pytest.approx(8.5, abs=0.02)
    y = said(1.0, 0.7, 1.0, 0.5, 1.0)
    assert len(shorter_pauses(y, SR, 9.0)[0]) / SR == pytest.approx(3 + 2 * SHORT_PAUSE_SEC, abs=0.05)
    assert len(shorter_pauses(y, SR, 0.2)[0]) / SR == pytest.approx(4.0, abs=0.03)


def test_a_phrase_the_voice_ran_into_stays_with_the_one_before():
    parts = ["Bu birinchi gap,", "bu esa ikkinchisi.", "Mana uchinchi gap."]
    kept, pauses = cue_pauses(said(2.4, 0.4, 1.2), SR, parts)
    assert kept == [2] and pauses[0][0] == pytest.approx(2.4, abs=0.03)
    assert cue_pauses(said(4.0), SR, parts) == ([], [])


def test_starts_never_overlap():
    assert starts(0.0, 10.0, [2.0, 2.0, 2.0], [0.3, 0.3], [1.0, 6.0]) == [0.0, 2.3, 6.0]


def test_cues_are_kept_in_the_manifest_and_must_be_in_the_text(tmp_path):
    f = JobManifest(name="clip", input_video="c.mp4", speech_segments=[line(1.0, "Bir. Ikki.", ("Ikki", 3.5))]).save(tmp_path / "m.json")
    assert JobManifest.load(f).speech_segments[0].cues == [("Ikki", 3.5)]
    with pytest.raises(ValueError, match="Uch"):
        phrases(line(1.0, "Bir. Ikki.", ("Uch", 3.5)))


def test_the_ear_tells_two_near_pauses_apart(tmp_path):
    """The longer pause stands after "va"; the cue begins with it, so the shorter pause before it is the right one."""
    y = said(2.0, 0.15, 0.3, 0.5, 2.0)
    parts = ["Pichoqni pastaga botiring", "va pastani nonga suring."]
    right, wrong = 2.075, 2.7
    by_ear = heard_cuts(y, SR, parts, lambda sound, _text: 0.0 if len(sound) / SR < 2.3 else 0.1)
    assert by_ear == [pytest.approx(right, abs=0.03)]
    assert heard_cuts(y, SR, parts, lambda *_a: 0.5) == [None]
    seg = line(5.0, " ".join(parts), ("va pastani", 9.0))
    assert cue_pauses(y, SR, parts)[1][0][0] == pytest.approx(wrong - 0.25, abs=0.03)
    (tmp_path / "0.qc.json").write_text(json.dumps({"cuts": [["va pastani"], by_ear]}))
    pieces = place(tmp_path, [seg], [y])
    assert [p.start for p in pieces] == [5.0, 9.0] and pieces[0].end == pytest.approx(7.0, abs=0.05)
