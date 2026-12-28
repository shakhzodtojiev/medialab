# System Architecture & Technical Design

This document provides a comprehensive technical overview of the architecture, mathematical formulations, and engineering workflows of the **medialab Super App** for Uzbek voice synthesis, neural inpainting, video composition, and media engineering.

---

## 1. Unified Super App Architecture

medialab is built on a clean layered architecture:
1. **Interface Layer:** Unified CLI (`./medialab`, `src/cli/`: `app.py` parser + `commands/` per area) and Python SDK (`src/sdk.py`, `from src import sdk as ml`).
2. **Domain Engine Layer:** Four specialized processing engines (`VideoEngine`, `AudioEngine`, `ImageEngine`, `LinguisticsEngine`).
3. **Renderers:** Remotion is the only picture/motion/cover renderer: `DocFilm` and `DocShort` (long YouTube videos and Shorts, Stage 6) and MedKit (`MedExplainer`, `ClinicCard`, `MedThumbnail`, `MedIcons`; Stage 7), dubbing covers and subtitle plates (`DubCover`, `SubtitleCard`; Stage 3, `src/remotion/`). Python voices, times, mixes, exports props and QA-checks.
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
        WHISPER["OpenAI Whisper (small / base)<br/>Transcription, word timestamps"]
        MIXER["AudioMixer (FFmpeg EBU R128)<br/>Dynamic Sidechain Ducking (-14 LUFS)"]
        BUILDER["VideoBuilder (Apple Silicon VideoToolbox)<br/>Hardware H.264 Remuxing"]
        MEDKIT["Remotion MedKit (React templates)<br/>local Chrome or Remotion Lambda (AWS)"]
    end

    subgraph OUTPUT["4. Single Master Production Output"]
        OUT_VID["~/Downloads/medialab/PROJECT/TITLE/TITLE.mp4 (film, dubbed video)<br/>~/Downloads/medialab/PROJECT/shorts/TITLE/TITLE.mp4 (Short)"]
        OUT_THUMB["TITLE.jpg beside each video (also embedded), TITLE.txt for films and Shorts, TITLE.srt (YouTube subtitles) for long videos"]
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

No pipeline builds a speech model itself. `AudioEngine`, the dubbing pipeline, DocFilm, Shorts and the clinic end card
all call `create_tts_engine()`; the registry resolves the engine (argument → `--tts-engine`/env → manifest `tts_engine`
→ `data/config/models.json` → `navoiy`) and its voice/model. DocFilm and Shorts name their engine and voice in the spec.
Details: [MODEL_SELECTION.md](MODEL_SELECTION.md).

```mermaid
flowchart LR
    P["Pipelines (run, docfilm voice, audio synthesize)"] --> R["src/voice/tts/registry.py<br/>create_tts_engine()"]
    S["data/config/models.json<br/>--tts-engine / MEDIALAB_TTS_*<br/>manifest tts_engine, spec engine and voice"] --> R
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
    W --> W1["Clean Visual Master (data/jobs/JOB/JOB_clean.mp4)"]
    
    A --> B["Stage 1: Stem Separation (Demucs htdemucs)"]
    B --> C1["Clean Instrumental Stem (no_vocals.wav)"]
    B --> C2["Isolated Vocal Stem (vocals.wav)"]
    C2 --> D["Speaker Reference Slice (ref_speaker.wav)"]
    
    E["Uzbek text, project and title (data/jobs/JOB/manifest.json)"] --> NORM["Uzbek Linguistic Normalizer (src/voice/uzbek_normalizer.py)"]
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
    M --> N["Dubbed video and its cover (~/Downloads/medialab/PROJECT/TITLE/)"]
```

---

## 3. Pipeline Execution Stages

### Stage 0: Neural Watermark & Text Inpainting ([`src/media/ai_inpaint.py`](../src/media/ai_inpaint.py))
* **Class:** [`AIWatermarkRemover`](../src/media/ai_inpaint.py)
* **Model:** Big-LaMa (`JosephCatrambone/big-lama-torchscript`, `lama.pt`) Large Mask Inpainting using Fast Fourier Convolutions (FFC).
* **Hardware Acceleration:** Native PyTorch Metal Performance Shaders (`mps`) on Apple Silicon.

