# CLI Reference & Production Workflows

This document provides a comprehensive operational guide to the **medialab Super App** command-line interface (`./medialab`) and practical step-by-step production recipes for processing video, audio, images, and subtitles.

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
| **`refs`** | Style references in `references/`: list the sets, stills of a clip (`frames <clip>`), copy your own Pinterest boards at full size (`pinterest [--board B]`, official API, `PINTEREST_ACCESS_TOKEN` in `.env`), or a YouTube video/Short/playlist up to 4K SDR, made playable in QuickTime (HEVC + AAC), with stills and `videos.json` (`youtube <url> [--name N] [--start 1:15 --end 1:40] [--playlist]`). | `[list \| frames <clip> [--n 8] \| pinterest [--board B] \| youtube <url> …]` |
| **`download`** | Download YouTube video in 4K, 1440p, 1080p via `yt-dlp`. | `<url> [--quality 4k] [--init]` |
| **`probe`** | Inspect video resolution, FPS, duration, and subtitle layout. | `<video>` |
| **`transcribe`** | Transcribe foreign speech with Whisper into timestamps. | `<media> [--model tiny] [--lang en]` |
| **`init`** | Initialize workspace & manifest for a new translation job. | `<video> [--speaker <id>] [--model tiny]` |
| **`auto-subtitles`** | Automatically split manifest speech into subtitle cards. | `<manifest> [--max-chars 26]` |
| **`run`** | Execute full end-to-end dubbing pipeline from manifest/video. | `<target> [--speaker <id>] [--burn-subtitles]` |
| **`cover`** (alias `thumbnail`) | Remotion `DubCover` for a dubbed video or image (YouTube, Instagram 1:1, Reels 9:16, Feed 4:5). A film's one cover is `remotion thumbnail`. | `[target] [--platform youtube\|instagram\|reels\|feed\|all] [--variant 1-4] [--all] [--text1..3]` |
| **`voices`** | Multi-speaker profile manager (list, add, from-video, test). | `list \| add \| from-video \| test` |
| **`video`** | Video engine domain tools (probe, trim, extract-audio, compress, upscale-ai). | `probe \| trim \| extract-audio \| compress \| upscale-ai` |
| **`audio`** | Audio engine domain tools (separate, transcribe, synthesize, master). | `separate \| transcribe \| synthesize \| master` |
| **`image`** | Image engine domain tools (thumbnail, optimize, crop, upscale-ai). | `thumbnail \| optimize \| crop \| upscale-ai` |
| **`subtitles`** | Subtitle engine domain tools (export-srt, export-vtt). | `export-srt \| export-vtt` |
| **`models`** | Choose the TTS engine/voice/model and every other model slot. | `list \| use \| voices \| add-voice \| test \| slots \| set \| reset` |
| **`remotion`** | Remotion MedKit: render a resolved storyboard with React templates, original narration kept, QA-gated 4K (local or Remotion Lambda). | `icons \| export \| render \| lambda-deploy \| publish \| thumbnail` (Recipe 20) |
| **`formats`** | YouTube / Instagram size presets. | - |

