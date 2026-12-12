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