#### 1. 1:1 Native Resolution Window (Zero Downscale Blur)
Early inpainting attempts downsampled video crops (e.g. $1080 \times 540 \to 512 \times 512$) and upscaled them back, causing massive horizontal blur and loss of high-frequency textures. The current pipeline processes the exact target area at 1:1 pixel scale:
* The box is the video's own: `watermark_bbox` in the job manifest, $x_0, y_0, x_1, y_1$ in the frame's pixels. There is no default box.
* The crop window is that box plus 16 px of surroundings, grown to a multiple of 32 px (at least 64) and shifted to stay inside the frame.
* Result: no scaling blur; the background resolution is fully preserved.

#### 2. Mask
* By default the whole box is repainted; the surroundings in the crop window stay original video pixels and give the model its context.
* A box that is mostly empty makes the network invent a new texture on each frame. For text on a moving background give `watermark_mask`: a picture of the crop window, white where the letters are (a few pixels wider than the strokes), so that only the letters are repainted.

#### 3. Gaussian Alpha Feathering
To eliminate hard boundary seams where inpainted pixels meet original video pixels, an alpha mask is precomputed using a Gaussian blur kernel ($\sigma = 1.5\text{ px}$):
$$\mathbf{I}_{\text{blended}} = (1.0 - \alpha) \odot \mathbf{I}_{\text{raw}} + \alpha \odot \mathbf{H}_t$$
where $\alpha \in [0.0, 1.0]^{H \times W \times 1}$ and $\odot$ denotes element-wise multiplication.

#### 4. Motion-Adaptive Temporal Filtering (Zero Flickering & Zero Ghosting)
To prevent frame-to-frame shimmer without dragging ghost trails of past colors across moving scenes (such as camera pans or moving trees):
* **Context Difference Metric:** Measured only on the unmasked surrounding pixels $\mathcal{M}^c$:
  $$\Delta_{\text{context}} = \frac{1}{|\mathcal{M}^c|} \sum_{(x,y) \in \mathcal{M}^c} |\mathbf{I}_t(x,y) - \mathbf{I}_{t-1}(x,y)|$$
* **Scene Cut Detection:** a frame is a cut when $\Delta_{\text{context}} \ge 2.0$ or the whole picture (every 8th pixel) changes by $\Delta_{\text{frame}} \ge 18.0$ on average.
* **Adaptive Weight Formulation:**
  $$\gamma = \begin{cases} 
  1.0 & \text{if } \Delta_{\text{context}} \ge 2.0 \lor \Delta_{\text{frame}} \ge 18.0 \lor \mathbf{H}_{t-1} \text{ is None (Instant tracking)} \\
  0.85 & \text{otherwise (Subtle sensor noise stabilizer)}
  \end{cases}$$
  $$\mathbf{H}_t = (1.0 - \gamma) \cdot \mathbf{H}_{t-1} + \gamma \cdot \mathbf{P}_t$$
  where $\mathbf{P}_t$ is Big-LaMa's prediction on frame $t$.

#### 5. Streaming Memory Footprint
By piping raw uncompressed frames through `ffmpeg rawvideo` (`stdin` and `stdout`), memory usage is capped at **~1.5 GB RAM**, completely preventing Out-Of-Memory crashes on 8 GB M1/M2 Macs.

---

