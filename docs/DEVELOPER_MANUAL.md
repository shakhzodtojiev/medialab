# medialab: developer and AI agent manual

The one document to read before changing anything. It says what the project is for, the rules the owner has set,
where everything lives and how each kind of video is made. Details live in the linked documents.

## Contents
1. [Purpose](#1-purpose)
2. [The owner's rules](#2-the-owners-rules)
3. [Codebase map](#3-codebase-map)
4. [How the pieces fit](#4-how-the-pieces-fit)
5. [DocFilm: long YouTube videos and Shorts](#5-docfilm-long-youtube-videos-and-shorts)
6. [Styles and templates](#6-styles-and-templates)
7. [MedKit: explainers rebuilt in Remotion](#7-medkit-explainers-rebuilt-in-remotion)
8. [Dubbing foreign videos](#8-dubbing-foreign-videos)
9. [Style references](#9-style-references)
10. [Voices](#10-voices)
11. [Quality checks](#11-quality-checks)
12. [Media tools, SDK and 4K](#12-media-tools-sdk-and-4k)
13. [Tests](#13-tests)
14. [Skills](#14-skills)

---

## 1. Purpose

medialab makes Uzbek videos for the owner's four projects (YouTube channels): documentary films, Shorts, explainers and
covers, and foreign videos dubbed into Uzbek.

* `yangizamonurologiya` (Latin) and `prostataadenomasi` (Cyrillic) belong to the **Yangi Zamon urology clinic** in
  Navoiy: prostate adenoma (HoLEP, MiLEP), kidney stones and other urology.
* `shakhzodtojiev` and `tizimmuhandisi` (Latin) are not the clinic's.

A video names its project in its spec; the script and the clinic's branding come from
`projects/<project>/project.json` (`src/core/projects.py`). See [projects/README.md](../projects/README.md).

## 2. The owner's rules

These come from the owner and hold for every change:

* **Remotion draws every picture.** Python voices, times, mixes, renders through Remotion and checks the result;
  it never draws a frame (no PIL drawing, OpenCV drawing, MoviePy, matplotlib, ffmpeg text or transitions;
  `tests/test_remotion_only.py`).
* **Silent first, voice last.** Build and review a video silent; voice it with ElevenLabs only at the end, to save
  credits. Ask which engine and voice before voicing a video; the default is not changed.
* **The clinic's voice is Farruh**: ElevenLabs for narration and caption timing (forced alignment). When its credits run
  out, a film may use the same speaker on VoiceLab (`"engine": "voicelab"`), one engine per film. No other voice or
  speech model for clinic videos, and Farruh does not speak for the other projects.
* **Calm clinic content.** No comparison with open surgery (it is not done today); only modern methods are compared
  (TURP and HoLEP, HoLEP and MiLEP). Effects only soft and pleasant: no glitch, shake, white flash or neon.
* **The look** of every style is clean, like an Apple keynote, with soft modern motion: one soft glow at most, never a neon
  one. The style is picked per video by its topic, never one per channel. "Like X" means resemble X, never
  copy it.
* **Covers name the topic** in a large question, use the video's own art and stop the eye. No line with the title along the
  top, on films and Shorts alike.
* **New objects per disease.** A film about a new disease gets its own animations and characters; only the house style stays.
* **Check every render frame by frame** (flicker, stale or duplicate frames, strips over effects) before reporting
  it done.
* **One script per project.** Everything the viewer reads is Uzbek in the project's script, Latin or Cyrillic. The checks
  stop a text in the wrong one. The voice text is always Latin.
* **The clinic stays in the clinic's projects**: its logo, end card, contacts and voice never appear in the other two.
* **Titles** are short and exact: the topic alone, at most 50 characters, nothing added after a dash. The title names the
  folder, the files (`<title>.mp4`, `<title>.jpg`, `<title>.txt`, no suffix) and the upload.
* **Names.** Every file, folder, id, CLI message and document in the repository is in English.
* **Finished videos go to `~/Downloads/medialab/<project>/`** and nowhere else: a film in `<title>/`, every Short in
  `shorts/<title>/`. The code never cleans that folder.
* **The repository keeps only what makes new videos.** When the owner says a video is finished, its whole job is deleted
  (`clean <job> --finished`): no specs, texts, takes or records of finished videos stay.
* **One branch.** Work on `main`; fetch and rebase first; commit by path; never push without asking.

## 3. Codebase map

```text
medialab/
├── medialab                     # launcher: ./medialab <command> (= uv run python -m src.cli)
├── pyproject.toml, uv.lock      # Python 3.11 dependencies (uv sync), pytest and ruff config
├── src/
│   ├── cli/                     # app.py (parser, dispatch) + commands/{system,media,dubbing,voice,films}.py
│   ├── sdk.py                   # `from src import sdk as ml`
│   ├── core/                    # config (paths, OUTPUT_DIR, shown()), projects (project.json, finished folders),
│   │                            #   model_settings (models.json, .env), platforms, manifest (dubbing jobs),
│   │                            #   media_utils, status_reporter
│   ├── films/                   # docfilm (the pipeline of long videos and Shorts), captions (a Short's pages), kit (names
│   │                            #   and music the Remotion kit offers), templates (the style samples), article,
│   │                            #   remotion_medkit (MedKit), clinic_card (voiced end card)
│   ├── voice/                   # tts/ (registry, base, navoiy, elevenlabs, voicelab), forced_align (ElevenLabs),
│   │                            #   uzbek_normalizer, tts_lexicon, uzbek_asr (CER/WER judge), word_aligner,
│   │                            #   voice_match, speaker_manager, linguistics_engine
│   ├── audio/                   # audio_mixer (loudnorm -14 LUFS, ducking), audio_score (DocFilm music),
│   │                            #   keynote_sfx (the kit's sounds + music from Mixkit), vocal_separator (Demucs),
│   │                            #   audio_engine
│   ├── remotion/                # bridge (stills, render), covers (DubCover), subtitles (SubtitleCard), styles
│   ├── media/                   # video_engine, video_editor, video_builder, video_analyzer, image_engine, frames,
│   │                            #   ai_inpaint (Big-LaMa), youtube (yt-dlp, up to 4K), references (style refs)
│   ├── dubbing/                 # pipeline, transcriber (Whisper)
│   └── qa/                      # visual_qa (flicker, freezes, foreign-text audit), spec_check (title, script, spelling,
│                                #   text), craft_check (the video skills' rules a program can judge), source_check
│                                #   (are the cited papers real, PubMed)
├── studio/                      # Remotion 4.0.549 (all @remotion/* pinned to the same version)
│   ├── src/Root.tsx             # every composition
│   ├── src/docfilm/             # DocFilm, DocShort, DocCover: looks, backdrops, cuts, sound, scenes/ (SCENES.md),
│   │                            #   objects (CATALOG.md)
│   ├── src/medkit/              # MedExplainer, ClinicCard, MedThumbnail, MedIcons; brand.ts (clinic contacts)
│   ├── src/dubbing/             # DubCover, SubtitleCard
│   ├── src/shared/FxKit.tsx     # Lottie, light leak, DrawPath, NoiseDrift, hand-drawn annotations
│   ├── styles.json              # every style by its unique name
│   ├── public/                  # brand, lottie, sfx + music (generated), jobs/<job>/ (props, voiced specs, sound;
│   │                            #   git-ignored except clinic_card/)
│   └── scripts/                 # render-stills, docfilm-stills, ci-smoke
├── projects/                    # the four projects: <project>/project.json (script, clinic)
├── templates/                   # every style twice, youtube/<style>/ and shorts/<style>/: worked example, sample, cover
├── references/                  # style references (git-ignored except README)
├── examples/dubbing/            # dubbing manifest template
├── .claude/skills/              # docfilm, medialab-video, uzbek-writing (the project's own) and 14 borrowed (§14)
├── docs/                        # these documents
├── tests/                       # pytest
├── data/                        # voices/<id>/ (reference, match.json), lexicon/, config/models.json; not committed:
│                                #   jobs/<job>/ (spec, texts, takes, drafts), cache/ (Mixkit downloads), input/
│                                #   (downloaded videos, made on demand)
└── CosyVoice/, navoiy-tts/, pretrained_models/   # local TTS runtime and weights (not committed)
```

## 4. How the pieces fit

* **Pictures:** Remotion renders every picture, motion effect, cover, caption, subtitle plate and pictogram. Python
  reaches it through `src/remotion/` or `npx remotion` and draws nothing.
* **Project:** `get_project(spec["project"])` gives the script, whether it is the clinic's, and the folders in Downloads.
  `src/qa/spec_check.py` holds the shared checks: title, script, a Short's text.
* **Voice:** clinic videos use ElevenLabs `eleven_v4` with voice Farruh (`9TwIsobDB8LwfbmaVTlt`); the other projects name
  their `voice` in the spec. A take of the very same sentence in the same voice from another job is reused for free.
  Every engine goes through `create_tts_engine()`, and every take is scored by an Uzbek ASR judge.
* **Timing:** each scene is timed from its take (picture first, the voice after a short lead, then a
  breath). Shorts captions use ElevenLabs forced alignment of the known text for each word's start and end.
* **Sound:** a sound is loudest when its picture lands: `keynote_sfx` measures each file's loudest moment (`peak` in
  `SOURCES.json`) and `sound.tsx` starts a swell that much earlier. Every AAC encode uses `media_utils.AAC` (temporal noise
  shaping off: it made clicks). A two-pass loudnorm brings every final to -14 LUFS; `level()` then measures the true peak of
  the encoded file and takes off what AAC added, so it stays at or under -1 dBTP. A film has the channel's procedural score,
  a Short its style's track; both have the kit's sounds (Mixkit).
* **Output:** finals go to `~/Downloads/medialab/<project>/` (`OUTPUT_DIR`); drafts, pending and rejected renders
  stay in `data/jobs/`. A final is QA-gated: a failed check leaves `*.REJECTED.mp4` in the job folder. Every place in one
  table: [README, "Where things live"](../README.md#where-things-live).
* **End card (the clinic's projects):** films end with `ClinicCard` (contacts from `studio/src/medkit/brand.ts`), voiced
  by the same voice; Shorts end with their own vertical clinic card (`clinicCall`).

## 5. DocFilm: long YouTube videos and Shorts

There are two kinds of video, made the same way: `"format": "youtube"` (default, 1920×1080) or `"short"` (1080×1920). A
video is only `data/jobs/<job>/shots.json` (+ `SCRIPT.md`, `RESEARCH.md` for people); one sentence = one animated shot,
a scene ([SCENES.md](../studio/src/docfilm/SCENES.md)) or a catalogue object
([CATALOG.md](../studio/src/docfilm/CATALOG.md)), in one of 12 styles. In the clinic's projects the logo is a 3D coin top
right in films. Full steps: [.claude/skills/docfilm/SKILL.md](../.claude/skills/docfilm/SKILL.md).

```bash
uv run python -m src.films.docfilm check  <job>                 # names and parameters, title, script, spelling, clinic rules, voice text, craft rules
uv run python -m src.films.docfilm stills <job> --k 0.5,0.9     # contact sheets: no line over text
uv run python -m src.films.docfilm render <job>                 # silent 1080p draft (estimated timing), QA
uv run python -m src.films.docfilm voice  <job> [--redo id,id]  # one take per line (credits), Uzbek ASR checked
uv run python -m src.films.docfilm render <job> --final         # mix, 4K, -14 LUFS, QA, with its cover and text
uv run python -m src.films.docfilm clean  <job> --finished      # the owner said it is finished: delete the job
```

* **Checks:** `[check]` lines are names, the parameters of every scene (read from the table in SCENES.md, so a mistyped one is
  stopped before the render), script, spelling, titles, clinic rules and voice text (`src/films/kit.py`, `src/qa/spec_check.py`,
  `spec_problems`); `[craft]` lines are the rules of the video skills (`src/qa/craft_check.py`): pace, first frame, words on
  screen, empty phrases, variety of scenes, sources. Voice and final stop until both pass. What only eyes can judge is in the
  `medialab-video` skill, "All skills in every video".
* **Sources:** `uv run python -m src.qa.source_check check <job>` asks PubMed whether every cited PMID exists, names the right
  author and year, is not retracted, and has the numbers of our fact in its abstract; `search "<words>"` and `show <pmid>`
  help find and read papers. Only the search words and the PMIDs leave the computer.
* **Timing:** a film's picture lands 0.35 s before its line and rests 0.55 s after it; a Short speaks after 0.1 s and runs
  tighter (0.25 / 0.3 s). `ready()` makes the props again whenever the spec or a take changed.
* **Captions (Shorts):** in the project's script, 2-3 words a page (at most 20 characters; a clause end closes a page; no
  lone words; "Yangi Zamon" never split), y 1345-1505; the spoken word lights up. Silent drafts estimate the word times.
* **Shorts cut from a film:** the spec's `shorts` list; every command takes `--short <name>[,<name>]` or `--short all`. The
  film's takes are reused; a Short's own `lines` are voiced once and never enter the film.
* **Output:** `~/Downloads/medialab/<project>/<title>/`, a Short in `<project>/shorts/<title>/`: `<title>.mp4` (4K), `.jpg` (the
  cover, embedded; a Short opens with it for 0.5 s), `.txt` (title, description with a film's chapters, sources, tags).
  In Cyrillic texts HoLEP/MiLEP are written ХОЛЕП/МИЛЕП. A 7-minute film costs about 6,000 ElevenLabs credits plus about
  600 for redos.

## 6. Styles and templates

12 styles ([styles.json](../studio/styles.json), `./medialab styles`): golden, lumen, notebook, atlas, editorial, neon, paper,
messenger, dusk, hazard, arena, confetti. A style is a `Look` in `looks.ts` (two palettes, typefaces, how titles, key words,
cards, entrances and cuts look), a backdrop in `backdrops.tsx` and a track in `sound.tsx`; every scene works in all of
them, wide and tall. The style is chosen per video by its topic, never one per channel.

[templates/](../templates/README.md) holds each style twice, in two folders that never mix: `youtube/<style>/` and
`shorts/<style>/`, the same sourced story told long and short. `<style>.json` is the worked example a new video is copied
from, `<style>.mp4` (local) and `<style>.jpg` the sample made from it.

```bash
uv run python -m src.films.templates build [--only <style>] [--kind youtube|shorts]   # render samples (no voice, no credits)
uv run python -m src.films.templates index                                            # templates/README.md
```

A new style needs all of it: look, backdrop, track, `styles.json` entry and both templates (`tests/test_style_catalog.py`,
`tests/test_templates.py`, and `ci-smoke` renders every scene in every style's templates).

## 7. MedKit: explainers rebuilt in Remotion

For an explainer storyboard that was already voiced: Remotion renders the picture from the resolved
`storyboard.json` and the original narration is kept bit-exact.

**Flow.** `./medialab remotion export` (props + narration stream-copied from a finished video) → stills (one frame per
scene) → `render --draft` (1080p, about 3 min) + flicker/freeze check → `render` 4K (`*.qa_pending.mp4`) → `publish()`
(flicker, freezes ≥ 4 s, audio MD5 equal to the source, cover art) → `~/Downloads/medialab/<project>/<title>/<title>.mp4`
(` (new)` beside an existing file) or `*.REJECTED.mp4` in `data/jobs/remotion/<job>/`. `render --project` decides the
script and whether the clinic's end card closes the film; give it to drafts too.

| File (`studio/src/medkit/`) | Holds |
|---|---|
| `MedExplainer.tsx` | composition, metadata, scene sequences, transitions, light leaks |
| `scenes/templates.tsx` | `illustrated`, `grid`, `flowchart`, `comparison`, `timeline`, `stat_chart`, `outro` |
| `art/heroes.tsx`, `art/icons.tsx` | hero art (anatomy, prostate section, morcellation), SVG pictograms |
| `ui/kit.tsx` | motion identity (`EASE` = cubic-bezier(0.2,0,0,1), QUICK/STANDARD/SLOW 0.25/0.45/1.2 s), `useReveal`, `useFocus`, `Header`, `Card`, `Backdrop` |
| `ClinicCard.tsx`, `Thumbnail.tsx`, `brand.ts` | end card, cover (layouts question/solution/recovery/process), clinic contacts |

Transitions by meaning: `push` (illustrated, flowchart, timeline), `rise` (grid, stat_chart), `split` (comparison),
`iris` (outro). Lessons now covered by code or tests: `ffmpeg -shortest` dropped the last AAC packet (never used); a
full-width push at 25 fps flickered (push is 28 % + crossfade); a still scene over 4 s fails the freeze check (ambient
push-in and shine keep scenes alive); set `visual.emphasis` per heading (the automatic pick can land on a verb).

**Remotion Lambda (optional).** Region `eu-central-1`, role `remotion-lambda-role`, function
`remotion-render-<version>-mem3008mb-disk10240mb-900sec` (named after the installed Remotion version; redeploy after
an upgrade), site `medialab-medkit` (`./medialab remotion lambda-deploy` after template changes). Sign in with
`aws login`; the bridge sets `AWS_PROFILE=default`. `public/jobs/` (voice, narration) is never uploaded. A new
account is limited to 10 concurrent Lambdas (`--max-lambdas 9`), which is no faster than the Mac.

## 8. Dubbing foreign videos

```bash
./medialab download "<youtube url>" --quality 4k      # -> data/input/
./medialab init data/input/<video>.mp4 --project <project> --title "<title>"   # job + transcript
# write natural Uzbek sentences into the "text" fields of data/jobs/<job>/manifest.json
./medialab run data/jobs/<job>/manifest.json --speaker donolik_sari
```

The pipeline separates stems (Demucs), voices every segment, checks it with the Uzbek ASR, locks each segment to its
scene time, masters to -14 LUFS over the original music, renders the video to `~/Downloads/medialab/<project>/<title>/`
(a vertical one to `<project>/shorts/<title>/`) and puts a Remotion `DubCover` beside it, embedded too. Do not translate
word for word: write short sentences that fit the scene at a natural pace. See [DUBBING.md](DUBBING.md).

## 9. Style references

Looks the owner likes go in `references/<set>/` (git-ignored, others' work). `./medialab refs youtube <url>` takes a
YouTube video, Short or playlist (or only `--start`..`--end`) up to 4K SDR, makes it playable in QuickTime (HEVC +
AAC) and writes 12 stills and `videos.json`; `./medialab refs pinterest` copies the owner's own boards at full size
through the official API (`PINTEREST_ACCESS_TOKEN`); `./medialab refs frames <clip>` makes stills. Study the
pictures and stills, describe the look (palette, type, layout, motion), then rebuild it in Remotion. Never put a
reference's pixels in a video. See the medialab-video skill, §2e.

## 10. Voices

* **Clinic (published):** ElevenLabs `eleven_v4`, voice Farruh. Check credits first
  (`elevenlabs user subscription get`); about 1 credit per character; unchanged lines are reused free.
* **Local voices (dubbing):** `donolik_sari` (default), `najot_nur`, `nurli_media`, `afzal_rafiqov`: Navoiy-TTS
  (CosyVoice2 0.5B + the Aisha Group 600 h checkpoint) cloned from owner-picked clips. Each has
  `data/voices/<id>/reference.wav`, `match.json` (matching EQ) and listening samples `sample_original.wav` /
  `sample_clone.wav`. They copy real people, so they are not used in published clinic videos without consent.
  Pitch shifting and fine-tuning the flow decoder were tried and rejected by ear; do not retry.
* Add a voice: `./medialab voices add --id <id> --name "<name>" --audio clean.wav`, or `voices from-video`.
* Choose engines and model slots: [MODEL_SELECTION.md](MODEL_SELECTION.md); details:
  [TTS_AND_VOICE_CLONING.md](TTS_AND_VOICE_CLONING.md).

## 11. Quality checks

* **Before voicing:** stills of every shot or beat; no line crosses text; Uzbek letters ў қ ғ ҳ render; safe zones
  for Shorts.
* **Every render:** `qa()` runs the flicker check, `freeze_spans` (no still stretch ≥ 4 s), the HD colour table (bt709) and the
  sound's peak (nothing over full scale); finals are gated on it. Then look frame by frame for single-frame spikes and duplicate frames, and at a few full-size frames.
* **Sound:** finals measure -14 LUFS integrated, true peak ≤ -1 dBTP on the finished file, not on the mix before the encode
  (`ffmpeg -af ebur128=peak=true`).
* **Voice:** each take gets a `.qc.json` from the Uzbek ASR; names and abbreviations flagged by the ASR are usually
  ASR limits, not voice errors; re-voice only real slips (`--redo`).

## 12. Media tools, SDK and 4K

`./medialab video {probe, trim, extract-audio, extract-frame, extract-candidates, compress, upscale-ai, broll,
jumpcut, concat, grade, speed, reframe}`, `audio {separate, transcribe, synthesize, master, enhance, fade}`,
`image {optimize, crop, upscale-ai}`, `subtitles {export-srt, export-vtt}`: see
[CLI_AND_WORKFLOWS.md](CLI_AND_WORKFLOWS.md). The SDK exposes the same engines:

```python
from src import sdk as ml
from src.core.config import OUTPUT_DIR

meta = ml.video.probe("data/input/video.mp4")
no_vocals, vocals = ml.audio.separate("data/input/video.mp4")
text = ml.linguistics.apply_orthoepy(ml.linguistics.normalize("1986-yilda 25 ta algoritm o'rganildi."))
speech = ml.audio.synthesize(text, engine="elevenlabs", voice="farruh")
master = ml.audio.master(no_vocals, speech, "data/jobs/demo/master.wav")
ml.video.dub("data/input/video.mp4", master, OUTPUT_DIR / "video.mp4", resolution="4k", video_bitrate="40000k")
ml.dub("data/jobs/video/manifest.json", tts_engine="elevenlabs", tts_voice="<voice id>")   # the whole pipeline
```

**Why 4K.** YouTube gives a 4K upload its high-bitrate VP9/AV1 encode, which stays sharp even on a 1080p screen; a
1080p upload gets a heavily compressed H.264. So every film and Short final is 3840×2160 or 2160×3840 (Remotion
`--scale 2`). Instagram turns 4K into 1080p anyway. For real footage there are two upscaling tracks: hardware Lanczos
+ VideoToolbox (about 85 s for a 3-minute video) and Real-ESRGAN (`upscale-ai`, about 2 hours on an M2, minutes on a
cloud RTX 4090). A published YouTube video's file cannot be replaced: upload as Unlisted until it is checked.

## 13. Tests

```bash
uv run pytest -q && (cd studio && npx tsc --noEmit)
```

`tests/conftest.py` points `OUTPUT_DIR` at a temp folder, so tests never write into Downloads. Main suites:
`test_remotion_only` (no drawing in Python), `test_projects` (settings, finished folders), `test_spec_check` (titles,
script, spelling, texts), `test_craft_check` (the video skills' rules), `test_source_check` (cited papers, no network), `test_skills` (every skill: licence, source, its place), `test_docfilm` (both formats: checks, timing, delivery),
`test_captions`, `test_film_kit` (names, scene parameters, colours), `test_keynote_sfx`, `test_dubbing`, `test_manifest`,
`test_pipeline`, `test_transcriber`, `test_ai_inpaint`, `test_video_analyzer`, `test_navoiy_engine`, `test_speaker_manager`,
`test_cyrillic_tempo` (script, tempo, stray sounds),
`test_remotion_medkit`, `test_covers`, `test_references` (Pinterest, YouTube, playable conversion), `test_output_dir`,
`test_style_catalog`, `test_templates`, `test_tts_registry`, `test_uzbek_asr`, `test_uzbek_normalizer`,
`test_tts_lexicon`, `test_voice_match`, `test_visual_qa`, `test_video_editor`, `test_platforms`,
`test_super_app_engines`, `test_status_reporter`, `test_article`, `test_bugfixes` and `test_improvements` (faults that must
not come back). CI: [CI_CD.md](CI_CD.md).

## 14. Skills

Claude Code loads the skills in `.claude/skills/`. Three are the project's own: `medialab-video` and `docfilm` say how a
video is made and hold the table that gives every skill its step and its check ("All skills in every video");
`uzbek-writing` is Uzbek for the ear and the state's spelling rules. The others are borrowed,
MIT, each with its `LICENSE`; `SOURCE.md` names the commit and what was changed, and an "In medialab" note at the top says
which of our rules win. `tests/test_skills.py` guards this.

| skill | from | what it adds |
| :--- | :--- | :--- |
| `motion-design` | [LottieFiles](https://github.com/LottieFiles/motion-design-skill) | duration, easing, stagger, layers, weight; the copy is the latest version (commit `d77a9fc`) |
| `motion-art-direction` | [iart-ai](https://github.com/iart-ai/motion-skills) | one motion language per style, one hero per frame, what stays still |
| `explainer-video` | iart-ai | story to scenes: one idea, one stage, the subject fills the frame |
| `chart-animation` | iart-ai | how numbers move: the shape of the data picks the chart, slow down on the turning point |
| `animated-infographic` | iart-ai | scenes of several parts: the finished frame first, revealed by importance |
| `animation-vocabulary` | [Emil Kowalski](https://github.com/emilkowalski/skills) | the exact name of an effect described in loose words |
| `apple-design` | Emil Kowalski | the Keynote look: screens in a video, covers, type, depth |
| `ffmpeg-skill` | [kajisho5](https://github.com/kajisho5/ffmpeg-skill) | editing real footage: cut, pauses, 9:16, microphone sync, HDR, checks |
| `scriptwriting` | [salomonMuriel](https://github.com/salomonMuriel/media-production-skills) | the story: hook, promise, turns, ending; reading a script as an editor |
| `voice-direction` | salomonMuriel | how a line should be spoken, and listening for faults |
| `long-form-youtube` | [yaxeen](https://github.com/yaxeen/storytelling-skills) | the shape of a long video: first 30 seconds, chapters, open questions |
| `titles-and-thumbnails` | yaxeen | title and cover as one promise the video keeps |
| `retention-audit` | yaxeen | after publishing: where viewers leave and why |
| `medical-fact-check` | [kgraph57](https://github.com/kgraph57/evidentia) | every claim against its source, level of evidence, what a wrong reading could do |

Installed for the user, not in the repo: the Remotion plugin (its skills have no licence to pass them on), `dataviz`,
`ui-ux-pro-max`, `frontend-design`, `superpowers`, LottieFiles' Creator.

Looked at on 2026-12-24 and not added:

* [video-shotcraft](https://github.com/Vincentwei1021/video-shotcraft) (Apache-2.0): product adverts, 98 MB, in Chinese. Its
  best judged rules are in `medialab-video` in our words.
* [impeccable](https://github.com/pbakaus/impeccable) (Apache-2.0): websites and apps; it downloads a ready-made program and
  runs it.
* [taste-skill](https://github.com/Leonxlnx/taste-skill), [hallmark](https://github.com/Nutlope/hallmark),
  [design-motion-principles](https://github.com/kylezantos/design-motion-principles): websites and app screens only.
* [apple-design-skill](https://github.com/dickwu/apple-design-skill): carries Apple's own guideline pages word for word, which
  a public repo may not pass on.
* [reav](https://github.com/kunchenguid/reav), [rea-video](https://github.com/JuneYaooo/rea-video): taking a reference video
  apart. `./medialab refs` already fetches it and makes the stills; these fetch more programs from the network.
* [elevenlabs/skills](https://github.com/elevenlabs/skills) (MIT): how to call their API; our engine does it, and their sound
  and music cost credits.
* [science-skills](https://github.com/google-deepmind/science-skills) (Apache-2.0): its PubMed skill is a program that asks for
  an e-mail or a key. `src/qa/source_check.py` does the part we need with neither.
* [medsci-skills](https://github.com/Aperivue/medsci-skills): 63 MB for writing scientific papers.
* [youtube-agent-skill](https://github.com/Jakeschincariol/youtube-agent-skill),
  [claude-youtube](https://github.com/AgriciDaniel/claude-youtube),
  [youtube-skills](https://github.com/sergebulaev/youtube-skills): short texts around programs, paid data or a publishing
  service; the three texts above cover the craft.
* [bullshit-detector](https://github.com/SerhiiKorniienko/bullshit-detector): general claims, not medicine.
* `sound-design` of salomonMuriel: a sound for every event and 11 programs; ours is a calm track with few sounds. Its rule that
  a sound peaks on the picture is built in (`sound.tsx`).
* Vercel's [agent-skills](https://github.com/vercel-labs/agent-skills): no licence file. GSAP's skills: GSAP does not follow
  the frame, so it cannot be used in renders.