Pictures (viral templates, DocFilm, MedKit) are rendered with Remotion in `studio/`; see Recipes 15-16 and 19-20.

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
  ./medialab video trim data/input/video.mp4 --start 10.0 --duration 30.0 --output ~/Downloads/medialab/clip.mp4
  ```
* **Extract audio to WAV or MP3:**
  ```bash
  ./medialab video extract-audio data/input/video.mp4 --output data/audio/extracted.wav --sample-rate 48000
  ```
* **Apple Silicon VideoToolbox compression:**
  ```bash
  ./medialab video compress data/input/video.mp4 --quality high --resolution 1080p --output ~/Downloads/medialab/compressed.mp4
  ```
* **AI Super-Resolution 4K upscaler via Real-ESRGAN (Apple Silicon GPU):**
  ```bash
  ./medialab video upscale-ai data/input/why_algorithms.mp4 --scale 2 --model realesr-animevideov3 --bitrate 35000k --output ~/Downloads/medialab/video_4k.mp4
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
* **Remotion cover for an image (`DubCover`):**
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
  ./medialab image upscale-ai ~/Downloads/medialab/thumbnail.jpg --scale 3 --model realesr-animevideov3 --output ~/Downloads/medialab/thumbnail_4k.jpg
  ```

### D. `medialab subtitles` (Subtitles Engine)
* **Export job manifest to standard SRT:**
  ```bash
  ./medialab subtitles export-srt data/jobs/why_algorithms/manifest.json --output ~/Downloads/medialab/subtitles.srt
  ```
* **Export job manifest to WebVTT:**
  ```bash
  ./medialab subtitles export-vtt data/jobs/why_algorithms/manifest.json --output ~/Downloads/medialab/subtitles.vtt
  ```

### E. `medialab remotion` (Remotion MedKit)
* **Icons:** `./medialab remotion icons` lists the SVG pictograms (`studio/src/medkit/art/icons.tsx`; preview: Still `MedIcons` in Studio)
* **Export a job:** `./medialab remotion export <storyboard.json> --audio <finished video or WAV> [--name <job>]`
* **Render:** `./medialab remotion render <job> [--title <publish title> | --output <mp4>] [--draft] [--frames A-B] [--scale 2] [--concurrency N] [--audio-source <video>] [--cover <jpg>] [--lambda [--max-lambdas 9] [--frames-per-lambda N]]`
* **Cloud bundle:** `./medialab remotion lambda-deploy` (after any template/icon/Lottie change)
* **QA gate only:** `./medialab remotion publish <x.qa_pending.mp4> --output <final.mp4> [--audio-source <video>] [--cover <jpg>]`

---

## 3. Common Production Workflow Recipes

### Recipe 1: Production Uzbek Dubbing with Default Narrator (Donolik Sari)
Executes the full pipeline using Aisha Group's Navoiy-TTS engine with cloned timbre from Donolik Sari, calm philosophical delivery, and synchronized subtitle card overlays:
```bash
# Dub using default Donolik Sari voice profile
python src/dubbing/pipeline.py

# Or explicitly by name:
python src/dubbing/pipeline.py --speaker donolik_sari --emotion clone
```
* **Output:** `~/Downloads/medialab/video.mp4`

---

### Recipe 2: AI Watermark & Hardcoded Title Inpainting (Standalone)
To clean hardcoded titles, logos, or watermarks from any video without running the full audio dubbing pipeline:
```bash
# Run standalone Big-LaMa video inpainting with 1:1 native resolution & temporal filtering
uv run python -c "
from src.media.ai_inpaint import AIWatermarkRemover
remover = AIWatermarkRemover()
remover.inpaint_video('data/input/video.MP4', 'data/input/video_clean.mp4', force=True)
"
```
* **Performance on Apple Silicon M2:** ~5.7 fps (907 frames processed in ~158 seconds).
* **RAM Footprint:** ~1.5 GB (Zero risk of Out-Of-Memory crashes on 8 GB Macs).

---

### Recipe 3: Zero-Shot Voice Cloning with the 4 Built-in Voices
Clones speaker vocal timbre and applies emotional inflection using the Navoiy-TTS CosyVoice2 runtime:
```bash
# 1. Donolik Sari (Default) - Calm, contemplative monologue
python src/dubbing/pipeline.py --speaker donolik_sari --emotion clone

# 2. Najot Nur - Clear, articulate modern conversational voice
python src/dubbing/pipeline.py --speaker najot_nur --emotion clone

# 3. Nurli Media - Philosophical narrator voice
python src/dubbing/pipeline.py --speaker nurli_media --emotion clone

# 4. Afzal Rafiqov - Calm, solemn reader
python src/dubbing/pipeline.py --speaker afzal_rafiqov --emotion clone

