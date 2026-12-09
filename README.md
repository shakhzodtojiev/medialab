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
  * **Model-agnostic engines:** choose **Navoiy** (local, offline, free), **ElevenLabs** `eleven_v4` or **VoiceLab** `lison-v2` (cloud, native Uzbek catalogue voices) at any time: `medialab models use <engine>`, `--tts-engine` per run, or `"tts_engine"` per project. `edge-tts` stays prohibited.
  * **One quality gate for every engine:** each take is judged by the Uzbek ASR `navai-uz/whisper-small-uzbek` (CER, missing words, odd pauses, slot fit) and held to one even tempo; takes are stored per engine/voice and reused when the text is unchanged (no re-voicing, no credits).
  * **Every other model is a slot too:** STT, aligner, Uzbek ASR judge, Demucs separator, Real-ESRGAN upscaler and LaMa inpainter are selectable via `medialab models set <slot> <model>` / `--use-model slot=model` ([docs/MODEL_SELECTION.md](docs/MODEL_SELECTION.md)).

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

* **Owner rule (PROJECT_RULES Rule 0): all picture, motion effects and thumbnails are made in Remotion only; Python only voices, times, mixes, exports and QA-checks.** The PIL thumbnail module below is legacy (kept for old jobs).

* **Legacy: Video-Derived Multi-Platform Thumbnails ([`src/thumbnail_generator.py`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/thumbnail_generator.py)):**
  * **Zero External Image Requirement:** Automatically inspects the video, evaluates brightness balance and contrast variance, and extracts the optimal keyframe.
  * **Complete Social Media Suite:** Automatically formats for **YouTube (16:9)**, **Instagram Feed (1:1)**, **Reels/Shorts/TikTok (9:16)** with ambient blurred background fill, and **Portrait Feed (4:5)**.
  * **Zero Manual Effort:** Every dubbing run automatically generates the master localized thumbnail (`data/output/thumbnail.jpg`) and social pack.

* **Remotion 2D Motion Graphics Studio, 9 UI/UX Designs, Semantic Objects & SFX Templates ([`studio/`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/studio/), [`src/animation/`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/animation/)):**
  * **9 Selectable UI/UX Design Templates ([`templates/designs/`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/templates/designs/)):** `tech_neon`, `editorial_gold`, `corporate_clean`, `viral_kinetic`, `apple_keynote`, `emerald_heritage`, `editorial_white`, `brand_story`, and `crimson_collage`, with starter storyboards and 16:9 / 9:16 previews.
  * **Canonical YouTube & Instagram Formats ([`src/platforms.py`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/platforms.py)):** Native Remotion canvases and matching cover thumbnails for **YouTube 16:9** (`ViralExplainer16x9` + `ViralThumbnail4K`), **Instagram Reels / YouTube Shorts 9:16** (`ViralShorts9x16` + `ViralThumbnail9x16` with mobile safe zones), **Instagram Feed 4:5** (`InstagramFeed4x5` + `ViralThumbnail4x5`), and **Instagram Square 1:1** (`InstagramSquare1x1` + `ViralThumbnail1x1`).
  * **Video-to-Motion Overlay Pipeline ([`src/animation/video_overlay.py`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/animation/video_overlay.py)):** Transcribes existing footage with Whisper and composites motion HUDs, split-screens, or cutaways over original or Uzbek-dubbed audio (`clean`, `hud`, `split`, `cutaway`).
  * **12 Semantic Visual Object Animations ([`src/animation/semantic_objects.py`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/animation/semantic_objects.py)):** Detects concepts from speech (*"inson aqli"* -> neural `mind`, *"g'oya"* -> glowing `idea`, *"daromad"* -> `money`, `growth`, `strategy`, `audience`, `time`, `problem`, `success`, `camera_media`, `security`, `rocket_launch`) and renders bespoke animated 2D vector SVGs ([`SemanticObjectSvg.tsx`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/studio/src/components/SemanticObjectSvg.tsx)).
  * **7 SFX Templates & 14 Studio 48kHz WAV Packs ([`templates/sfx/`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/templates/sfx/), [`src/animation/sfx_templates.py`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/animation/sfx_templates.py)):** `collage_studio`, `brand_cinema`, `editorial_minimal`, `cyber_hud`, `documentary_warm`, `viral_punch`, and `silent`, plus automatic design pairing and custom `.wav` override support.
  * **Zero-Flicker Chrome Guard (`src/video_builder.py`):** Captures headless Chrome frames safely (`--disable-shared-memory-capture`) and runs `VideoBuilder.detect_video_flicker()` with automatic software-GL single-worker retry.