### Stage 1: Stem Separation & Voice Profiling ([`src/audio/vocal_separator.py`](../src/audio/vocal_separator.py))
* **Class:** [`VocalSeparator`](../src/audio/vocal_separator.py)
* **Model:** Meta Demucs Hybrid Transformer (`htdemucs`; model slot `separator`), run with `--two-stems=vocals`.
* **Output** in `data/jobs/<job>/audio/stems/`: the instrumental score (`no_vocals.wav`), the dry voice (`vocals.wav`) and a 6 s slice of the original speaker ($t \in [12.5, 18.5]\text{s}$, `ref_speaker.wav`). Existing stems are reused.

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
  * Compute: once MLX is installed, a worker on the Apple GPU does the model's work, else the processor (`MEDIALAB_TTS_DEVICE=cpu` asks for it) ([`navoiy_mlx.py`](../src/voice/tts/navoiy_mlx.py), about three times faster), see [TTS_AND_VOICE_CLONING.md](TTS_AND_VOICE_CLONING.md).
  * Voice match ([`src/voice/voice_match.py`](../src/voice/voice_match.py)): each local voice has `data/voices/<id>/match.json`, a matching-EQ curve that gives every take the real speaker's tone balance (chest resonance, presence), plus a pause cap. Takes keep the model's own pace (`match_pace` is opt-in). Among equally intelligible takes, the CAM++ speaker similarity picks the one closest to the real speaker. Disable with `MEDIALAB_VOICE_MATCH=0`.
  * Rejected by ear (do not retry): pitch-shifting the vocoder F0 toward the speaker and fine-tuning the flow decoder (SFT) on the reference. Both looked fine on metrics but sounded broken or slurred.

#### 3. Visual Scene-Locked Timeline Synchronization & Automated Whisper QC
* **Visual Scene Anchor Locking:** In full video dubbing mode, speech segments are anchored directly to their scene cut timestamps (`seg.start`). Instead of allowing early segments to push subsequent segments into cumulative drift (lag), each scene begins exactly on its visual keyframe.
* **Dramaturgic Syllable/Time-Matched Adaptation:** To prevent unnatural speedup, translations are adapted concisely so that their syllable count fits the scene window naturally at standard 1.0x human speaking speed.
* **Automated Uzbek ASR Quality Control (QC):** Every synthesized segment is scored by the Uzbek-native ASR `navai-uz/whisper-small-uzbek` (CER, missing words, odd pauses, slot overflow) before timeline insertion; vanilla Whisper is used only for word timestamps and foreign-glyph checks.
* **Engines:** local Navoiy-TTS (Aisha Group 600h checkpoint) or the cloud engines ElevenLabs / VoiceLab, all behind the same QC gate; `edge-tts` remains prohibited.
* **Clinic videos** (DocFilm, Shorts, MedKit) speak with Farruh, voiced last after the silent cut is approved: ElevenLabs `eleven_v4`, or the same speaker on VoiceLab for a film when the ElevenLabs credits run out. The other projects name their own voice; the local cloned voices serve dubbing.

---

### Stage 3: Subtitle Plates in Remotion ([`src/remotion/subtitles.py`](../src/remotion/subtitles.py), Still `SubtitleCard`)
* **Pure Dubbed Mode (Default):** no burned-in subtitles; clean visuals with native audio.
* **Subtitle Overlay Mode (`--burn-subtitles`):** each card is rendered by Remotion as a transparent PNG (`studio/src/dubbing/SubtitleCard.tsx`, Montserrat, auto-fitted lines, Cyrillic incl. ў қ ғ ҳ), all in one bundle (`studio/scripts/render-stills.mjs`); ffmpeg lays them over the video at their times.
* **Script:** the cards are made from the voice text, which is always Latin; in a Cyrillic project they are turned into Cyrillic (`to_cyr`).
* **Permanent blank base plate (`blank_card.png`):** a card without text; with `clean_watermark` it stays under all cards and seals the original video's subtitles from t = 0.

---

### Stage 4: Timeline Assembly, Broadcast Vocal Mastering & Ducking ([`src/audio/audio_mixer.py`](../src/audio/audio_mixer.py))
* **Class:** [`AudioMixer`](../src/audio/audio_mixer.py)
* **Scene-locked speech (`assemble_vocal_track`, `sequential=False`):** every take is trimmed, levelled (`target_rms_db = -18.5 dB`) and starts exactly at its segment's `start`. If the line before it is still speaking, it follows 0.08 s later and the log says so; a take that runs past its scene is reported too.
* **Vocal mastering (`AudioMixer.VOCAL_MASTERING_CHAIN`, an ffmpeg filter chain):**
  1. **High-pass at 75 Hz:** removes subsonic rumble and pops.
  2. **Chest resonance (220 Hz, +2.2 dB):** natural warmth.
  3. **De-mud (480 Hz, -2.2 dB):** removes a boxy tone.
  4. **Presence (3400 Hz, +1.6 dB):** clear consonants.
  5. **De-esser:** smooths sharp s, sh and ch sounds.
  6. **Air (10.5 kHz, +1.4 dB).**
  7. **Compressor:** `threshold=-19dB, ratio=2.6, attack=14ms, release=135ms`.
  8. **Limiter:** peaks at `-0.8 dB`.

  Deliberately no exciter (it amplifies vocoder buzz) and no short echo (it makes the voice metallic).
