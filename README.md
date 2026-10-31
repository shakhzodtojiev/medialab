# 🎬 AI Video Dubbing & Localization Pipeline (Uzbek)

An end-to-end, automated AI localization and restoration system engineered to dub vertical and horizontal foreign videos (Reels, TikTok, Shorts, YouTube) into **native, broadcast-quality Uzbek** speech. The pipeline handles neural vocal separation, continuous unbroken speech synthesis, anti-collision timeline synchronization, deep phonetic text normalization, balanced audio mixing, and neural video inpainting to remove hardcoded titles and watermarks with zero blur and zero flickering.

---

## 🌟 Key Features

* **Neural Watermark & Title Inpainting ([`src/ai_inpaint.py`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/ai_inpaint.py)):**
  * **1:1 Native Resolution Processing:** Inpaints directly inside the native $768 \times 160$ crop window without downsampling or upscaling, completely eliminating blur.
  * **Tight Dilated Character Mask:** Targets only the letter glyphs and anti-aliased outlines (27.9% mask coverage), keeping **72.1% of native background pixels untouched**.
  * **1.5px Gaussian Feathering:** Soft alpha blending at mask boundaries for invisible transitions.
  * **Adaptive Motion & Scene Cut Stabilizer:** Automatically resets history on scene cuts and camera motion ($\gamma = 1.0$), while applying subtle noise stabilization on steady shots ($\gamma = 0.85$), eliminating both flickering and ghosting trails.
  * **Streaming Memory Architecture:** Streams raw video frames through FFmpeg pipes, consuming only **~1.5 GB RAM** (perfect for 8 GB Apple Silicon M1/M2 Macs).

* **Visual Scene-Locked ADR Dubbing & Zero-Lag Sync ([`src/audio_mixer.py`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/audio_mixer.py)):**
  * **Frame Anchor Locking:** Anchors speech segment starts directly to scene transition timestamps (`seg.start`), eliminating cumulative drift and lag.
  * **Syllable-Matched Adaptation:** Adapts Uzbek dialogue concisely to match visual scene windows at a natural 1.0x human speaking rate without artificial speedup.
  * **Zero Burned-in Subtitles (Pure Dubbing Mode):** Emits pure, broadcast-quality localized audio with pristine original visuals, strictly avoiding unwanted burned-in subtitles.
  * **Automated Whisper Quality Control:** Audits every synthesized segment with OpenAI Whisper to guarantee 0% foreign character leaks and authentic Uzbek phonetics.

* **Uzbek Phonetic & Linguistic Normalizer ([`src/uzbek_normalizer.py`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/uzbek_normalizer.py)):**
  * Standardizes specialized phonetic tokens: enforces hard stop /ɡ/ in *algebra* (`al geb ra`), natural phrasing for *Xorazm* (*Xorazm diyoridan*), and smooth flow for *al-Xorazmiy* and *algoritm*.
  * Standardizes all variants of Uzbek apostrophes and modifier letters (`o‘`, `g‘`, `sh`, `ch`, `’`, `ʻ`, `'`).
  * Expands digits, years, ordinals, percentages, and currencies into natural spoken Uzbek words.
  * Suppresses unwanted speech artifacts, trailing laughter ("ih" / chuckles), and unnatural breathing pauses.

* **Voice Synthesis & Cloning ([`src/tts/`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/tts)):**
  * **Navoiy-TTS (CosyVoice2 0.5B):** 600h studio-trained model by Aisha Group supporting zero-shot speaker timbre transfer (e.g. Najot Nur, Nurli Media) and expressive emotional presets.
  * **100% Offline & Pure Neural:** Strict prohibition of `edge-tts` — zero cloud dependencies, pure local execution.

* **Continuous Unbroken Vocal Synthesis Mode:**
  * Option to synthesize the complete monologue in a single unbroken pass, guaranteeing identical vocal timbre, natural conversational pacing, and pitch continuity across the entire video.

