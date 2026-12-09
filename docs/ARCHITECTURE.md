# System Architecture & Technical Design

This document provides a comprehensive technical overview of the architecture, mathematical formulations, and engineering workflows of the **Medialab Super App** for Uzbek voice synthesis, neural inpainting, video composition, and media engineering.

---

## 1. Unified Super App Architecture

Medialab is built on a clean layered architecture:
1. **Interface Layer:** Unified Bash CLI (`./medialab`) and Python SDK facade (`medialab.py`, `import medialab as ml`).
2. **Domain Engine Layer:** Four specialized processing engines (`VideoEngine`, `AudioEngine`, `ImageEngine`, `LinguisticsEngine`).
3. **Renderers (PROJECT_RULES Rule 0):** Remotion is the only picture/motion/cover renderer (MedKit `MedExplainer`, `FootageExplainer`, studio compositions, `MedThumbnail`; §Stage 7). The Python `AnimationEngine` only voices, QCs and times the storyboard; its own picture path and the PIL thumbnail/overlay modules are legacy and frozen.
4. **Core Processing & Neural Pipeline Layer:** Neural networks and broadcast DSP algorithms (Big-LaMa, Meta Demucs, Navoiy-TTS CosyVoice2 or cloud ElevenLabs/VoiceLab, OpenAI Whisper, Uzbek ASR judge, Real-ESRGAN, Pillow, FFmpeg EBU R128). No model is hard-wired: each is resolved through the model registry / model slots (§1.1).

```mermaid
flowchart TD
    subgraph UI_SDK["1. Unified Interface Layer"]
        CLI["medialab (Root CLI Executable)"]
        SDK["medialab.py (Python SDK Facade: ml.*)"]
    end

    subgraph ENGINES["2. Super App Domain Engines"]
        VE["VideoEngine (ml.video)<br/>probe, trim, extract_audio, compress, inpaint, dub"]
        AE["AudioEngine (ml.audio)<br/>separate, transcribe, synthesize, master, trim_silence"]
        IE["ImageEngine (ml.image)<br/>thumbnail, optimize, crop_social"]
        LE["LinguisticsEngine (ml.linguistics)<br/>normalize, apply_orthoepy, export_srt, export_vtt"]
    end

    subgraph PIPELINE["3. Deep Neural & Broadcast DSP Layer"]
        LAMA["Big-LaMa (TorchScript on MPS)<br/>1:1 Native Resolution Inpainting"]
        DEMUCS["Meta Demucs (htdemucs)<br/>Vocal & Instrumental Separation"]
        NAVOIY["Navoiy-TTS (CosyVoice2 0.5B + 600h)<br/>Zero-Shot Uzbek Voice Cloning"]
        WHISPER["OpenAI Whisper (tiny/base)<br/>Transcription & Automated QC Loop"]
        MIXER["AudioMixer (FFmpeg EBU R128)<br/>Dynamic Sidechain Ducking (-14 LUFS)"]
        BUILDER["VideoBuilder (Apple Silicon VideoToolbox)<br/>Hardware H.264 Remuxing"]
        MEDKIT["Remotion MedKit (React templates)<br/>local Chrome or Remotion Lambda (AWS)"]
    end

    subgraph OUTPUT["4. Single Master Production Output"]
        OUT_VID["data/output/video.mp4 or owner-titled master (4K)"]
        OUT_THUMB["data/output/thumbnail.jpg (cover art)"]
    end

    CLI --> ENGINES
    SDK --> ENGINES
    VE --> LAMA
    VE --> BUILDER
    AE --> DEMUCS
    AE --> NAVOIY
    AE --> WHISPER
    AE --> MIXER
    LE --> NAVOIY
    CLI --> MEDKIT
    MEDKIT --> OUTPUT
    ENGINES --> OUTPUT
```

---

## 1.1 Model-Agnostic TTS Layer

No pipeline names a speech model. `VideoEngine`/`AudioEngine`, the dubbing pipeline, the animation
engine, Remotion Studio, design previews and video overlays all call `create_tts_engine()`; the
registry resolves the engine (argument → `--tts-engine`/env → project `tts_engine` →
`data/config/models.json` → `navoiy`) and its voice/model. Details: [MODEL_SELECTION.md](MODEL_SELECTION.md).