* **Ducking and loudness:** `sidechaincompress` lowers the original music under the voice; a two-pass `loudnorm` brings the mix to `-14 LUFS`, `-1 dBTP`.

---

### Stage 5: Hardware-Accelerated Video Composition ([`src/media/video_builder.py`](../src/media/video_builder.py))
* **Class:** [`VideoBuilder`](../src/media/video_builder.py)
* **Hardware Video Codec:**
  * macOS: Apple Silicon hardware encoder `h264_videotoolbox` at 20 Mbps (40 Mbps at 4K); an H.264 picture that needs no change is copied, not re-encoded.
  * Linux/CUDA: NVIDIA NVENC `h264_nvenc` with fallback to software `libx264`.
* **Smooth Video Retiming (`setpts`):**
  When synthesized Uzbek speech runs longer than the original video duration, VideoBuilder retimes video playback smoothly (`setpts=ratio*PTS`), ensuring the background video motion never freezes at the end.
* **Labels (`labels` of the manifest):** name tags, chapter cards and lists drawn in the original are redrawn in Uzbek by Remotion (`DubLabel`, transparent ProRes 4444, [`src/dubbing/labels.py`](../src/dubbing/labels.py)) and laid over the original's at the same frames. With labels the video is not retimed: a voice more than a second longer than the picture stops the build.
* **Subtitle cards (`--burn-subtitles` only):** each `card_<i>.png` is overlaid at the layout's `overlay_x`, `overlay_y` for its own `start`-`end`; with `clean_watermark` the blank plate lies under all of them.
* **Output:** `<title>.mp4` with its cover `<title>.jpg` (Remotion `DubCover`, embedded too) in `~/Downloads/medialab/<project>/<title>/`; a vertical video is a Short and goes to `<project>/shorts/<title>/`. The project and the title come from the manifest (or `--project`, `--title`) and are checked before any work starts. Nothing else in that folder is touched.

---

