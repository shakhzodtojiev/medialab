# CLI reference and production recipes

The command line (`./medialab`, the same as `uv run python -m src.cli`) and step-by-step recipes for every kind of
video.

Every video belongs to one of the four projects ([projects/README.md](../projects/README.md)), named in its spec
(`"project"`) or with `--project`. Finished files always go to that project's folder in Downloads: a film to
`~/Downloads/medialab/<project>/<title>/`, a Short to `~/Downloads/medialab/<project>/shorts/<title>/`. Specs, takes, drafts
and rejected renders stay in `data/jobs/` until the video is finished. The full table:
[README, "Where things live"](../README.md#where-things-live).

---

## 1. Commands

```bash
./medialab <command> [options]
```

| Command | Purpose | Main arguments |
| :--- | :--- | :--- |
| `status` | Hardware, models, voices, the jobs in work and each project's finished videos. | |
| `formats` | YouTube and Instagram size presets. | |
| `styles` | Every video style by its unique name (`studio/styles.json`). | `[name]` |
| `refs` | Style references in `references/` (Recipe 3). | `list \| frames <clip> \| pinterest \| youtube <url>` |
| `download` | A YouTube video into `data/input/` (up to 4K) for dubbing. | `<url> [--quality 4k\|2k\|1080\|best] [--init] [--speaker ID]` |
| `probe` | Resolution, fps, duration and subtitle layout of a video. | `<video>` |
| `transcribe` | Foreign speech to timed text (Whisper). | `<media> [--model small] [--lang en]` |
| `init` | A dubbing job (`data/jobs/<name>/manifest.json`) with the transcript. | `<video> [--project P] [--title T] [--speaker ID] [--no-transcribe] [--clean-watermark]` |
| `auto-subtitles` | Split manifest speech into subtitle cards. | `<manifest> [--max-chars 26]` |
| `run` | The whole dubbing pipeline. | `<manifest or video> [--project P] [--title T] [--speaker ID] [--resolution 4k] [--burn-subtitles]` |
| `cover` (alias `thumbnail`) | Remotion `DubCover` for a dubbed video, a picture or a YouTube url. | `<target> [--platform youtube\|instagram\|reels\|feed\|all] [--title T] [--timestamp S]` |
| `voices` | Local voice profiles. | `list \| add \| from-video \| default \| test` |
| `video` | Video tools. | `probe \| trim \| extract-audio \| extract-frame \| extract-candidates \| compress \| upscale-ai \| broll \| jumpcut \| concat \| grade \| speed \| reframe` |
| `audio` | Audio tools. | `separate \| transcribe \| synthesize \| master \| enhance \| fade` |
| `image` | Image tools. | `optimize \| crop \| upscale-ai` |
| `subtitles` | Export a manifest's subtitles. | `export-srt \| export-vtt` |
| `article` | A clinic article to a draft DocFilm `shots.json`. | `<url or file> --project P [--job <job>]` |
| `remotion` | MedKit: rebuild a voiced explainer in Remotion (Recipe 14). | `icons \| export \| render \| lambda-deploy \| publish \| thumbnail` |
| `models` | TTS engine, voice and every other model slot. | `list \| use \| voices \| add-voice \| test \| slots \| set \| reset` |

DocFilm and Shorts have their own entry points (`uv run python -m src.films.docfilm …`,
`uv run python -m src.films.viral_voice …`), because they work on one job at a time.

**Model flags** (any command, before or after it): `--tts-engine NAME`, `--tts-voice VOICE`, `--tts-model MODEL`,
`--use-model SLOT=MODEL` (repeatable). Without them the choice saved in `data/config/models.json` is used.

---

## 2. Tool reference

### `video`
```bash
./medialab video probe data/input/video.mp4
./medialab video trim data/input/video.mp4 --start 10 --duration 30 --output data/jobs/demo/clip.mp4   # stream copy
./medialab video extract-audio data/input/video.mp4 --output data/jobs/demo/audio.wav --sample-rate 48000
./medialab video extract-frame data/input/video.mp4 [--timestamp 14.5] [--output frame.jpg]          # default: best frame
./medialab video extract-candidates data/input/video.mp4 --count 6
./medialab video compress data/input/video.mp4 --quality high --resolution 1080p                      # VideoToolbox
./medialab video upscale-ai data/input/video.mp4 --scale 2 --model realesr-animevideov3 --bitrate 35000k
```

### `audio`
```bash
./medialab audio separate data/input/video.mp4 --output-dir data/jobs/demo/stems     # Demucs: no_vocals.wav + vocals.wav
./medialab audio transcribe data/jobs/demo/stems/vocals.wav --model small --lang en
./medialab audio synthesize "Assalomu alaykum." --speaker donolik_sari --output data/jobs/demo/test.wav
./medialab audio master --background data/jobs/demo/stems/no_vocals.wav --vocals data/jobs/demo/uz.wav \
    --output data/jobs/demo/master.wav --bg-volume 0.35 --vocal-volume 1.55               # -14 LUFS + ducking
./medialab audio enhance raw_voice.wav
./medialab audio fade video.mp4 --fade-in 0.35 --fade-out 0.60
```

### `image`
```bash
./medialab image optimize banner.png --max-width 1920 --quality 90 --output banner.webp
./medialab image crop photo.jpg --ratio 9:16 --output reels_cover.jpg   # 1:1, 16:9, 9:16, 4:5
./medialab image upscale-ai frame.jpg --scale 3 --model realesr-animevideov3
```

### `subtitles`
```bash
./medialab subtitles export-srt data/jobs/<job>/manifest.json --output data/jobs/<job>/subtitles.srt
./medialab subtitles export-vtt data/jobs/<job>/manifest.json --output data/jobs/<job>/subtitles.vtt
```

---

## 3. Recipes

### Recipe 1: a viral Short

A Short is one spec, `data/jobs/viral_<name>/short.json`, in one of 7 templates (`neon` top 3, `paper` myth and fact,
`messenger` the patient asks, `dusk` one day, `hazard` 3 mistakes, `arena` A or B, `confetti` quiz). The Keynote look
with soft motion is the default. Catalogue, spec fields and the rules for every Short:
[TEMPLATES.md](../studio/src/viral/TEMPLATES.md).

```bash
# 1. silent first: check the texts, estimated timing and captions, then look at the stills and the draft
uv run python -m src.films.viral_voice check <name>                    # title, script, clinic rules, voice text
uv run python -m src.films.viral_voice preview <name> --render
(cd studio && node scripts/viral-stills.mjs --safe out/<name> <name>)   # a still of every beat, safe zones tinted

# 2. only when the silent cut is approved: ask which voice, check credits, then voice
elevenlabs user subscription get
uv run python -m src.films.viral_voice voice <name> [--redo 2,5]   # one ElevenLabs take per beat

# 3. real timing from the takes + word-synced captions (ElevenLabs forced alignment)
uv run python -m src.films.viral_voice mix <name>

# 4. 1080p draft with QA, then the 4K final
uv run python -m src.films.viral_voice render <name>
uv run python -m src.films.viral_voice render <name> --final

# 5. only when the owner says the Short is finished: delete its spec, text, takes and renders
uv run python -m src.films.viral_voice clean <name> --finished
```

The final goes to `~/Downloads/medialab/<project>/shorts/<title>/`:

* `<title>.mp4`: 2160×3840, -14 LUFS, QA-gated.
* `<title>.jpg`: the thumbnail (the style's `<style>-reelcover` still from the spec's `cover`, 2160×3840). It also opens
  the video for 0.5 s (silent, the voice follows), so YouTube's "select a frame" and Instagram's first frame can show it,
  and it is embedded as cover art.
* `<title>.txt`: the one text for YouTube and Instagram, no hashtags, in the project's script (SARLAVHA, TAVSIF, TEGLAR
  or САРЛАВҲА, ТАВСИФ, ТЕГЛАР). It is written by hand as `data/jobs/viral_<name>/<title>.txt`; after editing it,
  `viral_voice deliver <name>` copies it again.

