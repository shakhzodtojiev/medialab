# CLI Reference & Production Workflows

This document provides a comprehensive operational guide to the **Medialab Super App** command-line interface (`./medialab`) and practical step-by-step production recipes for processing video, audio, images, and subtitles.

---

## 1. Unified CLI Overview (`./medialab`)

The primary command-line tool is the root executable [`medialab`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/medialab) (or `python -m src [command]`):

```bash
./medialab [COMMAND] [OPTIONS]
```

### Top-Level Commands Summary

| Command | Purpose | Key Arguments |
| :--- | :--- | :--- |
| **`status`** | System health, MPS hardware, neural models, voices & jobs audit. | *(none)* |
| **`download`** | Download YouTube video in 4K, 1440p, 1080p via `yt-dlp`. | `<url> [--quality 4k] [--init]` |
| **`probe`** | Inspect video resolution, FPS, duration, and subtitle layout. | `<video>` |
| **`transcribe`** | Transcribe foreign speech with Whisper into timestamps. | `<media> [--model tiny] [--lang en]` |
| **`init`** | Initialize workspace & manifest for a new translation job. | `<video> [--speaker <id>] [--model tiny]` |
| **`auto-subtitles`** | Automatically split manifest speech into subtitle cards. | `<manifest> [--max-chars 26]` |
| **`run`** | Execute full end-to-end dubbing pipeline from manifest/video. | `<target> [--speaker <id>] [--burn-subtitles]` |
| **`thumbnail`** | Generate localized Uzbek YouTube thumbnails. | `[target] [--variant 1-4] [--all]` |
| **`voices`** | Multi-speaker profile manager (list, add, from-video, test). | `list \| add \| from-video \| test` |
| **`video`** | Video engine domain tools (probe, trim, extract-audio, compress, upscale-ai). | `probe \| trim \| extract-audio \| compress \| upscale-ai` |
| **`audio`** | Audio engine domain tools (separate, transcribe, synthesize, master). | `separate \| transcribe \| synthesize \| master` |
| **`image`** | Image engine domain tools (thumbnail, optimize, crop, upscale-ai). | `thumbnail \| optimize \| crop \| upscale-ai` |
| **`subtitles`** | Subtitle engine domain tools (export-srt, export-vtt). | `export-srt \| export-vtt` |
| **`models`** | Choose the TTS engine/voice/model and every other model slot. | `list \| use \| voices \| add-voice \| test \| slots \| set \| reset` |
| **`animate` / `studio` / `designs` / `overlay` / `sfx` / `concepts` / `formats`** | 2D animation, Remotion studio, motion designs, overlays, SFX packs, platform formats. | see Recipes 15-18 |

**Global model flags (work with any command, before or after it):**
`--tts-engine NAME`, `--tts-voice VOICE`, `--tts-model MODEL`, `--use-model SLOT=MODEL` (repeatable).
Without flags the persisted choice in `data/config/models.json` is used (default engine: `navoiy`).

---

## 2. Domain Subcommand Reference

### A. `medialab video` (Video Engine)
* **Probe metadata:**
  ```bash
  ./medialab video probe data/input/video.mp4
  ```
* **Instant stream trimming (zero re-encoding):**
  ```bash
  ./medialab video trim data/input/video.mp4 --start 10.0 --duration 30.0 --output data/output/clip.mp4
  ```
* **Extract audio to WAV or MP3:**
  ```bash
  ./medialab video extract-audio data/input/video.mp4 --output data/audio/extracted.wav --sample-rate 48000
  ```
* **Apple Silicon VideoToolbox compression:**
  ```bash
  ./medialab video compress data/input/video.mp4 --quality high --resolution 1080p --output data/output/compressed.mp4
  ```
* **AI Super-Resolution 4K upscaler via Real-ESRGAN (Apple Silicon GPU):**
  ```bash
  ./medialab video upscale-ai data/input/why_algorithms.mp4 --scale 2 --model realesr-animevideov3 --bitrate 35000k --output data/output/video_4k.mp4
  ```