* **AI Vocal & Instrumental Separation ([`src/vocal_separator.py`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/vocal_separator.py)):**
  * Uses Meta Demucs Hybrid Transformer (`htdemucs`) to strip original foreign dialogue with zero acoustic leakage, preserving the pristine instrumental background score.

* **Multi-Video Translation & Job Manifest System ([`src/manifest.py`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/manifest.py)):**
  * Automated pipeline to translate and dub **any new video** (Shorts, Reels, or widescreen YouTube).
  * **Automated Speech Transcription ([`src/transcriber.py`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/transcriber.py)):** Built-in OpenAI Whisper integration extracts timestamps and original dialogue automatically.
  * **Responsive Layout Engine ([`src/video_analyzer.py`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/video_analyzer.py)):** Automatically computes optimal subtitle card width, height, font size, and golden-ratio placement for 9:16 vertical or 16:9 widescreen formats.
  * **Auto-Subtitles Generator:** Automatically divides speech sentences into beautifully balanced, non-cluttered subtitle cards.

* **Multi-Speaker Voice Registry ([`src/speaker_manager.py`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/speaker_manager.py)):**
  * Built-in library of 3 studio-grade voice profiles:
    1. **`donolik_sari` (Default):** Deep, calm, philosophical monologue narrator (*Donolik Sari* channel).
    2. **`najot_nur`:** Clear, modern conversational vocal timbre (*Najot Nur* channel).
    3. **`nurli_media`:** Wise, reflective philosophical narration (*Nurli Media* channel).
  * CLI tools to register new voices from WAV/MP3 files or extract directly from videos with Demucs.

* **Aesthetic Subtitle Card Overlay ([`src/subtitle_cards.py`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/subtitle_cards.py)):**
  * High-contrast rounded card plates rendered via Pillow with dynamic font auto-scaling to prevent overflow.
  * **Zero-Leak Blank Base Layer (`blank_card.png`):** Continuously overlaid under all subtitle cards from `t=0.0s` to `t=99999s`, physically guaranteeing that underlying foreign text never peeks through during transitions, starts, or video endings.
  * Frame-accurate alignment across the entire video timeline without animations, blinking, or flicker.

* **Hardware Acceleration & Single Output Guarantee:**
  * Native support for Apple Silicon VideoToolbox (`h264_videotoolbox`) on macOS and NVIDIA NVENC on Linux.
  * Guarantees strictly **one master localized video** is maintained in `data/output/` (`video_uzbek_full.mp4`).

---

## 📂 Project Architecture

