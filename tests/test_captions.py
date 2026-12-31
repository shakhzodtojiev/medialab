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
    assert to_cyr("XoLEP, MiLEP") == "ХОЛЕП, МИЛЕП"
    assert to_cyr("Germaniyaning Jena Surgical kompaniyasi, golmiy lazer") == "Германиянинг Йена Сержикал компанияси, гольмий лазер"
    assert to_cyr("Apelsinni, apelsinda") == "Апельсинни, апельсинда"
    assert to_cyr("Uni Germaniyaning Yena shahrida ishlab chiqarishadi.") == "Уни Германиянинг Йена шаҳрида ишлаб чиқаришади."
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


def test_word_times_found_here_are_not_taken_for_the_exact_ones(tmp_path, monkeypatch):
    """A film's subtitle file is timed on this computer for free; a Short that uses the same take asks for the exact times
    once, and the film then uses those too."""
    from src.voice import forced_align

    asked = []
    said = lambda name, at: lambda wav, text: asked.append(name) or [{"text": w, "start": at + i, "end": at + i + 0.5} for i, w in enumerate(text.split())]  # noqa: E731
    monkeypatch.setattr(forced_align, "_local", said("here", 0.0))
    monkeypatch.setattr(forced_align, "_request", said("exact", 0.1))
    wav = tmp_path / "a.wav"
    wav.write_bytes(b"")
    starts = [forced_align.align(wav, "Tosh ketdi.", local=local)[0].start for local in (True, True, False, False, True)]
    assert starts == [0.0, 0.0, 0.1, 0.1, 0.1] and asked == ["here", "exact"]


def test_a_page_stands_long_enough_to_be_read():
    """A filmed person speaks fast: four words in 0.6 s are not two pages that flash by."""
    said = [("мана", 0.0, 0.18), ("шу", 0.18, 0.30), ("ерга", 0.30, 0.42), ("келиб", 0.42, 0.56), ("даволаниб", 0.56, 1.08), ("кетинглар.", 1.08, 1.62)]
    got = [" ".join(w["w"] for w in p["words"]) for p in pages([{"w": w, "s": s, "e": e} for w, s, e in said])]
    assert got == ["мана шу ерга", "келиб даволаниб", "кетинглар."]
    slow = [{"w": w, "s": s * 3, "e": e * 3} for w, s, e in said]
    assert [" ".join(w["w"] for w in p["words"]) for p in pages(slow)] == ["мана шу", "ерга келиб", "даволаниб кетинглар."], "said slowly nothing changes"


def test_local_word_times_go_to_the_recognisers_device(monkeypatch, tmp_path):
    """The recogniser stands on the GPU: what it is given has to be there too, or every subtitle time is only estimated."""
    from types import SimpleNamespace as Fake

    import numpy as np
    import torch

    from src.voice import forced_align
    from src.voice.uzbek_asr import UzbekASR

    class Tokenizer:
        eos_token_id = 9

        def encode(self, word, add_special_tokens):
            return [len(word)]

        def get_decoder_prompt_ids(self, language, task):
            return [(1, 5)]

    class Model:
        device = torch.device("meta")  # a device that is not the processor, on every computer
        config = Fake(decoder_start_token_id=1)
        generation_config = Fake(alignment_heads=[[0, 0]])

        def __call__(self, feats, decoder_input_ids, output_attentions):
            assert feats.device == decoder_input_ids.device == self.device
            seen = torch.zeros(1, 1, decoder_input_ids.shape[1], 1500)
            seen[0, 0, 1, :25] = seen[0, 0, 2, 25:50] = 1.0  # the first word in the first half second, the second after it
            return Fake(cross_attentions=[seen])

    def processor(sound, sampling_rate, return_tensors):
        return Fake(input_features=torch.zeros(1, 80, 3000))

    processor.tokenizer = Tokenizer()
    monkeypatch.setattr(UzbekASR, "_load", lambda *_: (processor, Model()))
    monkeypatch.setattr(UzbekASR, "_load_audio_16k", lambda *_: np.zeros(16000, dtype=np.float32))
    words = forced_align._local(tmp_path / "take.wav", "Tosh ketdi.")
    assert [w["text"] for w in words] == ["Tosh", "ketdi."] and 0.4 <= words[1]["start"] <= 0.6
