# CLI Reference & Production Workflows

This document provides a comprehensive operational guide to the command-line interface (CLI) and practical step-by-step workflow recipes for localizing videos with the pipeline.

---

## 1. CLI Arguments & Flags

The primary pipeline entrypoint is located at [`src/pipeline.py`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/pipeline.py):

```bash
python src/pipeline.py [OPTIONS]
```

### Options Reference

| Argument | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| **`--input`** | `Path` | `data/input/video.MP4` | Path to the source MP4 video file to be localized. |
| **`--manifest`** | `Path` | `None` | Path to a custom `JobManifest` JSON file (auto-configures segments, layout, and video). |
| **`--output`** | `Path` | `None` | Custom output MP4 destination path. |
| **`--mode`** | `str` | `all` | Pipeline execution mode (`all`, `separate`, `subtitles`, `dubbed`). |
| **`--speaker`** | `str` | `donolik_sari` | Cloned speaker profile name or ID (`donolik_sari`, `najot_nur`, `nurli_media`). |
| **`--list-speakers`** | `flag` | `False` | Display all registered speaker voices in the registry and exit. |
| **`--emotion`** | `str` | `calm` | Emotion preset for Navoiy-TTS (`calm`, `warm`, `happy`, `sad`, `angry`, `whispers`). |
| **`--speed`** | `float` | `1.0` | Global speech speed multiplier. |
| **`--ref-wav`** | `Path` | `None` | Custom reference speaker WAV for Navoiy-TTS voice cloning (overrides `--speaker`). |
| **`--force-tts`** | `flag` | `False` | Force re-synthesis of speech segments even if cached. |
| **`--clean-watermark`** | `flag` | `True` | Remove hardcoded English title / watermark using Big-LaMa neural inpainting. |
| **`--no-clean-watermark`** | `flag` | `False` | Skip AI watermark inpainting and use original raw visual track. |

---

## 2. Common Production Workflow Recipes

### Recipe 1: Production Uzbek Dubbing with Default Narrator (Donolik Sari)
Executes the full pipeline using Aisha Group's Navoiy-TTS engine with cloned timbre from Donolik Sari, calm philosophical delivery, and synchronized subtitle card overlays:
```bash
# Dub using default Donolik Sari voice profile
python src/pipeline.py

# Or explicitly by name:
python src/pipeline.py --speaker donolik_sari --emotion calm
```
* **Output:** `data/output/video_uzbek_full.mp4`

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
* **Output:** `data/output/video_uzbek_full.mp4`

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
* **Output:** `data/jobs/my_video/output/my_video_uzbek_full.mp4`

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
out_master = OUTPUT_DIR / 'video_uzbek_full.mp4'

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
# Execute master production dubbing script
python scripts/build_final_master_dub.py
```
* **Key Operations:**
  1. Loads job manifest and verifies all 23 speech segments against their visual scene timestamps (`seg.start`).
  2. Assembles vocal track with silence trimming (`AudioMixer.trim_silence`) and visual anchor locks.
  3. Mixes with clean Demucs background stems (`no_vocals.wav`) mastered at `-14 LUFS` EBU R128.
  4. Muxes into clean H.264 1080p 60fps video with zero burned-in subtitles.
  5. Enforces single output guarantee: `data/output/video_uzbek_full.mp4`.