* **Remotion MedKit: storyboard → React templates → 4K, original voice kept ([`studio/src/medkit/`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/studio/src/medkit/), [`src/animation/remotion_medkit.py`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/animation/remotion_medkit.py)):**
  * **Python times, Remotion draws (Rule 0):** a resolved Python storyboard (scene `start`/`end`, cue `at`) renders in Remotion with one template per scene type (`illustrated`, `grid`, `flowchart`, `comparison`, `timeline`, `stat_chart`, `outro`) and the medical hero art ported to self-drawing SVG (`anatomy`, `prostate_section`, `morcellation`).
  * **No re-voicing:** narration is stream-copied from a finished video, the picture renders muted and the audio is muxed back with `-c:a copy` (MD5-identical).
  * **Motion identity (LottieFiles `motion-design` skill):** one easing curve, focus staging that follows the narrator, hand-drawn heading highlights and card underlines (`@remotion/rough-notation`), transitions chosen by meaning (`push`, `rise`, `split`, `iris`), stat rings, creator-mcp Lottie objects.
  * **QA gate:** full-timeline flicker audit, frozen-stretch check, audio MD5 check, cover art, `*.REJECTED.mp4` on failure (PROJECT_RULES §14).
  * **Optional cloud render:** Remotion Lambda (AWS `eu-central-1`); the voice never leaves the machine.
  * First film: *Prostata adenomasini lazer bilan davolash — HoLEP* (3:40, 4K).

* **Hardware Acceleration & Single Output Guarantee:**
  * Native support for Apple Silicon VideoToolbox (`h264_videotoolbox`) on macOS and NVIDIA NVENC on Linux.
  * Guarantees strictly **one master video** in `data/output/` (`video.mp4` for a dubbing run) plus only the finished versions the owner chose to keep, under the owner's names (today: `Prostata adenomasini lazer bilan davolash — HoLEP.mp4` + `thumbnail.jpg`).

---

## 📂 Project Architecture