```text
medialab/
├── README.md                          # Master documentation (this file)
├── PROJECT_RULES.md                   # Mandatory user rules & dubbing standards
├── requirements.txt                   # Production Python dependencies
├── docs/                              # Deep technical documentation suite
│   ├── uzbek_dubbing_standards_and_rules.md # Full dubbing rules, phonetics & ADR sync guide
│   ├── architecture.md                # System design, dataflow & inpainting math
│   ├── uzbek_tts_models_benchmark.md  # Ecosystem benchmark of all offline & online TTS models
│   ├── tts_and_voice_cloning.md       # CosyVoice analysis, benchmark & engine guide
│   ├── api_reference.md               # Complete Python API documentation
│   ├── installation_and_hardware.md   # macOS (Apple Silicon) & Linux/CUDA deployment
│   ├── cli_and_workflows.md           # CLI recipes & workflow guide
│   └── troubleshooting_and_faq.md     # Error resolutions, inpainting & memory FAQ
├── src/                               # Modular application source code
│   ├── tts/                           # Dedicated TTS models & engines package
│   │   ├── __init__.py                # Package exports
│   │   └── navoiy_engine.py           # CosyVoice2 / Navoiy-TTS voice cloner
│   ├── assets/                        # Static assets (watermark masks, fonts)
│   │   └── watermark_mask.png         # Dilated character-level inpainting mask
│   ├── ai_inpaint.py                  # Big-LaMa neural video watermark/text inpainter
│   ├── uzbek_normalizer.py            # Uzbek linguistic, phonetic & laughter cleaner
│   ├── speaker_manager.py             # Multi-speaker voice profile registry (3 voices)
│   ├── vocal_separator.py             # Demucs vocal and background isolation
│   ├── subtitle_cards.py              # Responsive subtitle card plate renderer
│   ├── video_analyzer.py              # Probes video streams & calculates dynamic layout
│   ├── transcriber.py                 # Automated Whisper speech transcription engine
│   ├── manifest.py                    # Structured job & translation manifest system
│   ├── audio_mixer.py                 # 8-stage broadcast mastering & dynamic sidechain ducking
│   ├── video_builder.py               # Hardware-accelerated VideoToolbox compositor
│   ├── config.py                      # Central configuration, timing & coordinates
│   ├── cli.py                         # Unified Medialab CLI entrypoint
│   └── pipeline.py                    # Multi-video orchestrator
├── templates/                         # Job manifests and schemas for any video
│   ├── job_manifest.template.json     # Standard manifest template
│   ├── example_vertical_9x16.json     # Example manifest for 9:16 Shorts/Reels
│   └── example_horizontal_16x9.json   # Example manifest for 16:9 YouTube videos
├── data/                              # Media assets & pipeline outputs
│   ├── input/                         # Source video files
│   │   ├── video.MP4                  # Raw source video
│   │   └── video_clean.mp4            # AI-inpainted video (clean visual track)
│   ├── output/                        # Final localized MP4 video exports
│   │   └── video_uzbek_full.mp4       # Single master localized video (Dubbed + Subtitles)
│   ├── audio/stems/                   # Demucs background & vocal stems
│   ├── audio/navoiy/                  # Synthesized Navoiy-TTS speech segments
│   ├── audio/mixed/                   # Master synchronized audio tracks
│   ├── subtitle_cards/                # Rendered PNG subtitle plates (17 cards + blank_card.png)
│   └── voices/                        # 3 studio cloned voice profiles (donolik_sari, najot_nur, nurli_media)
│       ├── voices.json                # Master voice profile registry
│       ├── donolik_sari/reference.wav # Default voice reference (7.60s, 24kHz)
│       ├── najot_nur/reference.wav    # Najot Nur voice reference (6.90s, 24kHz)
│       └── nurli_media/reference.wav  # Nurli Media voice reference (6.93s, 24kHz)
├── tests/                             # Automated test suite (30 unit tests passing)
│   ├── test_manifest.py               # Tests for manifest models and auto-subtitles
│   ├── test_video_analyzer.py         # Tests for video probing and dynamic layout
│   ├── test_transcriber.py            # Tests for Whisper transcription
│   ├── test_ai_inpaint.py             # Tests for inpainting engine and masking
│   ├── test_uzbek_normalizer.py       # Tests for phonetic and text normalization
│   ├── test_speaker_manager.py        # Tests for speaker registry and all 3 voice profiles
│   ├── test_navoiy_engine.py          # Tests for Navoiy-TTS synthesis
│   └── test_pipeline.py               # End-to-end integration and smoke tests
├── pretrained_models/                 # Local AI model weights (CosyVoice2 & Navoiy)
├── CosyVoice/                         # Upstream CosyVoice neural runtime submodule
└── navoiy-tts/                        # Upstream Navoiy-TTS checkout
```

---

## ⚡ Quick Start

### 1. Environment Setup (macOS Apple Silicon)
```bash
# Clone the repository
git clone https://github.com/USER/medialab.git
cd medialab

# Create virtual environment using uv
uv venv --python 3.11 .venv
source .venv/bin/activate

# Install dependencies
uv pip install -r requirements.txt
```

### 2. Run the Full Localization Pipeline
Execute the full end-to-end pipeline with one command:

```bash
# 1. Default run with Donolik Sari narrator voice
python src/pipeline.py

# 2. Dub with any of the 3 registered voices
python src/pipeline.py --speaker donolik_sari --emotion calm
python src/pipeline.py --speaker najot_nur --emotion calm
python src/pipeline.py --speaker nurli_media --emotion calm

# 3. List all registered cloned speaker profiles
python src/pipeline.py --list-speakers
```

This single command automatically:
1. Removes the hardcoded English title via **Big-LaMa Neural Inpainter** (`video_clean.mp4`) with zero blur or flickering.
2. Isolates the background score (`no_vocals.wav`) via **Demucs**.
3. Synthesizes continuous unbroken speech in authentic native Uzbek using Aisha Navoiy-TTS / CosyVoice2, normalized with [`UzbekNormalizer`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/uzbek_normalizer.py) and pinned seeds for rhythmic cadence.
4. Renders 17 high-contrast static subtitle card plates and a permanent `blank_card.png` underlay (0% English text leaks across 100% of frames).
5. Masters the vocals with an 8-stage broadcast mastering chain and dynamic sidechain ducking + EBU R128 (-14 LUFS) normalization.
6. Encodes and exports the final localized video to `data/output/video_uzbek_full.mp4`.

### 3. Translating Any New Video (3 Simple Steps)
Medialab is a complete, automated software tool designed to translate and dub **any new video** (vertical Shorts/Reels or widescreen YouTube videos):

```bash
# Step 1: Probe video, separate stems & auto-transcribe foreign dialogue with Whisper
python -m src.cli init data/input/my_new_video.mp4 --transcribe --speaker donolik_sari

# Step 2: Open data/jobs/my_new_video/manifest.json and insert your Uzbek translation in "text" fields
# (Optional: auto-regenerate subtitle cards anytime: python -m src.cli auto-subtitles data/jobs/my_new_video/manifest.json)

# Step 3: Run full dubbing & localization
python -m src.cli run data/jobs/my_new_video/manifest.json
```
Output is saved to: `data/jobs/my_new_video/output/my_new_video_uzbek_full.mp4`.

---

## 🛠️ CLI Usage & Options

```bash
python src/pipeline.py [OPTIONS]
```

| Flag | Default | Description |
| :--- | :--- | :--- |
| `--speaker` | `donolik_sari` | Cloned speaker voice name or ID (`donolik_sari`, `najot_nur`, `nurli_media`). |
| `--list-speakers`| | List all registered speaker voice profiles and exit. |
| `--emotion` | `calm` | Emotion preset for Navoiy-TTS: `calm`, `warm`, `happy`, `sad`, `angry`, `whispers`. |
| `--speed` | `1.0` | Global tempo multiplier. |
| `--mode` | `all` | `all` (Full run), `separate` (Demucs only), `subtitles`, `dubbed`. |
| `--input` | `data/input/video.MP4` | Path to source MP4 video. |
| `--ref-wav` | `None` | Custom speaker reference WAV (overrides `--speaker`). |
| `--force-tts` | `False` | Force re-synthesis of speech segments even if cached. |
| `--clean-watermark` | `True` | Inpaint hardcoded titles/watermarks using Big-LaMa. |
| `--no-clean-watermark` | `False` | Skip AI watermark inpainting and use raw visual video. |

### Multi-Speaker Voice Cloning & Registration (`src/speaker_manager.py`)
Medialab includes 3 built-in voices and supports registering custom voices:

```bash
# 1. List all available cloned voices
python src/speaker_manager.py list

# 2. Dub with any voice by ID or display name
python src/pipeline.py --speaker "Donolik Sari"
python src/pipeline.py --speaker "Najot Nur"
python src/pipeline.py --speaker "Nurli Media"

# 3. Add a new speaker voice from an audio file
python src/speaker_manager.py add --name "Alisher Valiyev" --id alisher --audio /path/to/sample.wav --emotion calm

# 4. Extract and register a voice directly from a video file
python src/speaker_manager.py from-video --video /path/to/interview.mp4 --name "Jasur" --start 12.0 --duration 6.0

# 5. Test synthesize a voice sample
python src/speaker_manager.py test najot_nur --text "Assalomu alaykum, bu yangi ovoz sinovi."
```