### B. `medialab audio` (Audio Engine)
* **Meta Demucs stem separation:**
  ```bash
  ./medialab audio separate data/input/video.mp4 --output-dir data/audio/stems/
  ```
* **Whisper speech transcription:**
  ```bash
  ./medialab audio transcribe data/audio/extracted.wav --model tiny --lang en
  ```
* **Navoiy-TTS speech synthesis:**
  ```bash
  ./medialab audio synthesize "Al-Xorazmiy buyuk allomadir." --speaker donolik_sari --output data/audio/test_speech.wav
  ```
* **Broadcast mastering (EBU R128 -14 LUFS + dynamic ducking):**
  ```bash
  ./medialab audio master \
      --background data/audio/stems/no_vocals.wav \
      --vocals data/audio/uzbek_vocals.wav \
      --output data/audio/mastered.wav \
      --bg-volume 0.35 --vocal-volume 1.55
  ```

### C. `medialab image` (Image Engine)
* **Generate localized YouTube thumbnail:**
  ```bash
  ./medialab image thumbnail data/input/thumbnail_maxres.jpg --variant 1
  ```
* **Compress and optimize image (WebP/JPEG):**
  ```bash
  ./medialab image optimize banner.png --max-width 1920 --quality 90 --output banner.webp
  ```
* **Crop to social media aspect ratios (`1:1`, `9:16`, `16:9`, `4:5`):**
  ```bash
  ./medialab image crop photo.jpg --ratio 1:1 --output instagram_post.jpg
  ./medialab image crop photo.jpg --ratio 9:16 --output reels_cover.jpg
  ```
* **AI Super-Resolution upscaling via Real-ESRGAN (720p/1080p -> 4K Ultra HD):**
  ```bash
  ./medialab image upscale-ai data/output/thumbnail.jpg --scale 3 --model realesr-animevideov3 --output data/output/thumbnail_4k.jpg
  ```

### D. `medialab subtitles` (Subtitles Engine)
* **Export job manifest to standard SRT:**
  ```bash
  ./medialab subtitles export-srt data/jobs/why_algorithms/manifest.json --output data/output/subtitles.srt
  ```
* **Export job manifest to WebVTT:**
  ```bash
  ./medialab subtitles export-vtt data/jobs/why_algorithms/manifest.json --output data/output/subtitles.vtt
  ```

---

## 3. Common Production Workflow Recipes

### Recipe 1: Production Uzbek Dubbing with Default Narrator (Donolik Sari)
Executes the full pipeline using Aisha Group's Navoiy-TTS engine with cloned timbre from Donolik Sari, calm philosophical delivery, and synchronized subtitle card overlays:
```bash
# Dub using default Donolik Sari voice profile
python src/pipeline.py

# Or explicitly by name:
python src/pipeline.py --speaker donolik_sari --emotion calm
```
* **Output:** `data/output/video.mp4`

---

### Recipe 2: AI Watermark & Hardcoded Title Inpainting (Standalone)
To clean hardcoded titles, logos, or watermarks from any video without running the full audio dubbing pipeline:
```bash
# Run standalone Big-LaMa video inpainting with 1:1 native resolution & temporal filtering
uv run python -c "
from src.ai_inpaint import AIWatermarkRemover
remover = AIWatermarkRemover()
remover.inpaint_video('data/input/video.MP4', 'data/input/video_clean.mp4', force=True)
"
```
* **Performance on Apple Silicon M2:** ~5.7 fps (907 frames processed in ~158 seconds).
* **RAM Footprint:** ~1.5 GB (Zero risk of Out-Of-Memory crashes on 8 GB Macs).

---