# Adjusting tempo:
python src/dubbing/pipeline.py --speaker donolik_sari --speed 1.05
```
* **Hardware Target:** Apple Silicon Mac (MPS/CPU) or Linux servers with NVIDIA CUDA GPUs (`fp16`).
* **Output:** `~/Downloads/medialab/video.mp4`

---

### Recipe 4: Multi-Speaker Voice Profile Management & Named Dubbing
The project includes a dedicated Voice Profile Manager ([`src/voice/speaker_manager.py`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/voice/speaker_manager.py)) enabling custom zero-shot voices:

```bash
# 1. View all registered speakers (Donolik Sari, Najot Nur, Nurli Media, Afzal Rafiqov)
python src/voice/speaker_manager.py list
# Or via the pipeline:
python src/dubbing/pipeline.py --list-speakers

# 2. Dub with any built-in speaker
python src/dubbing/pipeline.py --speaker "Donolik Sari"
python src/dubbing/pipeline.py --speaker "Najot Nur"
python src/dubbing/pipeline.py --speaker "Nurli Media"

# 3. Add a new speaker profile from an audio WAV/MP3 file
python src/voice/speaker_manager.py add \
    --name "Alisher Valiyev" \
    --id alisher \
    --audio /path/to/clear_speech.wav \
    --emotion calm \
    --description "Calm voice for business and entrepreneurship topics"

# 4. Extract and register a speaker directly from an existing video
python src/voice/speaker_manager.py from-video \
    --video /path/to/interview.mp4 \
    --name "Jasur Karimov" \
    --start 15.0 \
    --duration 6.0

# 5. Dub a video using your newly registered speaker
python src/dubbing/pipeline.py --speaker alisher --emotion calm
```

---

### Recipe 5: Demucs Stem Separation Only
Isolates the background instrumental music and dry vocals from a new video without synthesizing speech:
```bash
python src/dubbing/pipeline.py --mode separate --input data/input/video.MP4
```
* **Outputs in `data/audio/stems/`:**
  * `no_vocals.wav` (Clean instrumental score).
  * `vocals.wav` (Isolated original actor vocals).
  * `ref_speaker.wav` (Reference audio slice).

---

### Recipe 6: Translating & Localizing Any New Video from Scratch
medialab supports an automated 3-step workflow for translating **any new video** (vertical Reels/Shorts or widescreen YouTube videos):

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
python -m src.cli run data/jobs/my_video/manifest.json --speaker "Donolik Sari"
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
from src.media.video_builder import VideoBuilder
from src.remotion.subtitles import render_cards
from src.core.config import SUBTITLE_CARDS_DATA, SUBTITLES_DIR, MIXED_DIR, OUTPUT_DIR
from pathlib import Path

clean_video = Path('data/input/video_clean.mp4')
final_audio = MIXED_DIR / 'uzbek_final_audio.wav'
out_master = OUTPUT_DIR / 'video.mp4'

render_cards(SUBTITLE_CARDS_DATA, SUBTITLES_DIR)  # Remotion SubtitleCard plates
VideoBuilder.build_full(clean_video, final_audio, SUBTITLES_DIR, out_master, SUBTITLE_CARDS_DATA)
print('Master video successfully rebuilt at:', out_master)
"
```
Takes only ~5–6 seconds on Apple Silicon.

---

### Recipe 9: Production Master Dubbing with Frame-Locked Sync & Zero Subtitles
For pure dubbed videos (such as YouTube documentaries, BBC Ideas, etc.) where zero burned-in subtitles are required, 100% natural Uzbek spoken pronunciation is demanded, and audio must strictly align with visual scene transitions without unnatural speedup:

```bash
# Execute master production dubbing via medialab CLI
./medialab run data/jobs/why_algorithms/manifest.json
```
* **Key Operations:**
  1. Loads job manifest and verifies all 23 speech segments against their visual scene timestamps (`seg.start`).
  2. Assembles vocal track with silence trimming (`AudioMixer.trim_silence`) and visual anchor locks.
  3. Mixes with clean Demucs background stems (`no_vocals.wav`) mastered at `-14 LUFS` EBU R128.
  4. Muxes into clean H.264 1080p 25fps video with zero burned-in subtitles.
  5. Writes the master: `~/Downloads/medialab/video.mp4` (other files there are never touched).