```mermaid
flowchart LR
    P["Pipelines (run, animate, studio, overlay, audio synthesize)"] --> R["src/tts/registry.py<br/>create_tts_engine()"]
    S["data/config/models.json<br/>--tts-engine / MEDIALAB_TTS_*<br/>project tts_engine"] --> R
    R --> N["navoiy (local CosyVoice2 clone)"]
    R --> E["elevenlabs (eleven_v4)"]
    R --> V["voicelab (lison-v2)"]
    E --> Q["CloudTTSEngine QC loop<br/>Uzbek ASR, tempo, credits"]
    V --> Q
    N --> QN["Navoiy best-of-N QC"]
    Q --> T["audio/tts_<engine>_<voice>/*.wav + .qc.json"]
    QN --> TN["audio/navoiy/*.wav + .qc.json"]
```

## 2. High-Level Streaming Localization Pipeline

The pipeline is structured as an automated, five-stage streaming architecture designed to take foreign video content (such as vertical Reels, Shorts, and TikToks or horizontal YouTube videos) and produce broadcast-quality localized video with native Uzbek speech, original instrumental music preservation, and crisp subtitle card overlays.

```mermaid
flowchart TD
    A["Raw Input Video (data/input/video.MP4)"] --> W["Stage 0: Neural Watermark Inpainter (Big-LaMa on MPS)"]
    W --> W1["Clean Visual Master (data/input/video_clean.mp4)"]
    
    A --> B["Stage 1: Stem Separation (Demucs htdemucs)"]
    B --> C1["Clean Instrumental Stem (no_vocals.wav)"]
    B --> C2["Isolated Vocal Stem (vocals.wav)"]
    C2 --> D["Speaker Reference Slice (ref_speaker.wav)"]
    
    E["Uzbek Script & Subtitles (src/config.py)"] --> NORM["Uzbek Linguistic Normalizer (src/uzbek_normalizer.py)"]
    NORM --> F["Stage 2: Speech Generation (src/tts/)"]
    D -.-> F
    F --> G["CosyVoice2 / Navoiy-TTS (Voice Cloner)"]
    
    G --> H["Synthesized Speech (Navoiy Segments)"]
    
    E --> I["Stage 3: Subtitle Card Renderer (Pillow)"]
    I --> J["Rendered High-Contrast Cards (card_*.png)"]
    
    H --> K["Stage 4: Audio Mixing & Assembly (FFmpeg)"]
    C1 --> K
    K --> L["Master Audio Track (uzbek_final_audio.wav)"]
    
    W1 --> M["Stage 5: Hardware Video Builder (VideoToolbox / NVENC)"]
    L --> M
    J --> M
    M --> N["Single Master Localized Video (data/output/video.mp4)"]
```

---

## 2. Pipeline Execution Stages

### Stage 0: Neural Watermark & Text Inpainting ([`src/ai_inpaint.py`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/ai_inpaint.py))
* **Class:** [`AIWatermarkRemover`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/ai_inpaint.py)
* **Model:** Big-LaMa (`JosephCatrambone/big-lama-torchscript`, `lama.pt`) Large Mask Inpainting using Fast Fourier Convolutions (FFC).
* **Hardware Acceleration:** Native PyTorch Metal Performance Shaders (`mps`) on Apple Silicon.

#### 1. 1:1 Native Resolution Window (Zero Downscale Blur)
Early inpainting attempts downsampled video crops (e.g. $1080 \times 540 \to 512 \times 512$) and upscaled them back, causing massive horizontal blur and loss of high-frequency textures. The current pipeline processes the exact target area at 1:1 pixel scale:
* Crop Box: $(x_0=156, y_0=95)$ to $(x_1=924, y_1=255)$ on a $1080 \times 1920$ canvas.
* Dimensions: $W = 768\text{ px}$ (divisible by 64), $H = 160\text{ px}$ (divisible by 32).
* Result: Exactly 0% scaling blur; the underlying background resolution is fully preserved.

#### 2. Tight Dilated Character Mask
Instead of blanking out a giant bounding box ($750 \times 120\text{ px}$) that forces the neural network to hallucinate random textures on each frame, the engine utilizes a pixel-accurate character mask:
* Character Mask Coverage: **27.9% of the crop** ($34,296\text{ px}$).
* Untouched Native Context: **72.1% of the crop** ($88,584\text{ px}$) remains original video pixels.
* 4-Iteration Morphological Dilation: Ensures that anti-aliasing stroke edges, font outlines, and compression halos are fully enveloped.

