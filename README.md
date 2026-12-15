# medialab

Uzbek medical videos for the Yangi Zamon urology clinic channel (Navoiy): documentary films, viral reels,
explainers and covers, plus dubbing of foreign videos into Uzbek with local or cloud TTS.

**One idea shapes the code:** every picture (motion, text, covers) is made in **Remotion** (`studio/`).
**Python** writes and voices the script, times it, mixes the sound, renders through Remotion and QA-checks
the result. It never draws a frame.

---

## What it makes

| Workflow | Where | Output |
| :--- | :--- | :--- |
| **Viral templates**: 10 ready styles (question, top-3, myth/fact, number, before/after, chat, day timeline, mistake, versus, quiz), each with a sound pack and visual FX | `studio/src/viral/` ([TEMPLATES.md](studio/src/viral/TEMPLATES.md)), sounds `src/audio/viral_sfx.py` | Reel 9:16, film 16:9, cover 16:9 and reel cover 9:16 |
| **DocFilm**: documentaries in the premium gold style, one sentence per animated scene | `src/films/docfilm.py` + `studio/src/docfilm/` ([CATALOG.md](studio/src/docfilm/CATALOG.md)) | 4K film, reel, cover, YouTube description |
| **MedKit**: an explainer storyboard rebuilt in Remotion with its original voice kept bit-exact | `src/films/remotion_medkit.py` + `studio/src/medkit/` | 4K film, clinic end card, thumbnail |
| **Dubbing**: a foreign video translated and voiced in Uzbek | `src/dubbing/` ([docs/DUBBING.md](docs/DUBBING.md)) | Dubbed master with original music and effects kept |

**Where finished videos go:** straight into **`~/Downloads/medialab/<project>/`**, one folder in Downloads
for all finished videos (film, cover, YouTube text, Instagram reel; a Shorts series in `shorts/`), every file
named by the video's title only. There is no `~/Downloads/medialab` copy. Drafts, pending and rejected renders stay in
`data/jobs/`; the Downloads folder is never cleaned or tidied by the code (`OUTPUT_DIR` in `src/core/config.py`,
`MEDIALAB_OUTPUT_DIR` for another folder).

## Project structure

```text
medialab/
├── medialab                 # Launcher: ./medialab <command>  (= uv run python -m src.cli)
├── src/
│   ├── cli/                 # The ./medialab command line: app.py (parser) + commands/{system,media,dubbing,voice,films}
│   ├── sdk.py               # Python SDK: `from src import sdk as ml`
│   ├── core/                # config, model settings, platforms (16:9 / 9:16 / 4:5 / 1:1), manifest, status
│   ├── voice/               # TTS engines (tts/: navoiy local, elevenlabs, voicelab), Uzbek normaliser,
│   │                        #   lexicon, Uzbek ASR judge, word aligner, speaker profiles
│   ├── audio/               # mixer and mastering, stem separation, SFX synthesis, viral sound packs
│   ├── films/               # docfilm (DocFilm pipeline), remotion_medkit (MedKit bridge), clinic_card
│   ├── remotion/            # bridge to Remotion (stage, stills, render), covers (DubCover), subtitle plates
│   ├── media/               # real-footage tools: probe, frames, edit, encode, upscale, inpaint, crop
│   ├── dubbing/             # pipeline, transcriber
│   └── qa/                  # visual QA (flicker, freezes)
├── studio/                  # Remotion 4 (React): every picture of the project
│   ├── src/Root.tsx         # All compositions: <style>-reel/-film/-cover/-reelcover, DocFilm, MedKit, Dubbing
│   ├── src/viral/           # 7 viral templates: styles, beats, FX, sound cues, samples
│   ├── src/docfilm/         # DocFilm kit and its 60+ animated object catalogue
│   ├── src/medkit/          # MedKit explainer templates, SVG pictograms (art/icons.tsx), clinic card, thumbnail
│   ├── src/dubbing/         # DubCover (dubbed-video covers) and SubtitleCard (transparent subtitle plates)
│   ├── src/shared/FxKit.tsx # Shared effects: Lottie, light leak, draw-path, noise, annotations
│   ├── public/              # brand, lottie, sfx/viral (generated), jobs/<name> (props), jobs/_stage (render-time)
│   └── scripts/             # render-stills.mjs (batch stills), viral-preview.mjs, docfilm-stills.cjs
├── projects/                # Registry of every video project (table + one folder per film, Cyrillic titles)
├── references/              # Style references (Pinterest boards, saved pictures/clips): only to look at, git-ignored
│                            #   ./medialab refs [frames <clip> | pinterest [--board B] | youtube <url>]  (src/media/references.py)
├── examples/
│   └── dubbing/             # Job manifest template
├── docs/                    # Guides (see docs/INDEX.md)
├── tests/                   # pytest suite (+ `npx tsc --noEmit` in studio/)
├── data/                    # Runtime: jobs/, voices/, lexicon/, config/; input/ only when a foreign video is downloaded (not committed)
└── CosyVoice/, navoiy-tts/, pretrained_models/   # Local TTS runtime and weights (4.8 GB, not committed)
```