---

### Recipe 10: Covers for a Dubbed Video (Remotion `DubCover`)
Three headline plates on the video's best frame, rendered by Remotion (`studio/src/dubbing/DubCover.tsx`):

```bash
# YouTube cover straight from the video (best keyframe is picked automatically)
./medialab cover data/input/why_algorithms.mp4

# All four platforms in one Remotion batch (YouTube 16:9, Instagram 1:1, Reels 9:16, Feed 4:5)
./medialab cover data/input/why_algorithms.mp4 --platform all

# Look at 6 candidate frames first, or use a given second
./medialab cover data/input/why_algorithms.mp4 --candidates
./medialab cover data/input/why_algorithms.mp4 --timestamp 45.0 --platform all

# Own headline
./medialab cover data/input/why_algorithms.mp4 --text1 "AL-XORAZMIY" --text2 "DUNYONI QANDAY" --text3 "O'ZGARTIRDI?"
```
A film's one cover is still `./medialab remotion thumbnail`.

---

### Recipe 11: End-to-End Python SDK Workflow (`from src import sdk as ml`)
For developers automating workflows or integrating medialab into external Python applications:

```python
from src import sdk as ml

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
final_video = ml.video.dub("data/input/my_video.mp4", master_wav, "~/Downloads/medialab/video.mp4")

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
./medialab video extract-frame data/input/my_video.mp4 --timestamp 14.5 --output ~/Downloads/medialab/frame_14s.jpg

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
from src import sdk as ml
ml.video.dub('data/input/why_algorithms.mp4', 'data/jobs/why_algorithms/audio/master.wav', '~/Downloads/medialab/video.mp4', resolution='4k', video_bitrate='40000k')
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
    --output ~/Downloads/medialab/video.mp4

# Image AI upscale (Thumbnail 1280x720 -> 3840x2160 in ~3 seconds):
./medialab image upscale-ai ~/Downloads/medialab/thumbnail.jpg \
    --scale 3 \
    --model realesr-animevideov3 \
    --output ~/Downloads/medialab/thumbnail.jpg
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

### Recipe 15: Viral Templates (reels, films, covers)

10 ready styles in `studio/src/viral/` (catalogue: `studio/src/viral/TEMPLATES.md`), each with its own sound pack
and visual FX locked to the animation.

```bash
uv run python -m src.audio.viral_sfx                       # build sound packs -> studio/public/sfx/viral/
cd studio
npx remotion studio                                        # folders Viral-01-neon ... Viral-07-confetti
node scripts/viral-preview.mjs out/preview neon,arena       # quick half-size stills of chosen templates
npx remotion render src/index.ts neon-reel out/reel.mp4 --scale 2            # 4K reel 2160x3840
npx remotion render src/index.ts neon-film out/film.mp4 --scale 2            # 4K film 3840x2160
npx remotion still  src/index.ts neon-cover out/cover.jpg --scale 2          # 4K cover
npx remotion render src/index.ts arena-reel out/my.mp4 --props my_spec.json   # your own beats/voice
```

A spec (`ViralSpec`, `studio/src/viral/types.ts`) holds the template, beats, optional `audio` (voice), `music`,
`sfx` / `sfxVolume`, `fx` and the cover. With a voice track the effects duck to 0.55.

Voice and word-synced captions (after the silent cut is approved; ask which voice first):

```bash
uv run python -m src.films.viral_voice preview <name> --render   # silent check: estimated timing + captions
uv run python -m src.films.viral_voice voice   <name>            # ElevenLabs takes, free reuse of identical lines
uv run python -m src.films.viral_voice mix     <name>            # timing from the takes, forced-aligned captions
uv run python -m src.films.viral_voice render  <name> --final    # 4K, -14 LUFS, QA -> ~/Downloads/medialab/<title>/
```

---

### Recipe 16: DocFilm Documentary

A film is only `data/jobs/<job>/shots.json` (plus SCRIPT.md / RESEARCH.md for people); worked examples in
`projects/` (the project registry), object catalogue in `studio/src/docfilm/CATALOG.md`, full workflow in the `docfilm` skill.

```bash
uv run python -m src.films.docfilm check  <job>                  # kinds exist, no digits / hard words in speech
uv run python -m src.films.docfilm stills <job>                  # contact sheet before voicing
uv run python -m src.films.docfilm voice  <job> [--redo id,id]   # one take per line, Uzbek ASR checked
uv run python -m src.films.docfilm mix    <job>                  # vocals + clinic card -> audio.m4a, real timing
uv run python -m src.films.docfilm render <job> --final --title "<publish title>"
uv run python -m src.films.docfilm reel   <job>                  # Instagram reel from the same film
uv run python -m src.films.docfilm cover  <job>                  # the one cover -> ~/Downloads/medialab/<title>.jpg (+ embed)
uv run python -m src.films.docfilm description <job>             # YouTube text: chapters, sources, clinic
```

**Start from a clinic article.** `./medialab article` turns an article (a yangizamon.uz page URL, or a local
`.html`, `.md` or `.json` file) into a draft `shots.json`: the opening paragraphs become the hook, each section a
numbered chapter, every sentence one shot (Latin narration with numbers in words, Cyrillic headlines, medical
acronyms kept in Latin), and the clinic call at the end. Shots start as neutral `question` / `laserWrite` cards:
swap in the right catalogue objects before voicing. It never overwrites an edited draft without `--force`.

```bash
./medialab article https://yangizamon.uz/blog/<slug> --job <job>   # -> data/jobs/<job>/shots.json + article.json
./medialab article notes/maqola.md --job <job> --max-words 300 --max-chapters 4
uv run python -m src.films.docfilm check <job>                      # the draft passes; then edit, stills, voice
```

---

### Recipe 17: Pro Video & Audio Editing Suite (B-Roll, Jump-Cut, Concat, Color Grade, Reframe, Speed)
Edit any raw video, A-Roll/B-Roll footage, or audio track directly via Apple Silicon / FFmpeg acceleration:

```bash
# 1. Insert B-Roll footage onto A-Roll speaker (fullscreen cutaway or Picture-in-Picture corner window)
./medialab video broll speaker.mp4 broll_product.mp4 --start 4.5 --duration 3.2 --mode pip --pip-pos top-right
./medialab video broll speaker.mp4 broll_city.mp4 --start 10.0 --duration 4.0 --mode fullscreen

