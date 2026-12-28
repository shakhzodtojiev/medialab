# medialab

[![CI](https://github.com/shakhzodtojiev/medialab/actions/workflows/ci.yml/badge.svg)](https://github.com/shakhzodtojiev/medialab/actions/workflows/ci.yml)

Uzbek videos for four YouTube channels, of two kinds: long YouTube videos and Shorts, each with its cover and text, plus
dubbing of foreign videos into Uzbek. Two of the channels are the Yangi Zamon urology clinic's (Navoiy).

**One idea shapes the code:** every picture (motion, text, covers) is made in **Remotion** (`studio/`).
**Python** voices the script, times it, mixes the sound, renders through Remotion and QA-checks the result. It never
draws a frame (`tests/test_remotion_only.py` enforces this).

---

The owner's rules for every video and every change stand in [RULES.md](RULES.md), those of a single project in
`projects/<project>/RULES.md`; Claude Code loads them by itself in every session (`CLAUDE.md`).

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
| **DocFilm**: long YouTube videos (1920x1080) and Shorts (1080x1920), one sentence per animated scene, in 12 styles that all make both | `src/films/docfilm.py` + `studio/src/docfilm/` ([SCENES.md](studio/src/docfilm/SCENES.md), [CATALOG.md](studio/src/docfilm/CATALOG.md)) | 4K video, cover, upload text; the Shorts cut from a film |
| **MedKit**: an explainer storyboard rebuilt in Remotion, its original voice kept bit-exact | `src/films/remotion_medkit.py` + `studio/src/medkit/` | 4K film, cover |
| **Dubbing**: a foreign video translated and voiced in Uzbek | `src/dubbing/` ([docs/DUBBING.md](docs/DUBBING.md)) | Dubbed video with the original music and effects, cover |
| **Style references**: pictures and clips to resemble (your folders, Pinterest boards, YouTube) | `src/media/references.py`, `references/` | Only to look at; the look is rebuilt in Remotion |

Videos are made silent first and voiced last, to save credits. The clinic's voice is Farruh.

**Every style has two templates**, the same story told long and short, in two folders that never mix: `templates/youtube/`
and `templates/shorts/` ([all of them](templates/README.md)). Each holds the sample's cover and the complete spec it is made
from, with sources; the sample videos are not in git (`uv run python -m src.films.templates build` makes them). Watch them
and name the style for a new video by its unique name.

## Where things live

| What | Where | Kept |
| :--- | :--- | :--- |
| The projects' settings | `projects/<project>/project.json` | in git |
| A video being made, long or Short | `data/jobs/<job>/`: `shots.json` (the spec), `SCRIPT.md`, `RESEARCH.md`, `shorts/<Short title>.txt`, `audio/` (voice takes) | on this Mac until it is finished |
| A dubbing being made | `data/jobs/<video name>/`: `manifest.json`, `audio/` (stems, takes, mix); the source in `data/input/` | same |
| Drafts, stills, rejected renders | `data/jobs/remotion/<job>/` | same |
| What Remotion reads for one video | `studio/public/jobs/<job>/` (props, sound) | same |
| The clinic's voiced end card | `data/jobs/clinic_card/`, `studio/public/jobs/clinic_card/` | always: every clinic film uses it |
| The owner's own videos to work on | `~/Downloads/medialab/<project>/input/`: the folder names the project; only read, the owner deletes them | the owner's folder |
| **A finished film** | `~/Downloads/medialab/<project>/<title>/`: `<title>.mp4`, `.jpg`, `.txt`, `.srt` | the owner's folder |
| **A finished Short** | `~/Downloads/medialab/<project>/shorts/<title>/`: `<title>.mp4`, `.jpg`, `.txt` | the owner's folder |

* **The title names everything**: the folder, the files, the cover and the first line of the text. It is short and says
  the topic alone (at most 50 characters, nothing added after a dash); the checks stop a longer one.
* The `.jpg` is the cover, also embedded in the video; a Short also opens with it. A Short's `.txt` is its one text for
  YouTube and Instagram, without hashtags; a film's is its YouTube title, description with chapters, and tags. A film's `.srt`
  is its subtitles for YouTube; the picture carries none.
* **The repository keeps only what makes new videos.** Once the owner says a video is finished, `clean <job> --finished`
  deletes its spec, texts, takes and drafts.
* The code never cleans, moves or deletes anything in the Downloads folder (`OUTPUT_DIR` in `src/core/config.py`;
  `MEDIALAB_OUTPUT_DIR` points it elsewhere). The owner uploads a finished video and then deletes it there: a missing one is
  not an error.

## Project structure

```text
medialab/
├── medialab                 # Launcher: ./medialab <command>  (= uv run python -m src.cli)
├── projects/                # the four projects: project.json each (script, clinic)
├── src/
│   ├── cli/                 # ./medialab: app.py (parser) + commands/{system,media,dubbing,voice,films}
│   ├── sdk.py               # Python SDK: `from src import sdk as ml`
│   ├── core/                # config (paths, OUTPUT_DIR), projects, model settings, platforms, manifest, status
│   ├── films/               # docfilm (long videos and Shorts), captions, subtitles (a film's .srt), kit (what the
│   │                        #   Remotion kit offers), templates, article (article -> shots.json), remotion_medkit, clinic_card
│   ├── voice/               # TTS engines (tts/: navoiy, elevenlabs, voicelab), word times (ElevenLabs or local Whisper),
│   │                        #   Uzbek normaliser + lexicon, Uzbek ASR judge, word aligner, voice match, speakers
│   ├── audio/               # mixer + mastering (-14 LUFS), score, stem separation, the kit's sounds and music (Mixkit)
│   ├── remotion/            # bridge to Remotion (stills, render), dubbing covers, subtitle plates, style catalogue
│   ├── media/               # footage tools (probe, frames, edit, encode, upscale, inpaint, privacy blur, slow motion, a
│   │                        #   filmed person's voice), YouTube download, style references (Pinterest, YouTube)
│   ├── dubbing/             # dubbing pipeline, transcriber
│   └── qa/                  # visual QA (flicker, freezes), spec checks (titles, script, spelling, texts), craft
│                            #   checks (pace, first frame, words), source checks (cited papers, PubMed)
├── studio/                  # Remotion 4 (React): every picture of the project
│   ├── src/Root.tsx         # every composition: DocFilm, DocShort, their covers, MedKit, dubbing
│   ├── src/docfilm/         # the kit: 12 looks, backdrops, cuts, sounds, scenes (SCENES.md), objects (CATALOG.md)
│   ├── src/medkit/          # MedKit templates, SVG pictograms, clinic card, cover; brand.ts (clinic contacts)
│   ├── src/dubbing/         # DubCover, DubLabel and SubtitleCard
│   ├── src/three/           # 3D scenes (three.js), a bundle of their own: a clip a film shows as footage, a still for a cover
│   ├── src/shared/FxKit.tsx # shared effects: Lottie, light leak, draw-path, noise, annotations
│   ├── styles.json          # every style by its unique name (golden, lumen, neon, paper, …); samples in templates/
│   ├── public/              # brand, lottie, sfx/music (generated), jobs/<job> (props, sound)
│   └── scripts/             # stills and the CI smoke render (docfilm-stills, render-stills, ci-smoke; temp-bundle removes what they leave)
├── templates/               # every style twice: youtube/<style>/ and shorts/<style>/ (spec, sample, cover), README
├── references/              # style references (git-ignored except README)
├── examples/dubbing/        # dubbing job manifest template
├── .claude/skills/          # how videos are made here, and the borrowed skills (docs/SKILLS.md)
├── docs/                    # guides (docs/INDEX.md)
├── tests/                   # pytest (+ `npx tsc --noEmit` in studio/)
├── TODO.md                  # hand-off between the cloud session and the Mac
├── data/                    # jobs/, cache/, input/ stay on this Mac; voices/, lexicon/, config/ are in git
└── CosyVoice/, navoiy-tts/, pretrained_models/   # local TTS runtime and weights (not committed)
```

## Quick start

```bash
uv sync                                   # Python 3.11 .venv from uv.lock (+ pytest, ruff)
(cd studio && npm install)                # Remotion
./medialab status                         # hardware, models, voices, jobs, finished videos per project
uv run python -m src.audio.keynote_sfx --music   # sounds and the styles' music (Mixkit) -> studio/public/{sfx,music}/
(cd studio && npx remotion studio)        # preview every composition at http://localhost:3000
```

ElevenLabs: install and sign in to the `elevenlabs` CLI (`elevenlabs auth login`); check credits with
`elevenlabs user subscription get` before voicing. What else a fresh clone lacks (logos, sounds, keys, models):
[INSTALLATION_AND_HARDWARE.md, §4.10](docs/INSTALLATION_AND_HARDWARE.md#410-what-a-fresh-clone-lacks).

### DocFilm: a long YouTube video or a Short

A video is only `data/jobs/<job>/shots.json`; `"format"` says which kind. It starts as a copy of the template in its style
and format. See [.claude/skills/docfilm/SKILL.md](.claude/skills/docfilm/SKILL.md). `./medialab article <url | file>
--project <project>` drafts one from a clinic article.

```bash
uv run python -m src.qa.source_check check <job>                # the cited papers are real (PubMed)
uv run python -m src.films.docfilm check  <job>                 # names and parameters, title, script, spelling, clinic rules, voice text, craft rules
uv run python -m src.films.docfilm stills <job> --k 0.5,0.9     # contact sheets: no line over text
uv run python -m src.films.docfilm render <job>                 # silent 1080p draft (estimated timing), QA
uv run python -m src.films.docfilm voice  <job> [--redo id,id]  # one take per line (credits), Uzbek ASR checked
uv run python -m src.films.docfilm render <job> --final         # mix, 4K, -14 LUFS / -1 dBTP, QA, with its cover, text and a film's .srt
uv run python -m src.films.docfilm clean  <job> --finished      # the owner said it is finished: delete the job
```

The Shorts cut from a film are its spec's `shorts` list; the same commands work on them with `--short <name>` or
`--short all`. Also: `timing`, `mix`, `cover`, `description`, `subtitles` (one part again), plain `clean` (drafts and mixes only).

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

DocFilm has its own entry point: `uv run python -m src.films.docfilm`. Model flags work on any `./medialab` command: `--tts-engine`, `--tts-voice`,
`--tts-model`, `--use-model slot=model`. See [docs/MODEL_SELECTION.md](docs/MODEL_SELECTION.md).

## Tests

```bash
uv run pytest -q && (cd studio && npx tsc --noEmit)
```

CI runs both on every push to `main`, with ruff, the lock file and a still of every scene in every style (see
[docs/CI_CD.md](docs/CI_CD.md)). Tests never write into the Downloads folder.

## Documentation

* [Documentation index](docs/INDEX.md)

## License

* Code: Apache 2.0. CosyVoice2 runtime: Apache 2.0. Big-LaMa weights: Apache 2.0.
* Navoiy-TTS checkpoint: research and commercial use under Aisha Group guidelines.
* Sounds and music: Mixkit (free licence, commercial use, no attribution, not passed on: git-ignored). Map data: Natural
  Earth (public domain).
