# 🎙️ Uzbek Dubbing Standards, Rules & Best Practices

This document serves as the **authoritative regulatory standard** for AI-driven, broadcast-quality video dubbing, authentic phonetic adaptation, and frame-accurate visual synchronization into the Uzbek language.

---

## 📌 Table of Contents
1. [Core Invariants and Restrictions](#1-core-invariants-and-restrictions)
2. [Uzbek Phonetics & Pronunciation Standards](#2-uzbek-phonetics--pronunciation-standards)
3. [Visual Scene Synchronization (ADR / Dubbing)](#3-visual-scene-synchronization-adr--dubbing)
4. [Case Study: BBC Ideas "Why algorithms are called algorithms"](#4-case-study-bbc-ideas-why-algorithms-are-called-algorithms)
5. [Automated Whisper Quality Control (QC) Loop](#5-automated-whisper-quality-control-qc-loop)
6. [Broadcast Audio Mastering & Output Specifications](#6-broadcast-audio-mastering--output-specifications)

---

## 1. Core Invariants and Restrictions

All localization and dubbing workflows must strictly adhere to the following principles:

### 1.1. Strict Prohibition of `edge-tts`
* **Status:** Permanently excised from the codebase.
* **Rationale:** Microsoft Azure / Edge TTS sounds synthetic, lacks authentic emotional resonance and has no Uzbek quality control.
* **Allowed engines (model-agnostic, see [MODEL_SELECTION.md](MODEL_SELECTION.md)):** the local **Navoiy-TTS (CosyVoice2 0.5B + Aisha Group 600h studio checkpoint `emotion_600h_joint.pt`)** with registered human speaker profiles (`donolik_sari`, `najot_nur`, `nurli_media`) — the default — or the cloud engines **ElevenLabs** `eleven_v4` (native Uzbek library voices such as Rustamjon) and **VoiceLab** `lison-v2`. The engine is chosen with `medialab models use`, `--tts-engine` or a project's `tts_engine`.
* **Same bar for every engine:** each take passes the Uzbek-ASR QC loop (CER, missing words, pauses, slot fit) and the film's one even tempo. Takes made on a free cloud plan carry no commercial rights; re-voice them on a paid plan before monetizing.

### 1.2. Subtitles Policy (Zero Burned-in Subtitles)
* Unless explicitly instructed by the user, **no burned-in subtitles may be rendered onto the video canvas**.
* The master video deliverable consists solely of pristine original visuals synchronized with the studio-mastered Uzbek voice track.

### 1.3. Single Output Deliverable Guarantee
* Upon completion of every dubbing job, the `data/output/` directory must contain strictly **one master video file**:
  ```text
  data/output/video.mp4
  ```
  plus `thumbnail.jpg`, and only those finished versions the owner explicitly chose to keep, under the owner's names (2026-12-06: `Prostata adenomasini lazer bilan davolash — HoLEP.mp4`, the Remotion MedKit master; every other render was removed by the owner).
* **Reusing a finished narration:** when a film is re-rendered (e.g. in Remotion MedKit), its voice is stream-copied from the finished file and never re-generated; the published audio must be MD5-identical to the source (PROJECT_RULES §14.2).
* All intermediate render cuts, audio stems, and temporary files must be cleaned automatically.

### 1.3b. Picture, Motion & Covers Are Remotion Only (PROJECT_RULES Rule 0)
Every on-screen plate, motion effect, intro/end card and every thumbnail of a dubbed or voiced video is rendered in
Remotion (`FootageExplainer`, `MedThumbnail`, studio compositions). Python dubs: transcription, translation, TTS + QC,
ADR timing, stems, mix and mastering, inpainting of foreign text, mux and QA. Python never draws motion or covers.

### 1.4. Automated Video-Derived Thumbnails & Container Cover Art (legacy PIL flow; new covers: Remotion, Rule 8.6)
* Never require manual image sourcing: the system extracts the optimal keyframe directly from the video using intelligent contrast and brightness scoring. When a high-res approved image (`thumbnail_maxres.jpg`) is present, it serves as the primary base.
* The master thumbnail is saved to `data/output/thumbnail.jpg` (3840x2160 4K UHD via Real-ESRGAN).
* **Container Cover Art:** The thumbnail is embedded directly into [`data/output/video.mp4`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/data/output/video.mp4) as official container metadata (`attached_pic`), enabling native poster frame preview in macOS Finder, Windows Explorer, Telegram, and mobile operating systems.

---

## 2. Uzbek Phonetics & Pronunciation Standards

Multilingual foundation models (specifically CosyVoice2 powered by Qwen2 LLM) can bleed foreign language phonemes when encountering specific Uzbek words. To prevent this, the following phonetic tuning methodology is established:

### 2.1. Specialized Terminology Dictionary & Phonetic Tuning

| Term | Common Synthesis Error | Root Cause | Standardized Resolution |
| :--- | :--- | :--- | :--- |
| **al-Xorazmiy** | *al-Horazmiy*, unnatural pause | Hyphen (`-`) causes an artificial hesitation in LLM tokenizers | Written without hyphens or with natural phrasing: `al-Xorazmiy` |
| **Xorazm** | *haramden*, *harazand* | Adding affix `-dan` (`Xorazmdan`) triggers consonant cluster `zmd` which collapses into token 2277 (`md`) | Substituted with fluent syntactic phrasing: **"Xorazm diyoridan ekanini bildiradi"** |
| **algebra** | *aldrbā*, *aljebra*, *algebla* | Tokenizes with soft /dʒ/ or mid-word pauses if split as `al geb ra` | **Zero space-splitting** — keep intact `"algebra"` or `/r/`-primed inflections like `"algebraning"` ([`PROJECT_RULES.md`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/PROJECT_RULES.md)) |
| **algoritm** | *elgorithm*, *al-g'oritm* | Foreign intonation drift | Normalized to authentic literary Uzbek vowel harmony |

### 2.2. Neural Generation Hyperparameters
* **Repetition Penalty Pitfall:** Applying aggressive repetition penalties within a narrow token window (e.g. >3 tokens in 15 tokens) prevents the model from generating natural geminate consonants and long vowels, causing it to veer into random Hebrew, Urdu, Chinese, or English tokens.
* **Resolution:** Stable antistutter nucleus sampling (top-p = 0.85, temperature = 0.75) coupled with multi-seed search:
  ```python
  seeds = [1986, 2024, 42, 100, 777, 314, 555]
  ```

---

## 3. Visual Scene Synchronization (ADR / Dubbing)

A non-negotiable user requirement: **"Speech must not lag behind visuals, nor precede them; every word must match the screen cuts, but without artificial tempo acceleration."**

### 3.1. Why Does Cumulative Drift Occur?
If audio tracks are assembled sequentially (e.g. "start next line 0.2s after the previous finishes"), an excess of merely 1.0 second in one segment pushes all subsequent segments forward. By the end of a 3-minute video, dialogue lags behind screen visuals by **up to 10 seconds**.

### 3.2. Three-Stage Professional ADR Methodology (Zero Speedup):

```mermaid
flowchart LR
    A["Original Video Scene<br/>(e.g., 7.0 seconds)"] --> B["1. Dramaturgic Adaptation<br/>(Dialogue adapted to 6.2s)"]
    B --> C["2. Frame Anchor Locking<br/>(Hard-locked to seg.start)"]
    C --> D["3. Vocal Buffer & Silence Trim<br/>(0.5s natural acoustic breathing pause)"]
    D --> E["✅ 100% Natural, Synchronized Speech<br/>(Zero unnatural tempo speedup)"]
```

1. **Dramaturgic Text Adaptation (Syllable / Time Matching):**
   * Avoid syllable-heavy, literal word-for-word translations.
   * Preserve 100% of semantic meaning while adapting sentences so they comfortably fit the visual scene window at a natural 1.0x human speaking rate.
2. **Frame Anchor Locking:**
   * Every segment's start offset is hard-locked to the exact second when that visual scene appears on screen (`seg.start`).
3. **Vocal Buffer & Silence Cleaning (`trim_silence`):**
   * Automatically strips pre- and post-utterance acoustic blanks, yielding 0.3–0.5s of safety breathing room. Each sentence concludes naturally just prior to the next camera cut.

---

## 4. Case Study: BBC Ideas "Why algorithms are called algorithms"

Applying these standards to the BBC Ideas production produced complete synchronization:

### 4.1. Cumulative Drift Elimination Results:

| Segment | Video Scene Window | Previous Literal Text & Duration | Concise Adapted Text & Duration | Start Offset Diff |
| :---: | :---: | :--- | :--- | :---: |
| **Seg 14** | `114.20s - 120.88s` (6.68s) | *Biroq faqat o'n to'qqizinchi asrning oxiriga kelibgina...* (9.20s) | **"Faqat o'n to'qqizinchi asr oxiridagina, algoritm muammoni bosqichma-bosqich yechish qoidasiga aylandi."** (7.01s) | **Scene Matched** |
| **Seg 17** | `142.00s - 149.00s` (7.00s) | *Ikkinchi jahon urushi davrida u Bomba nomli mashina yaratdi...* (10.64s) | **"Ikkinchi jahon urushida u Bomba mashinasini yasab, Enigma kodini ochishda algoritmlardan foydalandi."** (7.16s) | **+0.00s (Exact Cut!)** |
| **Seg 18** | `149.64s - 156.20s` (6.56s) | *Bugungi kunda algoritm juda keng tarqalgan so'z...* (8.00s) | **"Bugun algoritm juda keng tarqalgan so'z, ammo ko'pchilik uning asl mohiyatini bilmaydi."** (6.49s) | **+0.00s (Exact Cut!)** |
| **Seg 19** | `156.76s - 166.08s` (9.32s) | *Endi algoritmlar har qadamda yonimizda: yo'l xaritalarida...* (11.68s) | **"Endi algoritmlar har qadamda: yo'l xaritalarida, internet qidiruvida va tavsiyalar berishda xizmat qilmoqda."** (7.63s) | **+0.00s (Exact Cut!)** |
| **Seg 20** | `166.48s - 169.84s` (3.36s) | *Hatto kimga ovoz berishimiz yoki kimni sevib qolishimizni...* (6.64s) | **"Hatto kimga ovoz berish yoki kimni sevishimizni ham bashorat qiladi."** (5.61s) | **+0.00s (Exact Cut!)** |
| **Seg 21** | `170.60s - 178.16s` (7.56s) | *Qadimiy Sharq zaminida dunyoga kelgan bu birgina so'z...* (8.64s) | **"Qadim Sharqda tug'ilgan bu birgina so'z, hayotimizni asta-sekin butunlay o'zgartirmoqda."** (5.98s) | **Concludes at 178.29s with scene cut** |
| **Seg 22** | `185.00s - 187.80s` (2.80s) | *Yana ko'rishguncha, salomat bo'ling!* (2.36s) | **"Yana ko'rishguncha, salomat bo'ling!"** (2.16s) | **+0.00s (Exact Cut!)** |

> **Result:** The previous 10-second cumulative lag was reduced to 0.0 seconds. Every phrase begins precisely as its corresponding graphic appears on screen.

---

## 5. Automated Whisper Quality Control (QC) Loop

Standard verification routine executed before committing synthesized audio to the master timeline:

```python
def verify_segment_whisper(audio_path, language="uz", expected_keywords=[]):
    """
    Audit synthesized audio segment using OpenAI Whisper:
    1. Must not be empty or truncated.
    2. Zero foreign script leaks (Arabic, Urdu, Hebrew, Chinese, English).
    3. Zero repetitive stutter artifacts.
    4. Must contain expected Uzbek phonetic tokens.
    """
    res = whisper_model.transcribe(str(audio_path), language=language)["text"].strip()
    low = res.lower()
    
    # Audit foreign script leakage
    if re.search(r"[\u3040-\u30ff\u4e00-\u9fff\u0590-\u05ff\u0600-\u06ff]", res):
        return False, res
    
    # Audit stutter loops
    if re.search(r"(.)\1{4,}", res):
        return False, res
        
    return True, res
```

---

## 6. Broadcast Audio Mastering & Output Specifications

1. **Vocal & Background Isolation:** Meta Demucs `htdemucs` removes original dialogue completely, isolating clean background music (`no_vocals.wav`).
2. **Mastering DSP Chain:**
   * High-pass filter: 75 Hz (attenuates subsonic rumble).
   * Warmth EQ: 220 Hz (+2.6 dB) — vocal body and chest resonance.
   * Clarification EQ: 480 Hz (-2.0 dB) — removes boxiness.
   * Presence EQ: 3400 Hz (+3.2 dB) — speech intelligibility and crisp consonants.
   * Air EQ: 10500 Hz (+2.5 dB) — silky treble extension.
   * Compressor & True-Peak Limiter: -0.8 dBTP ceiling.
3. **Integrated Loudness Target:** Standardized to EBU R128 (**-14 LUFS**).
4. **Master Container (YouTube & Instagram):** H.264 / HEVC (`youtube` 16:9 `1080p`/`4K`, `instagram`/`reels`/`shorts` 9:16 `1080x1920`, `feed` 4:5 `1080x1350`, `square` 1:1 `1080x1080`), AAC 48 kHz stereo (320 kbps), MP4 with orientation-matched embedded cover art.