# 2. Auto Jump-Cut: strip awkward silences & dead air cleanly
./medialab video jumpcut raw_talking.mp4 --threshold -34dB --min-silence 0.45

# 3. Join clips with hard cuts (a transition is a Remotion job)
./medialab video concat intro.mp4 main.mp4 outro.mp4 --output merged.mp4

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

### Recipe 18: Choosing Any Model at Any Time (`models`)

```bash
# 1. See every engine, the active one, and every model slot
./medialab models

# 2. Make a TTS engine the default (persisted in data/config/models.json)
./medialab models use elevenlabs --voice farruh
./medialab models use voicelab --voice amir --model lison-v2
./medialab models use navoiy                          # local, offline, free

# 3. One run only (nothing persisted)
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

Per project: add `"tts_engine": "elevenlabs", "tts_voice": "farruh"` to a job manifest.
Switching engines never mixes takes: each engine/voice has its own `audio/tts_<engine>_<voice>/` folder, and an
unchanged scene reuses its QC'd take (no model load, no credits). Details: [MODEL_SELECTION.md](MODEL_SELECTION.md).

---

### Recipe 19: Viral Motion Effects & Objects (Remotion toolkit)

Installed for Claude Code: the official **Remotion plugin** (14 skills: best practices, effects, Lottie,
transitions, captions, render, Elements ...), the official **LottieFiles `motion-design`** skill
(`.claude/skills/motion-design/`), the project skill **`medialab-video`** (`.claude/skills/medialab-video/`) and the
LottieFiles **`creator-mcp`** server (sign in once with `/mcp`).

```bash
cd studio
npx remotion studio                                                  # live preview (Elements browser included)
node scripts/viral-preview.mjs out/preview                            # smoke test: stills of all 10 templates
npx remotion elements use <element-page-url> --composition <id>     # add a ready component (Remotion Elements, Remocn, snapcn)
npx remotion upgrade                                                 # keep every @remotion/* on one version
```

Effects in `studio/src/shared/FxKit.tsx`: `LottieAsset` (files in `studio/public/lottie/`), `LightLeakOverlay`,
`DrawPath`, `NoiseDrift`, `HandUnderline` / `HandHighlight` / `HandCircle`; plus `@remotion/effects`
(glow, blur, chromatic aberration, light leak ...), `@remotion/shapes`, `@remotion/motion-blur` `Trail`,
`@remotion/google-fonts` (use `cyrillic-ext` for ў қ ғ ҳ). All motion must be driven by `useCurrentFrame()`.


### Recipe 20: Rebuild an Explainer in Remotion with Its Original Voice (`remotion`)

The **MedKit** templates (`studio/src/medkit/`) render any resolved medialab storyboard in Remotion: one React
template per `scene_type`, the medical hero art and 37 pictograms as SVG components, the same palette and
timing. The narration of an existing video is reused bit-for-bit, so nothing is re-voiced.

```bash
# 1. pictogram names a storyboard may use (SVG, studio/src/medkit/art/icons.tsx)
./medialab remotion icons

