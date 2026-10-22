# System Architecture & Technical Design

This document details the architectural design, algorithmic workflows, and component interactions of the **AI Video Dubbing & Localization Pipeline** for Uzbek voice synthesis and video rendering.

---

## 1. High-Level System Overview

The system is engineered as an end-to-end, modular, five-stage pipeline that consumes vertical/horizontal foreign video content (e.g. Reels, Shorts, TikTok) and produces broadcast-quality localized video with native Uzbek speech, original background music preservation, and crisp aesthetic subtitle card overlays.

```mermaid
flowchart TD
    A["Raw Input Video (video.MP4)"] --> B["Stage 1: Vocal Separation (Demucs)"]
    B --> C1["Clean Instrumental Stem (no_vocals.wav)"]
    B --> C2["Isolated Vocal Stem (vocals.wav)"]
    C2 --> D["Reference Speaker Slice (ref_speaker.wav)"]

    E["Script Timings & Uzbek Text (config.py)"] --> F["Stage 2: Speech Generation"]
    D -.-> F
    F --> G1["Microsoft Edge Neural TTS (uz-UZ-SardorNeural)"]
    F --> G2["Coqui XTTS-v2 Voice Cloning"]
    F --> G3["CosyVoice2 / Navoiy-TTS 0.5B Cloning"]

    G3 --> H["Synchronized Vocal Segments (navoiy_seg_*.wav)"]
    E --> I["Stage 3: Subtitle Card Renderer (Pillow)"]
    I --> J["Rendered Overlay Cards (card_*.png)"]

    H --> K["Stage 4: Audio Assembly & Mixing (FFmpeg)"]
    C1 --> K
    K --> L["Final Mixed Audio Track (uzbek_final_audio.wav)"]

    A --> M["Stage 5: Final Video Builder (FFmpeg VideoToolbox)"]
    L --> M
    J --> M
    M --> N1["video_uzbek_dubbed_navoiy.mp4 (Dubbed Audio Only)"]
    M --> N2["video_uzbek_full_navoiy.mp4 (Dubbed + Subtitles)"]
```

---

## 2. Pipeline Execution Stages