#### 3. Gaussian Alpha Feathering
To eliminate hard boundary seams where inpainted pixels meet original video pixels, an alpha mask is precomputed using a Gaussian blur kernel ($\sigma = 1.5\text{ px}$):
$$\mathbf{I}_{\text{blended}} = (1.0 - \alpha) \odot \mathbf{I}_{\text{raw}} + \alpha \odot \mathbf{H}_t$$
where $\alpha \in [0.0, 1.0]^{H \times W \times 1}$ and $\odot$ denotes element-wise multiplication.

#### 4. Motion-Adaptive Temporal Filtering (Zero Flickering & Zero Ghosting)
To prevent frame-to-frame shimmer without dragging ghost trails of past colors across moving scenes (such as camera pans or moving trees):
* **Context Difference Metric:** Measured only on the unmasked surrounding pixels $\mathcal{M}^c$:
  $$\Delta_{\text{context}} = \frac{1}{|\mathcal{M}^c|} \sum_{(x,y) \in \mathcal{M}^c} |\mathbf{I}_t(x,y) - \mathbf{I}_{t-1}(x,y)|$$
* **Scene Cut Detection:** Known hard cut boundaries $\mathcal{K} = \{219, 455, 686\}$ at 30 fps (corresponding to $t \approx 7.30\text{s}, 15.17\text{s}, 22.87\text{s}$).
* **Adaptive Weight Formulation:**
  $$\gamma = \begin{cases} 
  1.0 & \text{if } t \in \mathcal{K} \lor \Delta_{\text{context}} \ge 2.0 \lor \mathbf{H}_{t-1} \text{ is None (Instant tracking)} \\ 
  0.85 & \text{if } \Delta_{\text{context}} < 2.0 \text{ (Subtle sensor noise stabilizer)} 
  \end{cases}$$
  $$\mathbf{H}_t = (1.0 - \gamma) \cdot \mathbf{H}_{t-1} + \gamma \cdot \mathbf{P}_t$$
  where $\mathbf{P}_t$ is Big-LaMa's prediction on frame $t$.

#### 5. Streaming Memory Footprint
By piping raw uncompressed frames through `ffmpeg rawvideo` (`stdin` and `stdout`), memory usage is capped at **~1.5 GB RAM**, completely preventing Out-Of-Memory crashes on 8 GB M1/M2 Macs.

---

### Stage 1: Stem Separation & Voice Profiling ([`src/vocal_separator.py`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/vocal_separator.py))
* **Class:** [`VocalSeparator`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/vocal_separator.py)
* **Model:** Meta Demucs Hybrid Transformer (`htdemucs` bag of 4 models).
* **Workflow:**
  1. Extract uncompressed audio from video container (`pcm_s16le`, 44.1 kHz stereo).
  2. Perform deep source separation into 4 sub-bands: drums, bass, other, and vocals.
  3. Recombine drums, bass, and other into a single clean instrumental background score (`no_vocals.wav`).
  4. Save dry vocal stems (`vocals.wav`).
  5. Slice a high-SNR reference window ($t \in [12.5, 18.5]\text{s}$) to extract speaker timbre for zero-shot cloning (`ref_speaker.wav`).

---

### Stage 2: Linguistic Normalization & Speech Synthesis

#### 1. Uzbek Linguistic & Phonetic Normalizer ([`src/uzbek_normalizer.py`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/uzbek_normalizer.py))
Before text enters speech synthesis, it passes through [`UzbekNormalizer`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/uzbek_normalizer.py):
* **Apostrophe Canonicalization:** Harmonizes all typographic variations (`‘`, `’`, `'`, `ʻ`, `ʼ`) for `o‘` and `g‘`.
* **Number & Numeral Expansion:** Expands digits, years, ordinals, percentages, and currencies into natural spoken Uzbek words.
* **Dialectal Pronunciation Protection:** Enforces standard phonetic orthography (e.g. `halovat` instead of mispronounced `halavat`).
* **Artifact Suppression:** Strips trailing laughter tokens, chuckles, and audible breathing noises ("ih" sounds) from generated audio.

