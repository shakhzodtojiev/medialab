# medialab

Uzbek medical videos for the Yangi Zamon urology clinic (Navoiy): documentary films, Shorts/Reels, explainers and
covers, plus dubbing of foreign videos into Uzbek.

**One idea shapes the code:** every picture (motion, text, covers) is made in **Remotion** (`studio/`).
**Python** writes and voices the script, times it, mixes the sound, renders through Remotion and QA-checks the
result. It never draws a frame (`tests/test_remotion_only.py` enforces this).

---

## What it makes

| Workflow | Where | Output |
| :--- | :--- | :--- |
| **DocFilm**: documentaries in the premium gold style, one sentence per animated scene | `src/films/docfilm.py` + `studio/src/docfilm/` ([CATALOG.md](studio/src/docfilm/CATALOG.md)) | 4K film, cover, YouTube text, 4K Instagram reel |
| **Viral Shorts**: 7 story formats (top 3, myth/fact, the patient asks, one day, 3 mistakes, A or B, quiz) in a clean Apple Keynote look, voiced, with word-synced captions | `studio/src/viral/` ([TEMPLATES.md](studio/src/viral/TEMPLATES.md)) + `src/films/viral_voice.py` | 4K vertical Short, covers |
| **MedKit**: an explainer storyboard rebuilt in Remotion, its original voice kept bit-exact | `src/films/remotion_medkit.py` + `studio/src/medkit/` | 4K film, clinic end card, cover |
| **Dubbing**: a foreign video translated and voiced in Uzbek | `src/dubbing/` ([docs/DUBBING.md](docs/DUBBING.md)) | Dubbed master with the original music and effects |
| **Style references**: pictures and clips to resemble (your folders, Pinterest boards, YouTube) | `src/media/references.py`, `references/` | Only to look at; the look is rebuilt in Remotion |

The clinic's voice is ElevenLabs (voice Farruh) for narration and caption timing. Videos are made silent first and
voiced last, to save credits.

**Where finished videos go:** straight into **`~/Downloads/medialab/<project>/`**: one folder per film (film, cover,
YouTube text, and one folder per reel/Short named by its title) and one folder per Shorts series (`shorts/`), inside it one folder per Short with the
video, its thumbnail (also the video's first 0.5 s and its embedded cover art) and its one description (`<title>.mp4`, `<title>.jpg`,
`<title>.txt`; the same text for YouTube and Instagram). Every file is
named by the video's title only. Drafts, pending and rejected renders stay in `data/jobs/`. The code never cleans or deletes anything in the
Downloads folder (`OUTPUT_DIR` in `src/core/config.py`; `MEDIALAB_OUTPUT_DIR` points it elsewhere).

**Every finished video is registered** in [projects/](projects/README.md): one folder per film (named by its Cyrillic
title, with `PROJECT.md`, `shots.json`, `SCRIPT.md`, `RESEARCH.md`) and `projects/shorts/` for the Shorts (each spec
and description named by its title: `<title>.json`, `<title>.txt`). `data/` is not committed, so `projects/` is the lasting record.

**Every style has a sample video** in [templates/](templates/README.md): the long YouTube film styles in `templates/youtube/`,
the Shorts styles in `templates/shorts/`. Watch them and name the style for a new video by its unique name.

## Project structure