```text
medialab/
├── medialab                           # Root executable CLI wrapper (chmod +x)
├── medialab.py                        # Python SDK facade ('import medialab as ml')
├── pyproject.toml                     # Package, Ruff & pytest configuration
├── README.md                          # Master documentation (this file)
├── PROJECT_RULES.md                   # Mandatory user rules & dubbing standards
├── requirements.txt                   # Production Python dependencies
├── scripts/
│   └── download_models.py             # Offline AI weights downloader (CosyVoice2, Navoiy, Big-LaMa, Whisper)
├── docs/                              # Deep technical documentation suite
│   ├── DEVELOPER_MANUAL.md            # ⭐ Master Developer & AI Agent Manual (Qomusiy Qo'llanma)
│   ├── UZBEK_DUBBING_STANDARDS_AND_RULES.md # Full dubbing rules, phonetics & ADR sync guide
│   ├── ARCHITECTURE.md                # System design, dataflow & inpainting math
│   ├── API_REFERENCE.md               # Complete Python API & SDK documentation
│   ├── CLI_AND_WORKFLOWS.md           # CLI recipes & workflow guide
│   ├── TTS_AND_VOICE_CLONING.md       # CosyVoice analysis, benchmark & engine guide
│   ├── MODEL_SELECTION.md             # ⭐ Choose any TTS engine / model slot at any time
│   ├── UZBEK_TTS_MODELS_BENCHMARK.md  # Ecosystem benchmark of all offline & online TTS models
│   ├── INSTALLATION_AND_HARDWARE.md   # macOS (Apple Silicon) & Linux/CUDA deployment
│   └── TROUBLESHOOTING_AND_FAQ.md     # Error resolutions, inpainting & memory FAQ
├── src/                               # Modular application source code
│   ├── video_engine.py                # VideoEngine (probe, trim, extract_audio, compress, inpaint, dub, upscale_ai)
│   ├── audio_engine.py                # AudioEngine (separate, transcribe, synthesize, master, trim_silence)
│   ├── image_engine.py                # ImageEngine (thumbnail, optimize, crop_social, upscale_ai)
│   ├── linguistics_engine.py          # LinguisticsEngine (normalize, apply_orthoepy, export_srt, export_vtt)
│   ├── media_utils.py                 # Cross-platform FFmpeg encoder detection, font fallback & checked subprocesses
│   ├── status_reporter.py             # System status & health diagnostic reporter
│   ├── thumbnail_generator.py         # YouTube & social thumbnail localization generator
│   ├── speaker_manager.py             # Multi-speaker voice profile registry (3 studio voices)
│   ├── uzbek_normalizer.py            # Uzbek linguistic, phonetic & laughter cleaner
│   ├── vocal_separator.py             # Demucs vocal and background isolation
│   ├── transcriber.py                 # Automated Whisper speech transcription engine
│   ├── audio_mixer.py                 # Broadcast mastering & dynamic sidechain ducking
│   ├── video_builder.py               # Hardware-accelerated VideoToolbox / NVENC / libx264 compositor
│   ├── ai_inpaint.py                  # Big-LaMa neural video watermark/text inpainter
│   ├── manifest.py                    # Structured job & translation manifest system
│   ├── platforms.py                   # Canonical YouTube (16:9/9:16) & Instagram (9:16/4:5/1:1) specs
│   ├── config.py                      # Central configuration & defaults
│   ├── model_settings.py              # Model selection settings (data/config/models.json, model slots)
│   ├── uzbek_asr.py                   # Uzbek-native ASR judge (whisper-small-uzbek) for TTS QC
│   ├── tts_lexicon.py                 # Hard-word lexicon learned from QC reports (check / update)
│   ├── visual_qa.py                   # Full-frame visual QA (foreign-text leak audit)
│   ├── cli.py                         # Unified Medialab CLI entrypoint & argument parser
│   ├── pipeline.py                    # Multi-video orchestrator with Whisper QC
│   ├── animation/                     # 2D animation, 9 UI/UX designs, semantic objects, SFX packs, video overlay & Remotion bridge
│   │   └── remotion_medkit.py         # MedKit bridge: icons, export, render (local / Lambda), audio mux, QA publish
│   └── tts/                           # Pluggable TTS engines package
│       ├── __init__.py                # Package exports (create_tts_engine, engines)
│       ├── registry.py                # Engine registry: resolve engine/voice/model, takes folders
│       ├── base.py                    # TTSBackend contract + CloudTTSEngine shared QC loop
│       ├── navoiy_engine.py           # Local CosyVoice2 / Navoiy-TTS voice cloner + multi-seed QC
│       ├── elevenlabs_engine.py       # ElevenLabs eleven_v4 (CLI, Keychain sign-in)
│       └── voicelab_engine.py         # VoiceLab.uz lison / lison-v2 (VOICELAB_API_KEY in .env)
├── studio/                            # React + Remotion studio (16:9, 9:16, 4:5, 1:1 compositions + covers)
│   ├── src/medkit/                    # MedKit: theme, ui/kit (motion identity), art/heroes (SVG), scenes/templates, MedExplainer
│   ├── src/components/FxKit.tsx       # Lottie, light leak, draw-path, noise, hand-drawn annotations
│   ├── public/medkit/icons/           # Python pictograms as PNG (generated by `medialab remotion icons`)
│   ├── public/lottie/                 # Lottie objects (medkit_check / medkit_alert / medkit_laser, heartbeat, pulse)
│   └── public/jobs/<name>/            # Exported MedKit jobs: props.json (+ audio.m4a, git-ignored)
├── templates/                         # Reusable manifest, UI/UX design & SFX templates
│   ├── designs/                       # 9 starter storyboards + 16:9 / 9:16 preview MP4/JPG assets
│   └── sfx/                           # 7 SFX templates, catalog.json & core_pack/ (14 48kHz stereo WAVs)
├── data/                              # Media assets & runtime workspaces (kept clean between jobs)
│   ├── input/                         # Source video files
│   ├── output/                        # Final masters only (owner-named), thumbnail.jpg
│   ├── config/models.json             # Your model choices (only what you changed; no secrets)
│   ├── lexicon/                       # Uzbek TTS hard-word lexicon (fail rates + rewording tips)
│   ├── voices/                        # 3 studio cloned voice profiles (donolik_sari, najot_nur, nurli_media)
│   │   ├── voices.json                # Master voice profile registry
│   │   ├── donolik_sari/reference.wav # Default voice reference (7.60s, 24kHz)
│   │   ├── najot_nur/reference.wav    # Najot Nur voice reference (6.90s, 24kHz)
│   │   └── nurli_media/reference.wav  # Nurli Media voice reference (6.93s, 24kHz)
│   └── jobs/                          # Isolated workspaces per video job
├── tests/                             # Automated unit & studio contract test suite
├── pretrained_models/                 # Local AI model weights (CosyVoice2, Navoiy-TTS, Real-ESRGAN)
├── CosyVoice/                         # Upstream CosyVoice neural runtime checkout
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

### 2. Check System Health & Models
```bash
./medialab status
```
This gives an instant audit of Apple Silicon acceleration, neural weights (`CosyVoice2-0.5B`, `Navoiy-TTS 600h`), voice profiles, active jobs, and master exports.

### 3. Run the Full Localization Pipeline
Execute the full end-to-end pipeline with one simple command:

```bash
# 1. Default run (Pure dubbing, no subtitles, Donolik Sari voice)
./medialab run data/jobs/why_algorithms/manifest.json

