# Dubbing foreign videos into Uzbek

How to dub any video into Uzbek with medialab: the three steps, the job manifest and the voices. The manifest
template is [`examples/dubbing/job_manifest.template.json`](../examples/dubbing/job_manifest.template.json).

## The owner's rules for every dub

All from 2026-12-28, for all projects; a new one is added here the day it is said.

1. **The meaning stays whole.** Every line says what the original says: no term swapped for a general word (`algoritm` is not
   `usul`), no fact, number or "perhaps" dropped, nothing added. Not for the voice and not for the timing.
2. **Natural Uzbek.** A sentence as a person here would say it, not a word-for-word copy.
3. **Title, description, cover and the words in the picture** are translated in full too.
4. **No original speech under the dub**, only its music and sounds.
5. **Loanwords as Uzbeks say them:** the unstressed `o` is an `a` (`kampyutir`, `algaritm`, `texnalogiya`), an `a` is clear
   (`virtual`, written `virtuel` for the voice). The spelling goes into the word base once, for all videos.
6. **On the screen and in the subtitles the official spelling** (`kompyuter`, `algoritm`, `virtual`).
7. **A key word sounds the same everywhere.** Each sentence is voiced as a whole, so every place of it is checked and a
   garbled one voiced again.
8. **The speaker's own adult voice:** no childlike pitch, no stretching, no pitch shift.
9. **Quality is decided here:** no listening quizzes. A sample is given when the owner asks for one.
10. **The words belong to the picture of that very moment.** A sentence is heard when its picture is seen: the hand opens
    the book and the voice says so. Write `cues` for every line with more than one thought (step 2c).
11. **4K, subtitles as a file, everything in Downloads**, and the finished file checked from the first line to the last.

Before the final, read every line beside its `source_text` once more: 10 of 237 had lost something in the first long dub.

---

## 1. Quick Workflow for Translating Any New Video

### Step 1: Create the job and transcribe
```bash
./medialab download "<youtube url>" --quality 4k          # -> data/input/ (skip it for a file you already have)
./medialab init data/input/my_video.mp4 --project shakhzodtojiev --title "Jimlik kuchi"
```

* `--project` is one of the four projects ([projects/README.md](../projects/README.md)): it decides the folder in
  Downloads and the script of the title, the cover and the subtitles.