```text
medialab/
├── medialab                 # Launcher: ./medialab <command>  (= uv run python -m src.cli)
├── src/
│   ├── cli/                 # ./medialab: app.py (parser) + commands/{system,media,dubbing,voice,films}
│   ├── sdk.py               # Python SDK: `from src import sdk as ml`
│   ├── core/                # config (paths, OUTPUT_DIR), model settings, platforms, manifest, status
│   ├── films/               # docfilm, viral_voice (Shorts), remotion_medkit, clinic_card, article (article -> shots.json)
│   ├── voice/               # TTS engines (tts/: navoiy, elevenlabs, voicelab), ElevenLabs forced alignment,
│   │                        #   Uzbek normaliser + lexicon, Uzbek ASR judge, word aligner, voice match, speakers
│   ├── audio/               # mixer + mastering (-14 LUFS), score, stem separation, Shorts sound packs (Mixkit)
│   ├── remotion/            # bridge to Remotion (stills, render), dubbing covers, subtitle plates, style catalogue
│   ├── media/               # footage tools (probe, frames, edit, encode, upscale, inpaint), YouTube download,
│   │                        #   style references (Pinterest, YouTube)
│   ├── dubbing/             # dubbing pipeline, transcriber
│   └── qa/                  # visual QA (flicker, freezes)
├── studio/                  # Remotion 4 (React): every picture of the project
│   ├── src/Root.tsx         # every composition: DocFilm, <style>-reel/-film/-cover/-reelcover, MedKit, dubbing
│   ├── src/docfilm/         # DocFilm kit and its catalogue of 60+ animated objects
│   ├── src/viral/           # 7 viral templates: styles, beats, motion (vfx), sound cues, captions
│   ├── src/medkit/          # MedKit templates, SVG pictograms, clinic card, cover; brand.ts (clinic contacts)
│   ├── src/dubbing/         # DubCover and SubtitleCard
│   ├── src/shared/FxKit.tsx # shared effects: Lottie, light leak, draw-path, noise, annotations
│   ├── styles.json          # every style by its unique name (golden, lumen, neon, paper, …); samples in templates/
│   ├── public/              # brand, lottie, viral specs, sfx/music (generated), jobs/<name> (props, voice)
│   └── scripts/             # stills and smoke renders (viral-preview, viral-stills, docfilm-stills, ci-smoke)
├── projects/                # the registry of every video project
├── templates/               # one sample video of every style (youtube/, shorts/), metadata, README
├── references/              # style references (git-ignored except README)
├── examples/dubbing/        # dubbing job manifest template
├── docs/                    # guides (docs/INDEX.md)
├── tests/                   # pytest (+ `npx tsc --noEmit` in studio/)
├── data/                    # runtime, not committed: jobs/, voices/, lexicon/, config/, cache/; input/ for downloads
└── CosyVoice/, navoiy-tts/, pretrained_models/   # local TTS runtime and weights (not committed)
```

## Quick start

```bash
uv sync                                   # Python 3.11 .venv from uv.lock (+ pytest, ruff)
(cd studio && npm install)                # Remotion
./medialab status                         # hardware, models, voices, jobs
uv run python -m src.audio.keynote_sfx    # Shorts sound pack (Mixkit) -> studio/public/sfx/viral/keynote/
uv run python -m src.audio.keynote_sfx --music 175 480 440 443 160 173   # the Shorts' background tracks
(cd studio && npx remotion studio)        # preview every composition at http://localhost:3000
```

ElevenLabs: install and sign in to the `elevenlabs` CLI (`elevenlabs auth login`); check credits with
`elevenlabs user subscription get` before voicing.

### DocFilm

A film is only `data/jobs/<job>/shots.json`. See [.claude/skills/docfilm/SKILL.md](.claude/skills/docfilm/SKILL.md)
and the finished films in [projects/](projects/README.md). `./medialab article <url | file>` drafts one from a clinic
article.

```bash
uv run python -m src.films.docfilm check  <job>     # catalogue kinds exist, speech has no digits or hard words
uv run python -m src.films.docfilm stills <job>     # contact sheets to check the layout
uv run python -m src.films.docfilm voice  <job>     # ElevenLabs, one take per line, Uzbek ASR checked
uv run python -m src.films.docfilm mix    <job>     # vocals + score + clinic card, real timing, -14 LUFS
uv run python -m src.films.docfilm render <job> --final --title "<title>"   # 4K, QA-gated
uv run python -m src.films.docfilm cover  <job>     # the one cover, embedded in the film
uv run python -m src.films.docfilm description <job>   # <title>.txt: YouTube title, description, chapters, tags
uv run python -m src.films.docfilm reel   <job> --final   # 4K Instagram reel -> <title>/Инстаграм/
```

