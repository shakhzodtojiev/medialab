# Dubbing foreign videos into Uzbek

How to dub any video into Uzbek with medialab: the three steps, the job manifest and the voices. The manifest
template is [`examples/dubbing/job_manifest.template.json`](../examples/dubbing/job_manifest.template.json).

---

## 1. Quick Workflow for Translating Any New Video

### Step 1: Create the job and transcribe
```bash
./medialab download "<youtube url>" --quality 4k          # -> data/input/ (skip it for a file you already have)
./medialab init data/input/my_video.mp4 --project shakhzodtojiev --title "Jimlik kuchi"
```

* `--project` is one of the four projects ([projects/README.md](../projects/README.md)): it decides the folder in
  Downloads and the script of the title, the cover and the subtitles.
* `--title` names the folder, the video and its cover. Short and exact: the topic alone, at most 50 characters.
* `--speaker <id>` picks another local voice, `--lang en` names the original language, `--no-transcribe` skips Whisper.

This single step automatically:
1. Probes the video container (detects resolution, fps, duration, and 9:16 vs 16:9 aspect ratio).
2. Computes the optimal, responsive lower-third subtitle layout (`card_width`, `card_height`, `overlay_x`, `overlay_y`).
3. Transcribes the original dialogue with OpenAI Whisper into timestamped segments.
4. Saves an editable manifest to: `data/jobs/my_video/manifest.json`.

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
./medialab cover data/input/my_video.mp4 --platform all      # optional: covers for every platform, in data/input/covers/
```

The project, the title and the cover's texts are checked first. Then the pipeline separates the stems (Demucs), voices
every segment, checks each take with the Uzbek ASR, locks each segment to its scene time and masters to -14 LUFS over the
original music. Without `--burn-subtitles` there are no subtitles on the picture; a
horizontal video brings them as a file for YouTube (`<title>.srt`).

The result, with the cover also embedded in the video:

```text
~/Downloads/medialab/<project>/<title>/<title>.mp4, <title>.jpg, <title>.srt   a horizontal video
~/Downloads/medialab/<project>/shorts/<title>/<title>.mp4, <title>.jpg     a vertical one is a Short
```

`--output <path>` writes it elsewhere; `--project` and `--title` override the manifest for one run.

---

## 2. Manifest Schema Specification

Template: [`examples/dubbing/job_manifest.template.json`](../examples/dubbing/job_manifest.template.json).

| Field | Type | Description |
| :--- | :--- | :--- |
| `name` | `string` | The job's id (the video file's name). |
| `input_video` | `string` | Relative or absolute path to the raw source video. Required. |
| `project` | `string` | One of the four projects: `yangizamonurologiya`, `prostataadenomasi`, `shakhzodtojiev`, `tizimmuhandisi`. |
| `title` | `string` | The finished video's title in the project's script: the topic alone, at most 50 characters. |
| `speaker` | `string` | Selected voice profile ID (`donolik_sari`, `najot_nur`, `nurli_media`, `afzal_rafiqov`, etc.). |
| `tts_engine` | `string` (optional) | TTS engine for this job: `navoiy` (local), `elevenlabs`, `voicelab`. Omit to use the active engine (`medialab models`). |
| `tts_voice` | `string` (optional) | Voice alias or provider id for a cloud engine (e.g. `farruh`, `abror`, `amir`). The clinic's two projects speak with `farruh` only. |
| `default_emotion` | `string` | Default emotion preset (`calm`, `warm`, `happy`, `sad`, `angry`, `whispers`). |
| `clean_watermark` | `boolean` | Whether to run Big-LaMa neural inpainting on the visual video track. |
| `watermark_bbox` | `[x0, y0, x1, y1]` | The watermark in the video's pixels. Required with `clean_watermark`. |
| `watermark_mask` | `string` (optional) | A picture of the letters (white) inside that box, so that only they are repainted. |
| `thumbnail` | `object` (optional) | The cover: `text1`, `text2`, `text3` (its three lines; default: the title split in three), `title` (split instead of the video's title), `base_image` (default: the video's best frame), `f1_size`, `f2_size`, `f3_size`. |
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