#### 2. Speech Synthesis Engine ([`src/tts/`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/tts))
* **Engine selection:** Step 2 calls `create_tts_engine(tts_engine, voice=..., project_engine=manifest.tts_engine)`; the engine is `navoiy` (default), `elevenlabs` or `voicelab` ([MODEL_SELECTION.md](MODEL_SELECTION.md)). Takes go to `audio/navoiy/` or `audio/tts_<engine>_<voice>/`.
* **Cloud engines ([`src/tts/base.py`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/tts/base.py) `CloudTTSEngine`):** best-of-3 takes judged by the Uzbek ASR, tolerated sentence-end breaths, one even tempo (WSOLA), neighbour-sentence context, credit budget with a reserve so no scene is left unvoiced, a `.qc.json` report per segment.
* **Navoiy-TTS / CosyVoice2 ([`src/tts/navoiy_engine.py`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/tts/navoiy_engine.py)):**
  * Architecture: Qwen 0.5B LLM + Conditional Flow Matching (`flow.pt`) + HiFT 24kHz vocoder (`hift.pt`).
  * Capabilities: Zero-shot voice cloning from reference audio clips, 10 emotion modulation presets (`calm`, `warm`, `happy`, `sad`, etc.).
  * Checkpoint: Aisha Group 600h fine-tuned Uzbek model (`emotion_600h_joint.pt`).

#### 3. Visual Scene-Locked Timeline Synchronization & Automated Whisper QC
* **Visual Scene Anchor Locking:** In full video dubbing mode, speech segments are anchored directly to their scene cut timestamps (`seg.start`). Instead of allowing early segments to push subsequent segments into cumulative drift (lag), each scene begins exactly on its visual keyframe.
* **Dramaturgic Syllable/Time-Matched Adaptation:** To prevent unnatural speedup, translations are adapted concisely so that their syllable count fits the scene window naturally at standard 1.0x human speaking speed.
* **Automated Uzbek ASR Quality Control (QC):** Every synthesized segment is scored by the Uzbek-native ASR `navai-uz/whisper-small-uzbek` (CER, missing words, odd pauses, slot overflow) before timeline insertion; vanilla Whisper is used only for word timestamps and foreign-glyph checks (PROJECT_RULES Rule 6).
* **Engines:** local Navoiy-TTS (Aisha Group 600h checkpoint) or the cloud engines ElevenLabs / VoiceLab, all behind the same QC gate; `edge-tts` remains prohibited.

---

### Stage 3: Subtitle Card Plate Generation & Subtitle Modes ([`src/subtitle_cards.py`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/subtitle_cards.py))
* **Class:** [`SubtitleCardRenderer`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/subtitle_cards.py)
* **Rendering Engine:** Pillow (PIL) RGBA drawing context.
* **Pure Dubbed Mode (Default):** In production dubbing mode, subtitle cards are omitted (zero burned-in subtitles) to deliver clean, unencumbered broadcast visuals with native audio.
* **Subtitle Overlay Mode (Optional):** When requested by user, high-contrast rounded cards are composited with:
  * Canvas: $1080 \times 1920$ vertical canvas or $1920 \times 1080$ widescreen.
  * Placement: Golden ratio lower-third placement.
  * Permanent Blank Base Mask Plate (`blank_card.png`): Completely seals underlying video text.

---

### Stage 4: Timeline Assembly, Broadcast Vocal Mastering & Ducking ([`src/audio_mixer.py`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/audio_mixer.py))
* **Class:** [`AudioMixer`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/audio_mixer.py)
* **Sequential Speech Segment Alignment (`assemble_vocal_track`):**
  Places 12 synthesized segments sequentially with dynamic RMS leveling (`target_rms_db = -18.5 dB`) and artifact rejection filters, preserving natural conversational pauses between phrases.
* **8-Stage Broadcast Studio Vocal Mastering Chain:**
  1. **High-Pass Filter at 75 Hz:** Eliminates subsonic rumble and pops without affecting vocal body.
  2. **Warmth & Chest Resonance (220 Hz, +2.6 dB):** Imparts rich, confident, human vocal warmth (*shirali inson ovozi*).
  3. **De-Mud Clarification (480 Hz, -2.0 dB):** Removes hollow/boxy nasal frequencies.
  4. **Presence & Articulation Boost (3400 Hz, +3.2 dB):** Enhances consonant intelligibility (*jarangdorlik*).
  5. **Air & Brilliance Shelf (10.5 kHz, +2.5 dB):** Adds studio condenser mic sparkle.
  6. **Harmonic Exciter:** Synthesizes musical upper harmonics (`drive=2.0, freq=3200Hz`).
  7. **Optical Compressor:** Broadcast leveling (`threshold=-18dB, ratio=3.2:1, attack=12ms, release=120ms`).
  8. **True-Peak Limiter:** Caps peaks at `-0.8 dBTP` to prevent DAC inter-sample distortion.