### Stage 1: Stem Separation & Voice Profiling (`vocal_separator.py`)
* **Module:** [`VocalSeparator`](file:///Users/shakhzodtojiev/Downloads/Dev/ai-video-dubbing/src/vocal_separator.py#L9-L72)
* **Underlying Model:** Demucs Hybrid Transformer (`htdemucs` bag of models).
* **Objective:**
  1. Extract the audio track from the input container without transcode loss (`pcm_s16le`, 44.1 kHz).
  2. Perform 4-stem source separation: drums, bass, other, vocals.
  3. Combine drums, bass, and other into a single high-fidelity background score (`no_vocals.wav`).
  4. Isolate the dry human vocal stream (`vocals.wav`).
  5. Slice a representative high-SNR reference window (e.g. $t \in [12.5, 18.5]\text{s}$) to build the speaker acoustic embedding (`ref_speaker.wav`).

### Stage 2: Speech Synthesis & Neural Voice Cloning (`navoiy_engine.py`, `tts_engine.py`, `voice_cloner.py`)
The pipeline supports three interchangeable synthesis engines:

1. **Navoiy-TTS / CosyVoice2 Engine (Production Choice):**
   * **Base Runtime:** CosyVoice2 (0.5B parameters, Alibaba FunAudioLLM).
   * **Uzbek Adaptation:** Aisha Group Navoiy-TTS (`emotion_600h_joint.pt`), trained on 600 hours of studio and read Uzbek speech.
   * **Conditioning:**
     * *Speaker Prompt:* 24 kHz mono reference audio converted to 192-dim speaker embedding via `campplus.onnx` and quantized speech tokens via `speech_tokenizer_v2.onnx`.
     * *Emotion Guidance:* System prompt modulation (e.g. `[calm]`, `[warm]`, `[happy]`).
     * *Text Normalization:* Aggressive rule-based text expansion via `uztts.normalize` converting numbers, currencies, dates, times, and Cyrillic script into spoken Latin Uzbek phonetic units.

2. **Microsoft Edge Neural TTS (Baseline Option):**
   * Uses Microsoft Azure Neural voices `uz-UZ-SardorNeural` (male) and `uz-UZ-MadinaNeural` (female) via asynchronous WebSocket protocol.
   * Strengths: 100% cloud-hosted, zero GPU requirement, instantaneous execution.
   * Limitations: Pre-baked stock voice, cannot mimic the original actor's vocal profile.

3. **Coqui XTTS-v2 Engine (Multilingual Clone Fallback):**
   * 24-language autoregressive voice cloner using Turkish phonetics as an acoustic proxy.
   * Limitations: High rate of phonetic hallucinations, unnatural Turkish intonation cadence, and broken consonants on complex Uzbek morphology.

### Stage 3: Subtitle Card Generation (`subtitle_cards.py`)
* **Module:** [`SubtitleCardRenderer`](file:///Users/shakhzodtojiev/Downloads/Dev/ai-video-dubbing/src/subtitle_cards.py#L12-L85)
* **Rendering Engine:** Pillow (PIL) RGBA drawing context.
* **Layout Mathematics:**
  * Coordinate Frame: $1080 \times 1920$ vertical canvas.
  * Card Dimensions: $W = 818\text{ px}, H = 220\text{ px}$.
  * Placement: $X = 131\text{ px}, Y = 972\text{ px}$ (golden ratio lower-third placement).
  * Rounded Corner Radius: $R = 36\text{ px}$.
  * Border Stroke: $16\text{ px}$ soft grey `rgba(210, 203, 206, 255)`.
  * Background Plate: Dark charcoal/slate `rgba(33, 25, 26, 255)`.
  * Typography: Arial Bold (36–42 pt), crisp white `rgba(255, 255, 255, 255)` with multi-line auto-centering and vertical offset balancing.

### Stage 4: Synchronized Audio Assembly & Mixing (`audio_mixer.py`)
* **Module:** [`AudioMixer`](file:///Users/shakhzodtojiev/Downloads/Dev/ai-video-dubbing/src/audio_mixer.py#L5-L67)
* **Assembly Algorithm:**
  Individual speech segment clips $[s_0, s_1, \dots, s_{n-1}]$ generated with start offsets $[t_0, t_1, \dots, t_{n-1}]$ are placed onto an empty timeline using FFmpeg's `adelay` filter:
  $$\text{FilterPart}_i = [i:\text{a}]\text{adelay}=\lfloor t_i \times 1000 \rfloor|\lfloor t_i \times 1000 \rfloor[a_i]$$
  The delayed stems are then summed into a continuous speech stream via `amix`:
  $$[a_0][a_1]\dots[a_{n-1}]\text{amix}=\text{inputs}=n:\text{normalize}=0[\text{voice\_out}]$$
* **Dynamic Balancing:**
  The clean instrumental stem and synthesized voice track are blended using weighted volume normalization:
  $$\text{MixFilter} = [0:\text{a}]\text{volume}=0.85[\text{bg}]; [1:\text{a}]\text{volume}=1.35[\text{vox}]; [\text{bg}][\text{vox}]\text{amix}=\text{inputs}=2[\text{out}]$$

### Stage 5: Hardware-Accelerated Video Rendering (`video_builder.py`)
* **Module:** [`VideoBuilder`](file:///Users/shakhzodtojiev/Downloads/Dev/ai-video-dubbing/src/video_builder.py#L9-L85)
* **Video Encoding:**
  * macOS: Apple Silicon hardware encoder `h264_videotoolbox` targeting 9000 kbps bitrate.
  * Linux/CUDA: NVIDIA NVENC `h264_nvenc` with fallback to software `libx264`.
* **Subtitle Card Composite Chain:**
  14 transparent subtitle card PNGs are keyed into the video timeline using chained `enable='between(t, t_start, t_end)'` FFmpeg overlay filters:
  ```text
  [0:v][1:v]overlay=131:972:enable='between(t,0.00,1.25)'[v1];
  [v1][2:v]overlay=131:972:enable='between(t,1.25,2.50)'[v2];
  ...
  [v13][14:v]overlay=131:972:enable='between(t,28.00,30.25)'[vout]
  ```

---

## 3. Directory Layout & Artifact Registry

```text
ai-video-dubbing/
├── data/
│   ├── input/
│   │   └── video.MP4                      # Original vertical video
│   ├── output/
│   │   ├── video_uzbek_full_navoiy.mp4    # Dubbed voice + subtitle cards (Final)
│   │   ├── video_uzbek_dubbed_navoiy.mp4  # Dubbed voice only
│   │   └── video_uzbek_full.mp4           # Edge TTS version for comparison
│   ├── audio/
│   │   ├── stems/                         # Demucs extracted stems
│   │   │   ├── no_vocals.wav              # Isolated background music
│   │   │   ├── vocals.wav                 # Isolated original English vocals
│   │   │   └── ref_speaker.wav            # Reference slice for voice cloning
│   │   ├── navoiy/                        # 10 CosyVoice2/Navoiy speech segments
│   │   ├── tts_segments/                  # Edge TTS segments
│   │   ├── cloned/                        # XTTS-v2 segments
│   │   └── mixed/                         # Assembled master vocal tracks
│   └── subtitle_cards/                    # 14 generated RGBA subtitle plates
├── pretrained_models/
│   ├── CosyVoice2-0.5B/                   # Upstream flow, hift, config, ONNX models
│   └── navoiy-tts/                        # emotion_600h_joint.pt (2.0 GB checkpoint)
├── CosyVoice/                             # CosyVoice runtime submodule
├── navoiy-tts/                            # Navoiy-TTS repository checkout
├── src/                                   # Production source code
└── docs/                                  # Technical documentation suite
```