* `--title` names the folder, the video and its cover: the original's title translated in full, nothing added, at most 100
  characters, without ":", "/" and "|" (the "| CHANNEL" at its end stays in the upload's text only).
* `--speaker <id>` picks another local voice, `--lang en` names the original language, `--no-transcribe` skips Whisper.

This single step automatically:
1. Probes the video container (detects resolution, fps, duration, and 9:16 vs 16:9 aspect ratio).
2. Computes the optimal, responsive lower-third subtitle layout (`card_width`, `card_height`, `overlay_x`, `overlay_y`).
3. Transcribes the original dialogue with OpenAI Whisper into timestamped segments.
4. Saves an editable manifest to: `data/jobs/my_video/manifest.json`.

---

### Step 2: Edit / Translate the Uzbek Text
Open `data/jobs/my_video/manifest.json` and write the Uzbek in the `"text"` field of each segment. Write natural,
short sentences that fit the scene at a normal pace: everything the original says and nothing of your own, in the order
and the words of spoken Uzbek. Do not rely on speeding the voice up:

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

### Step 2b: Prepare the words, voice the lines (local voice)
```bash
uv run python -m src.voice.word_base new data/jobs/my_video/manifest.json     # words no video has voiced yet
uv run python -m src.voice.word_base set protsessor=pratsessor                # its loanwords as Uzbeks say them, kept for good
uv run python -m src.dubbing.voice_lines data/jobs/my_video/manifest.json     # one take a line, weak ones again
```

* **The word base** (`data/lexicon/uz_spoken_words.json`, `uz_proven_words.json`) grows with every dub: a word is worked
  on once. The unstressed `o` of a loanword is said `a` (`kampyutir`, `algaritm`), the stressed one stays (`ro'bot`): write
  it down with `set`. `learn` tries the spellings and keeps the one the letter judge likes best, for a doubtful word.
  Write the text itself in the official spelling.
* `voice_lines` can be stopped and started again, takes of unchanged text are kept. It names the lines no take of which
  is clean: reword them and run it again. Rewording never touches the meaning (rule 1 above): move the word,
  split the sentence or make more takes. Voice and hear the first minute (`--lines 0-9`) before the rest.
  On a Mac install the GPU environment first ([TTS_AND_VOICE_CLONING.md](TTS_AND_VOICE_CLONING.md)); it is then used by
  itself: a take costs 8 to 13 s instead of 20.
* It also names the lines that would start more than 0.4 s late, because the takes before them are longer than their time.
  Shorten those lines, the meaning kept. A take over its time already costs points, 0.3 s is free. Uzbek needs more syllables than English: write the translation to its time from the start,
  a line shortened later is voiced again.
* What the judge knows: the engine's helper word "Ha" left at the end of a sentence makes a take weak; a name heard in its
  own spelling (`written` in the manifest: Gugl, Google) is no mistake; "algoritm" and other hard loanwords are
  settled by more takes, never by a listening quiz for the owner.
* A last word heard without its last syllable («yoqibdi» as «yoq») points at the cut of the helper word, not at the model:
  compare the raw take before rewording (`cut_sacrificial_tail` in `navoiy_engine.py`).
* A list of single words at the end of a sentence («to'rt, olti, sakkiz, o'n») loses its last item in many takes: put
  "va" before it. A take may be joined from two others at the pause between their sentences.
* Before a commit read the new words of the base: no names of an unpublished video.

---

### Step 2c: The words at their picture
A line starts with its picture by itself. What comes later in the line does not: a short translation runs ahead of what is
shown. Give such a line `cues`, the phrase and the second of the original it belongs to, read from the original's
subtitles (YouTube's `.vtt`; inside a caption by its share of the words):

```json
{"start": 512.6, "end": 519.7, "text": "Avval suvni quyamiz. Keyin choy solamiz, endi qopqog'ini yopamiz.",
 "cues": [["Keyin choy", 514.4], ["endi qopqog'ini", 518.0]]}
```

* `src/dubbing/sync.py` cuts the take in the pause before each phrase and lets the rest wait for its second. It never waits
  so long that the next line would be late, and moves nothing that is already within 0.25 s.
* A take too long for its place first loses silence: its longest pauses shrink, none under 0.22 s. In the first long dub
  this alone took the late lines from 46 to 20.
* A cue must stand after a pause: a new sentence, or after a comma. Where the voice ran over the comma the phrase stays with the
  one before, and the run says so.
* First of all the demonstrations: hands, objects, a board, a question and its answer. Cues need no new takes.

---

### Step 3: Run Full Localization & Dubbing
After step 2b add `--no-qc`: the chosen takes are used as they are. When only the voice is new, the finished picture is
copied and gets the new sound (`picture.json` in the job remembers what it was made of): no 13 minutes of encoding
for a 26-minute 4K file. Delete `picture.json` to encode once more, for example after a change in the kit's
picture code.
```bash
./medialab run data/jobs/my_video/manifest.json [--speaker donolik_sari] [--resolution 4k] [--burn-subtitles]
./medialab cover data/input/my_video.mp4 --platform all      # optional: covers for every platform, in data/input/covers/
```

The project, the title and the cover's texts are checked first. Then the pipeline separates the stems (Demucs), voices
every segment, checks each take with the Uzbek ASR, locks each segment to its scene time and masters to -14 LUFS over the
original music. Without `--burn-subtitles` there are no subtitles on the picture; a
horizontal video brings them as a file for YouTube (`<title>.srt`). The original's description, translated in full into
`data/jobs/<job>/upload/description.txt`, comes along as `<title>.txt`.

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
| `title` | `string` | The original's title translated in full, in the project's script, at most 100 characters. |
| `speaker` | `string` | Selected voice profile ID (`donolik_sari`, `najot_nur`, `nurli_media`, `afzal_rafiqov`, etc.). |
| `tts_engine` | `string` (optional) | TTS engine for this job: `navoiy` (local), `elevenlabs`, `voicelab`. Omit to use the active engine (`medialab models`). |
| `tts_voice` | `string` (optional) | Voice alias or provider id for a cloud engine (e.g. `farruh`, `abror`, `amir`). The clinic's two projects speak with `farruh` only. |
| `original_voice` | `number` (optional) | How loud the original speech stays under the dub. `0` (default) removes it, and that is what the owner wants: the voice-over tried on 2026-12-28 (`0.75`) distracted from the dub. |
| `written` | `object` (optional) | Names as the voice says them and as the subtitles write them: `{"Gugl": "Google"}`. Common loanwords need no entry: write them officially, the local voice reads them from `data/lexicon/uz_spoken_words.json`. |
| `labels` | `array` (optional) | Words drawn in the original's picture, redrawn in Uzbek over it (section 4). |
| `default_emotion` | `string` | Default emotion preset (`calm`, `warm`, `happy`, `sad`, `angry`, `whispers`). |
| `clean_watermark` | `boolean` | Whether to run Big-LaMa neural inpainting on the visual video track. |
| `watermark_bbox` | `[x0, y0, x1, y1]` | The watermark in the video's pixels. Required with `clean_watermark`. |
| `watermark_mask` | `string` (optional) | A picture of the letters (white) inside that box, so that only they are repainted. |
| `thumbnail` | `object` (optional) | The cover: `text1`, `text2`, `text3` (its three lines; default: the title split in three), `title` (split instead of the video's title), `base_image` (default: the video's best frame), `f1_size`, `f2_size`, `f3_size`. Or the original's own cover with its words in Uzbek: `words`, `pictures` (section 5). |
| `layout` | `object` | Responsive subtitle card dimensions & coordinates: `card_width`, `card_height`, `overlay_x`, `overlay_y`, `border_thickness`, `base_font_size`. |
| `speech_segments`| `array` | Timestamped audio phrases with `start`, `end`, `text`, `speed`, `seed`, and `cues` (optional): `[phrase of the text, second]`, step 2c. |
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

---

## 4. Words drawn in the picture

Name tags, chapter cards and lists of the original are redrawn in Uzbek: Remotion draws them on a transparent canvas
(composition `DubLabel`, `studio/src/dubbing/DubLabel.tsx`), ffmpeg lays them over the original's at the same frames
(`src/dubbing/labels.py`). One entry of `labels`, all measures in 1920x1080 pixels and frames counted from 0:

```json
{"kind": "name", "first": 819, "last": 974, "box": [194, 790, 672, 180],
 "title": "Ism Familiya", "sub": "Talaba, Toshkent davlat universiteti", "motion": [[33, 15], [60, 43], [144, 73], [663, 180]]}
```

* `kind`: `name` (a name over a coloured strip), `level` (a small line `sub` over a large `title`), `list` (`items` with
  `tag`, `title`, `y` and the frames `lit` in which one is highlighted).
* `first`, `last`: the first and last frame the original's label is seen; `box`: its x, y, width and height when it stands.
* `motion`: its way in, frame by frame, measured in the original. `name`: width of the white, height of the strip;
  `level`: distance from its place, width of the strip; `list`: the top edge. The Uzbek one keeps slightly ahead of it, so
  nothing of the original shows at the edges.

People's names stay as the original spells them. Look at every label on the finished video, on its way in too.

---

## 5. The original's cover in Uzbek

When the original has a good cover of its own, keep it and translate its words: `base_image` is that cover, `words` are drawn
over the original's, `pictures` hide a word that stands on a picture. No headline plates are drawn then. All measures are in
the cover's 1280x720 pixels:

```json
"thumbnail": {
  "base_image": "data/jobs/<job>/cover/original.jpg",
  "words": [
    {"text": "ALGORITM", "box": [122, 577, 884, 130], "plate": "#211a07", "track": 0.1},
    {"text": "1-DARAJA", "at": [836, 98], "size": 46, "rotate": 8}
  ],
  "pictures": [{"image": "data/jobs/<job>/cover/frame.png", "circle": [819, 209, 197], "place": [79, -14, 1229]}]
}
```

* A word on a plate has a `box` (x, y, width, height with its white border) and the plate's colour; it fills the plate. A free
  word has its centre `at`, a `size` and a `rotate` in degrees. `track` is the space between letters in em.
* A picture is a clean frame of the video in a white ring: `circle` is x, y and the outer radius, `place` the frame's left, top
  and width. Find the very frame the cover used, so that nobody's face has to be painted anew.

`https://i.ytimg.com/vi/<id>/maxresdefault.jpg` is the original's cover. Look at the two side by side and at phone size.