# 2. Dub with any of the 3 studio voices
./medialab run data/jobs/why_algorithms/manifest.json --speaker donolik_sari
./medialab run data/jobs/why_algorithms/manifest.json --speaker najot_nur
./medialab run data/jobs/why_algorithms/manifest.json --speaker nurli_media

# 3. Optional: Burn subtitle cards onto video (default is Pure Dubbing)
./medialab run data/jobs/why_algorithms/manifest.json --burn-subtitles
```

### 4. Generate Localized YouTube Thumbnails
```bash
# Generate primary Uzbek master thumbnail (data/output/thumbnail.jpg)
./medialab thumbnail

# Generate all 4 preset variations (primary set to data/output/thumbnail.jpg)
./medialab thumbnail --all

# Generate with custom text
./medialab thumbnail --text1 "ALGORITM" --text2 "ASOSCHISI" --text3 "AL-XORAZMIY"
```

### 5. Translating Any New Video (Simple 3-Step Workflow)
Medialab is a complete, automated software tool designed to translate and dub **any new video** (vertical Shorts/Reels or widescreen YouTube videos):

```bash
# Step 1: Download or provide video, probe, separate stems & auto-transcribe foreign dialogue
./medialab init data/input/my_new_video.mp4 --speaker donolik_sari

# Step 2: Open data/jobs/my_new_video/manifest.json and insert your Uzbek translation in "text" fields
# (Optional: auto-regenerate subtitle cards anytime: ./medialab auto-subtitles data/jobs/my_new_video/manifest.json)

