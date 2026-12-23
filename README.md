# medialab

Uzbek videos for four YouTube channels: documentary films, Shorts/Reels, explainers and covers, plus dubbing of
foreign videos into Uzbek. Two of the channels are the Yangi Zamon urology clinic's (Navoiy).

**One idea shapes the code:** every picture (motion, text, covers) is made in **Remotion** (`studio/`).
**Python** voices the script, times it, mixes the sound, renders through Remotion and QA-checks the result. It never
draws a frame (`tests/test_remotion_only.py` enforces this).

---

## Four projects

Every video names its project in its spec (`"project": "<name>"`). The project decides the script of everything the
viewer reads and whether the video carries the clinic's logo, contacts, end card and voice. Settings and rules:
[projects/README.md](projects/README.md).

| Project | Script | Clinic |
| :--- | :--- | :--- |
| `yangizamonurologiya` | Latin | yes |
| `prostataadenomasi` | Cyrillic | yes |
| `shakhzodtojiev` | Latin | no |
| `tizimmuhandisi` | Latin | no |

## What it makes

| Workflow | Where | Output |
| :--- | :--- | :--- |
| **DocFilm**: documentaries, one sentence per animated scene, in 5 styles | `src/films/docfilm.py` + `studio/src/docfilm/` ([CATALOG.md](studio/src/docfilm/CATALOG.md)) | 4K film, cover, YouTube text, Shorts cut from it |
| **Viral Shorts**: 7 story formats (top 3, myth/fact, the patient asks, one day, 3 mistakes, A or B, quiz) in a clean Apple Keynote look, voiced, with word-synced captions | `src/films/viral_voice.py` + `studio/src/viral/` ([TEMPLATES.md](studio/src/viral/TEMPLATES.md)) | 4K vertical Short, thumbnail, text |
| **MedKit**: an explainer storyboard rebuilt in Remotion, its original voice kept bit-exact | `src/films/remotion_medkit.py` + `studio/src/medkit/` | 4K film, cover |
| **Dubbing**: a foreign video translated and voiced in Uzbek | `src/dubbing/` ([docs/DUBBING.md](docs/DUBBING.md)) | Dubbed video with the original music and effects, cover |
| **Style references**: pictures and clips to resemble (your folders, Pinterest boards, YouTube) | `src/media/references.py`, `references/` | Only to look at; the look is rebuilt in Remotion |

Videos are made silent first and voiced last, to save credits. The clinic's voice is Farruh.

**Every style has a sample video** in [templates/](templates/README.md): the film styles in `templates/youtube/`, the
Shorts styles in `templates/shorts/`. Watch them and name the style for a new video by its unique name.

## Where things live

| What | Where | Kept |
| :--- | :--- | :--- |
| The projects' settings | `projects/<project>/project.json` | in git |
| A film being made | `data/jobs/<job>/`: `shots.json` (the spec), `SCRIPT.md`, `RESEARCH.md`, `shorts/<Short title>.txt`, `audio/` (voice takes) | on this Mac until the film is finished |
| A Short being made | `data/jobs/viral_<name>/`: `short.json` (the spec), `<title>.txt`, `audio/` | same |
| A dubbing being made | `data/jobs/<video name>/`: `manifest.json`, `audio/` (stems, takes, mix); the source in `data/input/` | same |
| Drafts, stills, rejected renders | `data/jobs/remotion/<job>/` for films, the job folder for Shorts | same |
| What Remotion reads for one video | `studio/public/jobs/<job>/` (props, sound) | same |
| The clinic's voiced end card | `data/jobs/clinic_card/`, `studio/public/jobs/clinic_card/` | always: every clinic film uses it |
| **A finished film** | `~/Downloads/medialab/<project>/<title>/`: `<title>.mp4`, `.jpg`, `.txt` | the owner's folder |
| **A finished Short** | `~/Downloads/medialab/<project>/shorts/<title>/`: `<title>.mp4`, `.jpg`, `.txt` | the owner's folder |

