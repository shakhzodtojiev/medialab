# System Architecture & Technical Design

This document provides a comprehensive technical overview of the architecture, mathematical formulations, and engineering workflows of the **medialab Super App** for Uzbek voice synthesis, neural inpainting, video composition, and media engineering.

---

## 1. Unified Super App Architecture

medialab is built on a clean layered architecture:
1. **Interface Layer:** Unified CLI (`./medialab`, `src/cli/`: `app.py` parser + `commands/` per area) and Python SDK (`src/sdk.py`, `from src import sdk as ml`).
2. **Domain Engine Layer:** Four specialized processing engines (`VideoEngine`, `AudioEngine`, `ImageEngine`, `LinguisticsEngine`).
3. **Renderers:** Remotion is the only picture/motion/cover renderer: the 7 viral Shorts templates (`studio/src/viral/`, Stage 6), `DocFilm` and MedKit (`MedExplainer`, `ClinicCard`, `MedThumbnail`, `MedIcons`; Stage 7), dubbing covers and subtitle plates (`DubCover`, `SubtitleCard`; Stage 3, `src/remotion/`). Python voices, times, mixes, exports props and QA-checks.
4. **Core Processing & Neural Pipeline Layer:** Neural networks and broadcast DSP algorithms (Big-LaMa, Meta Demucs, Navoiy-TTS CosyVoice2 or cloud ElevenLabs/VoiceLab, OpenAI Whisper, Uzbek ASR judge, Real-ESRGAN, Pillow, FFmpeg EBU R128). No model is hard-wired: each is resolved through the model registry / model slots (§1.1).

```mermaid
flowchart TD
    subgraph UI_SDK["1. Unified Interface Layer"]
        CLI["medialab (Root CLI Executable)"]
        SDK["src/sdk.py (Python SDK: ml.*)"]
    end

    subgraph ENGINES["2. Super App Domain Engines"]
        VE["VideoEngine (ml.video)<br/>probe, trim, extract_audio, compress, inpaint, dub"]
        AE["AudioEngine (ml.audio)<br/>separate, transcribe, synthesize, master, trim_silence"]
        IE["ImageEngine (ml.image)<br/>optimize, crop_social, upscale; covers via Remotion"]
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
        OUT_VID["~/Downloads/medialab/video.mp4 (dubbing) or ~/Downloads/medialab/TITLE/TITLE.mp4 (film, 4K)"]
        OUT_THUMB["cover JPG beside each master (also embedded)"]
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
    P["Pipelines (run, docfilm voice, audio synthesize)"] --> R["src/voice/tts/registry.py<br/>create_tts_engine()"]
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
    
    E["Uzbek Script & Subtitles (src/core/config.py)"] --> NORM["Uzbek Linguistic Normalizer (src/voice/uzbek_normalizer.py)"]
    NORM --> F["Stage 2: Speech Generation (src/voice/tts/)"]
    D -.-> F
    F --> G["CosyVoice2 / Navoiy-TTS (Voice Cloner)"]
    
    G --> H["Synthesized Speech (Navoiy Segments)"]
    
    E --> I["Stage 3: Subtitle plates (Remotion SubtitleCard)"]
    I --> J["Rendered High-Contrast Cards (card_*.png)"]
    
    H --> K["Stage 4: Audio Mixing & Assembly (FFmpeg)"]
    C1 --> K
    K --> L["Master Audio Track (uzbek_final_audio.wav)"]
    
    W1 --> M["Stage 5: Hardware Video Builder (VideoToolbox / NVENC)"]
    L --> M
    J --> M
    M --> N["Single Master Localized Video (~/Downloads/medialab/video.mp4)"]
```

---

## 2. Pipeline Execution Stages

### Stage 0: Neural Watermark & Text Inpainting ([`src/media/ai_inpaint.py`](../src/media/ai_inpaint.py))
* **Class:** [`AIWatermarkRemover`](../src/media/ai_inpaint.py)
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

### Stage 1: Stem Separation & Voice Profiling ([`src/audio/vocal_separator.py`](../src/audio/vocal_separator.py))
* **Class:** [`VocalSeparator`](../src/audio/vocal_separator.py)
* **Model:** Meta Demucs Hybrid Transformer (`htdemucs` bag of 4 models).
* **Workflow:**
  1. Extract uncompressed audio from video container (`pcm_s16le`, 44.1 kHz stereo).
  2. Perform deep source separation into 4 sub-bands: drums, bass, other, and vocals.
  3. Recombine drums, bass, and other into a single clean instrumental background score (`no_vocals.wav`).
  4. Save dry vocal stems (`vocals.wav`).
  5. Slice a high-SNR reference window ($t \in [12.5, 18.5]\text{s}$) to extract speaker timbre for zero-shot cloning (`ref_speaker.wav`).