### Stage 6: Remotion picture side: DocFilm for long videos and Shorts, shared FX ([`studio/`](../studio/))
* **One kit, two formats (`studio/src/docfilm/`):** a video is a list of shots, one spoken sentence each. `DocFilm` (1920x1080) and `DocShort` (1080x1920, with captions) draw the same shots: scenes (`scenes/`, [`SCENES.md`](../studio/src/docfilm/SCENES.md), whose table is also what `check` compares a spec's parameters with) lay themselves out for the frame they are in, catalogue objects ([`CATALOG.md`](../studio/src/docfilm/CATALOG.md)) are framed. `DocCover` and `DocShortCover` draw the covers.
* **12 styles (`looks.ts`, `backdrops.tsx`, `cuts.tsx`, `sound.tsx`, [`studio/styles.json`](../studio/styles.json)):** a style is two palettes (the past or the problem, the present or the answer), typefaces, a skin (titles, key words, cards, entrances, cut), a backdrop and a music track. Each has a worked example in both formats in `templates/youtube/` and `templates/shorts/`.
* **Projects (`src/core/projects.py`, `src/qa/spec_check.py`):** every spec names its project. The project gives the script of the on-screen texts, the clinic's branding (logo, end card, contacts, default voice; off for the other projects) and the folder in Downloads. A title that is too long, a text in the wrong script or a clinic kind in another project stops the job before anything is voiced or rendered.
* **Pipeline (`src/films/docfilm.py`):** `data/jobs/<job>/shots.json` → checks (`src/qa/spec_check.py`, the video skills' craft rules in `src/qa/craft_check.py`, and the cited papers in `src/qa/source_check.py`) → timing from the takes, or estimated for a silent draft → props in `studio/public/jobs/<job>/` → render behind the gate (flicker, freezes, HD colours, sound peak) → the sound to -14 LUFS / -1 dBTP, measured on the encoded file (`level()`) → delivery with cover and text, a film also with its subtitle file. A Short's captions follow the voice word by word (`src/films/captions.py`, ElevenLabs forced alignment in `src/voice/forced_align.py`). A long video has no subtitles in its picture; `src/films/subtitles.py` writes them as `<title>.srt`, which the owner uploads to YouTube and the viewer turns on: cues of at most two lines of 42 characters that end with a sentence or clause, a filmed speaker named when they begin, the clinic card included, word times found on this computer (no credits). The Shorts cut from a film are the spec's `shorts` list and reuse its takes.
* **Sounds and music:** every scene names its few sound moments (`cues`), and a sound is loudest exactly then: a swell starts earlier by the `peak` measured from its file; the files come from Mixkit (`src/audio/keynote_sfx.py`, cached in `data/cache/`) into `studio/public/sfx/keynote/` and `studio/public/music/` (git-ignored). A film's score is generated (`src/audio/audio_score.py`).
* **Style references (`src/media/references.py`, `src/media/youtube.py`):** looks the owner likes, kept in `references/<set>/` (git-ignored): YouTube videos up to 4K SDR made playable in QuickTime (HEVC + AAC), Pinterest boards through the official API at full size, and stills from any clip. They are studied and rebuilt in Remotion, never put in a video.
* **Real footage (`studio/src/docfilm/scenes/footage.tsx`, `src/media/privacy_blur.py`):** the kind `footage` shows a filmed clip on one side and explains it on the other. All clips play in one layer under the scenes, so a clip runs on through several sentences without a cut; where a cut has an edge that runs over the picture (page, scope, columns, blob), the footage changes along the same edge (`edges.ts`, shared with `cuts.tsx`), never by a dissolve under the turning page; `timing` works out where each starts and stops the job when a clip is too short. Patients are blurred before a clip reaches `studio/public/jobs/` (git-ignored). `view` enlarges the endoscope's round picture out of the clip, found frame by frame by `src/media/screen_view.py`. A slowed clip melts one filmed picture into the next, by the real second of each (`VideoAnalyzer.frame_times`: a phone takes them unevenly); the slowest moments are clips of their own with pictures drawn in between (`src/media/slow_motion.py`).
* **The filmed person's own voice (`src/media/live_voice.py`):** a shot with `live` {from, to} is spoken by the person in the clip. Demucs takes the voice out of the room on this computer, the sentence is cut and levelled like the narrator's takes, `timing` starts the clip so that lips and words agree, and the local Whisper finds the word times (`forced_align.align(local=True)`). `mix` lays these sentences on the draft before the narrator is recorded.
* **3D (`studio/src/three/`):** a bundle of its own (`index.ts`): `UreterFlight` is rendered to a clip that a film shows like any footage, `AdenomaModel` to a transparent still that stands beside the surgeon on a cover. DocFilm never loads three.js, so its renders stay as fast as they were.
* **Shared FX (`studio/src/shared/FxKit.tsx`):** Lottie, light leak, draw-path, noise drift, hand-drawn annotations; used by DocFilm and MedKit.
* **Formats ([`src/core/platforms.py`](../src/core/platforms.py)):** `youtube` 16:9 `1920x1080` / 4K, `instagram` / `reels` / `shorts` 9:16 `1080x1920` / 4K, `feed` 4:5 `1080x1350`, `square` 1:1 `1080x1080`; Remotion renders 4K with `--scale 2`.
* **QA:** `VideoBuilder.detect_video_flicker()` and freeze checks (`src/qa/visual_qa.py`, `docfilm` `qa()`; `standing()` looks at the filmed part of the frame alone), a DocFilm final frame by frame beside the draft of the same version (`VideoBuilder.stray_frames()`), the HD colour table (bt709, set in `studio/remotion.config.ts`), EBU R128 loudness.

---

### Stage 7: Remotion MedKit, a second renderer for explainer storyboards ([`src/films/remotion_medkit.py`](../src/films/remotion_medkit.py), [`studio/src/medkit/`](../studio/src/medkit/))

```text
resolved storyboard.json ──► remotion export ──► studio/public/jobs/<job>/props.json  (scenes, start/end, at, accents, icon names)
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
          publish(): flicker audit · freeze >= 4 s · bt709 · audio MD5 == source ──► cover art ──► final (or *.REJECTED.mp4)
```

* **Composition `MedExplainer`** (`MedExplainer.tsx`): `calculateMetadata` loads `propsFile` (Studio) or takes inline props (render); each scene is a `<Sequence>` at its narration `start`/`end`; `SceneClock` gives templates scene progress, so every `at` cue lands on the spoken word. Laid out at 1920×1080, rendered `--scale=2` for 4K.
* **Templates** (`scenes/templates.tsx`): `illustrated`, `grid`, `flowchart`, `comparison`, `timeline`, `stat_chart`, `outro`; registry `TEMPLATES` must equal `SUPPORTED_SCENES` (tested).
* **Hero art** (`art/heroes.tsx`): `anatomy`, `prostate_section` (`holep` / `turp`), `morcellation`, SVG in a 0..100 space, with outline draw-in.
* **Motion identity** (`ui/kit.tsx`): `EASE` = cubic-bezier(0.2,0,0,1), QUICK/STANDARD/SLOW = 0.25/0.45/1.2 s, `useReveal` (card then content), `useFocus` + `FocusTitle` (narrator focus, hand-drawn underline), heading highlight (`visual.emphasis`), `Backdrop` (noise drift, dot grid, frame-offset copy for clip transitions), 2.5 % push-in per scene.
* **Transitions** (`SceneFrame`): by incoming scene type, `push` / `rise` (dip crossfade) / `split` / `iris` (own backdrop under the clip); light-leak overlay at every cut.
* **Assets:** `theme.ts` (corporate_clean palette + art palette, Nunito/Inter with `cyrillic-ext`), Lottie objects from creator-mcp in `public/lottie/`.
* **Remotion Lambda (optional):** `deploy_lambda_site()` uploads the bundle without `public/jobs/`; `render_job_lambda()` splits frames under the account concurrency limit (`--max-lambdas`, 9 for a new account) and muxes the audio locally. Region `eu-central-1`, function `remotion-render-<version>-mem3008mb-disk10240mb-900sec` (named after the installed Remotion version, 4.0.549 today; redeploy after an upgrade), site `medialab-medkit`; credentials from `aws login` via `AWS_PROFILE=default`.

---

## 4. Directory Layout

Where each kind of file of a video lives, from its spec to the finished folder:
[README, "Where things live"](../README.md#where-things-live).

```text
medialab/
├── data/
│   ├── config/models.json                 # Active model per slot, TTS engine voices, char budgets (MODEL_SELECTION.md)
│   ├── lexicon/uz_tts_hard_words.json     # Uzbek TTS pronunciation lexicon (src/voice/tts_lexicon.py)
│   ├── lexicon/uz_spoken_words.json       # Loanwords as the local voice reads them (src/voice/spoken_words.py)
│   ├── lexicon/uz_proven_words.json       # Words the local voice has said right (src/voice/word_base.py)
│   ├── voices/                            # 4 registered local voice profiles (Navoiy clone mode)
│   │   ├── voices.json                    # Central catalog of all registered speakers
│   │   ├── donolik_sari/                  # Default narrator voice: reference.wav (18.6 s, 24 kHz) + match.json
│   │   ├── najot_nur/                     # reference.wav (7.1 s) + match.json
│   │   ├── nurli_media/                   # reference.wav (12.9 s) + match.json
│   │   ├── afzal_rafiqov/                 # reference.wav (6.6 s) + match.json
│   │   └── <id>/                          #   each may hold sample_original.wav + sample_clone.wav (listening pair, git-ignored)
│   ├── input/                             # Downloaded source videos (git-ignored; made by `./medialab download`)
│   ├── jobs/<job>/                        # One workspace per video being made (git-ignored; deleted once it is finished):
│   │                                      #   shots.json, manifest.json or storyboard.json,
│   │                                      #   its texts, audio/ (takes, stems, mixes), drafts and rejected renders
│   └── cache/                             # Mixkit sound and music downloads (git-ignored)
│                                          # (finished videos are not here: ~/Downloads/medialab/<project>/)
├── projects/<project>/project.json    # The four projects: script and clinic branding (README.md explains the rules)
├── templates/                         # Every style twice: youtube/<style>/ and shorts/<style>/ (worked example, sample, cover)
├── references/                        # Style references (git-ignored except README.md)
├── examples/dubbing/job_manifest.template.json   # Universal dubbing manifest schema
├── studio/                            # Remotion: every picture of the project
│   ├── src/Root.tsx                   # All compositions (DocFilm, DocShort, their covers, MedKit, dubbing stills)
│   ├── src/docfilm/                   # The kit: looks, backdrops, cuts, sound, scenes/ (SCENES.md), objects (CATALOG.md)
│   ├── src/medkit/                    # MedKit: MedExplainer.tsx, ClinicCard.tsx, Thumbnail.tsx, IconSheet.tsx, brand.ts,
│   │                                  #   theme.ts, util.ts, types.ts, ui/kit.tsx, art/{heroes,icons}.tsx, scenes/templates.tsx
│   ├── src/dubbing/                   # DubCover and SubtitleCard stills, DubLabel clips for dubbing jobs
│   ├── src/three/                     # 3D scenes, a bundle of their own: UreterFlight.tsx (clip), AdenomaModel.tsx (still)
│   ├── src/shared/FxKit.tsx           # Lottie, light leak, DrawPath, NoiseDrift, hand-drawn annotations
│   ├── styles.json                    # Named video styles (src/remotion/styles.py, `./medialab styles`)
│   ├── scripts/                       # ci-smoke.mjs, render-stills.mjs, docfilm-stills.cjs, temp-bundle.cjs
│   └── public/                        # brand/, lottie/, sfx/, music/, jobs/<job>/ (what one video reads), jobs/_stage/
├── src/
│   ├── cli/                               # ./medialab: app.py (parser, dispatch) + commands/{system,media,dubbing,voice,films}.py
│   ├── sdk.py                             # Python SDK (`from src import sdk as ml`)
│   ├── core/                              # config, projects (project.json, finished folders), model_settings, platforms,
│   │                                      #   manifest, media_utils, status_reporter
│   ├── voice/                             # tts/ (registry, base, navoiy, elevenlabs, voicelab), voice_match (matching EQ),
│   │                                      #   forced_align (ElevenLabs or local Whisper), uzbek_normalizer, tts_lexicon, uzbek_asr,
│   │                                      #   linguistics_engine, speaker_manager, word_aligner
│   ├── audio/                             # audio_mixer (EBU R128, ducking), audio_engine, vocal_separator (Demucs),
│   │                                      #   keynote_sfx (sounds and music from Mixkit), audio_score
│   ├── films/                             # docfilm (long videos and Shorts), captions, subtitles, kit, templates (samples),
│   │                                      #   article (clinic article -> draft), remotion_medkit, clinic_card
│   ├── media/                             # video_analyzer, video_builder, video_editor, video_engine, image_engine,
│   │                                      #   ai_inpaint (Big-LaMa), frames (pick / extract real frames), youtube (yt-dlp),
│   │                                      #   references (style references); real footage: privacy_blur, live_voice,
│   │                                      #   screen_view (an endoscope's picture), slow_motion
│   ├── remotion/                          # bridge (stage, stills, render, to_jpeg), covers (DubCover), subtitles (SubtitleCard),
│   │                                      #   styles (style catalogue from studio/styles.json)
│   ├── dubbing/                           # pipeline (multi-video orchestrator), labels (words in the picture), sync (phrases at their picture), voice_lines (takes and their judges), transcriber (Whisper)
│   └── qa/                                # visual_qa (flicker and freeze audit), spec_check (title, script, spelling, Short's text),
│                                              #   craft_check (the video skills' rules), source_check (cited papers)
├── tests/                                 # pytest suite
└── docs/                                  # Technical documentation suite
```