* **The title names everything**: the folder, the files, the cover and the first line of the text. It is short and says
  the topic alone (at most 50 characters, nothing added after a dash); the checks stop a longer one.
* The `.jpg` is the cover, also embedded in the video; a Short also opens with it. A Short's `.txt` is its one text for
  YouTube and Instagram, without hashtags; a film's is its YouTube title, description with chapters, and tags.
* **The repository keeps only what makes new videos.** Once the owner says a video is finished, `clean <job> --finished`
  deletes its spec, texts, takes and drafts.
* The code never cleans, moves or deletes anything in the Downloads folder (`OUTPUT_DIR` in `src/core/config.py`;
  `MEDIALAB_OUTPUT_DIR` points it elsewhere).

## Project structure

```text
medialab/
├── medialab                 # Launcher: ./medialab <command>  (= uv run python -m src.cli)
├── projects/                # the four projects: project.json each (script, clinic)
├── src/
│   ├── cli/                 # ./medialab: app.py (parser) + commands/{system,media,dubbing,voice,films}
│   ├── sdk.py               # Python SDK: `from src import sdk as ml`
│   ├── core/                # config (paths, OUTPUT_DIR), projects, model settings, platforms, manifest, status
│   ├── films/               # docfilm, viral_voice (Shorts), remotion_medkit, clinic_card, article (article -> shots.json),
│   │                        #   templates (the style samples)
│   ├── voice/               # TTS engines (tts/: navoiy, elevenlabs, voicelab), ElevenLabs forced alignment,
│   │                        #   Uzbek normaliser + lexicon, Uzbek ASR judge, word aligner, voice match, speakers
│   ├── audio/               # mixer + mastering (-14 LUFS), score, stem separation, Shorts sound packs (Mixkit)
│   ├── remotion/            # bridge to Remotion (stills, render), dubbing covers, subtitle plates, style catalogue
│   ├── media/               # footage tools (probe, frames, edit, encode, upscale, inpaint), YouTube download,
│   │                        #   style references (Pinterest, YouTube)
│   ├── dubbing/             # dubbing pipeline, transcriber
│   └── qa/                  # visual QA (flicker, freezes), spec checks (titles, script, descriptions)
├── studio/                  # Remotion 4 (React): every picture of the project
│   ├── src/Root.tsx         # every composition: DocFilm, <style>-reel/-film/-cover/-reelcover, MedKit, dubbing
│   ├── src/docfilm/         # DocFilm kit and its catalogue of 60+ animated objects
│   ├── src/viral/           # 7 viral templates: styles, beats, motion (vfx), sound cues, captions
│   ├── src/medkit/          # MedKit templates, SVG pictograms, clinic card, cover; brand.ts (clinic contacts)
│   ├── src/dubbing/         # DubCover and SubtitleCard
│   ├── src/shared/FxKit.tsx # shared effects: Lottie, light leak, draw-path, noise, annotations
│   ├── styles.json          # every style by its unique name (golden, lumen, neon, paper, …); samples in templates/
│   ├── public/              # brand, lottie, sfx/music (generated), jobs/<job> (props, sound)
│   └── scripts/             # stills and smoke renders (viral-preview, viral-stills, docfilm-stills, ci-smoke)
├── templates/               # one sample video of every style (youtube/, shorts/), metadata, README
├── references/              # style references (git-ignored except README)
├── examples/dubbing/        # dubbing job manifest template
├── docs/                    # guides (docs/INDEX.md)
├── tests/                   # pytest (+ `npx tsc --noEmit` in studio/)
├── data/                    # jobs/, cache/, input/ stay on this Mac; voices/, lexicon/, config/ are in git
└── CosyVoice/, navoiy-tts/, pretrained_models/   # local TTS runtime and weights (not committed)
```

## Quick start