The delivered MP4 is rebuilt from the clean master `data/jobs/viral_<name>/final.mp4`, so `viral_voice cover <name>` can be
re-run without stacking covers (after a plain `viral_voice clean <name>`, which deletes the master and render leftovers,
re-render first). YouTube chooses its three suggested frames itself; the YouTube app lets you pick any frame, and the JPG
can also be uploaded. Sounds: the keynote pack comes from Mixkit (`uv run python -m src.audio.keynote_sfx`, cached in
`data/cache/mixkit/`); the classic look uses synthesised packs (`uv run python -m src.audio.viral_sfx`).

In Remotion Studio (`cd studio && npx remotion studio`) the templates are the folders `Viral-01-neon` …
`Viral-07-confetti`, each as `<name>-reel`, `<name>-film`, `<name>-cover` and `<name>-reelcover`.

### Recipe 2: a DocFilm documentary

A film is `data/jobs/<job>/shots.json` (+ `SCRIPT.md`, `RESEARCH.md`); the shot kinds are in
[CATALOG.md](../studio/src/docfilm/CATALOG.md), the worked example is
[templates/youtube/sampler.json](../templates/youtube/sampler.json), and the full workflow is the `docfilm` skill.

```bash
uv run python -m src.films.docfilm check  <job>                  # kinds, title, script, clinic rules, voice text
uv run python -m src.films.docfilm timing <job>
uv run python -m src.films.docfilm stills <job> --k 0.5,0.9      # contact sheets before voicing
uv run python -m src.films.docfilm voice  <job> [--redo id,id]   # one take per line, Uzbek ASR checked
uv run python -m src.films.docfilm mix    <job>                  # vocals + score (+ the clinic's end card), real timing
uv run python -m src.films.docfilm render <job>                  # 1080p draft + QA
uv run python -m src.films.docfilm render <job> --final          # 4K -> <project>/<title>/<title>.mp4
uv run python -m src.films.docfilm cover  <job>                  # <title>.jpg, embedded in the film
uv run python -m src.films.docfilm description <job>             # <title>.txt: YouTube title, text, chapters, tags

# the film's Shorts (the spec's `reels` list), only after the film is approved
uv run python -m src.films.docfilm reel   <job> --stills [--reel a,b]   # one still per line; no --reel = every Short
uv run python -m src.films.docfilm reel   <job>                  # 1080p drafts + QA
uv run python -m src.films.docfilm reel   <job> --final          # 4K -> <project>/shorts/<Short title>/, one folder each

uv run python -m src.films.docfilm clean  <job>                  # drafts, stills, mix wavs (spec and takes stay)
uv run python -m src.films.docfilm clean  <job> --finished       # the owner said it is finished: delete the whole job
uv run python -m src.films.templates build [--only <style>]      # sample video of every style -> templates/ (README, metadata)
```

