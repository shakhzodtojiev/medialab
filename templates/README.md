# 📑 Video Localization Job Manifests & Templates

This directory contains standardized JSON schemas, presets, and templates for translating and localizing **any video** with Medialab.

---

## 1. Quick Workflow for Translating Any New Video

### Step 1: Initialize Project & Auto-Transcribe
Run the initialization command on your new video:
```bash
python -m src.cli init data/input/my_video.mp4 --transcribe --speaker donolik_sari
```
Or:
```bash
python src/pipeline.py init data/input/my_video.mp4 --transcribe
```

This single step automatically:
1. Probes the video container (detects resolution, fps, duration, and 9:16 vs 16:9 aspect ratio).
2. Computes the optimal, responsive lower-third subtitle layout (`card_width`, `card_height`, `overlay_x`, `overlay_y`).
3. Isolates vocal and background instrumental stems using Meta Demucs.
4. Transcribes the original dialogue with OpenAI Whisper into timestamped segments.
5. Saves an editable manifest to: `data/jobs/my_video/manifest.json`.

---

### Step 2: Edit / Translate the Uzbek Text
Open `data/jobs/my_video/manifest.json` and fill in or refine the Uzbek translation in the `"text"` field of each segment:

```json
{
  "start": 1.25,
  "end": 4.10,
  "text": "O'zbek tilidagi tarjima qatori.",
  "source_text": "Original English sentence from Whisper",
  "speed": 1.0,
  "seed": 1986,
  "emotion": "calm"
}
```

> [!TIP]
> Subtitle cards can be automatically re-generated from your updated text at any time:
> ```bash
> python -m src.cli auto-subtitles data/jobs/my_video/manifest.json
> ```

---

### Step 3: Run Full Localization & Dubbing
Execute the pipeline targeting your manifest:
```bash
python -m src.cli run data/jobs/my_video/manifest.json --speaker donolik_sari
```
Or:
```bash
python src/pipeline.py run data/jobs/my_video/manifest.json
```

Output (master single-output guarantee):
`data/output/video.mp4` + `data/output/thumbnail.jpg` (or pass `--output <path>`).

---

## 2. Motion Animation UI/UX Design Templates (`templates/designs/`)

Medialab ships **9 reusable UI/UX design templates** paired across Python and Remotion TSX (`tech_neon`, `editorial_gold`, `corporate_clean`, `viral_kinetic`, `apple_keynote`, `emerald_heritage`, `editorial_white`, `brand_story`, `crimson_collage`):

```bash
# List templates and rendered preview status
.venv/bin/python -m src.cli designs list

# Initialize a new storyboard from a design preset for Instagram or YouTube
.venv/bin/python -m src.cli designs init crimson_collage --format instagram --name my_reel
.venv/bin/python -m src.cli designs init brand_story --format youtube --name my_case_study

# Render or refresh 16:9 / 9:16 preview clips in templates/designs/previews/
.venv/bin/python -m src.cli designs preview crimson_collage --format instagram
```

---

## 3. SFX Effect Templates & 48kHz WAV Packs (`templates/sfx/`)

* `templates/sfx/catalog.json` — Master index of SFX templates, sound descriptions, and design defaults.
* `templates/sfx/core_pack/` — 14 isolated 48kHz Stereo WAV assets (`whoosh`, `pop`, `impact`, `sub_drop`, `riser`, `chime`, `shimmer`, `tick`, `camera_shutter`, `typewriter`, `marker_swipe`, `stamp`, `glitch_blip`, `page_flip`).
* `templates/sfx/<template_id>/` — 7 curated presets (`collage_studio`, `brand_cinema`, `editorial_minimal`, `cyber_hud`, `documentary_warm`, `viral_punch`, `silent`), each containing `template.json` and `demo_mix.wav`. Drop custom `<kind>.wav` files into any template folder or pass `--sfx-pack <dir>` to override synthesized effects automatically.

```bash
.venv/bin/python -m src.cli sfx list
.venv/bin/python -m src.cli sfx scaffold
```

---

## 4. Manifest Schema Specification

| Field | Type | Description |
| :--- | :--- | :--- |
| `name` | `string` | Unique project/job identifier. |
| `input_video` | `string` | Relative or absolute path to the raw source video. |
| `speaker` | `string` | Selected voice profile ID (`donolik_sari`, `najot_nur`, `nurli_media`, etc.). |
| `tts_engine` | `string` (optional) | TTS engine for this job: `navoiy` (local), `elevenlabs`, `voicelab`. Omit to use the active engine (`medialab models`). |
| `tts_voice` | `string` (optional) | Voice alias or provider id for a cloud engine (e.g. `rustamjon`, `farruh`, `amir`). |
| `default_emotion` | `string` | Default emotion preset (`calm`, `warm`, `happy`, `sad`, `angry`, `whispers`). |
| `clean_watermark` | `boolean` | Whether to run Big-LaMa neural inpainting on the visual video track. |
| `watermark_bbox` | `[x0, y0, x1, y1]` | Optional bounding box if watermark removal is enabled. |
| `layout` | `object` | Responsive subtitle card dimensions & coordinates: `card_width`, `card_height`, `overlay_x`, `overlay_y`, `border_thickness`, `base_font_size`. |
| `speech_segments`| `array` | Timestamped audio phrases with `start`, `end`, `text`, `speed`, `seed`. |
| `subtitle_cards` | `array` | Sequential subtitle plates with `start`, `end`, `lines` (`["Line 1", "Line 2"]`). |

---

Storyboards (`example_*.json`, `designs/`) and overlay projects accept the same optional `tts_engine` / `tts_voice` fields.

## 5. Available Voice Profiles

* **`donolik_sari` (Default):** Deep, calm, philosophical monologue narrator.
* **`najot_nur`:** Clear, resonant, modern conversational narrator.
* **`nurli_media`:** Wise, measured, reflective narration.
* **Custom Voices:** Register new voices with `python -m src.cli voices add --name "X" --audio sample.wav`.
* **Cloud catalogue voices** (when `tts_engine` is `elevenlabs` / `voicelab`): `./medialab models voices <engine>`; listen first with `./medialab models test --engine <engine> --voice <alias>`.