### Recipe 3: Zero-Shot Voice Cloning with the 3 Built-in Voices
Clones speaker vocal timbre and applies emotional inflection using the Navoiy-TTS CosyVoice2 runtime:
```bash
# 1. Donolik Sari (Default) - Calm, contemplative monologue
python src/pipeline.py --speaker donolik_sari --emotion calm

# 2. Najot Nur - Clear, articulate modern conversational voice
python src/pipeline.py --speaker najot_nur --emotion calm

# 3. Nurli Media - Philosophical narrator voice
python src/pipeline.py --speaker nurli_media --emotion calm

# Adjusting tempo:
python src/pipeline.py --speaker donolik_sari --speed 1.05
```
* **Hardware Target:** Apple Silicon Mac (MPS/CPU) or Linux servers with NVIDIA CUDA GPUs (`fp16`).
* **Output:** `data/output/video.mp4`

---

### Recipe 4: Multi-Speaker Voice Profile Management & Named Dubbing
The project includes a dedicated Voice Profile Manager ([`src/speaker_manager.py`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/speaker_manager.py)) enabling custom zero-shot voices:

```bash
# 1. View all registered speakers (Donolik Sari, Najot Nur, Nurli Media)
python src/speaker_manager.py list
# Or via the pipeline:
python src/pipeline.py --list-speakers

# 2. Dub with any built-in speaker
python src/pipeline.py --speaker "Donolik Sari"
python src/pipeline.py --speaker "Najot Nur"
python src/pipeline.py --speaker "Nurli Media"

# 3. Add a new speaker profile from an audio WAV/MP3 file
python src/speaker_manager.py add \
    --name "Alisher Valiyev" \
    --id alisher \
    --audio /path/to/clear_speech.wav \
    --emotion calm \
    --description "Tadbirkorlik va biznes mavzusidagi xotirjam ovoz"

# 4. Extract and register a speaker directly from an existing video
python src/speaker_manager.py from-video \
    --video /path/to/interview.mp4 \
    --name "Jasur Karimov" \
    --start 15.0 \
    --duration 6.0

# 5. Dub a video using your newly registered speaker
python src/pipeline.py --speaker alisher --emotion calm
```

---

### Recipe 5: Demucs Stem Separation Only
Isolates the background instrumental music and dry vocals from a new video without synthesizing speech:
```bash
python src/pipeline.py --mode separate --input data/input/video.MP4
```
* **Outputs in `data/audio/stems/`:**
  * `no_vocals.wav` (Clean instrumental score).
  * `vocals.wav` (Isolated original actor vocals).
  * `ref_speaker.wav` (Reference audio slice).

---

### Recipe 6: Translating & Localizing Any New Video from Scratch
Medialab supports an automated 3-step workflow for translating **any new video** (vertical Reels/Shorts or widescreen YouTube videos):

#### Step 1: Initialize Project & Transcribe Foreign Speech
```bash
# Probes resolution, extracts Demucs stems, transcribes speech with Whisper, and creates a manifest:
python -m src.cli init data/input/my_video.mp4 --transcribe --speaker donolik_sari
```
* Generates a project workspace at: `data/jobs/my_video/`.
* Creates an editable translation manifest at: `data/jobs/my_video/manifest.json`.

#### Step 2: Edit or Translate the Uzbek Text
Open `data/jobs/my_video/manifest.json` and insert your translated Uzbek sentences into the `"text"` fields:
```json
{
  "start": 0.0,
  "end": 3.5,
  "text": "O'zbek tilidagi tarjima qatori.",
  "source_text": "Original speech transcribed by Whisper."
}
```
* Optional: Regenerate subtitle card plate splits at any time:
  ```bash
  python -m src.cli auto-subtitles data/jobs/my_video/manifest.json
  ```

#### Step 3: Run Full Dubbing & Localization
```bash
# Dub the new video using your edited manifest:
python -m src.cli run data/jobs/my_video/manifest.json

# Or with any specific cloned voice:
python -m src.cli run data/jobs/my_video/manifest.json --speaker "Najot Nur"
```
* **Output:** `data/jobs/my_video/output/my_video.mp4`