* **Dynamic Sidechain Ducking & EBU R128 Loudness Normalization:**
  Uses `sidechaincompress` to dynamically attenuate the background instrumental score when dialogue is present, mastered to `-14.0 LUFS` integrated loudness.

---

### Stage 5: Hardware-Accelerated Video Composition ([`src/video_builder.py`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/video_builder.py))
* **Class:** [`VideoBuilder`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/video_builder.py)
* **Hardware Video Codec:**
  * macOS: Apple Silicon hardware encoder `h264_videotoolbox` targeting 9000 kbps bitrate.
  * Linux/CUDA: NVIDIA NVENC `h264_nvenc` with fallback to software `libx264`.
* **Permanent Blank Card Underlay Layer:**
  `blank_card.png` is placed at `overlay=131:972:enable='between(t,0,99999)'` behind all subtitle cards. This guarantees that **0% of underlying English subtitle text** is ever visible during card transitions, video starts, or final frames.
* **Smooth Video Retiming (`setpts`):**
  When synthesized Uzbek speech runs longer than the original video duration, VideoBuilder retimes video playback smoothly (`setpts=ratio*PTS`), ensuring the background video motion never freezes at the end.
* **17 Synchronized Subtitle Cards:**
  17 transparent subtitle card PNGs (`card_0.png` through `card_16.png`) are keyed sequentially across the timeline with sub-frame accuracy.
* **Single Output File Enforcement:**
  Prunes any intermediate or redundant `.mp4` files, guaranteeing strictly **one master localized video**: `data/output/video.mp4` (+ `thumbnail.jpg`).

---

### Stage 6: Remotion Motion Studio, Semantic Objects, Overlays & SFX Templates ([`src/animation/`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/animation/), [`studio/`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/studio/))
* **UI/UX Design Templates ([`src/animation/designs.py`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/animation/designs.py), [`studio/src/themes.ts`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/studio/src/themes.ts)):**
  9 cohesive design systems (`tech_neon`, `editorial_gold`, `corporate_clean`, `viral_kinetic`, `apple_keynote`, `emerald_heritage`, `editorial_white`, `brand_story`, `crimson_collage`) paired across Python storyboards, Backdrop SVGs (`BrandEditorialFrame`, `CollagePinboardFrame`, `RedPushpin`), and React spring scenes.
* **Canonical YouTube & Instagram Formats ([`src/platforms.py`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/platforms.py), [`studio/src/Root.tsx`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/studio/src/Root.tsx)):**
  Unifies 4 platform presets (`youtube` 16:9 `1920x1080` / 4K `3840x2160`, `instagram` / `reels` / `shorts` 9:16 `1080x1920` / 4K `2160x3840`, `feed` 4:5 `1080x1350`, `square` 1:1 `1080x1080`) with orientation-matched cover stills (`ViralThumbnail4K`, `ViralThumbnail9x16`, `ViralThumbnail4x5`, `ViralThumbnail1x1`) and 9:16 mobile safe zones.
* **Video-to-Motion Overlay Pipeline ([`src/animation/video_overlay.py`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/animation/video_overlay.py)):**
  Transcribes source video via Whisper (`TranscriptMotionAnalyzer`), auto-detects aspect ratio, and composites `hud`, `split`, `cutaway`, or `clean` Remotion layers over `<OffthreadVideo>` with original or Navoiy-TTS dubbed audio.
* **Semantic Visual Object Engine ([`src/animation/semantic_objects.py`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/animation/semantic_objects.py), [`SemanticObjectSvg.tsx`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/studio/src/components/SemanticObjectSvg.tsx)):**
  Maps spoken Uzbek/English concepts (`mind`, `idea`, `money`, `growth`, `strategy`, `audience`, `time`, `problem`, `success`, `camera_media`, `security`, `rocket_launch`) into custom stroke-drawn & spring-animated 2D SVGs across both `ConceptScene` and `VideoOverlayHud`.