Each Short's text is `data/jobs/<job>/shorts/<Short title>.txt`; it is copied beside the finished Short.

**From a clinic article.** `./medialab article` turns a yangizamon.uz page (or a local `.html`, `.md`, `.json`) into a
draft `shots.json`: the opening paragraphs become the hook, each section a chapter, each sentence one shot (Latin
narration with numbers in words, headlines in the project's script) and, in the clinic's projects, the clinic call at the
end. Shots start as neutral `question` / `laserWrite` cards: swap in the right catalogue kinds before voicing. An edited
draft is only replaced with `--force`.

```bash
./medialab article https://yangizamon.uz/blog/<slug> --project prostataadenomasi --job <job>
./medialab article notes/article.md --project yangizamonurologiya --job <job> --max-words 300 --max-chapters 4
```

### Recipe 3: style references

```bash
./medialab refs                                                    # every set with its pictures and clips
./medialab refs youtube "<video, Short or playlist url>" --name shorts_look
./medialab refs youtube "<url>" --start 1:15 --end 1:40           # only that part
./medialab refs youtube "<playlist url>" --playlist --quality 1080
./medialab refs pinterest [--board "Shorts look"]                 # PINTEREST_ACCESS_TOKEN in .env
./medialab refs frames references/shorts_look/<clip>.mp4 --n 8     # stills of any clip
```

* **YouTube** (yt-dlp): the best stream up to the chosen quality, SDR before HDR. VP9/AV1/Opus are converted to
  HEVC (`hvc1`) + AAC so the clip plays in QuickTime on this Mac; H.264 is kept as is. 12 stills per video go to
  `<title>_frames/`, and `videos.json` records each source URL. `--cookies-from-browser chrome` for age-restricted
  videos.
* **Pinterest**: only the owner's own boards, through the official API v5 (no scraping). Images come as originals
  (`/originals/`), or the largest listed size; video pins come from the highest-resolution HLS stream.
* `references/` is git-ignored except its README: these are other people's works, kept to study the look (palette,
  type, layout, motion), never copied into a video.

