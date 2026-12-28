import numpy as np

from src.voice.uzbek_asr import articulation_rate, count_syllables
from src.voice.uzbek_normalizer import latin_to_cyrillic


def test_latin_to_cyrillic_uzbek_rules():
    assert latin_to_cyrillic("To'qima to'liq olingach") == "Тўқима тўлиқ олингач"
    assert latin_to_cyrillic("siydik yo'li") == "сийдик йўли"
    assert latin_to_cyrillic("Qaysi belgilar e'tibor talab qiladi?") == "Қайси белгилар эътибор талаб қилади?"
    assert latin_to_cyrillic("TAYYORGARLIK") == "ТАЙЁРГАРЛИК"
    assert latin_to_cyrillic("AN'ANAVIY USUL") == "АНЪАНАВИЙ УСУЛ"
    assert latin_to_cyrillic("OG'RIQ") == "ОҒРИҚ"
    assert latin_to_cyrillic("infeksiya") == "инфекция"
    assert latin_to_cyrillic("Ultratovush") == "Ультратовуш"
    assert latin_to_cyrillic("Harorat 38°C dan yuqori") == "Ҳарорат 38°C дан юқори"
    assert latin_to_cyrillic("Xolep") == "Холеп"


def test_articulation_rate_ignores_pauses():
    sr = 16000
    def tone(s):
        return 0.3 * np.sin(2 * np.pi * 220 * np.arange(int(s * sr)) / sr)

    text = "bir ikki uch to'rt besh olti"  # 8 syllables
    assert count_syllables(text) == 8
    fast = np.concatenate([tone(2.0)])
    paused = np.concatenate([tone(1.0), np.zeros(int(0.6 * sr)), tone(1.0)])
    assert abs(articulation_rate(fast, sr, text) - 4.0) < 0.2
    # a sentence pause must not make the voice count as "slower"
    assert abs(articulation_rate(paused, sr, text) - 4.0) < 0.2


def test_cut_sacrificial_tail_keeps_sentence_and_drops_tail():
    import torch

    from src.voice.tts.navoiy_engine import cut_sacrificial_tail

    sr = 24000
    def t(s):
        return 0.4 * torch.sin(2 * torch.pi * 180 * torch.arange(int(s * sr)) / sr)

    audio = torch.cat([t(1.0), torch.zeros(int(0.25 * sr)), t(0.3)])[None]
    out, cut = cut_sacrificial_tail(audio, sample_rate=sr)
    assert cut
    assert 1.0 <= out.shape[-1] / sr <= 1.2  # sentence + short natural decay, tail removed
    # no pause before the tail -> nothing is cut (QC then judges the take)
    merged, cut2 = cut_sacrificial_tail(t(1.3)[None], sample_rate=sr)
    assert not cut2 and merged.shape[-1] == int(1.3 * sr)


def test_cut_sacrificial_tail_drops_a_split_tail():
    """'Ha' rendered as breath + 'a': the cut must not leave the breath as a lone blip."""
    import torch

    from src.voice.tts.navoiy_engine import cut_sacrificial_tail

    sr = 24000
    def t(s):
        return 0.4 * torch.sin(2 * torch.pi * 180 * torch.arange(int(s * sr)) / sr)

    audio = torch.cat([t(1.0), torch.zeros(int(0.35 * sr)), t(0.15), torch.zeros(int(0.12 * sr)), t(0.3)])[None]
    out, cut = cut_sacrificial_tail(audio, sample_rate=sr)
    assert cut
    assert 1.0 <= out.shape[-1] / sr <= 1.2
    # seed-100 case: breath "h", a 10 ms dip, then a loud "a" the model stopped in
    audio = torch.cat([t(1.0), torch.zeros(int(0.45 * sr)), 0.1 * t(0.08), torch.zeros(int(0.01 * sr)), t(0.05)])[None]
    out, cut = cut_sacrificial_tail(audio, sample_rate=sr)
    assert cut and 1.0 <= out.shape[-1] / sr <= 1.2


def test_cut_sacrificial_tail_keeps_a_last_syllable_after_a_stop():
    """«yoqibdi», «turibdi»: the stop inside the last word is 0.1-0.2 s of silence, a sentence pause 0.5 s and more."""
    import torch

    from src.voice.tts.navoiy_engine import cut_sacrificial_tail

    sr = 24000
    def t(s):
        return 0.4 * torch.sin(2 * torch.pi * 180 * torch.arange(int(s * sr)) / sr)

    def z(s):
        return torch.zeros(int(s * sr))

    # "yoq" + stop + "ibdi", a sentence pause, "Ha": only "Ha" goes (measured on a real take)
    out, cut = cut_sacrificial_tail(torch.cat([t(0.6), z(0.19), t(0.08), z(1.1), t(0.15)])[None], sample_rate=sr)
    assert cut and 0.87 <= out.shape[-1] / sr <= 1.0
    # the model stopped before "Ha": the last syllable is not a tail
    audio = torch.cat([t(0.8), z(0.16), t(0.13)])[None]
    out, cut = cut_sacrificial_tail(audio, sample_rate=sr)
    assert not cut and out.shape == audio.shape


def test_find_orphan_fragments_flags_lone_blips_only():
    from src.audio.audio_mixer import AudioMixer

    sr = 24000
    def t(s):
        return 0.3 * np.sin(2 * np.pi * 180 * np.arange(int(s * sr)) / sr)

    def z(s):
        return np.zeros(int(s * sr))

    blip = np.concatenate([t(1.0), z(0.37), t(0.15), z(0.17), t(1.0)])
    found = AudioMixer.find_orphan_fragments(blip, sr)
    assert len(found) == 1 and abs(found[0][0] - 1.37) < 0.05
    # "I-kki": a short vowel, then a ~0.12 s closure before the rest of the word -> not a blip
    ikki = np.concatenate([t(1.0), z(0.27), t(0.09), z(0.12), t(1.0)])
    assert AudioMixer.find_orphan_fragments(ikki, sr) == []


def test_ends_abruptly_tells_cut_off_from_natural_ending():
    import torch

    from src.voice.tts.navoiy_engine import ends_abruptly

    sr = 24000
    tone = 0.4 * torch.sin(2 * torch.pi * 150 * torch.arange(sr) / sr)
    assert ends_abruptly(tone[None], sample_rate=sr)  # still sounding at the last sample
    decayed = tone * torch.linspace(1.0, 0.0, sr).clamp(min=0) ** 4
    assert not ends_abruptly(torch.cat([decayed, torch.zeros(sr // 10)])[None], sample_rate=sr)