---

### Stage 2: Linguistic Normalization & Speech Synthesis

#### 1. Uzbek Linguistic & Phonetic Normalizer ([`src/voice/uzbek_normalizer.py`](../src/voice/uzbek_normalizer.py))
Before text enters speech synthesis, it passes through [`UzbekNormalizer`](../src/voice/uzbek_normalizer.py):
* **Apostrophe Canonicalization:** Harmonizes all typographic variations (`‘`, `’`, `'`, `ʻ`, `ʼ`) for `o‘` and `g‘`.
* **Number & Numeral Expansion:** Expands digits, years, ordinals, percentages, and currencies into natural spoken Uzbek words.
* **Dialectal Pronunciation Protection:** Enforces standard phonetic orthography (e.g. `halovat` instead of mispronounced `halavat`).
* **Artifact Suppression:** Strips trailing laughter tokens, chuckles, and audible breathing noises ("ih" sounds) from generated audio.

#### 2. Speech Synthesis Engine ([`src/voice/tts/`](../src/voice/tts))
* **Engine selection:** Step 2 calls `create_tts_engine(tts_engine, voice=..., project_engine=manifest.tts_engine)`; the engine is `navoiy` (default), `elevenlabs` or `voicelab` ([MODEL_SELECTION.md](MODEL_SELECTION.md)). Takes go to `audio/navoiy/` or `audio/tts_<engine>_<voice>/`.
* **Cloud engines ([`src/voice/tts/base.py`](../src/voice/tts/base.py) `CloudTTSEngine`):** best-of-3 takes judged by the Uzbek ASR, tolerated sentence-end breaths, one even tempo (WSOLA), neighbour-sentence context, credit budget with a reserve so no scene is left unvoiced, a `.qc.json` report per segment.
* **Navoiy-TTS / CosyVoice2 ([`src/voice/tts/navoiy_engine.py`](../src/voice/tts/navoiy_engine.py)):**
  * Architecture: Qwen 0.5B LLM + Conditional Flow Matching (`flow.pt`) + HiFT 24kHz vocoder (`hift.pt`).
  * Capabilities: Zero-shot voice cloning from reference audio clips, 10 emotion modulation presets (`calm`, `warm`, `happy`, `sad`, etc.).
  * Checkpoint: Aisha Group 600h fine-tuned Uzbek model (`emotion_600h_joint.pt`).
  * Voice match ([`src/voice/voice_match.py`](../src/voice/voice_match.py)): each local voice has `data/voices/<id>/match.json`, a matching-EQ curve that gives every take the real speaker's tone balance (chest resonance, presence), plus a pause cap. Takes keep the model's own pace (`match_pace` is opt-in). Among equally intelligible takes, the CAM++ speaker similarity picks the one closest to the real speaker. Disable with `MEDIALAB_VOICE_MATCH=0`.
  * Rejected by ear (do not retry): pitch-shifting the vocoder F0 toward the speaker and fine-tuning the flow decoder (SFT) on the reference. Both looked fine on metrics but sounded broken or slurred.

#### 3. Visual Scene-Locked Timeline Synchronization & Automated Whisper QC
* **Visual Scene Anchor Locking:** In full video dubbing mode, speech segments are anchored directly to their scene cut timestamps (`seg.start`). Instead of allowing early segments to push subsequent segments into cumulative drift (lag), each scene begins exactly on its visual keyframe.
* **Dramaturgic Syllable/Time-Matched Adaptation:** To prevent unnatural speedup, translations are adapted concisely so that their syllable count fits the scene window naturally at standard 1.0x human speaking speed.
* **Automated Uzbek ASR Quality Control (QC):** Every synthesized segment is scored by the Uzbek-native ASR `navai-uz/whisper-small-uzbek` (CER, missing words, odd pauses, slot overflow) before timeline insertion; vanilla Whisper is used only for word timestamps and foreign-glyph checks.
* **Engines:** local Navoiy-TTS (Aisha Group 600h checkpoint) or the cloud engines ElevenLabs / VoiceLab, all behind the same QC gate; `edge-tts` remains prohibited.
* **Clinic videos** (DocFilm, Shorts, MedKit) use only ElevenLabs `eleven_v4` with voice Farruh, voiced last after the silent cut is approved; the local cloned voices serve dubbing.