### Recipe 4: dub a foreign video

```bash
./medialab download "<youtube url>" --quality 4k                         # -> data/input/ (or put your own file there)
./medialab init data/input/my_video.mp4 --project <project> --title "<title>"   # manifest with the Whisper transcript
```

Write natural Uzbek into the `"text"` fields of `data/jobs/my_video/manifest.json` (short sentences that fit each
scene at a normal pace, not a word-for-word translation):

```json
{ "start": 0.0, "end": 3.5, "text": "O'zbek tilidagi gap.", "source_text": "Original speech transcribed by Whisper." }
```

```bash
./medialab auto-subtitles data/jobs/my_video/manifest.json     # only if subtitles are wanted
./medialab run data/jobs/my_video/manifest.json [--resolution 4k] [--burn-subtitles]
./medialab cover data/input/my_video.mp4 --platform all        # optional: YouTube, 1:1, 9:16, 4:5 in data/input/covers/
```

The video goes to `~/Downloads/medialab/<project>/<title>/<title>.mp4` (a vertical one to `<project>/shorts/<title>/`; or
`--output`), with its cover `<title>.jpg` beside it and embedded. Each segment is locked to its scene time, checked by the
Uzbek ASR and mastered to -14 LUFS over the original music. Details: [DUBBING.md](DUBBING.md).

### Recipe 5: local voices

```bash
./medialab voices list                                           # donolik_sari (default), najot_nur, nurli_media, afzal_rafiqov
./medialab voices test najot_nur --text "Assalomu alaykum."       # data/audio/test_najot_nur.wav
./medialab voices add --name "<name>" --id <id> --audio clean.wav --transcribe
./medialab voices from-video --video interview.mp4 --name "<name>" --start 15 --duration 6
./medialab voices default <id>
./medialab run data/jobs/<job>/manifest.json --speaker <id> [--emotion calm] [--speed 1.05]
```

These Navoiy-TTS clones serve dubbing. The clinic's videos speak with Farruh only.

### Recipe 6: watermark inpainting and stems only

```bash
uv run python -c "
from src.media.ai_inpaint import AIWatermarkRemover
box = [156, 95, 924, 255]  # the watermark in the video's pixels: x0 y0 x1 y1
AIWatermarkRemover(box).inpaint_video('data/input/video.mp4', 'data/input/video_clean.mp4', force=True)
"
./medialab audio separate data/input/video.mp4 --output-dir data/jobs/demo/stems
```

Big-LaMa on MPS runs about 5.7 fps on an M2 (907 frames in about 158 s) in about 1.5 GB of RAM. In a dubbing job
write the box into the manifest (`watermark_bbox`) and set `clean_watermark` (or pass `--clean-watermark`).

### Recipe 7: covers for a dubbed video (`DubCover`)

```bash
./medialab cover "<title>.mp4" --title "<title>"               # best keyframe -> <title>.jpg beside it, embedded too
./medialab cover data/input/video.mp4 --candidates             # look at 6 candidate frames first
./medialab cover data/input/video.mp4 --timestamp 45 --platform all     # data/input/covers/<video>/, not embedded
./medialab cover frame.jpg --text1 "AL-XORAZMIY" --text2 "DUNYONI QANDAY" --text3 "O'ZGARTIRDI?" --output cover.jpg
```

`run` already makes the cover of a dubbed video; this command redoes it. A film made in Remotion has its own:
`docfilm cover` (DocFilm) or `remotion thumbnail` (MedKit).

### Recipe 8: the Python SDK

```python
from src import sdk as ml
from src.core.projects import get_project

ml.status()
meta = ml.video.probe("data/input/my_video.mp4")
no_vocals, vocals = ml.audio.separate("data/input/my_video.mp4", output_dir="data/jobs/my_video/stems")
segments = ml.audio.transcribe(vocals, model_size="small", language="en")
text = ml.linguistics.apply_orthoepy(ml.linguistics.normalize("1986-yil 15-mayda birinchi algoritm yozildi."))
speech = ml.audio.synthesize(text, speaker="donolik_sari", output_path="data/jobs/my_video/speech.wav")
master = ml.audio.master(no_vocals, speech, "data/jobs/my_video/master.wav")
folder = get_project("shakhzodtojiev").film_dir("Jimlik kuchi")   # ~/Downloads/medialab/shakhzodtojiev/Jimlik kuchi
ml.video.dub("data/input/my_video.mp4", master, folder / "Jimlik kuchi.mp4", resolution="4k")

ml.dub("data/jobs/my_video/manifest.json")                        # or the whole dubbing pipeline at once
```