### Viral Shorts

A Short is one spec, `studio/public/viral/<name>.json`. Build and review it silent, then voice it.

```bash
uv run python -m src.films.viral_voice preview <name> --render   # silent draft: estimated timing + captions
uv run python -m src.films.viral_voice voice   <name>            # ElevenLabs, one take per beat
uv run python -m src.films.viral_voice mix     <name>            # real timing + word-synced captions
uv run python -m src.films.viral_voice render  <name> --final --folder shorts   # 4K, -14 LUFS, QA
uv run python -m src.films.viral_voice deliver <name> --folder shorts   # copy an edited description beside the video
uv run python -m src.films.viral_voice cover   <name> --folder shorts   # 4K thumbnail: beside the video, its first 0.5 s, embedded
cd studio && node scripts/viral-stills.mjs --safe out/<name> public/viral/<name>.json   # safe-zone check
```

### MedKit

```bash
./medialab remotion export <job>/storyboard.json --audio <finished film.mp4> --name <job>
./medialab remotion render <job> --draft                         # 1080p draft in data/jobs/remotion/<job>/
./medialab remotion render <job> --title "<title>" --audio-source <finished film.mp4>   # 4K, QA-gated
```

### Dubbing

```bash
./medialab download <youtube url>                       # up to 4K -> data/input/
./medialab init data/input/<video>.mp4                  # job folder + foreign transcript (Whisper)
# write the Uzbek text into data/jobs/<job>/manifest.json
./medialab run data/jobs/<job>/manifest.json --speaker donolik_sari
```

### Style references

```bash
./medialab refs                                         # every set in references/
./medialab refs youtube <url> --name <set> [--start 1:15 --end 1:40]   # up to 4K, playable on the Mac, + stills
./medialab refs pinterest [--board <name>]              # your own boards, full size (PINTEREST_ACCESS_TOKEN)
./medialab refs frames <clip>                           # stills of a clip
```

## Command line

| Command | What it does |
| :--- | :--- |
| `status`, `formats`, `styles` | System health; YouTube / Instagram size presets; every video style by its unique name |
| `refs` | Style references: list, `frames`, `pinterest`, `youtube` |
| `download`, `probe`, `transcribe` | Get a YouTube video (up to 4K), inspect a video, transcribe speech (Whisper) |
| `init`, `run`, `auto-subtitles`, `cover` | Dubbing job: create, run, rebuild subtitle plates; Remotion cover for YouTube / Instagram / Reels / Feed |
| `voices`, `models` | Voice profiles; the TTS engine, voice and every model slot |
| `video`, `audio`, `image`, `subtitles` | Media tools: trim, compress, upscale; separate, master; thumbnail, crop; SRT/VTT |
| `remotion` | MedKit: `icons`, `export`, `render` (local or Lambda), `thumbnail`, `publish`, `lambda-deploy` |
| `article` | A clinic article (URL or .html / .md / .json) -> draft DocFilm `shots.json` |

DocFilm and Shorts have their own entry points: `uv run python -m src.films.docfilm` and
`uv run python -m src.films.viral_voice`. Model flags work on any `./medialab` command: `--tts-engine`, `--tts-voice`,
`--tts-model`, `--use-model slot=model`. See [docs/MODEL_SELECTION.md](docs/MODEL_SELECTION.md).

## Tests

```bash
uv run pytest -q && (cd studio && npx tsc --noEmit)
```

CI runs both on every push (see [docs/CI_CD.md](docs/CI_CD.md)). Tests never write into the Downloads folder.

## Documentation

* [Documentation index](docs/INDEX.md)

## License

* Code: Apache 2.0. CosyVoice2 runtime: Apache 2.0. Big-LaMa weights: Apache 2.0.
* Navoiy-TTS checkpoint: research and commercial use under Aisha Group guidelines.
* Shorts sounds and music: Mixkit (free licence, commercial use, no attribution).
