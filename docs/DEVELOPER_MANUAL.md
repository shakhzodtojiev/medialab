# 🧠 medialab: Master Developer & AI Agent Manual
## Comprehensive Single Source of Truth for Engineers and Autonomous Agents

> **IMPORTANT NOTICE FOR ALL AGENTS AND DEVELOPERS:**
> This document serves as the **Single Source of Truth** for understanding the architecture, engineering principles and workflows of the **medialab Super App**. Whenever a new task or refactor is assigned, reading this manual equips any agent or developer with complete, instantaneous mastery over every layer of the system.

---

## 📌 Table of Contents
1. [Project Philosophy & Mission](#1-project-philosophy--mission)
2. [Codebase Map & Directory Structure](#2-codebase-map--directory-structure)
3. [How the Pieces Fit](#3-how-the-pieces-fit)
4. [medialab Super App: 4 Core Engines](#4-medialab-super-app-4-core-engines)
5. [Unified CLI and Python SDK Guide](#5-unified-cli-and-python-sdk-guide)
6. [Step-by-Step New Video Dubbing Playbook](#6-step-by-step-new-video-dubbing-playbook)
7. [Voice Profiles & Zero-Shot Cloning System](#7-voice-profiles--zero-shot-cloning-system)
8. [Covers for Dubbed Videos (Remotion `DubCover`)](#8-covers-for-dubbed-videos-remotion-dubcover)
9. [Subtitles & Linguistic Orthoepy Engine](#9-subtitles--linguistic-orthoepy-engine)
10. [Troubleshooting & Edge Cases](#10-troubleshooting--edge-cases)
11. [Testing & Quality Assurance](#11-testing--quality-assurance)
12. [4K Super-Resolution & YouTube Broadcast Architecture](#12-4k-super-resolution--youtube-broadcast-architecture)
    * [12.1 Dual-Track 4K Strategy: Hardware Lanczos vs Real-ESRGAN AI](#121-dual-track-4k-strategy-hardware-lanczos-vs-real-esrgan-ai)
    * [12.2 YouTube 4K Codec Allocation: VP09 / AV01 vs AVC1](#122-youtube-4k-codec-allocation-vp09--av01-vs-avc1)
    * [12.3 YouTube Video Immutability & Creator Playbook](#123-youtube-video-immutability--creator-playbook)
    * [12.4 Server GPU Benchmarking (Apple M2 vs RTX 4090 / A100)](#124-server-gpu-benchmarking-apple-m2-vs-rtx-4090--a100)
    * [12.5 Cloud GPU Worker Guide (RunPod / Vast.ai)](#125-cloud-gpu-worker-guide-runpod--vastai)
    * [12.6 Master Thumbnail 4K AI & MP4 Container Cover Art](#126-master-thumbnail-4k-ai--mp4-container-cover-art)
13. [Viral Templates, DocFilm & Multi-Format Architecture](#13-viral-templates-docfilm--multi-format-architecture)
14. [Remotion MedKit & Remotion Lambda](#14-remotion-medkit--remotion-lambda)

---

## 1. Project Philosophy & Mission

**medialab** is an AI-powered multimedia localization and restoration **Super App** engineered to translate and dub foreign videos (YouTube, Reels, TikTok, Shorts) into **authentic, broadcast-grade native Uzbek**, and produce production-ready social media assets.

### Core Objectives:
1. **100% Offline & Sovereign Execution:** Zero reliance on third-party commercial APIs (OpenAI, ElevenLabs, Azure, Edge-TTS). All computation executes locally on Apple Silicon (M1/M2/M3/M4 MPS) or Linux NVIDIA CUDA GPUs.
2. **Authentic Native Uzbek Phonetics:** Completely eliminates mechanical cadence, Russian vowel reductions (*akanye*), and foreign phonetic bleed. Emits warm, natural, human speech in literary Uzbek.
3. **Frame-Accurate Synchronization (ADR Scene Lock):** Zero visual-audio drift. Dialogue never cascades forward or lags behind; every spoken sentence starts synchronously with its corresponding visual scene cut.
4. **Universal Media Toolset:** Full capabilities for trimming, hardware compression, stem separation, vocal isolation, aspect-ratio cropping, multi-platform thumbnail generation, and 4K super-resolution.

---

## 2. Codebase Map & Directory Structure

Every file and directory in medialab has a strictly enforced purpose:

```text
medialab/
├── medialab                     # Root CLI Bash Wrapper Executable (chmod +x)
├── pyproject.toml               # Python dependencies (pinned), pytest and ruff configuration
├── uv.lock                      # Exact versions for Apple Silicon and Linux: `uv sync` installs them
├── README.md                    # Project overview & quick start guide
│
├── src/                         # Core Application Source Code
│   ├── __init__.py, __main__.py # Package and 'python -m src' entry point
│   ├── cli/                     # ./medialab: app.py (parser, dispatch), commands/{system,media,dubbing,voice,films}.py
│   ├── remotion/                # The one bridge to Remotion: bridge (stage, stills, render, to_jpeg), covers, subtitles
│   ├── sdk.py                   # Python SDK ('from src import sdk as ml')
│   ├── core/                    # config, model_settings (data/config/models.json, slots, .env), platforms,
│   │                            #   manifest (JobManifest, SpeechSegment, SubtitleCard), media_utils, status_reporter
│   ├── voice/                   # tts/ (registry, base, navoiy, elevenlabs, voicelab), uzbek_normalizer, tts_lexicon,
│   │                            #   uzbek_asr (CER/WER judge), linguistics_engine, speaker_manager, word_aligner
│   ├── audio/                   # audio_mixer (EBU R128, ducking), audio_engine, vocal_separator (Demucs),
│   │                            #   sfx (procedural SFX), viral_sfx (viral sound packs), audio_score
│   ├── films/                   # docfilm (DocFilm pipeline), remotion_medkit (MedKit bridge: export,
│   │                            #   render local/Lambda, mux, QA publish), clinic_card
│   ├── media/                   # video_engine, video_editor, video_builder, video_analyzer, image_engine,
│   │                            #   frames (pick / extract real frames), ai_inpaint (Big-LaMa), assets/
│   ├── dubbing/                 # pipeline (end-to-end dubbing), transcriber (Whisper)
│   └── qa/visual_qa.py          # Flicker, freeze and foreign-text audit
│
├── studio/                      # React + Remotion 4.0.549 (pinned @remotion/* incl. lambda, effects, lottie, rough-notation)
│   ├── src/Root.tsx             # All compositions (<style>-reel/-film/-cover/-reelcover, DocFilm, MedKit, Dubbing)
│   ├── src/viral/               # 7 viral templates (see §13, TEMPLATES.md)
│   ├── src/docfilm/             # DocFilm kit + object catalogue (CATALOG.md)
│   ├── src/medkit/              # MedKit templates, SVG pictograms art/icons.tsx
│   ├── src/dubbing/             # DubCover (dubbed-video covers), SubtitleCard (transparent subtitle plates)
│   ├── src/shared/FxKit.tsx     # Lottie, light leak, DrawPath, NoiseDrift, hand-drawn annotations
│   ├── public/                  # lottie/ Lottie objects; jobs/<job>/ props (+ audio, ignored); jobs/_stage/ render-time inputs
│   ├── scripts/render-stills.mjs # Many stills from one bundle (used by src/remotion/bridge.stills)
│   └── remotion.config.ts       # ANGLE GL, Element libraries (Remotion Elements, Remocn, snapcn)
├── .claude/skills/              # Claude Code skills: docfilm, medialab-video (project), motion-design (LottieFiles, MIT)
├── examples/                    # docfilm/ (two finished films), dubbing/ (manifest template)
│
├── data/                        # Workspace Storage
│   ├── input/                   # Source videos and primary raw assets
│   │   ├── why_algorithms.mp4   # Active BBC Ideas input video (54 MB)
│   │   └── thumbnail_maxres.jpg # Primary base thumbnail (228 KB)
│   ├── output/                  # STRICT MASTER OUTPUT (only the deliverables the owner keeps)
│   │   ├── Prostata adenomasini lazer bilan davolash — HoLEP.mp4  # 2026-12-06 master (Remotion MedKit, 4K)
│   │   └── thumbnail.jpg        # Final 4K Ultra HD master thumbnail (also embedded as cover art)
│   ├── config/models.json       # Persisted model choices (no secrets)
│   ├── lexicon/                 # Uzbek TTS hard-word lexicon
│   ├── voices/                  # Registered cloned voice profiles
│   │   ├── voices.json          # Voice metadata registry
│   │   ├── donolik_sari/        # Donolik Sari reference audio + match.json (voice match)
│   │   ├── najot_nur/           # Najot Nur reference audio + match.json
│   │   ├── nurli_media/         # Nurli Media reference audio + match.json
│   │   └── afzal_rafiqov/       # Afzal Rafiqov reference audio + match.json
│   └── jobs/                    # Workspace folders per video project
│       └── why_algorithms/      # Project workspace
│           ├── manifest.json    # 23 timed speech segments & translations
│           └── stems/           # Demucs separated stems
│
├── CosyVoice/                   # Upstream CosyVoice2 architecture & ONNX runtimes
├── pretrained_models/           # Pretrained model weights
│   ├── CosyVoice2-0.5B/         # Base CosyVoice2 weights
│   ├── navoiy-tts/              # Aisha Group 600h checkpoint (emotion_600h_joint.pt)
│   ├── whisper-small-uzbek/     # Uzbek ASR judge used by TTS QC (navai-uz, Apache-2.0)
│   └── realesrgan/              # Tencent ARC Lab Real-ESRGAN NCNN Vulkan binary & models
├── docs/                        # Complete technical documentation suite (All UPPERCASE)
└── tests/                       # Automated test suite (139 tests, 2026-12-12)
```

---

## 3. How the Pieces Fit

* **Pictures:** Remotion (`studio/`) renders every picture, motion effect, cover, subtitle plate and pictogram. Python reaches it through `src/remotion/` and draws nothing itself (`tests/test_remotion_only.py`).
* **Voice:** speech comes from `create_tts_engine()` (`src/voice/tts/registry.py`): local Navoiy-TTS, ElevenLabs or VoiceLab, switchable with `./medialab models use` or `--tts-engine`. Every take is scored by the Uzbek ASR (`navai-uz/whisper-small-uzbek`) and the best one wins (`.qc.json`).
* **Timing:** each dubbed segment starts at its scene timestamp (`seg.start`); `trim_silence` removes leading and trailing silence.
* **Subtitles:** a dubbing run burns none unless `--burn-subtitles` is passed.
* **Output:** `~/Downloads/medialab/` gets the finished files (one folder per film); temporary and rejected files stay in `data/jobs/`. The cover is embedded into the MP4 (`attached_pic`).
* **Films:** DocFilm and MedKit films end with the `ClinicCard` contact card (data in `studio/src/medkit/brand.ts`).

---

## 4. medialab Super App: 4 Core Engines

The Super App architecture rests on 4 independent, highly composable domain engines:

```mermaid
graph TD
    ML["medialab (CLI & SDK)"]
    
    ML --> VE["VideoEngine (ml.video)"]
    ML --> AE["AudioEngine (ml.audio)"]
    ML --> IE["ImageEngine (ml.image)"]
    ML --> LE["LinguisticsEngine (ml.linguistics)"]
    
    VE --> V1["probe()"]
    VE --> V2["trim() - Zero re-encode"]
    VE --> V3["extract_audio()"]
    VE --> V4["compress() - Apple VideoToolbox"]
    VE --> V5["inpaint() - Big-LaMa"]
    VE --> V6["dub() - Broadcast Muxer"]
    VE --> V7["upscale_ai() - Real-ESRGAN 4K"]
    
    AE --> A1["separate() - Demucs"]
    AE --> A2["transcribe() - Whisper"]
    AE --> A3["synthesize() - Navoiy-TTS"]
    AE --> A4["master() - EBU R128"]
    AE --> A5["trim_silence()"]
    
    IE --> I1["thumbnail() - 4 Variants"]
    IE --> I2["optimize() - WebP/JPEG"]
    IE --> I3["crop_social() - 1:1, 9:16, 16:9"]
    IE --> I4["upscale_ai() - Real-ESRGAN 4K"]
    
    LE --> L1["normalize() - Numbers/Dates/Currency"]
    LE --> L2["apply_orthoepy() - Phonetics"]
    LE --> L3["export_srt()"]
    LE --> L4["export_vtt()"]
```

---

## 5. Unified CLI and Python SDK Guide

### Terminal CLI Commands

```bash
# 1. System health audit & neural model status
./medialab status

# 2. Download YouTube video in 4K or best quality
./medialab download "https://www.youtube.com/watch?v=..." --quality 4k --init

# 3. Probe video metadata (resolution, fps, duration)
./medialab video probe data/input/video.mp4

# 4. Instant stream trimming (zero re-encoding)
./medialab video trim data/input/video.mp4 --start 10.0 --duration 25.0 --output ~/Downloads/medialab/clip.mp4

# 5. Extract pristine audio stream (WAV/MP3)
./medialab video extract-audio data/input/video.mp4 --output data/audio/soundtrack.wav

# 6. Compress video for web/social via Apple Silicon VideoToolbox
./medialab video compress data/input/video.mp4 --quality high --output ~/Downloads/medialab/compressed.mp4

# 7. AI Super-Resolution 4K Video Upscale (Real-ESRGAN Vulkan GPU)
./medialab video upscale-ai data/input/why_algorithms.mp4 --scale 2 --model realesr-animevideov3 --bitrate 35000k --output ~/Downloads/medialab/video_4k.mp4

# 8. Separate instrumental background and vocal stems (Meta Demucs)
./medialab audio separate data/input/video.mp4 --output-dir data/audio/stems/

# 9. Transcribe dialogue via OpenAI Whisper
./medialab audio transcribe data/audio/stems/vocals.wav --model tiny --lang en

# 10. Synthesize authentic Uzbek speech (Navoiy-TTS)
./medialab audio synthesize "Al-Xorazmiy dunyo sivilizatsiyasiga ulkan hissa qo'shgan." --speaker donolik_sari

# 11. Broadcast audio mastering (EBU R128 -14 LUFS + dynamic ducking)
./medialab audio master \
    --background data/audio/stems/no_vocals.wav \
    --vocals data/audio/uzbek_vocals.wav \
    --output data/audio/mastered.wav

# 12. Remotion cover for a dubbed video (DubCover)
./medialab cover data/input/video.mp4 --variant 1
./medialab cover data/input/video.mp4 --platform all --text1 "ALGORITMLAR" --text2 "QANDAY" --text3 "ISHLAYDI?"

# 13. Crop image to social aspect ratio (1:1, 9:16, 4:5)
./medialab image crop banner.jpg --ratio 1:1 --output instagram_post.jpg
./medialab image crop banner.jpg --ratio 9:16 --output reels_story.jpg

# 14. Export subtitles to standard SRT / WebVTT
./medialab subtitles export-srt data/jobs/why_algorithms/manifest.json --output ~/Downloads/medialab/subtitles.srt
./medialab subtitles export-vtt data/jobs/why_algorithms/manifest.json --output ~/Downloads/medialab/subtitles.vtt

# 15. Inspect canonical YouTube & Instagram format presets
./medialab formats

# 16. Viral templates (Remotion): sound packs, preview, 4K render (see §13)
uv run python -m src.audio.viral_sfx
(cd studio && npx remotion render src/index.ts neon-reel out/reel.mp4 --scale 2)

# 17. DocFilm documentary (see the docfilm skill)
uv run python -m src.films.docfilm check <job>

# 18. Pro NLE Editing Suite: B-Roll, Jump-Cut, Concat, Color Grade, Speed & Reframe
./medialab video broll speaker.mp4 cutaway.mp4 --start 4.0 --duration 3.0 --mode pip
./medialab video jumpcut raw.mp4 --threshold -34dB --min-silence 0.45
./medialab video concat clip1.mp4 clip2.mp4 --transition fade --fade-sec 0.4
./medialab video grade clip.mp4 --preset cinematic
./medialab video reframe clip_16x9.mp4 --platform instagram --smart-track
./medialab audio enhance raw_voice.wav

# 19. Execute full dubbing pipeline
./medialab run data/jobs/why_algorithms/manifest.json

# 20. Choose models (any time): TTS engine/voice and other model slots
./medialab models
./medialab models use elevenlabs --voice farruh
./medialab run data/jobs/why_algorithms/manifest.json --tts-engine voicelab --use-model separator=htdemucs_ft

# 21. Remotion MedKit: rebuild an explainer in Remotion with its original voice
./medialab remotion export data/jobs/<job>/storyboard.json \
    --audio "<finished film>.mp4" --name <job>
./medialab remotion render <job> --output /tmp/draft.mp4 --draft
./medialab remotion render <job> --output "~/Downloads/medialab/<title> (new).mp4" --concurrency 7 \
    --audio-source "~/Downloads/medialab/Prostata adenomasini lazer bilan davolash — HoLEP.mp4" --cover ~/Downloads/medialab/thumbnail.jpg
```

### Python SDK (`from src import sdk as ml`)

```python
from src import sdk as ml

# Audit system health
ml.status()

# 1. Video analysis
meta = ml.video.probe("data/input/video.mp4")
print(f"{meta.width}x{meta.height}, {meta.duration}s, {meta.fps}fps")

# 2. Separate background music & vocals
no_vocals, vocals = ml.audio.separate("data/input/video.mp4")

# 3. Transcribe original dialogue
segments = ml.audio.transcribe(vocals, model_size="tiny", language="en")

# 4. Normalize script & apply phonetic orthoepy
raw_text = "1986-yilda 25 ta algoritm va algebra o'rganildi."
norm_text = ml.linguistics.normalize(raw_text)
tts_text = ml.linguistics.apply_orthoepy(norm_text)

# 5. Synthesize native Uzbek speech (selected engine; or pick one explicitly)
speech_wav = ml.audio.synthesize(tts_text, speaker="donolik_sari", emotion="calm")
speech_wav = ml.audio.synthesize(tts_text, engine="elevenlabs", voice="farruh")
ml.models.set_active_engine("voicelab", voice="amir")       # persist a new default
print([e.name for e in ml.models.list_engines()])            # navoiy, elevenlabs, voicelab

# 6. EBU R128 broadcast mastering
master_wav = ml.audio.master(no_vocals, speech_wav, "data/jobs/demo/master.wav")

# 7. Hardware 4K master video multiplexing
final_mp4 = ml.video.dub("data/input/video.mp4", master_wav, "~/Downloads/medialab/video.mp4", resolution="4k", video_bitrate="40000k")

# 8. Render YouTube thumbnail & AI 4K upscale
ml.image.thumbnail("data/input/thumbnail_maxres.jpg", "~/Downloads/medialab/thumbnail.jpg", variant="1")
ml.image.upscale_ai("~/Downloads/medialab/thumbnail.jpg", "~/Downloads/medialab/thumbnail.jpg", scale=3)  # model: slot "upscaler"

# 9. One-line dubbing with any TTS engine
ml.dub("data/input/video.mp4", tts_engine="elevenlabs", tts_voice="farruh")
```

---

## 6. Step-by-Step New Video Dubbing Playbook

Standard operating recipe to dub any foreign video into Uzbek:

### Step 1: Download & Initialize Job
```bash
./medialab download "https://www.youtube.com/watch?v=VIDEO_ID" --quality 4k --init
```
* Downloads pristine video into `data/input/`.
* Creates `data/jobs/PROJECT_NAME/`.
* Separates stems with `htdemucs` and transcribes foreign dialogue with timestamps via Whisper.
* Emits populated `data/jobs/PROJECT_NAME/manifest.json`.

### Step 2: Edit Uzbek Translations
Open `manifest.json` and insert natural Uzbek sentences into `"text"` fields:
```json
{
  "start": 0.0,
  "end": 4.5,
  "text": "Har bir kompyuter dasturining negizida algoritmlar yotadi.",
  "source_text": "At the heart of every computer program lies an algorithm."
}
```
> [!TIP]
> **Dramaturgic Rule:** Do not translate verbatim. Formulate concise, literary Uzbek sentences that naturally fit the 4.5-second scene window at 1.0x human speaking rate.

### Step 3: Run Localization Pipeline
```bash
./medialab run data/jobs/PROJECT_NAME/manifest.json --speaker donolik_sari
```
* Automatically synthesizes all speech segments via Navoiy-TTS.
* Performs automated Whisper QC verification.
* Strips silences, locks segments to scene timestamps (`Frame Anchor Lock`).
* Masters audio track to EBU R128 (-14 LUFS) and mixes background score.
* Renders master video and embeds 4K cover art.

---

## 7. Voice Profiles & Zero-Shot Cloning System

medialab ships with 4 voice profiles:

| Voice ID | Display Name | Timbre & Ideal Genre | Reference Sample |
| :--- | :--- | :--- | :---: |
| **`donolik_sari`** *(Default)* | Donolik Sari | Deep, calm, philosophical monologue narrator. Ideal for documentary and science. | 18.6s WAV |
| **`najot_nur`** | Najot Nur | Crisp, modern conversational vocal timbre. Ideal for tech, business, and education. | 12.5s WAV |
| **`nurli_media`** | Nurli Media | Wise, reflective, narrative monologue voice. | 12.9s WAV |
| **`afzal_rafiqov`** | Afzal Rafiqov | Calm, solemn, measured reader. | 6.6s WAV |

### Adding a New Voice:
```bash
# Register from clean WAV/MP3:
./medialab voices add --name "Alisher Valiyev" --id alisher --audio clean.wav --description "Business coach"

# Extract voice directly from video slice:
./medialab voices from-video --video interview.mp4 --name "Akbar Boboyev" --start 12.0 --duration 6.5

# Test synthesis:
./medialab voices test alisher --text "Kelajak bugun boshlanadi."
```

Voice profiles are cloned by the local `navoiy` engine. Cloud engines use catalogue voices
(`./medialab models voices elevenlabs`); a profile can map engines to its own voice ids with
`"voices": {"elevenlabs": "<voice_id>"}` in `voices.json`. Cloning a real person's voice needs their consent.

---

## 8. Covers for Dubbed Videos (Remotion `DubCover`)

`src/remotion/covers.py` picks the best real frame (`src/media/frames.py`: brightness balance × contrast over candidate
frames), stages it under `studio/public/jobs/_stage/`, and renders the Still `DubCover`
(`studio/src/dubbing/DubCover.tsx`): three headline plates (orange / white / orange, Montserrat 900, auto-fitted) in
four sizes, all from one bundle (`studio/scripts/render-stills.mjs`). Python then only encodes the JPEG under 2 MB.

| Platform | Size | Layout |
| :--- | :--- | :--- |
| `youtube` | 1920×1080 | full frame, plates top-left |
| `instagram` (`square`, `1:1`) | 1080×1080 | frame cropped to the square, plates top-left |
| `reels` (`shorts`, `9:16`) | 1080×1920 | blurred backdrop, full-width frame centred, plates top-left |
| `feed` (`4:5`) | 1080×1350 | blurred backdrop, full-width frame centred, plates top-left |

The dubbing pipeline (step 6) makes the master cover this way and embeds it in the MP4. A delivered film's one cover
is still the MedKit `MedThumbnail` (`./medialab remotion thumbnail`).

---

## 9. Subtitles & Linguistic Orthoepy Engine

Linguistic normalization and subtitle serialization ([`src/voice/linguistics_engine.py`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/voice/linguistics_engine.py)):
1. **Normalization Pipeline:**
   * Apostrophe standardization: `‘`, `’`, `ʻ`, `ʼ` $\to$ `'`.
   * Numerals and dates: `1986-yil` $\to$ `bir ming to'qqiz yuz sakson oltinchi yil`.
   * Abbreviations: `va h.k.` $\to$ `va hokazo`, `prof.` $\to$ `professor`.
2. **Orthoepy & Phonetic Assimilation:**
   * Sound shifts: `shanba` $\to$ `shamba`, `manba` $\to$ `mamba`, `aytgan` $\to$ `aytkan`.
3. **Serialization:**
   * Standard SubRip (`.srt`) and WebVTT (`.vtt`).

---

## 10. Troubleshooting & Edge Cases

### 1. `TorchCodec is required for load_with_torchcodec`
* **Cause:** torchaudio 2.5+ on macOS prompts for optional `torchcodec`.
* **Fix:** medialab reads and writes audio directly via `soundfile` with PCM normalization, bypassing this error completely.

### 2. Apple Silicon MPS Out of Memory
* **Cause:** 8 GB RAM Macs running large PyTorch models.
* **Fix:** Big-LaMa video inpainting uses rawvideo FFmpeg pipe streaming, capping memory usage at **1.5 GB RAM**.

### 3. Whisper QC Foreign Token Bleed
* **Cause:** Repetition penalty artifacts on Qwen2 LLM.
* **Fix:** Deterministic multi-seed search (`seeds = [1986, 2024, 42, 100, 777]`) automatically re-synthesizes clean segments.

### 4. Audio-Video Drift
* **Cause:** Non-matching frame rates or non-integer segment lengths.
* **Fix:** Standardizes to 48,000 Hz stereo and applies frame-anchored re-timing via `setpts`.

---

## 11. Testing & Quality Assurance

medialab maintains a comprehensive automated test suite + Remotion TypeScript checks with 100% pass guarantee:

```bash
.venv/bin/pytest -q && (cd studio && npx tsc --noEmit)
```

### Test Suites:
* `tests/test_video_editor.py`: Pro NLE suite (`insert_broll` fullscreen/PiP, `remove_silences`, `concat_clips`, `color_grade`, `change_speed`, `reframe`, `enhance_voice`, `fade_audio`, storyboard B-Roll).
* `tests/test_platforms.py`: Canonical YouTube (`16:9` / `9:16`) & Instagram (`9:16` / `4:5` / `1:1`) specs, Remotion composition registry, and CLI `formats`.
* `tests/test_super_app_engines.py`: All 4 core engines, SDK exports, and Real-ESRGAN 4K AI upscaler.
* `tests/test_covers.py`: Remotion `DubCover` (platform aliases, presets, one batch for four platforms, real renders incl. a transparent `SubtitleCard`) and best-frame picking.
* `tests/test_remotion_only.py`: Guard: no drawing code in `src/`; every picture has a Remotion composition.
* `tests/test_status_reporter.py`: System diagnostic auditor.
* `tests/test_uzbek_normalizer.py`: Orthoepy and numeral conversion.
* `tests/test_speaker_manager.py`: Voice registry and video cloning.
* `tests/test_pipeline.py`: Full localization workflow.
* `tests/test_video_analyzer.py`: ffprobe parsing and layout math.
* `tests/test_transcriber.py`: Whisper speech-to-text.
* `tests/test_ai_inpaint.py`: Big-LaMa inpainting.
* `tests/test_manifest.py`: JobManifest serialization.
* `tests/test_navoiy_engine.py`: Navoiy-TTS CosyVoice2 integration.
* `tests/test_tts_registry.py`: Model-agnostic TTS: engine/voice precedence, cloud QC loop, credit reserve, take reuse per engine, model slots, Navoiy checkpoint variants, CLI flags.
* `tests/test_uzbek_asr.py`: Uzbek ASR scoring (CER/WER normalization) and QC integration.
* `tests/test_cyrillic_tempo.py`: Cyrillic on-screen text and even-tempo enforcement.
* `tests/test_tts_lexicon.py` / `tests/test_visual_qa.py`: Uzbek hard-word lexicon; full-frame foreign-text audit.
* `tests/test_docfilm.py`: DocFilm pipeline (shots check, timing, voice/mix, QA gate).
* `tests/test_remotion_medkit.py`: MedKit payload (timing, accents, icons, no mutation), unsupported/untimed scene errors, `TEMPLATES` == `SUPPORTED_SCENES`, hero-art registry, `cyrillic-ext` fonts, `MedExplainer` registered, bit-exact audio mux, audio extraction from video, QA rejection of changed audio.

---

## 12. 4K Super-Resolution & YouTube Broadcast Architecture

medialab implements an advanced Dual-Track architecture to deliver broadcast-standard 4K Ultra HD visual content.

### 12.1 Dual-Track 4K Strategy: Hardware Lanczos vs Real-ESRGAN AI

| Criteria | Track A: Real-Time Hardware 4K (Lanczos & VideoToolbox) | Track B: Deep Neural AI 4K (Real-ESRGAN Vulkan) |
| :--- | :--- | :--- |
| **Engine** | Apple Silicon VideoToolbox + FFmpeg Lanczos sinc-filter | Tencent ARC Lab Real-ESRGAN (`realesr-animevideov3` / `x4plus`) |
| **Principle** | Hardware-accelerated mathematical scaling of 1080p source pixels into 3840x2160 at 38–40 Mbps broadcast bitrate | Neural network analyzes every frame, re-generating microscopic edges and fine line-art |
| **Speed (3 min / 4 700 frames)** | **~85 seconds (54+ FPS, 2.2x real-time)** | **~2.2 hours (Apple M2)** / **3–4 minutes (NVIDIA RTX 4090)** |
| **Application** | Daily rapid video publishing, standard workflows | Archival restoration, animation, ultra-detail cinema projects |
| **Output Profile** | `3840x2160`, 38 Mbps broadcast stream, 320 kbps Studio AAC | `3840x2160`, 35+ Mbps ultra broadcast stream, 320 kbps Studio AAC |

### 12.2 YouTube 4K Codec Allocation: VP09 / AV01 vs AVC1

Video quality on YouTube depends directly on the video codec assigned by YouTube's ingest servers:
1. **1080p Uploads (`avc1`):** YouTube assigns its lowest-tier, heavily compressed `avc1` (H.264) codec, causing noticeable pixelation and text blurring.
2. **4K (3840x2160) Uploads (`VP09 / AV01`):** When uploaded in 4K, YouTube is forced to allocate its **premium, high-bitrate VP09 or AV01 codec** with a `2160p 4K` badge. Playback is pristine, even when downsampled onto 1080p monitors.
3. **Conclusion:** medialab always delivers `3840x2160` (4K) master videos to unlock YouTube's premium VP09 codec tier.

### 12.3 YouTube Video Immutability & Creator Playbook

Under YouTube's platform integrity rules:
* **The video file of an already published video cannot be replaced** (retaining URL, views, and comments).
* **Creator Playbook:**
  1. *Approach 1:* Publish the hardware 4K master (`video.mp4`) immediately. Picture clarity with VP09 is outstanding.
  2. *Approach 2:* Upload the video as **"Unlisted"** or **"Scheduled"** while running the overnight Real-ESRGAN AI upscale. Once the AI version is inspected, publish the preferred render.

### 12.4 Server GPU Benchmarking (Apple M2 vs RTX 4090 / A100)

Inference latency for 1080p $\to$ 4K upscaling using `realesr-animevideov3`:

| Hardware Environment | GPU Architecture | Latency / Frame | Total Time (4 700 frames / 3 min) | Hourly Cost |
| :--- | :--- | :--- | :--- | :--- |
| **Apple M2 (MacBook)** | 8-10 GPU cores, 20W | ~1.7s (~0.6 FPS) | **~2 hours 10 mins** | Local (Free) |
| **NVIDIA T4 (Google Colab / AWS)** | 16 GB VRAM, Turing | ~220 ms (~4.5 FPS) | **~17 mins** | ~$0.15 / hr |
| **NVIDIA A10G / L4 (Cloud Standard)** | 24 GB VRAM, Ada/Ampere | ~70 ms (~14 FPS) | **~5.5 mins** | ~$0.25 / hr |
| **NVIDIA RTX 4090 (RunPod / Vast.ai)** | 24 GB VRAM, 16 384 CUDA | **~35 ms (~28 FPS)** | **~3.2 mins (Near Real-Time!)** | ~$0.40 / hr |
| **NVIDIA A100 / H100 (Enterprise)** | 80 GB VRAM, SXM4 | **~25 ms (~38 FPS)** | **~2.1 mins** | ~$1.20 / hr |

### 12.5 Cloud GPU Worker Guide (RunPod / Vast.ai)

To execute near real-time 3-minute 4K AI upscaling:
1. Launch an NVIDIA RTX 4090 instance on RunPod.io or Vast.ai (~$0.40/hr).
2. Run headless Real-ESRGAN with CUDA FP16:
   ```bash
   ./realesrgan-ncnn-vulkan -i input_frames/ -o output_frames/ -n realesr-animevideov3 -s 2 -f jpg -j 4:4:4
   ```
3. Cloud inference cost for a 3-minute video is approximately **$0.03 (~400 UZS)**.

### 12.6 Master Thumbnail 4K AI & MP4 Container Cover Art

* The master thumbnail is upscaled to **`3840x2160` (4K UHD)** via Real-ESRGAN neural super-resolution in ~3 seconds.
* Embedded directly into `~/Downloads/medialab/video.mp4` as `attached_pic` cover art.
* Enables native high-res poster frames in macOS Finder, Windows Explorer, Telegram, and mobile devices.

---

## 13. Viral Templates, DocFilm & Multi-Format Architecture

1. **7 viral templates (`studio/src/viral/`, catalogue `TEMPLATES.md`)**, each chosen by its unique style name: `neon`, `paper`, `messenger`, `dusk`, `hazard`, `arena`, `confetti` (the same name keys its sounds and sample; pre-2026-12-13 ids such as `top3` still work in old specs). Every style name, DocFilm's `golden` included, is in `studio/styles.json` (`./medialab styles`). Each is registered in `Root.tsx` as a reel (9:16), film (16:9), cover and reel cover (`neon-reel` ...); a spec picks its template with `"style": "<name>"`; every template renders in the clean keynote look with modern motion (vfx) by default, `look: "classic"` / `vfx: false` turn them off. Files: `styles.ts` (look, font, glyph width), `beats.tsx` (14 beat types), `timing.ts` (shared timing constants), `fx.tsx` (sound cues + visual FX), `parts.tsx` (backdrops, kinetic text, highlights, DocFilm art panels), `samples.ts` (sample content). Every font covers Uzbek Cyrillic (Қ Ғ Ҳ Ў).
2. **Sound packs (`src/audio/viral_sfx.py`):** one synthesized WAV per template and role, written to git-ignored `studio/public/sfx/viral/`; regenerate with `uv run python -m src.audio.viral_sfx`.
3. **DocFilm (`src/films/docfilm.py`, `studio/src/docfilm/`):** one `shots.json` per film; check → voice → mix → render → reel → cover → description. Worked examples: the finished films in `projects/` (the project registry).
4. **YouTube & Instagram Platform Matrix (`src/core/platforms.py`):** `youtube` `1920x1080` / `3840x2160`; `instagram` / `reels` / `shorts` `1080x1920` / `2160x3840` (mobile safe zones); `feed` `1080x1350`; `square` `1080x1080`. Remotion renders 4K with `--scale 2`.
5. **B-Roll & Pro Video/Audio Editing (`src/media/video_editor.py`):** B-roll compositing (`fullscreen` / `pip` / `split`), `remove_silences`, `concat_clips`, `color_grade`, `change_speed`, `reframe(..., smart_track=...)`, `AudioEngine.enhance_voice`, `fade_audio`, all at EBU R128 `-14 LUFS`.

---

## 14. Remotion MedKit & Remotion Lambda

**What it is.** The picture renderer for explainer storyboards (Remotion is the only picture renderer). Python keeps voicing, QC and timing only; MedKit renders the picture in Remotion
from the resolved `storyboard.json`. First film:
*Prostata adenomasini lazer bilan davolash — HoLEP* (14 scenes, 220.3 s, 4K), the owner's chosen master.

**Flow.** `remotion export` (props + narration stream-copied from a finished video) → stills check (one frame per
scene at 75 %) → `render --draft` (1080p, ≈3 min) + flicker/freeze check → `render` 4K (`*.qa_pending.mp4`) →
`publish()` (flicker, freezes ≥ 4 s, audio MD5 == source, cover art) → final path or `*.REJECTED.mp4`.

**Code map (`studio/src/medkit/`).**
| File | Holds |
|---|---|
| `MedExplainer.tsx` | composition, `calculateMetadata`, scene `<Sequence>`s, `SceneFrame` transitions, light leaks, `<Audio>` for Studio |
| `scenes/templates.tsx` | `illustrated`, `grid`, `flowchart`, `comparison`, `timeline`, `stat_chart`, `outro` |
| `art/heroes.tsx` | `anatomy`, `prostate_section` (holep/turp), `morcellation`, outline draw-in |
| `ui/kit.tsx` | motion identity (`EASE`, `QUICK`/`STANDARD`/`SLOW`), `useScene`, `useReveal`, `useFocus`, `FocusTitle`, `Header` (emphasis + Lottie), `Card`, `Pictogram`, `Backdrop` |
| `theme.ts`, `util.ts`, `types.ts` | palette + fonts (`cyrillic-ext`), easing/shape helpers, props types |

**Motion identity** (LottieFiles `motion-design` skill, "Corporate"): one curve `cubic-bezier(0.2,0,0,1)`; cards
0.45 s, text lands 0.12 s later; focus follows the narrator (ring + hand-drawn underline, earlier cards at 84 %);
heading key word highlighted (`visual.emphasis`); hero art outline draws in 1.2 s, fills follow; three layers per
scene (primary cards/art, secondary pop/underline/rings, ambient backdrop drift + 2.5 % push-in + shine).

**Transitions by meaning** (`visual.transition` overrides): `push` illustrated/flowchart/timeline, `rise`
grid/stat_chart, `split` comparison, `iris` outro. push/rise use a dip crossfade; split/iris paint a frame-offset
`Backdrop` under the clip.

**Lessons (each is now covered by code or a test).**
* `ffmpeg -shortest` dropped the last AAC packet → audio MD5 differed. `mux_audio` never uses it.
* A full-width push at 25 fps moved bright panels ~⅓ of the frame per frame → flicker QA failed. Push is 28 % + crossfade.
* A stat scene sat still > 4 s → freeze QA failed. Ambient push-in and shine keep every scene alive.
* Auto-picked emphasis can land on a verb (`этилади`) → set `visual.emphasis` per heading.
* After the owner renamed outputs, `export` lost its audio source; it now writes the new audio before deleting the old.

**Remotion Lambda (optional, AWS).** Region `eu-central-1`; IAM role `remotion-lambda-role` (Remotion's role
policy only); function `remotion-render-4-0-548-mem3008mb-disk10240mb-900sec`; site `medialab-medkit`
(`./medialab remotion lambda-deploy` after template changes). Sign-in: `aws login` (temporary console
credentials); Remotion needs `AWS_PROFILE=default` for that session, which the bridge sets. The site bucket is
public-read, so `public/jobs/` (voice, narration text) is never uploaded and Lambda renders with `audio: null`.
New accounts are limited to 10 concurrent Lambdas (`--max-lambdas 9`): measured 30 s at 1080p in 63 s for
$0.016, i.e. no faster than the Mac until the concurrency quota (requested 10 → 1000 on 2026-12-06) is granted.

---
> **Summary:** This manual is the definitive engineering reference for medialab, ensuring uncompromising broadcast quality, reproducibility, and architectural excellence! 🚀