### Recipe 9: 4K and upscaling of real footage

* **Hardware 4K** (about 85 s for a 3-minute video): `run --resolution 4k` or `ml.video.dub(..., resolution="4k")`,
  Lanczos scaling + VideoToolbox, 40 Mbps, 320 kbps AAC.
* **Real-ESRGAN** (`realesr-animevideov3` for motion graphics, `realesrgan-x4plus` for camera footage), about 2 hours
  for 3 minutes on an M2:
  ```bash
  ./medialab video upscale-ai data/input/video.mp4 --scale 2 --model realesr-animevideov3 --bitrate 35000k
  ./medialab image upscale-ai frame.jpg --scale 3                     # 1280×720 -> 3840×2160 in about 3 s
  ```
* **Cloud GPU** for long videos: a rented RTX 4090 (RunPod, Vast.ai, about $0.35-0.45 an hour) runs the upstream
  `inference_realesrgan_video.py -n realesr-animevideov3 -s 2` on a 3-minute video in about 3 minutes.

Clinic films and Shorts need none of this: Remotion renders them at 4K directly (`--scale 2`).

### Recipe 10: editing tools

```bash
./medialab video broll speaker.mp4 cutaway.mp4 --start 4.5 --duration 3.2 --mode pip --pip-pos top-right
./medialab video jumpcut raw_talking.mp4 --threshold=-34dB --min-silence 0.45     # cut silences
./medialab video concat intro.mp4 main.mp4 outro.mp4 --output merged.mp4         # hard cuts; transitions are Remotion's
./medialab video grade clip.mp4 --preset cinematic       # noir, warm_editorial, vibrant_reels, clean_studio
./medialab video speed clip.mp4 --factor 1.25
./medialab video reframe wide.mp4 --platform instagram [--smart-track | --crop]
```

### Recipe 11: choosing models

```bash
./medialab models                                         # engines, the active one, every slot
./medialab models use elevenlabs --voice farruh           # saved in data/config/models.json
./medialab models use navoiy                              # local, offline
./medialab run data/jobs/<job>/manifest.json --tts-engine voicelab --tts-voice jasur   # one run only
./medialab models voices elevenlabs
./medialab models add-voice elevenlabs <alias> <voice_id>
./medialab models test --engine elevenlabs --voice farruh --text "Assalomu alaykum!"
./medialab models slots
./medialab models set transcriber medium && ./medialab models reset transcriber
./medialab run manifest.json --use-model separator=htdemucs_ft --use-model aligner=small
```

A job manifest can carry `"tts_engine"` and `"tts_voice"`. Each engine and voice has its own take folder
(`audio/tts_<engine>_<voice>/`), so takes never mix, and an unchanged line reuses its checked take for free. Details:
[MODEL_SELECTION.md](MODEL_SELECTION.md).

### Recipe 12: Remotion toolkit

Claude Code has the Remotion plugin skills, the LottieFiles `motion-design` skill (`.claude/skills/motion-design/`),
the project skills `medialab-video` and `docfilm`, and the LottieFiles `creator-mcp` server (sign in once with
`/mcp`).

```bash
cd studio
npx remotion studio                                               # live preview, Elements browser included
node scripts/viral-preview.mjs out/preview [neon,arena]           # stills of the viral templates
npx remotion elements use <element-page-url> --composition <id>   # a ready component (Remotion Elements, Remocn, snapcn)
npx remotion upgrade                                              # keeps every @remotion/* on one version
```

Shared effects (`studio/src/shared/FxKit.tsx`): `LottieAsset` (files in `studio/public/lottie/`),
`LightLeakOverlay`, `DrawPath`, `NoiseDrift`, `HandUnderline` / `HandHighlight` / `HandCircle`. Shorts motion is in
`studio/src/viral/vfx.tsx`. Every animation is driven by `useCurrentFrame()`; fonts load with the `cyrillic-ext`
subset for ў қ ғ ҳ. Keep effects soft: no glitch, shake, white flash or neon in clinic videos.