---

### Recipe 7: Standalone Video Probe & Layout Inspection
To inspect any video's dimensions, orientation, and automatically computed subtitle card layout:
```bash
python -m src.cli probe data/input/any_video.mp4
```

---

### Recipe 8: Rebuilding Localized Video without Re-Inpainting
If you have already generated `data/input/video_clean.mp4` and only want to re-render subtitles or re-mix audio:
```bash
uv run python -c "
from src.video_builder import VideoBuilder
from src.subtitle_cards import SubtitleCardRenderer
from src.config import SUBTITLE_CARDS_DATA, SUBTITLES_DIR, MIXED_DIR, OUTPUT_DIR
from pathlib import Path

clean_video = Path('data/input/video_clean.mp4')
final_audio = MIXED_DIR / 'uzbek_final_audio.wav'
out_master = OUTPUT_DIR / 'video.mp4'

renderer = SubtitleCardRenderer()
renderer.render_all(SUBTITLE_CARDS_DATA, SUBTITLES_DIR)
VideoBuilder.build_full(clean_video, final_audio, SUBTITLES_DIR, out_master, SUBTITLE_CARDS_DATA)
print('Master video successfully rebuilt at:', out_master)
"
```
Takes only ~5–6 seconds on Apple Silicon.

---

### Recipe 9: Production Master Dubbing with Frame-Locked Sync & Zero Subtitles
For pure dubbed videos (such as YouTube documentaries, BBC Ideas, etc.) where zero burned-in subtitles are required, 100% natural Uzbek spoken pronunciation is demanded, and audio must strictly align with visual scene transitions without unnatural speedup:

```bash
# Execute master production dubbing via Medialab CLI
./medialab run data/jobs/why_algorithms/manifest.json
```
* **Key Operations:**
  1. Loads job manifest and verifies all 23 speech segments against their visual scene timestamps (`seg.start`).
  2. Assembles vocal track with silence trimming (`AudioMixer.trim_silence`) and visual anchor locks.
  3. Mixes with clean Demucs background stems (`no_vocals.wav`) mastered at `-14 LUFS` EBU R128.
  4. Muxes into clean H.264 1080p 25fps video with zero burned-in subtitles.
  5. Enforces single output guarantee: `data/output/video.mp4`.

---

### Recipe 10: Generating Localized Thumbnails (Video or Image)
Generates eye-catching, high-contrast Uzbek localized thumbnails with drop shadows directly from video or base image:

```bash
# Generate default YouTube thumbnail directly from video (no separate image needed!)
./medialab thumbnail data/input/why_algorithms.mp4

# Generate complete multi-platform social pack (YouTube, Instagram 1:1, Reels 9:16, Feed 4:5)
./medialab thumbnail data/input/why_algorithms.mp4 --platform all

# Generate Instagram Reels / Shorts (9:16) thumbnail specifically
./medialab thumbnail data/input/why_algorithms.mp4 --platform reels

# Inspect video and extract 6 candidate frames to choose the best one
./medialab thumbnail data/input/why_algorithms.mp4 --candidates
# Or at a specific timestamp:
./medialab thumbnail data/input/why_algorithms.mp4 --timestamp 45.0 --platform all

# Generate with custom headline text boxes
./medialab thumbnail \
    --text1 "AL-XORAZMIY" \
    --text2 "DUNYONI QANDAY" \
    --text3 "O'ZGARTIRDI?"
```

---

### Recipe 11: End-to-End Python SDK Workflow (`import medialab as ml`)
For developers automating workflows or integrating Medialab into external Python applications:

```python
import medialab as ml

# 1. Check system status & models
status = ml.status()

# 2. Inspect video container
meta = ml.video.probe("data/input/my_video.mp4")
print(f"Video: {meta.width}x{meta.height}, {meta.fps}fps, {meta.duration:.1f}s")

# 3. Extract and isolate background music
stems_dir = "data/jobs/my_video/stems"
no_vocals, vocals = ml.audio.separate("data/input/my_video.mp4", output_dir=stems_dir)

# 4. Transcribe original foreign speech
segments = ml.audio.transcribe(vocals, model_size="tiny", language="en")

# 5. Normalize Uzbek script and synthesize speech
uzbek_text = ml.linguistics.normalize("1986-yil 15-mayda birinchi algoritm ishlab chiqildi.")
tts_text = ml.linguistics.apply_orthoepy(uzbek_text)
speech_wav = ml.audio.synthesize(tts_text, speaker="donolik_sari")

# 6. Master broadcast audio and mux final video
master_wav = ml.audio.master(no_vocals, speech_wav, "data/jobs/my_video/master.wav")
final_video = ml.video.dub("data/input/my_video.mp4", master_wav, "data/output/video.mp4")

# 7. Render localized thumbnails directly from video for all platforms!
ml.image.generate_multiplatform_pack("data/input/my_video.mp4", variant="1")
print(f"✅ Workflow complete: {final_video}")
```

---

### Recipe 12: Standalone Video Keyframe Extraction & Candidate Browsing
To extract video keyframes or browse candidates without running the full dubbing pipeline:

```bash
# Auto-detect and extract optimal keyframe
./medialab video extract-frame data/input/my_video.mp4

# Extract frame at exact timestamp
./medialab video extract-frame data/input/my_video.mp4 --timestamp 14.5 --output data/output/frame_14s.jpg

# Extract 6 candidate frames across timeline for selection
./medialab video extract-candidates data/input/my_video.mp4 --count 6
```

---

### Recipe 13: 4K Ultra HD Video & Image Super-Resolution

#### A. Fast Broadcast 4K Mastering (~85s for 3-minute video):
Uses Apple Silicon VideoToolbox hardware encoder with mathematical Lanczos sinc-interpolation filter. Produces broadcast-standard 3840x2160 video at 38–40 Mbps with 320 kbps Studio AAC and embeds official 4K cover art:

```bash
# Python SDK:
python -c "
import medialab as ml
ml.video.dub('data/input/why_algorithms.mp4', 'data/jobs/why_algorithms/audio/master.wav', 'data/output/video.mp4', resolution='4k', video_bitrate='40000k')
"
```

#### B. Deep Neural AI Super-Resolution via Real-ESRGAN:
Processes every single frame using Tencent ARC Lab's Real-ESRGAN neural network (`realesr-animevideov3` for animation/motion graphics or `realesrgan-x4plus` for photorealistic footage):

```bash
# Full video AI upscale (Apple Silicon GPU / Vulkan):
./medialab video upscale-ai data/input/why_algorithms.mp4 \
    --scale 2 \
    --model realesr-animevideov3 \
    --bitrate 35000k \
    --output data/output/video.mp4

# Image AI upscale (Thumbnail 1280x720 -> 3840x2160 in ~3 seconds):
./medialab image upscale-ai data/output/thumbnail.jpg \
    --scale 3 \
    --model realesr-animevideov3 \
    --output data/output/thumbnail.jpg
```

---

### Recipe 14: Cloud GPU Server Offloading (RunPod / Vast.ai)

For fast batch processing (rendering 4 700 frames in 3–4 minutes instead of 2.2 hours):