# 2. storyboard + narration -> studio/public/jobs/<name>/props.json + audio.m4a (stream copy from the video)
./medialab remotion export data/jobs/<job>/storyboard.json \
    --audio "<finished film>.mp4" --name <job>

# 3. preview: Studio (composition "MedExplainer"), a 1080p draft, or one frame range
cd studio && npx remotion studio && cd ..
./medialab remotion render <job> --draft                 # -> data/jobs/remotion/<job>/draft.mp4
./medialab remotion render <job> --frames 3440-3475      # -> …/frames_3440-3475.mp4 (previews never go to ~/Downloads/medialab)

# 4. 4K master: muted render -> audio muxed with -c:a copy -> QA gate (flicker, freezes >= 4 s,
#    audio MD5 == source) -> cover art (~/Downloads/medialab/<title>.jpg) -> ~/Downloads/medialab/<title>.mp4
#    (" (new)" if the name is taken). Pending/REJECTED files stay in data/jobs/remotion/<name>/.
./medialab remotion render <job> --title "<publish title>" \
    --concurrency 7 --audio-source "~/Downloads/medialab/Prostata adenomasini lazer bilan davolash — HoLEP.mp4"
```

| Scene type | Template | What moves |
|---|---|---|
| `illustrated` | art card + bullet cards | hero SVG (`anatomy`, `prostate_section`, `morcellation`), bullets slide in at `at`, active card glows |
| `grid` | 2×N or 3-up cards | cards rise, pictogram pops, accent stripe |
| `flowchart` | numbered steps | dashed arrows draw between steps |
| `comparison` | two tinted panels + VS | two hero arts side by side, facts pop in |
| `timeline` | milestone line | line draws, cards alternate above/below |
| `stat_chart` | bar rows | bars grow with counting numbers, idle shine |
| `outro` | summary card | Lottie check (made with creator-mcp), takeaways |

Optional storyboard fields read only by MedKit (the Python renderer ignores them):

| Field (in `visual`) | Effect |
|---|---|
| `emphasis` | key word of `heading` that gets the hand-drawn highlight (default: longest word) |
| `lottie` | Lottie file from `studio/public/lottie/` shown next to the badge, e.g. `medkit_alert.json` |
| `transition` | override the entry transition: `push`, `rise`, `split`, `iris` |

Every card also gets focus staging (active card ring + hand-drawn underline, earlier cards dim) and the hero
art draws its outline before the colours fill in. Check a full 1080p `--draft` (≈3 min) with
`VideoBuilder.detect_video_flicker` and `remotion_medkit.freeze_spans` before the 4K master.

The narration source today is the published master itself (the owner kept only that file; its audio is the
original ElevenLabs take, MD5 `65cff19b…`). A new render that would replace an owner-named file is written beside
it as `… (new).mp4` until the owner chooses.

Speed reference (M-series, 8 cores): 220 s film = 5 508 frames; 1080p `--draft` ≈ 3 min; 4K `--concurrency 6-7`
≈ 8.5 min (simple templates) to 15 min (with focus/annotations/draw-in).
Adding a scene type: write the template, add it to `TEMPLATES` and to `SUPPORTED_SCENES` in
`src/films/remotion_medkit.py`; `tests/test_remotion_medkit.py` fails until both sides match.

#### Rendering on Remotion Lambda (AWS)

One-time setup (already done for this machine, region `eu-central-1`):

```bash
brew install awscli
aws login --region eu-central-1          # browser sign-in; no access keys to store
# IAM role "remotion-lambda-role" with `npx remotion lambda policies role` as its inline policy
cd studio && AWS_PROFILE=default npx remotion lambda functions deploy --memory=3008 --disk=10240 --timeout=900
```

Every time:

```bash
./medialab remotion lambda-deploy                      # after any template/icon change (uploads bundle, never public/jobs)
./medialab remotion render <job> --lambda --title "<publish title>" \
    --audio-source "~/Downloads/medialab/Prostata adenomasini lazer bilan davolash — HoLEP.mp4"