---

## 🔬 Model Comparisons & Architectural Decisions

### 1. Watermark Removal: Big-LaMa vs. ProPainter

| Dimension | Big-LaMa (Our Implementation) | ProPainter |
| :--- | :--- | :--- |
| **Model Type** | Large Mask Feedforward Convolutional Inpainting (FFC) | Recurrent Flow Completion + Dual-Domain Transformer |
| **Hardware Fit** | **Ideal for Apple Silicon M1/M2 (MPS) & CPUs** | Heavy on NVIDIA CUDA; prone to crashes on Apple Silicon |
| **Memory Footprint** | **~1.5 GB RAM (Streaming FFmpeg rawvideo pipe)** | **8–14 GB+ Unified RAM / VRAM** (Causes OOM on 8 GB Macs) |
| **Processing Speed** | **Fast: ~5.7 fps** (~158s for 907 frames on M2) | Slow on Mac: ~0.5–1.0 fps (15–25 minutes for 30s video) |
| **Flickering Prevention** | Tight Dilated Mask + 1.5px Feather + Motion Tracker | Optical Flow propagation from adjacent frames |
| **Blur Level** | **0% Blur (1:1 Native Resolution processing)** | 0% Blur (Flow propagation) |

> [!NOTE]
> On an 8 GB Unified Memory Mac (such as MacBook Pro M2), ProPainter causes extreme memory paging (swap thrashing) and `OutOfMemoryError` crashes. Our Big-LaMa streaming pipeline with exact character masking and motion-adaptive filtering achieves equal visual quality while staying safely within 1.5 GB of RAM.

---

### 2. Voice Synthesis & Cloning: Navoiy-TTS (CosyVoice2 0.5B)

The project utilizes Aisha Group's Navoiy-TTS checkpoint built upon CosyVoice2:
* **Authentic Native Uzbek:** Trained on 600 hours of studio-recorded Uzbek speech.
* **Zero-Shot Voice Cloning:** Clones speaker timbre, tone, and pacing from reference audio samples (e.g. Najot Nur).
* **Emotion Modulation:** Supports rich presets (`calm`, `warm`, `happy`, `sad`, `angry`, `whispers`).
* **Linguistic Normalization:** Integrates [`UzbekNormalizer`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/uzbek_normalizer.py) for expanded numerals, dates, acronyms, and Cyrillic transliteration.

---

## 🧪 Testing & Verification

The project includes automated test coverage across all modules:
```bash
# Run the entire unit test suite
PYTHONPATH=. uv run python -m pytest tests/
```
Output:
```text
======================== 30 passed, 2 warnings in 6.52s ========================
```

---

## 📖 In-Depth Documentation

* [Project Rules & Standards (Mandatory)](PROJECT_RULES.md)
* [Uzbek Dubbing Standards, Phonetics & ADR Sync Guide](docs/uzbek_dubbing_standards_and_rules.md)
* [System Architecture & Mathematics](docs/architecture.md)
* [Python API Reference Guide](docs/api_reference.md)
* [CLI Reference & Production Workflows](docs/cli_and_workflows.md)
* [Hardware Setup, Apple Silicon & Deployment](docs/installation_and_hardware.md)
* [Troubleshooting, Inpainting & Memory FAQ](docs/troubleshooting_and_faq.md)
* [TTS Engines, CosyVoice & Voice Cloning Deep Dive](docs/tts_and_voice_cloning.md)
* [Uzbek TTS Ecosystem & Offline Models Benchmark](docs/uzbek_tts_models_benchmark.md)

---

## 📜 License
* Codebase: Apache 2.0.
* CosyVoice2 Runtime: Apache 2.0.
* Navoiy-TTS Checkpoint: Open research and commercial use under Aisha Group guidelines.
* Big-LaMa Weights: Apache 2.0 license by Samsung AI / Joseph Catrambone.