* **SFX Effect Templates & 48kHz Packs ([`src/animation/sfx.py`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/animation/sfx.py), [`src/animation/sfx_templates.py`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/animation/sfx_templates.py), [`src/animation/sfx_choreography.py`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/animation/sfx_choreography.py)):**
  14 procedural 48kHz stereo sound effects grouped into 7 templates (`collage_studio`, `brand_cinema`, `editorial_minimal`, `cyber_hud`, `documentary_warm`, `viral_punch`, `silent`) with custom `.wav` override directories inside `templates/sfx/`.

---

### Stage 7: Remotion MedKit, a second renderer for explainer storyboards ([`src/animation/remotion_medkit.py`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/animation/remotion_medkit.py), [`studio/src/medkit/`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/studio/src/medkit/))

```text
resolved storyboard.json ──► remotion export ──► studio/public/jobs/<job>/props.json  (scenes, start/end, at, accents, icon_src)
finished video.mp4 ───────► (ffmpeg -c:a copy) ─► studio/public/jobs/<job>/audio.m4a   (narration, bit-exact)
Python icon library ──────► remotion icons ───► studio/public/medkit/icons/*.png
                                   │
                                   ▼
          Remotion "MedExplainer" (React, frame-driven) ── npx remotion render --muted --scale=2
          (local Chrome, or Remotion Lambda: picture only, props.audio = null)
                                   │
                                   ▼
          mux_audio (-c:v copy -c:a copy, no -shortest) ──► *.qa_pending.mp4
                                   │
                                   ▼
          publish(): flicker audit · freeze >= 4 s · audio MD5 == source ──► cover art ──► final (or *.REJECTED.mp4)
```

* **Composition `MedExplainer`** (`MedExplainer.tsx`): `calculateMetadata` loads `propsFile` (Studio) or takes inline props (render); each scene is a `<Sequence>` at its narration `start`/`end`; `SceneClock` gives templates scene progress, so every `at` cue lands on the spoken word. Laid out at 1920×1080, rendered `--scale=2` for 4K.
* **Templates** (`scenes/templates.tsx`): `illustrated`, `grid`, `flowchart`, `comparison`, `timeline`, `stat_chart`, `outro`; registry `TEMPLATES` must equal `SUPPORTED_SCENES` (tested).
* **Hero art** (`art/heroes.tsx`): `anatomy`, `prostate_section` (`holep` / `turp`), `morcellation`, SVG in the same 0..100 space as `illustrations.py`, with outline draw-in.
* **Motion identity** (`ui/kit.tsx`): `EASE` = cubic-bezier(0.2,0,0,1), QUICK/STANDARD/SLOW = 0.25/0.45/1.2 s, `useReveal` (card then content), `useFocus` + `FocusTitle` (narrator focus, hand-drawn underline), heading highlight (`visual.emphasis`), `Backdrop` (noise drift, dot grid, frame-offset copy for clip transitions), 2.5 % push-in per scene.
* **Transitions** (`SceneFrame`): by incoming scene type, `push` / `rise` (dip crossfade) / `split` / `iris` (own backdrop under the clip); light-leak overlay at every cut.
* **Assets:** `theme.ts` (corporate_clean palette + art palette, Nunito/Inter with `cyrillic-ext`), Lottie objects from creator-mcp in `public/lottie/`.
* **Remotion Lambda (optional):** `deploy_lambda_site()` uploads the bundle without `public/jobs/`; `render_job_lambda()` splits frames under the account concurrency limit (`--max-lambdas`, 9 for a new account) and muxes the audio locally. Region `eu-central-1`, function `remotion-render-4-0-548-mem3008mb-disk10240mb-900sec`, site `medialab-medkit`; credentials from `aws login` via `AWS_PROFILE=default`.

---

## 3. Directory Layout & Artifact Registry