### Recipe 13: the clinic end card

Every film of the clinic's two projects ends with `ClinicCard` in the film's own style and script (clinic name, "Қўнғироқ
қилинг ва консультацияга ёзилинг", phone, site, address, QR code to yangizamon.uz), voiced by the film's voice, then 6 s
of reading time with the film's music. DocFilm adds it in `mix`. Contacts live only in `studio/src/medkit/brand.ts`; the
same text (`CLINIC_DESCRIPTION`) goes under the film on YouTube. The other projects' films never get the card
(`"clinic": false` in `projects/<project>/project.json`).

```bash
uv run python -m src.films.clinic_card voice export     # ElevenLabs takes + timing.json for MedKit films
```

### Recipe 14: rebuild a voiced explainer in Remotion (MedKit)

The MedKit templates (`studio/src/medkit/`) render a resolved storyboard in Remotion, one template per scene type,
and keep the existing narration bit for bit.

```bash
./medialab remotion icons                                           # pictogram names (art/icons.tsx)
./medialab remotion export data/jobs/<job>/storyboard.json --audio "<finished film>.mp4" --name <job>
./medialab remotion render <job> --project <project> --draft        # data/jobs/remotion/<job>/draft.mp4
./medialab remotion render <job> --project <project> --frames 3440-3475   # a frame range preview
./medialab remotion render <job> --project <project> --title "<title>" --concurrency 7 --audio-source "<finished film>.mp4"
./medialab remotion thumbnail --variant question --video ~/Downloads/medialab/<project>/<title>/<title>.mp4
```

`--project` decides the script and whether the clinic's end card closes the film; give it to previews too. The final
render is muted, the narration is muxed with `-c:a copy`, and `publish()` checks flicker, freezes ≥ 4 s and that the audio
MD5 equals the source. It writes `~/Downloads/medialab/<project>/<title>/<title>.mp4` (` (new)` beside a file of the same
name) or leaves `*.REJECTED.mp4` in `data/jobs/remotion/<job>/`. The cover goes beside the film as `<title>.jpg`
(3840×2160, under 2 MB) and is embedded in it; layouts `question`, `solution`, `recovery`, `process`.

| Scene type | Template | What moves |
|---|---|---|
| `illustrated` | art card + bullet cards | hero SVG (`anatomy`, `prostate_section`, `morcellation`), bullets slide in at `at` |
| `grid` | 2×N or 3-up cards | cards rise, pictogram pops |
| `flowchart` | numbered steps | dashed arrows draw between steps |
| `comparison` | two tinted panels | two hero arts side by side, facts pop in |
| `timeline` | milestone line | the line draws, cards alternate above and below |
| `stat_chart` | bar rows | bars grow with counting numbers |
| `outro` | summary card | Lottie check, takeaways |

Optional `visual` fields: `emphasis` (the heading word to highlight; set it, the automatic pick can land on a
verb), `lottie` (one file from `studio/public/lottie/`), `transition` (`push`, `rise`, `split`, `iris`).

Speed on an 8-core M-series: a 220 s film is 5,508 frames; a 1080p draft takes about 3 min, a 4K final 8.5-15 min.
A new scene type goes into `TEMPLATES` and into `SUPPORTED_SCENES` in `src/films/remotion_medkit.py`;
`tests/test_remotion_medkit.py` fails until both match.

**Remotion Lambda (optional).** One-time setup (done on this machine, region `eu-central-1`):

```bash
brew install awscli
aws login --region eu-central-1        # browser sign-in, no stored keys
# IAM role "remotion-lambda-role" with `npx remotion lambda policies role` as its inline policy
cd studio && AWS_PROFILE=default npx remotion lambda functions deploy --memory=3008 --disk=10240 --timeout=900
```

Then `./medialab remotion lambda-deploy` after any template change, and `render <job> --lambda --project <project>
--title "<title>" --audio-source "<finished film>.mp4"`. Lambda renders the picture only; the narration is muxed locally and the same
QA runs. Measured: 30 s at 1080p in 63 s for $0.016 on 9 Lambdas. A new account allows 10 concurrent Lambdas
(`--max-lambdas 9`), which is no faster than the Mac until the quota is raised.