## Quick start

```bash
uv sync                                   # Python 3.11 .venv with every dependency from uv.lock (+ pytest, ruff)
(cd studio && npm install)                # Remotion
./medialab status                         # hardware, models, voices, jobs
uv run python -m src.audio.viral_sfx      # build the viral sound packs (studio/public/sfx/viral/)
(cd studio && npx remotion studio)        # preview every template at http://localhost:3000
```

### Viral templates

```bash
cd studio
node scripts/viral-preview.mjs out/preview neon,paper                       # fast stills of chosen templates
node scripts/ci-smoke.mjs out/smoke                                         # one cover + reel frame of every style (what CI renders)
npx remotion render src/index.ts neon-reel out/reel.mp4 --scale 2          # 4K reel (2160x3840)
npx remotion still  src/index.ts neon-cover out/cover.jpg --scale 2        # 4K cover
npx remotion render src/index.ts neon-reel out/my.mp4 --props my_spec.json   # your own content
```

A spec lists the template, beats (hook, point, stat, myth, fact, split, versus, chat, time, quiz, result,
art, cta), an optional voice track and the cover. See `studio/src/viral/samples.ts` and
[TEMPLATES.md](studio/src/viral/TEMPLATES.md).

### DocFilm

A film is only `data/jobs/<job>/shots.json`. See `.claude/skills/docfilm/SKILL.md` and the finished films in [projects/](projects/README.md). `./medialab article <url | file>` drafts one
from a clinic article.

```bash
uv run python -m src.films.docfilm check  <job>     # catalogue kinds exist, speech has no digits or hard words
uv run python -m src.films.docfilm voice  <job>     # one take per line, Uzbek ASR checked
uv run python -m src.films.docfilm mix    <job>     # vocals + music + clinic card, real timing
uv run python -m src.films.docfilm render <job> --final --title "<title>"
uv run python -m src.films.docfilm reel   <job>     # Instagram reel from the same film
uv run python -m src.films.docfilm cover  <job>
```

### MedKit

```bash
./medialab remotion export <job>/storyboard.json --audio "~/Downloads/medialab/<finished>.mp4" --name <job>
./medialab remotion render <job> --output /tmp/draft.mp4 --draft
./medialab remotion render <job> --output "~/Downloads/medialab/<title>.mp4" --audio-source "~/Downloads/medialab/<finished>.mp4"
```

### Dubbing

```bash
./medialab init data/input/video.mp4                # job folder + foreign transcript (Whisper)
# write the Uzbek text into data/jobs/<job>/manifest.json
./medialab run data/jobs/<job>/manifest.json --speaker donolik_sari
```

## Command line

| Command | What it does |
| :--- | :--- |
| `status`, `formats` | System health; YouTube / Instagram size presets |
| `download`, `probe`, `transcribe` | Get a video, inspect it, transcribe speech (Whisper) |
| `init`, `run`, `auto-subtitles`, `cover` | Dubbing job: create, run, rebuild subtitle plates; Remotion cover for YouTube / Instagram / Reels / Feed |
| `voices`, `models` | Voice profiles; choose the TTS engine, voice and every model slot |
| `video`, `audio`, `image`, `subtitles` | Media tools: b-roll, jump-cut, concat, grade, reframe, upscale; separate, master; SRT/VTT |
| `remotion` | MedKit: `icons` (SVG pictogram list), `export`, `render` (local or Lambda), `publish` |
| `article` | A clinic article (page URL or .html / .md / .json) -> draft DocFilm `shots.json` in the golden style |

Model flags work on any command: `--tts-engine`, `--tts-voice`, `--tts-model`, `--use-model slot=model`.
TTS engines: `navoiy` (local CosyVoice2 + Navoiy-TTS), `elevenlabs`, `voicelab`. Every engine goes through
the same Uzbek ASR quality loop. See [docs/MODEL_SELECTION.md](docs/MODEL_SELECTION.md).

## Tests

```bash
uv run pytest -q && (cd studio && npx tsc --noEmit)
```

CI runs both on every push (see [docs/CI_CD.md](docs/CI_CD.md)). `tests/test_remotion_only.py` fails the build if
Python code starts drawing again (PIL drawing or fonts, OpenCV drawing, MoviePy, matplotlib, ffmpeg text or transitions).

## Documentation

* [Documentation index](docs/INDEX.md): architecture, CLI and workflows, API, dubbing, TTS and voice cloning,
  model selection, installation, troubleshooting, CI/CD

## License

* Code: Apache 2.0. CosyVoice2 runtime: Apache 2.0. Big-LaMa weights: Apache 2.0.
* Navoiy-TTS checkpoint: research and commercial use under Aisha Group guidelines.
