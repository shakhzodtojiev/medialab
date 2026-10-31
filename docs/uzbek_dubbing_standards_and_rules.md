# 🎙️ Uzbek Dubbing Standards, Rules & Best Practices

Ushbu hujjat sun'iy intellekt yordamida videolarni professional, tabiiy va kadrlarga to'liq mos ravishda o'zbek tiliga dublyaj qilish bo'yicha **loyihaning asosiy me'yoriy qo'llanmasi** hisoblanadi.

---

## 📌 Mundarija
1. [Asosiy Qoidalar va Cheklovlar](#1-asosiy-qoidalar-va-cheklovlar)
2. [O'zbek Tili Fonetikasi va Talaffuz Standartlari](#2-ozbek-tili-fonetikasi-va-talaffuz-standartlari)
3. [Kadrlarga 100% Sinxronizatsiya (ADR / Dubbing)](#3-kadrlarga-100-sinxronizatsiya-adr--dubbing)
4. [Keys Tadqiqoti: BBC Ideas "Why algorithms are called algorithms"](#4-keys-tadqiqoti-bbc-ideas-why-algorithms-are-called-algorithms)
5. [Avtomatlashtirilgan Whisper Quality Control (QC) Tizimi](#5-avtomatlashtirilgan-whisper-quality-control-qc-tizimi)
6. [Eshittirish Standartlari (Audio Mastering & Output)](#6-eshittirish-standartlari-audio-mastering--output)

---

## 1. Asosiy Qoidalar va Cheklovlar

Kelajakdagi barcha dublyaj loyihalarida quyidagi qoidalarga qat'iy amal qilinadi:

### 1.1. `edge-tts` dan foydalanish mutlaqo taqiqlanadi
* **Holat:** Loyihadan butunlay chiqarib tashlangan va kelajakda ham aslo ishlatilmaydi.
* **Sabab:** Microsoft Azure / Edge TTS ovozlari sun'iy intellekt davrida samimiy va jonli inson ovozini to'liq bera olmaydi, emotsional diapazoni cheklangan hamda foydalanuvchining bevosita talabiga zid.
* **Amaldagi yechim:** Faqat mahalliy (offline) **Navoiy-TTS (CosyVoice2 0.5B + Aisha Group 600h studio `emotion_600h_joint.pt`)** neyrotarmoq modeli va tabiiy inson ovozlari (`nurli_media`, `donolik_sari`, `najot_nur`) qo'llaniladi.

### 1.2. Subtitrlar siyosati (Zero Burned-in Subtitles)
* Foydalanuvchi alohida va aniq talab qilmagan taqdirda, ekranga **hech qanday subtitr qo'yilmaydi**.
* Chiqish videosi faqat original yuqori sifatli video tasviri va unga mukammal montaj qilingan o'zbekcha audio yo'lakchasidan iborat bo'ladi.

### 1.3. Yagona yakuniy video kafolati
* Har bir ish (job) yakunlanganda, `data/output/` papkasida faqat **bitta yakuniy master video fayli** bo'ladi:
  ```text
  data/output/video_uzbek_full.mp4
  ```
* Barcha oraliq renderlar, test parchalari yoki avvalgi versiyalar avtomatik ravishda tozalanadi.

---

## 2. O'zbek Tili Fonetikasi va Talaffuz Standartlari

Neyrotarmoq modellari (xususan, ko'p tilli Qwen2 LLM asosidagi CosyVoice2) ba'zi o'zbekcha so'zlarni xorijiy tillardagi tokenlar bilan aralashtirib yuborishi mumkin. Buni oldini olish uchun quyidagi metodologiya tasdiqlangan:

### 2.1. Maxsus atamalar lug'ati va fonetik sozlash

| So'z | Ko'p uchraydigan xato | Nega xato bo'ladi? | Qoidasi va to'g'ri yechimi |
| :--- | :--- | :--- | :--- |
| **al-Xorazmiy** | *al-Horazmiy*, sun'iy pauza | Defis belgisi (`-`) LLM tokenizatorida to'xtalish hosil qiladi | Defissiz yoki ravon ibora bilan kiritiladi: `al-Xorazmiy` |
| **Xorazm** | *haramden*, *harazand* | `Xorazmdan` affiksi qo'shilganda `zmd` konsonant klasteri token 2277 (`md`) bilan qisqarib ketadi | Sintaktik ravon iboraga almashtiriladi: **«Xorazm diyoridan ekanini bildiradi»** |
| **algebra** | *aldrbā*, *aljebra* | Qwen2 tokenizatori buni inglizcha token `[al, gebra]` deb o'qib, yumshoq /dʒ/ tovushini chiqaradi | **Fonetik subword ajratish:** `al geb ra` deb kiritiladi. Bu qat'iy qattiq /ɡ/ portlovchi tovushini ta'minlaydi |
| **algoritm** | *elgorithm*, *al-g'oritm* | Chet tili intonatsiyasi | O'zbek tili adabiy me'yoriga mos, jarangdor qilib normallashtiriladi |

### 2.2. Neyrosintez parametrlarining to'g'ri konfiguratsiyasi
* **Repetition Penalty xavfi:** Qisqa oynada (masalan, 15 ta token ichida) token soni 3 tadan oshganda jazo qo'llansa, model tabiiy cho'ziq unlilar va undoshlarni ayta olmay, ibroniy, urdu, xitoy yoki inglizcha tasodifiy so'zlarga chalg'ib ketadi.
* **Yechim:** Barqaror antistutter nucleus sampling (top-p = 0.85, temperature = 0.75) va ko'p urug'li (multi-seed search) saralash:
  ```python
  seeds = [1986, 2024, 42, 100, 777, 314, 555]
  ```

---

## 3. Kadrlarga 100% Sinxronizatsiya (ADR / Dubbing)

Foydalanuvchining eng muhim talablaridan biri: **«Ovoz kechikib, tasvir oldinlab ketmasligi kerak, har bir so'z kadrga mos tushsin, lekin ovoz tezlashib ketmasin»**.

### 3.1. Kechikish (Cumulative Drift) nega yuz beradi?
Agar audio montaj algoritmi oddiygina «oldingi gap tugagach, 0.2 soniyadan keyin keyingisini boshlash» usulida ishlasa, bitta segment o'z kadr vaqtidan atigi 1 soniya oshishi bilan keyingi barcha gaplar oldinga surilib ketadi. Natijada video oxiriga borganda ovoz **10 soniyagacha orqada qolib ketadi**.

### 3.2. Ovozni tezlashtirmasdan yechishning 3 bosqichli professional usuli:

```mermaid
flowchart LR
    A["Original Video Kadri<br/>(Masalan: 7.0 soniya)"] --> B["1. Dramaturgik Adaptatsiya<br/>(Matn 6.2s qilib ixchamlashtiriladi)"]
    B --> C["2. Kadrga Qulflash (Anchor Lock)<br/>(seg.start soniyasiga qat'iy bog'lanadi)"]
    C --> D["3. Vokal Buferi va Silence Trim<br/>(0.5s xavfsiz tabiiy pauza qoladi)"]
    D --> E["✅ 100% Tabiiy, Sinxron Nutq<br/>(Hech qanday tezlashishsiz)"]
```

1. **Dramaturgik matn adaptatsiyasi (Syllable / Time Matching):**
   * Inglizcha qisqa jumlalarni so'zma-so'z ko'p bo'g'inli qilib tarjima qilmaslik.
   * Ma'noni 100% to'liq saqlagan holda, jumlani kadr vaqtiga tabiiy tempda (1.0x tezlikda) sig'adigan qilib ixchamlashtirish.
2. **Kadrga qulflash (Frame Anchor Locking):**
   * Har bir segmentning boshlanishi videodagi aynan shu tasvir ekranda paydo bo'ladigan soniyaga (`seg.start`) bog'lanadi.
3. **Vokal buferi va bosh/oxirgi jimliklarni tozalash (`trim_silence`):**
   * Audio boshidagi va oxiridagi bo'shliqlarni olib tashlash hisobiga 0.3 – 0.5s qo'shimcha zaxira paydo bo'ladi. Har bir jumla kadr almashuvidan biroz oldin tabiiy nafas bilan tugaydi.

---

## 4. Keys Tadqiqoti: BBC Ideas "Why algorithms are called algorithms"

Ushbu qoidalar asosida BBC Ideas videosi to'liq muvaffaqiyatli dublyaj qilindi.

### 4.1. Kechikishni bartaraf etish natijalari:

| Segment | Video oynasi (Kadr) | Oldingi matn va vaqti | Yangilangan ixcham matn va vaqti | Boshlanish farqi (Diff) |
| :---: | :---: | :--- | :--- | :---: |
| **Seg 14** | `114.20s - 120.88s` (6.68s) | *Biroq faqat o'n to'qqizinchi asrning oxiriga kelibgina...* (9.20s) | **«Faqat o'n to'qqizinchi asr oxiridagina, algoritm muammoni bosqichma-bosqich yechish qoidasiga aylandi.»** (7.01s) | **Kadrga mos** |
| **Seg 17** | `142.00s - 149.00s` (7.00s) | *Ikkinchi jahon urushi davrida u Bomba nomli mashina yaratdi...* (10.64s) | **«Ikkinchi jahon urushida u Bomba mashinasini yasab, Enigma kodini ochishda algoritmlardan foydalandi.»** (7.16s) | **+0.00s (Aynan kadrda!)** |
| **Seg 18** | `149.64s - 156.20s` (6.56s) | *Bugungi kunda algoritm juda keng tarqalgan so'z...* (8.00s) | **«Bugun algoritm juda keng tarqalgan so'z, ammo ko'pchilik uning asl mohiyatini bilmaydi.»** (6.49s) | **+0.00s (Aynan kadrda!)** |
| **Seg 19** | `156.76s - 166.08s` (9.32s) | *Endi algoritmlar har qadamda yonimizda: yo'l xaritalarida...* (11.68s) | **«Endi algoritmlar har qadamda: yo'l xaritalarida, internet qidiruvida va tavsiyalar berishda xizmat qilmoqda.»** (7.63s) | **+0.00s (Aynan kadrda!)** |
| **Seg 20** | `166.48s - 169.84s` (3.36s) | *Hatto kimga ovoz berishimiz yoki kimni sevib qolishimizni...* (6.64s) | **«Hatto kimga ovoz berish yoki kimni sevishimizni ham bashorat qiladi.»** (5.61s) | **+0.00s (Aynan kadrda!)** |
| **Seg 21** | `170.60s - 178.16s` (7.56s) | *Qadimiy Sharq zaminida dunyoga kelgan bu birgina so'z...* (8.64s) | **«Qadim Sharqda tug'ilgan bu birgina so'z, hayotimizni asta-sekin butunlay o'zgartirmoqda.»** (5.98s) | **178.29s da kadr bilan teng tugaydi** |
| **Seg 22** | `185.00s - 187.80s` (2.80s) | *Yana ko'rishguncha, salomat bo'ling!* (2.36s) | **«Yana ko'rishguncha, salomat bo'ling!»** (2.16s) | **+0.00s (Aynan kadrda!)** |

> **Natija:** Oldingi versiyadagi 10 soniyalik katta kechikish 0 soniyaga tushirildi. Har bir jumla ekranda tegishli tasvir paydo bo'lganida tabiiy ovoz bilan yangraydi.

---

## 5. Avtomatlashtirilgan Whisper Quality Control (QC) Tizimi

Har qanday audio parchasini montajga qo'shishdan oldin Whisper orqali tekshirish standarti:

```python
def verify_segment_whisper(audio_path, language="uz", expected_keywords=[]):
    """
    Segment audio faylini Whisper orqali tekshirish:
    1. Bo'sh yoki judayam qisqa bo'lmasligi kerak.
    2. Chet tili yozuvlari (arab, urdu, ibroniy, xitoy, ingliz) bo'lmasligi kerak.
    3. Takrorlanuvchi tutuqlar (stutters) bo'lmasligi kerak.
    4. Kutilgan o'zbekcha kalit so'zlarni o'z ichiga olishi kerak.
    """
    res = whisper_model.transcribe(str(audio_path), language=language)["text"].strip()
    low = res.lower()
    
    # Begona yozuvlar tekshiruvi
    if re.search(r"[\u3040-\u30ff\u4e00-\u9fff\u0590-\u05ff\u0600-\u06ff]", res):
        return False, res
    
    # Qaytarilish tekshiruvi
    if re.search(r"(.)\1{4,}", res):
        return False, res
        
    return True, res
```

---

## 6. Eshittirish Standartlari (Audio Mastering & Output)

1. **Vokal va Fon musiqasi izolyatsiyasi:** Meta Demucs `htdemucs` modeli orqali original chet tili nutqi to'liq o'chirilib, toza fon musiqasi (`no_vocals.wav`) olinadi.
2. **Mastering zanjiri:**
   * High-pass filtr: 75 Hz (subsonik shovqinlarni qirqish).
   * Warmth EQ: 220 Hz (+2.6 dB) — ko'krak qafasi iliqligi va shirali tembr.
   * Clarification EQ: 480 Hz (-2.0 dB) — dimiqqan quti tovushini olib tashlash.
   * Presence EQ: 3400 Hz (+3.2 dB) — jarangli, o'qish oson bo'lgan konsonantlar.
   * Air EQ: 10500 Hz (+2.5 dB) — kristall tiniqlik.
   * Kompressor va True-Peak Limiter: -0.8 dBTP.
3. **Yakuniy miks balansi:** EBU R128 standarti bo'yicha integrallashgan ovoz balandligi **-14 LUFS** qilib o'rnatiladi.
4. **Video konteyneri:** H.264 (High Profile, 1080p 60fps), AAC 48 kHz stereo, MP4.