---

### Stage 3: Subtitle Plates in Remotion ([`src/remotion/subtitles.py`](../src/remotion/subtitles.py), Still `SubtitleCard`)
* **Pure Dubbed Mode (Default):** no burned-in subtitles; clean visuals with native audio.
* **Subtitle Overlay Mode (`--burn-subtitles`):** each card is rendered by Remotion as a transparent PNG (`studio/src/dubbing/SubtitleCard.tsx`, Montserrat, auto-fitted lines, Cyrillic incl. ў қ ғ ҳ), all in one bundle (`studio/scripts/render-stills.mjs`); ffmpeg lays them over the video at their times.
* **Permanent blank base plate (`blank_card.png`):** a card without text seals the original video's subtitles from t = 0.

---

### Stage 4: Timeline Assembly, Broadcast Vocal Mastering & Ducking ([`src/audio/audio_mixer.py`](../src/audio/audio_mixer.py))
* **Class:** [`AudioMixer`](../src/audio/audio_mixer.py)
* **Sequential Speech Segment Alignment (`assemble_vocal_track`):**
  Places 12 synthesized segments sequentially with dynamic RMS leveling (`target_rms_db = -18.5 dB`) and artifact rejection filters, preserving natural conversational pauses between phrases.
* **8-Stage Broadcast Studio Vocal Mastering Chain:**
  1. **High-Pass Filter at 75 Hz:** Eliminates subsonic rumble and pops without affecting vocal body.
  2. **Warmth & Chest Resonance (220 Hz, +2.6 dB):** Imparts rich, confident, human vocal warmth.
  3. **De-Mud Clarification (480 Hz, -2.0 dB):** Removes hollow/boxy nasal frequencies.
  4. **Presence & Articulation Boost (3400 Hz, +3.2 dB):** Enhances consonant intelligibility.
  5. **Air & Brilliance Shelf (10.5 kHz, +2.5 dB):** Adds studio condenser mic sparkle.
  6. **Harmonic Exciter:** Synthesizes musical upper harmonics (`drive=2.0, freq=3200Hz`).
  7. **Optical Compressor:** Broadcast leveling (`threshold=-18dB, ratio=3.2:1, attack=12ms, release=120ms`).
  8. **True-Peak Limiter:** Caps peaks at `-0.8 dBTP` to prevent DAC inter-sample distortion.
* **Dynamic Sidechain Ducking & EBU R128 Loudness Normalization:**
  Uses `sidechaincompress` to dynamically attenuate the background instrumental score when dialogue is present, mastered to `-14.0 LUFS` integrated loudness.

---

### Stage 5: Hardware-Accelerated Video Composition ([`src/media/video_builder.py`](../src/media/video_builder.py))
* **Class:** [`VideoBuilder`](../src/media/video_builder.py)
* **Hardware Video Codec:**
  * macOS: Apple Silicon hardware encoder `h264_videotoolbox` targeting 9000 kbps bitrate.
  * Linux/CUDA: NVIDIA NVENC `h264_nvenc` with fallback to software `libx264`.
* **Permanent Blank Card Underlay Layer:**
  `blank_card.png` is placed at `overlay=131:972:enable='between(t,0,99999)'` behind all subtitle cards. This guarantees that **0% of underlying English subtitle text** is ever visible during card transitions, video starts, or final frames.
* **Smooth Video Retiming (`setpts`):**
  When synthesized Uzbek speech runs longer than the original video duration, VideoBuilder retimes video playback smoothly (`setpts=ratio*PTS`), ensuring the background video motion never freezes at the end.
* **17 Synchronized Subtitle Cards:**
  17 transparent subtitle card PNGs (`card_0.png` through `card_16.png`) are keyed sequentially across the timeline with sub-frame accuracy.
* **Output:** the master localized video goes to `~/Downloads/medialab/video.mp4` (+ `thumbnail.jpg`); nothing else in that folder is touched.

---

