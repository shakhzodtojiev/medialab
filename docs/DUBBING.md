# Dubbing foreign videos into Uzbek

How to dub any video into Uzbek with medialab: the three steps, the job manifest and the voices. The manifest
template is [`examples/dubbing/job_manifest.template.json`](../examples/dubbing/job_manifest.template.json).

---

## 1. Quick Workflow for Translating Any New Video

### Step 1: Create the job and transcribe
From YouTube (downloads up to 4K into `data/input/` and creates the job):
```bash
./medialab download "<youtube url>" --quality 4k --init --speaker donolik_sari
```
Or from a local file:
```bash
./medialab init data/input/my_video.mp4 --speaker donolik_sari     # --no-transcribe to skip Whisper
```

This single step automatically:
1. Probes the video container (detects resolution, fps, duration, and 9:16 vs 16:9 aspect ratio).
2. Computes the optimal, responsive lower-third subtitle layout (`card_width`, `card_height`, `overlay_x`, `overlay_y`).
3. Isolates vocal and background instrumental stems using Meta Demucs.
4. Transcribes the original dialogue with OpenAI Whisper into timestamped segments.
5. Saves an editable manifest to: `data/jobs/my_video/manifest.json`.

---

### Step 2: Edit / Translate the Uzbek Text
Open `data/jobs/my_video/manifest.json` and write the Uzbek in the `"text"` field of each segment. Write natural,
short sentences that fit the scene at a normal pace; do not translate word for word, and do not rely on speeding
the voice up:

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
> ./medialab auto-subtitles data/jobs/my_video/manifest.json
> ```

---

### Step 3: Run Full Localization & Dubbing
```bash
./medialab run data/jobs/my_video/manifest.json [--speaker donolik_sari] [--resolution 4k] [--burn-subtitles]
./medialab cover data/input/my_video.mp4 --platform all      # optional: covers for every platform
```

The pipeline separates the stems (Demucs), voices every segment, checks each take with the Uzbek ASR, locks each
segment to its scene time, masters to -14 LUFS over the original music and writes the master to
`~/Downloads/medialab/video.mp4` with `thumbnail.jpg` beside it (or `--output <path>`). Without
`--burn-subtitles` there are no subtitles on the picture.

---

## 2. Manifest Schema Specification

Template: [`examples/dubbing/job_manifest.template.json`](../examples/dubbing/job_manifest.template.json).

| Field | Type | Description |
| :--- | :--- | :--- |
| `name` | `string` | Unique project/job identifier. |
| `input_video` | `string` | Relative or absolute path to the raw source video. |
| `speaker` | `string` | Selected voice profile ID (`donolik_sari`, `najot_nur`, `nurli_media`, `afzal_rafiqov`, etc.). |
| `tts_engine` | `string` (optional) | TTS engine for this job: `navoiy` (local), `elevenlabs`, `voicelab`. Omit to use the active engine (`medialab models`). |
| `tts_voice` | `string` (optional) | Voice alias or provider id for a cloud engine (e.g. `farruh`, `abror`, `amir`). |
| `default_emotion` | `string` | Default emotion preset (`calm`, `warm`, `happy`, `sad`, `angry`, `whispers`). |
| `clean_watermark` | `boolean` | Whether to run Big-LaMa neural inpainting on the visual video track. |
| `watermark_bbox` | `[x0, y0, x1, y1]` | Optional bounding box if watermark removal is enabled. |
| `layout` | `object` | Responsive subtitle card dimensions & coordinates: `card_width`, `card_height`, `overlay_x`, `overlay_y`, `border_thickness`, `base_font_size`. |
| `speech_segments`| `array` | Timestamped audio phrases with `start`, `end`, `text`, `speed`, `seed`. |
| `subtitle_cards` | `array` | Sequential subtitle plates with `start`, `end`, `lines` (`["Line 1", "Line 2"]`). |

---

## 3. Available Voice Profiles

* **`donolik_sari` (Default):** Deep, calm, philosophical monologue narrator.
* **`najot_nur`:** Clear, resonant, modern conversational narrator.
* **`nurli_media`:** Wise, measured, reflective narration.
* **`afzal_rafiqov`:** Calm, solemn, measured reading.
* **Custom Voices:** Register new voices with `./medialab voices add --name "X" --audio sample.wav`.
* The four voices are clones of real people's voices; use them for dubbing, not in published clinic videos without consent.
* **Cloud catalogue voices** (when `tts_engine` is `elevenlabs` / `voicelab`): `./medialab models voices <engine>`; listen first with `./medialab models test --engine <engine> --voice <alias>`.