```text
medialab/
├── data/
│   ├── input/
│   │   ├── video.MP4                      # Original source video
│   │   └── video_clean.mp4                # AI-inpainted clean visual master
│   ├── output/
│   │   ├── video.mp4                      # Master of a dubbing run (when present)
│   │   ├── <owner title>.mp4              # Owner-kept finished films, e.g. "Prostata adenomasini lazer bilan davolash — HoLEP.mp4"
│   │   └── thumbnail.jpg                  # Cover art (also embedded in the MP4s)
│   ├── audio/
│   │   ├── stems/                         # Demucs extracted stems (no_vocals.wav, vocals.wav, ref_speaker.wav)
│   │   ├── navoiy/                        # 12 synthesized speech segment WAV files
│   │   └── mixed/                         # Assembled master tracks (uzbek_vocals.wav, uzbek_final_audio.wav)
│   ├── subtitle_cards/                    # 17 rendered subtitle plates + blank_card.png base plate
│   └── voices/                            # 3 registered studio cloned voice profiles
│       ├── voices.json                    # Central catalog of all registered speakers
│       ├── donolik_sari/reference.wav     # Default narrator voice (7.60s, 24kHz)
│       ├── najot_nur/reference.wav        # Najot Nur voice (6.90s, 24kHz)
│       └── nurli_media/reference.wav      # Nurli Media voice (6.93s, 24kHz)
├── templates/                         # Standardized manifests, UI/UX designs & SFX packs
│   ├── job_manifest.template.json     # Universal manifest schema
│   ├── designs/                       # 9 starter storyboards + 16:9 / 9:16 preview MP4/JPG files
│   ├── sfx/                           # catalog.json, core_pack/ (14 WAVs) + 7 template directories
│   ├── example_vertical_9x16.json     # Example manifest for 9:16 Shorts/Reels
│   └── example_horizontal_16x9.json   # Example manifest for 16:9 YouTube videos
├── studio/                            # React + Remotion compositions (`16:9`, `9:16`, `4:5`, `1:1`)
│   ├── src/medkit/                    # MedKit: MedExplainer.tsx, theme.ts, util.ts, types.ts, ui/kit.tsx, art/heroes.tsx, scenes/templates.tsx
│   ├── src/components/FxKit.tsx       # Lottie, light leak, DrawPath, NoiseDrift, hand-drawn annotations
│   └── public/                        # medkit/icons (PNG), lottie/ (JSON), jobs/<job>/props.json (+ git-ignored audio)
├── src/
│   ├── assets/
│   │   └── watermark_mask.png             # Dilated character-level mask (27.9% coverage)
│   ├── ai_inpaint.py                      # Big-LaMa neural video watermark/text inpainter
│   ├── platforms.py                       # Canonical YouTube & Instagram format specs
│   ├── uzbek_normalizer.py                # Uzbek linguistic, phonetic & laughter cleaner
│   ├── speaker_manager.py                 # Multi-speaker voice profile registry (3 voices)
│   ├── vocal_separator.py                 # Demucs vocal separation wrapper
│   ├── subtitle_cards.py                  # Responsive subtitle card plate renderer
│   ├── video_analyzer.py                  # Video stream inspection & dynamic layout
│   ├── transcriber.py                     # Automated Whisper speech transcription engine
│   ├── manifest.py                        # Job & translation manifest data models
│   ├── audio_mixer.py                     # 8-stage broadcast mastering & dynamic sidechain ducking
│   ├── video_builder.py                   # Hardware-accelerated VideoToolbox compositor
│   ├── animation/                         # Designs, overlays, semantic objects, SFX templates & Remotion bridge
│   │   └── remotion_medkit.py             # MedKit bridge: icons, export, render (local/Lambda), mux, QA publish
│   ├── config.py                          # Central timings, coordinates & script definitions
│   ├── model_settings.py                  # Model choices (data/config/models.json) + model slots
│   ├── uzbek_asr.py                       # Uzbek-native ASR judge for TTS QC
│   ├── tts/                               # Pluggable TTS engines package
│   │   ├── __init__.py                    # Package exports (create_tts_engine, engines)
│   │   ├── registry.py                    # Engine registry: engine/voice/model resolution, takes folders
│   │   ├── base.py                        # TTSBackend contract + CloudTTSEngine QC loop
│   │   ├── navoiy_engine.py               # CosyVoice2 / Navoiy-TTS voice cloner (local)
│   │   ├── elevenlabs_engine.py           # ElevenLabs eleven_v4 (cloud)
│   │   └── voicelab_engine.py             # VoiceLab.uz lison-v2 (cloud)
│   ├── cli.py                             # Unified Medialab CLI entrypoint
│   └── pipeline.py                        # Multi-video orchestrator
├── tests/                                 # Automated test suite (166 unit & integration tests passing, incl. test_remotion_medkit.py)
└── docs/                                  # Technical documentation suite
```