```

Lambda renders the picture only (props sent with `audio: null`); the narration is muxed locally with
`-c:a copy`, then the same QA gate runs. Measured: 30 s at 1080p = 63 s and $0.016 on 9 Lambdas.
New AWS accounts allow only 10 concurrent Lambdas (`--max-lambdas 9` default), so Lambda is not faster than
the Mac until the concurrency quota is raised (requested: 1000); then raise `--max-lambdas`.

**Clinic end card in every film**

`MedExplainer` and `DocFilm` end with the `ClinicCard` in the film's own style (clinic name,
"Қўнғироқ қилинг ва консультацияга ёзилинг", phone, site, address, QR code to yangizamon.uz), fully voiced by
the films' voice, then 6 s of reading time while the film's own music keeps playing:

```bash
uv run python -m src.films.clinic_card voice export     # once: ElevenLabs takes + timing.json
# per film: append the card voice to the film's own vocals and extend its music bed
# (per-film remix scripts lived in the film's job folder; finished films are removed after delivery)
```
 Contact data lives only in
`studio/src/medkit/brand.ts`; preview with composition `ClinicCard` in Remotion Studio (`cd studio && npx remotion studio`). `clinic: false`
in props.json turns it off. The same text in Latin (`CLINIC_DESCRIPTION`) goes under every YouTube video.

**Cover: one thumbnail, made in Remotion**

```bash
./medialab remotion thumbnail [--variant question|solution|recovery|process] [--video <film.mp4>] [--no-embed] \
    [--brand-name "ПРОСТАТА БЕЗИ АДЕНОМАСИ"] [--tag "HoLEP АМАЛИЁТИ"]
# → ~/Downloads/medialab/<film>.jpg (3840x2160 JPG < 2 MB, named after the film given with --video), embedded into that
#   film (stream copy, audio verified unchanged). Default layout question: symptom question + "ЛАЗЕР БИЛАН ДАВОЛАШ";
#   process: "HoLEP АМАЛИЁТИ ҚАНДАЙ ЎТАДИ?" for step-by-step films.
```

Finished files always land in `~/Downloads/medialab/`; everything temporary stays in `data/jobs/remotion/<name>/`.
Edit the look in `studio/src/medkit/Thumbnail.tsx` (preview: Remotion Studio, composition `MedThumbnail`).