# Step 3: Run full dubbing & localization
./medialab run data/jobs/my_new_video/manifest.json
```
Master output is guaranteed at: `data/output/video.mp4`.

---

## 🛠️ Unified CLI Command Reference

```bash
./medialab [COMMAND] [OPTIONS]
```

| Command | Usage | Description |
| :--- | :--- | :--- |
| `status` | `./medialab status` | Inspect hardware acceleration, neural models, voice registry, and job statuses. |
| `formats` | `./medialab formats` | Display YouTube (`16:9`/`9:16`) & Instagram (`9:16`/`4:5`/`1:1`) video/cover presets. |
| `download` | `./medialab download <url>` | Download YouTube video in 4K/1080p and optionally initialize job (`--init`). |
| `init` | `./medialab init <video>` | Create job workspace, probe layout, and transcribe dialogue (`--lang`, `--clean-watermark`). |
| `run` | `./medialab run <manifest>` | Execute ADR dubbing with Whisper QC, EBU R128 mastering, and assembly (`--resolution 4k`, `--output`). |
| `studio` | `./medialab studio <storyboard>` | Render React/Remotion motion graphics (`--format youtube\|instagram\|feed\|square`, `--design`, `--sfx`, `--music`, `--captions`). |
| `designs` | `./medialab designs list` | List, initialize (`init`), preview (`preview`), or scaffold the 9 UI/UX design templates. |
| `overlay` | `./medialab overlay auto <video>` | Transcribe video speech and render smart motion graphics + B-Roll (`--broll-dir`, `--music`, `--captions`) over existing video. |
| `concepts` | `./medialab concepts` | List the 12 semantic visual objects (`mind`, `idea`, `money`, `strategy`, etc.) & animations. |
| `sfx` | `./medialab sfx list` | List, scaffold, or test the 7 SFX templates and 14 studio 48kHz WAV packs. |
| `animate` | `./medialab animate <storyboard>` | Render pure-Python animated explainer video from a storyboard JSON (`--format`, `--design`). |
| `subtitles`| `./medialab subtitles export-srt <manifest>` | Export manifest cards or speech segments to `.srt` / `.vtt` subtitle files. |
| `thumbnail`| `./medialab thumbnail` | Generate orientation-matched localized Uzbek thumbnails (`youtube`, `instagram`, `reels`, `feed`, `square`). |
| `video` | `./medialab video <subcmd>` | Pro video editor: `broll`, `jumpcut`, `concat`, `grade`, `speed`, `reframe`, `trim`, `compress`, `upscale-ai`. |
| `audio` | `./medialab audio <subcmd>` | Pro audio tools: `separate`, `transcribe`, `synthesize`, `master`, `enhance`, `fade`. |
| `voices` | `./medialab voices list` | List, add, extract from video, set default, or test studio voice profiles. |
| `probe` | `./medialab probe <video>` | Probe resolution, aspect ratio, frame rate, audio sample rate, and subtitle layout. |
| `transcribe`| `./medialab transcribe <media>` | Transcribe foreign speech with Whisper (`tiny`, `base`, `small`). |
| `remotion` | `./medialab remotion <subcmd>` | MedKit: `icons`, `export <storyboard> --audio <video>`, `render <job> --output … [--draft\|--frames\|--lambda]`, `lambda-deploy`, `publish`. |
| `models` | `./medialab models` | Choose the TTS engine/voice/model (`use`, `voices`, `add-voice`, `test`) and every other model slot (`slots`, `set`, `reset`). |

Global flags for any command: `--tts-engine`, `--tts-voice`, `--tts-model`, `--use-model slot=model`.

### Model Selection: any TTS model, any time (`./medialab models`)

```bash
./medialab models                                  # engines: navoiy (local) | elevenlabs | voicelab
./medialab models use elevenlabs --voice rustamjon # new default (data/config/models.json)
./medialab animate storyboard.json --tts-engine voicelab --tts-voice amir   # one run only
./medialab models test --engine elevenlabs --voice farruh --text "Salom!"
./medialab models set transcriber medium         # any other model slot (STT, aligner, separator, upscaler...)
./medialab run manifest.json --use-model separator=htdemucs_ft   # one run only
```

Every engine goes through the same Uzbek-ASR quality loop; takes are kept per engine and voice.
Projects can pin a model with `"tts_engine"` / `"tts_voice"`. See [docs/MODEL_SELECTION.md](docs/MODEL_SELECTION.md).

### Motion Effects Toolkit (Remotion + Lottie)

`studio/` ships Remotion 4.0.548 with effects (glow, light leaks, blur), Lottie objects, hand-drawn annotations,
self-drawing paths, motion-blur trails and Cyrillic Google fonts (`studio/src/components/FxKit.tsx`, demo
composition `FxShowcase9x16`). Claude Code skills: Remotion plugin, LottieFiles `motion-design`, project
`medialab-video`. See [Recipe 21](docs/CLI_AND_WORKFLOWS.md#recipe-21-viral-motion-effects--objects-remotion-toolkit).

**Remotion MedKit:** `./medialab remotion export|render` renders any resolved explainer storyboard with React
templates (one per scene type, medical art as SVG), keeps the original narration bit-exact and QA-gates the 4K
master. See [Recipe 22](docs/CLI_AND_WORKFLOWS.md#recipe-22-rebuild-an-explainer-in-remotion-with-its-original-voice-remotion) and PROJECT_RULES §14.

```bash
./medialab remotion export <job>/storyboard.json --audio "data/output/<finished video>.mp4" --name <job>
./medialab remotion render <job> --output /tmp/draft.mp4 --draft          # 1080p preview, ~3 min
./medialab remotion render <job> --output "data/output/<title>.mp4" --concurrency 7 \
    --audio-source "data/output/<finished video>.mp4" --cover data/output/thumbnail.jpg   # 4K master, ~12-15 min
