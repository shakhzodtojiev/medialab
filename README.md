# 🎬 AI Video Dubbing & Localization (Uzbek)

Ushbu loyiha istalgan xorijiy videolarni (xususan vertikal Reels / Shorts / TikTok formatidagi motivatsion va ta'limiy videolarni) to'liq avtomatlashtirilgan tarzda o'zbek tiliga professional darajada dublyaj qilish, AI orqali vokalni ajratish, sinxron ovoz berish va maxsus subtitr kartalarini chizib ustiga o'rnatish uchun yagona tizimdir.

---

## 📂 Loyiha Tuzilishi (Project Architecture)

```text
/Users/shakhzodtojiev/Downloads/Dev/ai-video-dubbing/
├── README.md                  # Loyiha qo'llanmasi
├── requirements.txt           # Kerakli kutubxonalar ro'yxati
├── .gitignore                 # Kesh va vaqtinchalik fayllarni chetlab o'tish
├── .venv/                     # Python 3.11 (Apple Silicon) virtual muhiti
├── src/                       # Loyiha modullari (Modulli arxitektura)
│   ├── __init__.py
│   ├── config.py              # Markaziy sozlamalar, vaqtlar va parametrlar
│   ├── vocal_separator.py     # Demucs AI orqali musiqa va vokalni 100% toza ajratish
│   ├── tts_engine.py          # Microsoft Neural TTS bilan o'zbekcha nutq sintezi
│   ├── voice_cloner.py        # XTTS-v2 orqali spiker ovozini klonlash
│   ├── subtitle_cards.py      # Pillow orqali subtitr kartalarini chizish
│   ├── audio_mixer.py         # Ovoz va fon musiqasini sinxron mikslash
│   ├── video_builder.py       # FFmpeg (Apple Silicon Videotoolbox) video yig'uvchi
│   └── pipeline.py            # Yagona komanda bilan to'liq ishga tushirish (CLI)
├── data/                      # Barcha media va ishchi ma'lumotlar
│   ├── input/                 # Dastlabki video (video.MP4)
│   ├── output/                # Yakuniy tayyor o'zbekcha videolar
│   │   ├── video_uzbek_full.mp4    # Dublyaj + Subtitr kartalari
│   │   └── video_uzbek_dubbed.mp4  # Faqat dublyaj
│   ├── audio/                 # Ovoz fayllari
│   │   ├── stems/             # Demucs ajratgan toza musiqa va vokal
│   │   ├── tts_segments/      # Yaratilgan o'zbekcha audio bo'laklari
│   │   ├── cloned/            # XTTS-v2 va Navoiy-TTS klonlangan namunalari
│   │   └── mixed/             # Yakuniy sinxronlashgan audio treklar
│   └── subtitle_cards/        # Render qilingan 14 ta PNG subtitr kartasi
└── tests/                     # Loyiha komponentlarini tekshirish testlari
    ├── test_pipeline.py       # Tizim integratsiyasi testi
    └── test_cloner.py         # XTTS-v2 klonlash moduli testi
```

---

## 🚀 Ishga Tushirish (Quick Start)

### 1. Muhitni faollashtirish
Loyihada Apple Silicon (M-seriya) uchun Python 3.11 virtual muhiti tayyorlab qo'yilgan:
```bash
cd /Users/shakhzodtojiev/Downloads/Dev/ai-video-dubbing
source .venv/bin/activate
```

### 2. To'liq jarayonni (Pipeline) bitta komanda bilan ishga tushirish:
```bash
python src/pipeline.py
```
Ushbu komanda ketma-ket:
1. Demucs yordamida musiqani vokaldan ajratadi.
2. O'zbekcha nutq bo'laklarini hosil qiladi.
3. Subtitr kartalarini generatsiya qiladi.
4. Ovoz va fon musiqasini mukammal mikslaydi.
5. Tayyor videolarni `data/output/` papkasiga saqlaydi.

---

## 🔬 Modullardan Alohida Foydalanish

### 1. Faqat vokalni fondan toza ajratish (Demucs):
```python
from src.vocal_separator import VocalSeparator
no_vocals, vocals = VocalSeparator.separate("data/input/video.MP4")
```

### 2. O'zbekcha TTS ovoz yaratish:
```python
from src.tts_engine import TTSEngine
tts = TTSEngine(voice="uz-UZ-SardorNeural")
tts.generate_segment("Jimlik orzularni asraydi.", "output.mp3", rate="+20%")
```

### 3. Spiker ovozini klonlash (XTTS-v2):
```python
from src.voice_cloner import XTTSVoiceCloner
cloner = XTTSVoiceCloner(device="cpu")
cloner.clone_to_file(
    text="Har bir qadamingizni oshkor qilmang.",
    speaker_wav="data/audio/stems/ref_speaker.wav",
    output_path="cloned_test.wav",
    language="tr"
)
```

### 4. Subtitr kartalarini chizish (Pillow):
```python
from src.subtitle_cards import SubtitleCardRenderer
renderer = SubtitleCardRenderer()
renderer.render_card(["Jimlik — bu kuch!"], "card.png")
```

---

## 🧪 Sinovlar (Tests)

Barcha modullar to'g'ri ishlashini tekshirish:
```bash
python tests/test_pipeline.py
python tests/test_cloner.py
```