```bash
uv sync                                   # Python 3.11 .venv from uv.lock (+ pytest, ruff)
(cd studio && npm install)                # Remotion
./medialab status                         # hardware, models, voices, jobs, finished videos per project
uv run python -m src.audio.keynote_sfx    # Shorts sound pack (Mixkit) -> studio/public/sfx/viral/keynote/
uv run python -m src.audio.keynote_sfx --music 175 480 440 443 160 173   # the Shorts' background tracks
(cd studio && npx remotion studio)        # preview every composition at http://localhost:3000
```

ElevenLabs: install and sign in to the `elevenlabs` CLI (`elevenlabs auth login`); check credits with
`elevenlabs user subscription get` before voicing.

### DocFilm

A film is only `data/jobs/<job>/shots.json`. See [.claude/skills/docfilm/SKILL.md](.claude/skills/docfilm/SKILL.md) and
the sample film [templates/youtube/sampler.json](templates/youtube/sampler.json). `./medialab article <url | file>
--project <project>` drafts one from a clinic article.

```bash
uv run python -m src.films.docfilm check  <job>     # kinds, title, script, clinic rules, no digits or hard words in speech
uv run python -m src.films.docfilm stills <job>     # contact sheets to check the layout
uv run python -m src.films.docfilm voice  <job>     # one take per line, Uzbek ASR checked
uv run python -m src.films.docfilm mix    <job>     # vocals + score (+ clinic card), real timing, -14 LUFS
uv run python -m src.films.docfilm render <job> --final   # 4K, QA-gated
uv run python -m src.films.docfilm cover  <job>     # the one cover, embedded in the film
uv run python -m src.films.docfilm description <job>      # <title>.txt: title, description, chapters, tags
uv run python -m src.films.docfilm reel   <job> --final   # its Shorts, 4K -> <project>/shorts/<Short title>/
uv run python -m src.films.docfilm clean  <job> --finished   # the owner said it is finished: delete the job
```

### Viral Shorts

A Short is only `data/jobs/viral_<name>/short.json`. Build and review it silent, then voice it.

```bash
uv run python -m src.films.viral_voice check   <name>            # title, script, clinic rules, voice text
uv run python -m src.films.viral_voice preview <name> --render   # silent draft: estimated timing + captions
uv run python -m src.films.viral_voice voice   <name>            # ElevenLabs, one take per beat
uv run python -m src.films.viral_voice mix     <name>            # real timing + word-synced captions
uv run python -m src.films.viral_voice render  <name> --final    # 4K, -14 LUFS, QA, thumbnail and text beside it
uv run python -m src.films.viral_voice clean   <name> --finished # the owner said it is finished: delete the job
(cd studio && node scripts/viral-stills.mjs --safe out/<name> <name>)   # after `preview`: one still per beat, safe zones
```

### MedKit

```bash
./medialab remotion export <job>/storyboard.json --audio <finished film.mp4> --name <job>
./medialab remotion render <job> --project <project> --draft     # 1080p draft in data/jobs/remotion/<job>/
./medialab remotion render <job> --project <project> --title "<title>" --audio-source <finished film.mp4>   # 4K, QA-gated
```

### Dubbing

```bash
./medialab download <youtube url>                       # up to 4K -> data/input/
./medialab init data/input/<video>.mp4 --project <project> --title "<title>"   # job folder + foreign transcript (Whisper)
# write the Uzbek text into data/jobs/<video>/manifest.json
./medialab run data/jobs/<video>/manifest.json --speaker donolik_sari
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
| `status`, `formats`, `styles` | System health, jobs and finished videos; YouTube / Instagram size presets; every video style by its unique name |
| `refs` | Style references: list, `frames`, `pinterest`, `youtube` |
| `download`, `probe`, `transcribe` | Get a YouTube video (up to 4K), inspect a video, transcribe speech (Whisper) |
| `init`, `run`, `auto-subtitles`, `cover` | Dubbing job: create, run, rebuild subtitle plates; Remotion cover for YouTube / Instagram / Reels / Feed |
| `voices`, `models` | Voice profiles; the TTS engine, voice and every model slot |
| `video`, `audio`, `image`, `subtitles` | Media tools: trim, compress, upscale; separate, master; optimize, crop; SRT/VTT |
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