./medialab remotion render <job> --lambda ...                              # same, on Remotion Lambda (AWS)
```

Which renderer (PROJECT_RULES Rule 0): **Remotion renders every picture, motion effect and cover**: MedKit
for storyboard films, `FootageExplainer` for voiced footage, studio compositions for Shorts/intros,
`MedThumbnail` for covers. Python never draws a frame: it voices and times the storyboard (TTS, QC, takes),
mixes audio, exports props, muxes and runs the QA gates.

### Multi-Speaker Voice Cloning & Registration (`./medialab voices`)

```bash
# 1. List all available cloned voices
./medialab voices list

# 2. Add a new speaker voice from an audio file (with optional zero-shot transcript)
./medialab voices add --name "Alisher Valiyev" --id alisher --audio /path/to/sample.wav --emotion calm --prompt-text "Assalomu alaykum."

# 3. Extract and register a voice directly from a video file
./medialab voices from-video --video /path/to/interview.mp4 --name "Jasur" --start 12.0 --duration 6.0

# 4. Set default speaker or test synthesize a voice sample
./medialab voices default najot_nur
./medialab voices test najot_nur --text "Assalomu alaykum, bu yangi ovoz sinovi."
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

### 2. Voice Synthesis: pluggable engines

| Engine | Kind | Strength | Cost |
| :--- | :--- | :--- | :--- |
| `navoiy` (default) | local | clones your own voice profiles, offline | free, ~30-40 s/sentence on CPU |
| `elevenlabs` | cloud | fast (4-7 s/sentence), native Uzbek library voices (e.g. Rustamjon) | 1 credit/char (Starter: 30k/month) |
| `voicelab` | cloud | Uzbek-first voices (Amir, Jasur ...) | 1.5 credits/char on `lison-v2` |

Cloud takes made on a free plan carry no commercial rights: re-voice them on a paid plan before monetizing.

The local engine uses Aisha Group's Navoiy-TTS checkpoint built upon CosyVoice2:
* **Authentic Native Uzbek:** Trained on 600 hours of studio-recorded Uzbek speech.
* **Zero-Shot Voice Cloning:** Clones speaker timbre, tone, and pacing from reference audio samples (e.g. Najot Nur).
* **Emotion Modulation:** Supports rich presets (`calm`, `warm`, `happy`, `sad`, `angry`, `whispers`).
* **Linguistic Normalization:** Integrates [`UzbekNormalizer`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/uzbek_normalizer.py) for expanded numerals, dates, acronyms, and Cyrillic transliteration.

---

## 🧪 Testing & Verification

The project includes automated unit and studio contract tests across Python engines and Remotion TSX components:
```bash
# Run the entire Python unit test suite & Remotion TypeScript checks
.venv/bin/pytest -q && (cd studio && npx tsc --noEmit)
```

166 tests (2026-12-06), including `tests/test_remotion_medkit.py` (payload, template/scene-type parity, Cyrillic
fonts, bit-exact audio mux, QA rejection).

---

## 📖 In-Depth Documentation

* [Project Rules & Standards (Mandatory)](PROJECT_RULES.md)
* [Master Developer & AI Agent Manual](docs/DEVELOPER_MANUAL.md)
* [Documentation Index](docs/INDEX.md)
* [Uzbek Dubbing Standards, Phonetics & ADR Sync Guide](docs/UZBEK_DUBBING_STANDARDS_AND_RULES.md)
* [System Architecture & Mathematics](docs/ARCHITECTURE.md)
* [Python API Reference Guide](docs/API_REFERENCE.md)
* [CLI Reference & Production Workflows](docs/CLI_AND_WORKFLOWS.md)
* [Hardware Setup, Apple Silicon & Deployment](docs/INSTALLATION_AND_HARDWARE.md)
* [Troubleshooting, Inpainting & Memory FAQ](docs/TROUBLESHOOTING_AND_FAQ.md)
* [TTS Engines, CosyVoice & Voice Cloning Deep Dive](docs/TTS_AND_VOICE_CLONING.md)
* [Model Selection: any TTS engine / model slot at any time](docs/MODEL_SELECTION.md)
* [Uzbek TTS Ecosystem & Offline Models Benchmark](docs/UZBEK_TTS_MODELS_BENCHMARK.md)
* [CI/CD: GitHub Actions checks, failures & delivery policy](docs/CI_CD.md)

---

## 📜 License
* Codebase: Apache 2.0.
* CosyVoice2 Runtime: Apache 2.0.
* Navoiy-TTS Checkpoint: Open research and commercial use under Aisha Group guidelines.
* Big-LaMa Weights: Apache 2.0 license by Samsung AI / Joseph Catrambone.