### Stage 6: Remotion picture side: viral templates, DocFilm, shared FX ([`studio/`](../studio/))
* **Viral templates (`studio/src/viral/`):** 7 styles (`neon`, `paper`, `messenger`, `dusk`, `hazard`, `arena`, `confetti`), each registered as a reel (9:16), film (16:9), cover and reel cover. A `ViralSpec` (template, beats, look, optional voice track and captions) drives `ViralVideo`. The default `look` is `keynote` (black stage, Inter, widget cards, one key colour) with soft modern motion from `vfx.tsx` (paper sweep, zoom/whip/mask cuts, marker, slider, light leaks); `look: "classic"` keeps the original neon designs and their `fx.tsx` effects. `timing.ts` holds the shared constants that place both the animation and the sound cues (`cuesFor`), so they land on the same frame. Captions (`captions.tsx`) are word-synced pages on a dark pill. Catalogue: [`TEMPLATES.md`](../studio/src/viral/TEMPLATES.md).
* **Shorts voice and timing (`src/films/viral_voice.py`):** one ElevenLabs take per beat (Farruh), ElevenLabs forced alignment of the known text (`src/voice/forced_align.py`) for each word's start and end, beat lengths from the real takes, then the voiced spec and voice in `studio/public/jobs/viral_<name>/`. A `--final` render goes to `~/Downloads/medialab/shorts/<title>/<title>.mp4` with its thumbnail `<title>.jpg` (the `<style>-reelcover` still: the video's first 0.5 s and its embedded cover art, built from the clean master in `data/jobs/viral_<name>/final.mp4`) and its one description `<title>.txt` beside it, the same for YouTube and Instagram (`deliver`; the text is kept in `projects/shorts/`), and copies the spec to `projects/shorts/<title>.json`.
* **Shorts sounds:** the keynote look uses a soft pack from Mixkit (`src/audio/keynote_sfx.py`, downloads cached in `data/cache/`); the classic look uses synthesized packs (`src/audio/viral_sfx.py`, built on `SFXGenerator`). Both write `studio/public/sfx/viral/<pack>/<role>.wav` (git-ignored).
* **Style references (`src/media/references.py`, `src/media/youtube.py`):** looks the owner likes, kept in `references/<set>/` (git-ignored): YouTube videos up to 4K SDR made playable in QuickTime (HEVC + AAC), Pinterest boards through the official API at full size, and stills from any clip. They are studied and rebuilt in Remotion, never put in a video.
* **DocFilm (`src/films/docfilm.py`, `studio/src/docfilm/`):** one `shots.json` per film; Python checks, voices, mixes and QA-gates, Remotion renders the film, reel and covers from a 60+ object catalogue ([`CATALOG.md`](../studio/src/docfilm/CATALOG.md)).
* **Shared FX (`studio/src/shared/FxKit.tsx`):** Lottie, light leak, draw-path, noise drift, hand-drawn annotations; used by DocFilm and MedKit.
* **Formats ([`src/core/platforms.py`](../src/core/platforms.py)):** `youtube` 16:9 `1920x1080` / 4K, `instagram` / `reels` / `shorts` 9:16 `1080x1920` / 4K, `feed` 4:5 `1080x1350`, `square` 1:1 `1080x1080`; Remotion renders 4K with `--scale 2`.
* **QA:** `VideoBuilder.detect_video_flicker()` and freeze checks (`src/qa/visual_qa.py`, `docfilm` `qa()`), EBU R128 loudness.

---

### Stage 7: Remotion MedKit, a second renderer for explainer storyboards ([`src/films/remotion_medkit.py`](../src/films/remotion_medkit.py), [`studio/src/medkit/`](../studio/src/medkit/))