1. **Provision GPU Instance:**
   - Provider: [RunPod.io](https://runpod.io) or [Vast.ai](https://vast.ai)
   - GPU: 1x NVIDIA RTX 4090 (24 GB VRAM) — Cost: ~$0.35–$0.45/hour
   - Template: PyTorch / Ubuntu 22.04 + CUDA 12.x
2. **Execute Headless Inference:**
   ```bash
   # Clone and run Real-ESRGAN with CUDA FP16:
   git clone https://github.com/xinntao/Real-ESRGAN.git && cd Real-ESRGAN
   pip install basicsr facexlib gfpgan torchvision
   python inference_realesrgan_video.py \
       -i /workspace/input_video.mp4 \
       -o /workspace/output_4k.mp4 \
       -n realesr-animevideov3 \
       -s 2 \
       --fps 25
   ```
3. **Economics:** 3-minute video processing completes in ~3.2 minutes at a total cloud cost of **~$0.03 (~400 UZS)**.

---

### Recipe 15: YouTube & Instagram Multi-Format Motion Rendering (`formats` + `studio`)
Inspect canonical dimensions, Remotion compositions, cover stills, and EBU R128 mastering rules, then render tailored outputs:

```bash
# View canonical presets for YouTube (16:9 / 9:16) & Instagram (9:16 Reels / 4:5 Feed / 1:1 Square)
./medialab formats

# Render YouTube 4K Widescreen (3840x2160 + ViralThumbnail4K cover)
./medialab studio storyboard.json --format youtube --resolution 4k

# Render Instagram Reels / YouTube Shorts (1080x1920 + mobile UI safe zones + ViralThumbnail9x16)
./medialab studio storyboard.json --format instagram

# Render Instagram Feed Portrait (1080x1350) or Square Post (1080x1080)
./medialab studio storyboard.json --format feed
./medialab studio storyboard.json --format square
```

---

### Recipe 16: Selectable UI/UX Motion Design Templates (`designs`)
Browse all 9 built-in design templates (`tech_neon`, `editorial_gold`, `corporate_clean`, `viral_kinetic`, `apple_keynote`, `emerald_heritage`, `editorial_white`, `brand_story`, `crimson_collage`), scaffold starters, initialize projects, or render previews:

```bash
# 1. List available design templates and preview readiness
./medialab designs list

# 2. Initialize an Instagram Reels storyboard using Crimson Kinetic Collage
./medialab designs init crimson_collage --format instagram --name my_collage_reel

# 3. Render preview clips + orientation-matched cover thumbnails
./medialab designs preview brand_story --format instagram
./medialab designs preview editorial_white --format youtube
```

---

### Recipe 17: Video-to-Motion Overlays & Semantic Object Animations (`overlay` + `concepts`)
Automatically transcribe speech from an existing talking-head/screen video and layer animated motion cards, split-screens, or bespoke 2D semantic vector objects (`mind` / "inson aqli", `idea`, `money`, `growth`, `strategy`, `audience`, `time`, `problem`, `success`, `camera_media`, `security`, `rocket_launch`):

```bash
# List all 12 spoken semantic concepts & their vector animations
./medialab concepts

# Option A: Two-step editable workflow (transcribe -> edit overlay_storyboard.json -> render)
./medialab overlay init data/input/clip.mp4 --design crimson_collage --format instagram
./medialab overlay render data/jobs/clip_overlay/overlay_storyboard.json --sfx collage_studio

# Option B: One-shot automated video + motion overlay + auto-matched B-Roll folder & ducked music
./medialab overlay auto data/input/clip.mp4 --design brand_story --format instagram \
    --broll-dir assets/broll --music music.mp3

# Option C: One-shot overlay + dub into native Uzbek via Navoiy-TTS (plus optional captions)
./medialab overlay auto data/input/english_clip.mp4 --dub --speaker donolik_sari --design editorial_white --captions
```

---

### Recipe 18: Procedural SFX Effect Templates & Custom WAV Packs (`sfx`)
Audition, scaffold, or customize 48kHz stereo sound effect presets matched to each design style:

```bash
# List the 7 curated SFX templates and 14 studio WAV sounds
./medialab sfx list

# Regenerate catalog.json, core_pack/*.wav, and demo_mix.wav in templates/sfx/
./medialab sfx scaffold

# Audition an individual sound or template into a test WAV
./medialab sfx test collage_studio
./medialab sfx test camera_shutter --output shutter_preview.wav

# Render with an explicit SFX template, custom WAV folder, custom background music, or no SFX
./medialab studio storyboard.json --design brand_story --sfx brand_cinema --music track.mp3
./medialab studio storyboard.json --sfx-pack ./my_custom_wavs/ --captions
./medialab studio storyboard.json --no-sfx
```

---

### Recipe 19: Pro Video & Audio Editing Suite (B-Roll, Jump-Cut, Concat, Color Grade, Reframe, Speed)
Edit any raw video, A-Roll/B-Roll footage, or audio track directly via Apple Silicon / FFmpeg acceleration:

```bash
# 1. Insert B-Roll footage onto A-Roll speaker (fullscreen cutaway or Picture-in-Picture corner window)
./medialab video broll speaker.mp4 broll_product.mp4 --start 4.5 --duration 3.2 --mode pip --pip-pos top-right
./medialab video broll speaker.mp4 broll_city.mp4 --start 10.0 --duration 4.0 --mode fullscreen

# 2. Auto Jump-Cut: strip awkward silences & dead air cleanly
./medialab video jumpcut raw_talking.mp4 --threshold -34dB --min-silence 0.45

# 3. Join multiple clips with smooth xfade + acrossfade transitions
./medialab video concat intro.mp4 main.mp4 outro.mp4 --transition smoothleft --fade-sec 0.4 --output merged.mp4

# 4. Cinematic color grading looks (cinematic, noir, warm_editorial, vibrant_reels, clean_studio)
./medialab video grade clip.mp4 --preset cinematic

# 5. Speed adjust (0.25x..4.0x) with pitch-safe audio & Smart Reframe (YouTube <-> Instagram)
./medialab video speed clip.mp4 --factor 1.25
./medialab video reframe youtube_16x9.mp4 --platform instagram                # blurred backdrop + centered video
./medialab video reframe youtube_16x9.mp4 --platform instagram --smart-track  # subject-tracked full-bleed crop
./medialab video reframe youtube_16x9.mp4 --platform feed --crop              # tight 4:5 center crop

# 6. Polish raw microphone speech (-14 LUFS broadcast EQ) and apply smooth audio fades
./medialab audio enhance raw_voice.wav
./medialab audio fade video.mp4 --fade-in 0.35 --fade-out 0.60
```

---

### Recipe 20: Choosing Any Model at Any Time (`models`)

```bash
# 1. See every engine, the active one, and every model slot
./medialab models

# 2. Make a TTS engine the default (persisted in data/config/models.json)
./medialab models use elevenlabs --voice rustamjon
./medialab models use voicelab --voice amir --model lison-v2
./medialab models use navoiy                          # local, offline, free

# 3. One run only (nothing persisted)
./medialab animate storyboard.json --tts-engine elevenlabs --tts-voice farruh
./medialab run data/jobs/<job>/manifest.json --tts-engine voicelab --tts-voice jasur

# 4. Voices of an engine, live VoiceLab catalogue, add your own alias
./medialab models voices elevenlabs
./medialab models voices voicelab --remote
./medialab models add-voice elevenlabs mynarrator <voice_id>

# 5. Listen before committing to a voice (writes data/audio/test_<engine>_<voice>.wav)
./medialab models test --engine elevenlabs --voice abror --text "Assalomu alaykum!"

# 6. Other model slots: STT, aligner, Uzbek ASR judge, separator, upscaler, inpaint
./medialab models slots
./medialab models set transcriber medium
./medialab models reset transcriber
./medialab run manifest.json --use-model separator=htdemucs_ft --use-model aligner=small
```

Per project: add `"tts_engine": "elevenlabs", "tts_voice": "farruh"` to a storyboard, overlay project or job manifest.
Switching engines never mixes takes: each engine/voice has its own `audio/tts_<engine>_<voice>/` folder, and an
unchanged scene reuses its QC'd take (no model load, no credits). Details: [MODEL_SELECTION.md](MODEL_SELECTION.md).