```text
resolved storyboard.json ──► remotion export ──► studio/public/jobs/<job>/props.json  (scenes, start/end, at, accents, icon namesrc)
finished video.mp4 ───────► (ffmpeg -c:a copy) ─► studio/public/jobs/<job>/audio.m4a   (narration, bit-exact)
pictograms ───────────────► SVG components in studio/src/medkit/art/icons.tsx (Still "MedIcons")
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
* **Remotion Lambda (optional):** `deploy_lambda_site()` uploads the bundle without `public/jobs/`; `render_job_lambda()` splits frames under the account concurrency limit (`--max-lambdas`, 9 for a new account) and muxes the audio locally. Region `eu-central-1`, function `remotion-render-<version>-mem3008mb-disk10240mb-900sec` (named after the installed Remotion version, 4.0.549 today; redeploy after an upgrade), site `medialab-medkit`; credentials from `aws login` via `AWS_PROFILE=default`.

---

## 3. Directory Layout & Artifact Registry

```text
medialab/
├── data/
│   ├── config/models.json                 # Active model per slot, TTS engine voices, char budgets (MODEL_SELECTION.md)
│   ├── lexicon/uz_tts_hard_words.json     # Uzbek TTS pronunciation lexicon (src/voice/tts_lexicon.py)
│   ├── voices/                            # 4 registered local voice profiles (Navoiy clone mode)
│   │   ├── voices.json                    # Central catalog of all registered speakers
│   │   ├── donolik_sari/                  # Default narrator voice: reference.wav (18.6 s, 24 kHz) + match.json
│   │   ├── najot_nur/                     # reference.wav (12.5 s) + match.json
│   │   ├── nurli_media/                   # reference.wav (12.9 s) + match.json
│   │   ├── afzal_rafiqov/                 # reference.wav (6.6 s) + match.json
│   │   └── <id>/                          #   each also holds sample_original.wav + sample_clone.wav (listening pair)
│   ├── input/                             # Downloaded source videos (git-ignored; made by `./medialab download`)
│   ├── jobs/<job>/                        # One workspace per job: manifest.json, storyboard.json, shots.json,
│   │                                      #   audio/ (takes, stems, mixes), drafts and rejected renders
│   ├── cache/                             # Mixkit sound and music downloads
│   └── audio/, subtitle_cards/            # Legacy workspace of the built-in demo job (git-ignored, created on demand)
│                                          # (finished videos are not here: ~/Downloads/medialab/<project>/)
├── projects/                          # Registry of every finished video (Cyrillic title folders; shorts/<title>.json + .txt)
├── references/                        # Style references (git-ignored except README.md)
├── examples/dubbing/job_manifest.template.json   # Universal dubbing manifest schema
├── studio/                            # Remotion: every picture of the project
│   ├── src/Root.tsx                   # All compositions (<style>-reel/-film/-cover/-reelcover, DocFilm, MedKit, dubbing stills)
│   ├── src/viral/                     # 7 viral templates: styles, beats, timing, FX, vfx, captions, samples
│   ├── src/docfilm/                   # DocFilm kit and object catalogue
│   ├── src/medkit/                    # MedKit: MedExplainer.tsx, ClinicCard.tsx, Thumbnail.tsx, IconSheet.tsx, brand.ts,
│   │                                  #   theme.ts, util.ts, types.ts, ui/kit.tsx, art/{heroes,icons}.tsx, scenes/templates.tsx
│   ├── src/dubbing/                   # DubCover and SubtitleCard stills for dubbing jobs
│   ├── src/shared/FxKit.tsx           # Lottie, light leak, DrawPath, NoiseDrift, hand-drawn annotations
│   ├── styles.json                    # Named video styles (src/remotion/styles.py, `./medialab styles`)
│   ├── scripts/                       # ci-smoke.mjs, render-stills.mjs, viral-preview.mjs, viral-stills.mjs, docfilm-stills.cjs
│   └── public/                        # brand/, lottie/, sfx/, music/, viral/<name>.json, jobs/<job>/, jobs/_stage/
├── src/
│   ├── cli/                               # ./medialab: app.py (parser, dispatch) + commands/{system,media,dubbing,voice,films}.py
│   ├── sdk.py                             # Python SDK (`from src import sdk as ml`)
│   ├── core/                              # config, model_settings, platforms, manifest, media_utils, status_reporter
│   ├── voice/                             # tts/ (registry, base, navoiy, elevenlabs, voicelab), voice_match (matching EQ),
│   │                                      #   forced_align (ElevenLabs), uzbek_normalizer, tts_lexicon, uzbek_asr,
│   │                                      #   linguistics_engine, speaker_manager, word_aligner
│   ├── audio/                             # audio_mixer (EBU R128, ducking), audio_engine, vocal_separator (Demucs),
│   │                                      #   sfx (procedural SFX), keynote_sfx (Mixkit pack), viral_sfx (classic packs), audio_score
│   ├── films/                             # docfilm, viral_voice (Shorts), article (clinic article -> DocFilm draft),
│   │                                      #   remotion_medkit, clinic_card
│   ├── media/                             # video_analyzer, video_builder, video_editor, video_engine, image_engine,
│   │                                      #   ai_inpaint (Big-LaMa), frames (pick / extract real frames), youtube (yt-dlp),
│   │                                      #   references (style references), assets/
│   ├── remotion/                          # bridge (stage, stills, render, to_jpeg), covers (DubCover), subtitles (SubtitleCard),
│   │                                      #   styles (style catalogue from studio/styles.json)
│   ├── dubbing/                           # pipeline (multi-video orchestrator), transcriber (Whisper)
│   └── qa/visual_qa.py                    # Flicker and freeze audit
├── tests/                                 # pytest suite (31 files, 213 tests, 2026-12-18)
└── docs/                                  # Technical documentation suite
```
