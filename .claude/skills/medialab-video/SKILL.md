---
name: medialab-video
description: How to make or change a video in this medialab project, and the checklist that puts every video skill to work in it. All picture, motion effects and thumbnails are Remotion only; Python only voices, times, mixes and QA-checks. Picks the Remotion composition (DocFilm for long YouTube videos and Shorts, MedKit, dubbing), the TTS model, motion effects (FxKit, Lottie, Remotion Elements), local vs Remotion Lambda rendering and the mandatory Uzbek QC. Use for any request to create, re-voice, animate, rebuild in Remotion, add motion effects/objects to, or render a video here.
---

# Making videos in medialab

The owner's rules stand in `RULES.md` and in `projects/<project>/RULES.md` of the video's project (all loaded by `CLAUDE.md`)
and win over this skill; this skill says how to follow them.

## 0. Remotion for everything you see, Python for everything else
Every picture, animation, motion effect, overlay, intro/outro and **thumbnail** is made in Remotion, using all the
Remotion/motion skills and MCP servers (`remotion-best-practices`, `remotion-markup`, `motion-design`, `creator-mcp`).
Python never draws or animates a frame (no PIL/OpenCV/MoviePy; `tests/test_remotion_only.py` enforces it). Dubbing
covers and subtitle plates are Remotion too (`DubCover`, `SubtitleCard`, via `src/remotion/`). Python keeps its own place: CLI/orchestration, ASR, linguistics,
TTS + Uzbek-ASR QC, storyboard timing, stems/mix/master, props export, ffmpeg mux, QA gates, inpainting/upscale of real footage.

## 0b. Which project, and the title
Every video belongs to one of four projects (`projects/README.md`): `yangizamonurologiya` (Latin, clinic),
`prostataadenomasi` (Cyrillic, clinic), `shakhzodtojiev` and `tizimmuhandisi` (Latin, not the clinic's). A video in
`~/Downloads/medialab/<project>/input/` belongs to that project. Ask which one if it is not clear, and write `"project": "<name>"` in the spec. The code takes the script, the clinic's logo, contacts, end
card and default voice, and the Downloads folder from it; never set them per video. Outside the clinic's projects nothing
of the clinic may appear.
The title is the topic alone, in a few words (about 30 characters, at most 50): «Buyrak toshi va siydik rangi». Nothing
added after a dash, no ":", "/" or "|". One title everywhere: folder, files, cover file, text. The checks stop the rest.
**A dub is the exception** (owner, 2026-12-28): the original's title, its description and the words drawn in its picture are
translated in full (title at most 100 characters), nothing added, in natural Uzbek. No original speech stays under the dub (the
owner heard it and found it distracting), and every word is pronounced naturally.
The meaning stays whole: no term swapped, no fact dropped to help the voice or the timing. Read section 7 of
`RULES.md` before every dub; how it is done: `docs/DUBBING.md`.

## 0c. All skills in every video (owner, 2026-12-24)
Every video uses every video skill, and you check it yourself; the owner should never have to ask. Load the skills of a
step with the Skill tool when you reach that step (once per session), apply them, then do the check in the last column.
Tell the owner in the hand-over message what was checked and what was not.

| step | skills | what they decide | how it is checked |
|---|---|---|---|
| facts | `medical-fact-check` (health; other topics: its steps 2, 3 and 5) | a table of claims, each beside its source; what kind of evidence it is; what only the clinic's doctor can say | `uv run python -m src.qa.source_check check <job>`: every PMID against PubMed; the abstracts read |
| title and cover | `titles-and-thumbnails` | the pair, before the script: the title is the clear name, the cover asks the question | `docfilm check`: the title; both at phone size |
| story | `docfilm`, `scriptwriting`, `explainer-video`; a long video: `long-form-youtube`; a new kind of video: `superpowers:brainstorming` | the structure and why, the hook as three tracks, one core idea, one thought per scene, open loops and where each closes, ending question | the self-tests of `scriptwriting`; `docfilm check`: sources, pace, words on screen, first frame |
| language | `uzbek-writing` | every Uzbek sentence and word on the screen: for the ear, plain, spelled right, nothing machine-made | `docfilm check`: spelling, empty phrases, digits, hard words; read aloud |
| style | `./medialab styles`, `templates/` (watch both formats); a new style: `motion-art-direction`, `frontend-design:frontend-design`, `ui-ux-pro-max:ui-ux-pro-max` | the look, by topic, different from the last video; its motion language written down first | the owner picks |
| scenes | `remotion:remotion-best-practices` → `remotion-markup` (text, timing, effects, transitions), `remotion-interactivity`, `remotion-elements` | which scene shows a sentence, text sizes, margins, layers | `docfilm check`: variety of scenes; `stills` at 0.5 and 0.9, read every sheet |
| parts of a scene | `animated-infographic` | the finished frame first, 3 to 5 parts, revealed by importance | `stills` at 0.9: the frame reads without the voice |
| screens, covers, type | `apple-design` | chat, search, phone and notification scenes; rank by size, weight and depth; tracking and leading by size | the stills and the cover at phone size |
| charts | `dataviz` (form, colours, labels), `chart-animation` (how it moves) | the form of a number (often one big number), one axis, honest zero, two colours everybody can tell apart, labels on the marks; one number moving at a time | `tests/test_film_kit.py` (colours); the stills |
| maps | `remotion:remotion-maps` | real shapes from GeoJSON, `[lon, lat]`, calm camera, source and date of the borders | the stills against an atlas |
| motion | `motion-design`; the owner describes an effect: `animation-vocabulary` | one personality per style, decelerating entrances longer than exits, stagger < 0.5 s, nothing over 1/3 of the screen without a keyframe, three layers of motion | the draft: one frame at a time around every cut |
| objects | `creator-mcp:creator-animation` (Lottie), CATALOG.md | a drawn object only where it means something, at most one Lottie per scene, no text inside it | the stills; the licence of anything downloaded |
| captions (Shorts only) | `remotion:remotion-captions` | 2-3 words a page, the spoken word lit, clear of the apps' buttons | the draft; after voicing, at the real word times |
| real footage | `ffmpeg-skill` (cut, join, pauses, 9:16, microphone sync, HDR to SDR, cuts and beats) | only a filmed clip or a video to dub; words and graphics over it stay Remotion's | its own `check.py`; watch the joins; a patient: `src/media/privacy_blur.py` first; the doctor's own voice, the screen enlarged, a 3D clip: docfilm skill, "Real footage" |
| voice | `voice-direction` (after the owner chose engine and voice) | the sentence rewritten before anything else, the stressed word last, what a take is judged by | `<take>.qc.json` of every line; the owner's ears |
| sound | `remotion-markup` (sfx, audio) | few soft sounds on the scene's own moments, each loudest when its picture lands, music under the voice | `tests/test_keynote_sfx.py`; −14 LUFS / −1 dBTP by `render`; listen to the first 10 s |
| render | `remotion:remotion-render` | Remotion's own browser, always a composition id, one render at a time on this Mac | the QA gate: flicker, freeze and a lone first or last frame, a final frame by frame beside its draft, HD colour table (bt709), no sound over full scale |
| hand-over | `superpowers:verification-before-completion` | nothing is "ready" without fresh evidence | duration, size, sound, cover, text, a long video's `.srt` (read through; its times heard in the finished sound), folder |
| after it is out | `retention-audit` (the owner sends the graph from YouTube Studio or Instagram) | where viewers left, which sentence was playing, one change for the next video | the graph itself, beside the channel's best video |

`docfilm check` prints the craft rules a machine can judge as `[craft]` lines (`src/qa/craft_check.py`) and stops voice and
final until they pass. The rest needs your eyes: **every sheet, every cut, every cover, before the owner sees them.**

What only eyes can judge (rules proven on finished videos; most come from `Vincentwei1021/video-shotcraft`, Apache-2.0,
said here in our words):
* Look at the draft as if for the first time: a first version is nearly always too fast. What the viewer should remember
  stands for a second after it has landed, before the cut (`[craft]` measures the last part of each scene).
* The opening has one hero, not a crowd. The subject of a scene fills most of the frame; more empty ground than subject
  means it is too small.
* Speed is acceleration, never a steady slide. The camera does not shake. The whole frame is hit at most three times in a
  video, never on every beat. A shine crosses the hero once at most, inside its rounded edge.
* Look at a still 480 px wide, the size on a phone: every word and every thin line still reads.
* A sound belongs to something seen on the screen and ends with it. It is loudest at the contact, not at the start of the file:
  a swell begins earlier (`sound.tsx` does this from the measured `peak`; a new sound: `uv run python -m src.audio.keynote_sfx`).
  Two different sounds closer than 0.4 s are one too many. (The peak rule: `salomonMuriel/media-production-skills`, MIT.)
* Stripes, grids and dots may stand or drift, never run: a pattern that moves half its own step in a frame flashes at every
  frame. When something covers the picture, let its edge run and its pattern stand still.
* When the picture is final, read every word on the screen once more: the text was written before the picture.

The skills borrowed on 2026-12-24 begin with an "In medialab" note. Where any skill and this project differ, the project
wins. What each skill is for, where it is used, and what was not added: `docs/SKILLS.md`.

## 0d. Agents (allowed by the owner, 2026-12-26)
Parts of a film that do not wait for each other go to agents at the same time. The story, the picture, every decision and the
check of what they bring stay yours.

| agent | gets | brings |
|---|---|---|
| facts | the topic, the clinic's known methods, `medical-fact-check` | `RESEARCH.md`: claims with their PMIDs, the doctor's questions |
| footage | the clips and what may never be shown | SDR copies, `FOOTAGE.md`: what is seen and said, privacy, the best moments, their order |
| fresh eyes | the draft and the spec, not your opinion of them | only defects, each with its second: language, facts, picture, story, privacy |

* An agent writes its own file and nothing else: no change to the kit or the spec, no commit, no deletion, no upload, no voice credits.
* Nothing filmed and no name leaves this computer; say so in every brief that touches footage.
* One heavy process at a time on this Mac, agents' ones included: while one converts or renders, the others read.
* Fresh eyes come before the voice is paid for, on the silent draft: on 2026-12-27 seven sentences had to be voiced twice.
* Open the source, look at the frame, read the sentence before you act on a finding. An agent's «done» is not evidence.

## 1. Pick the Remotion composition
There are two kinds of video, both made by DocFilm from one shots.json, in the same 12 styles. The length and the
filmed format decide which (owner, 2026-12-26): short in time and upright, like a clip of a minute, is a Short and gets no
wide copy; long in time or filmed wide is a long YouTube video. A patient's review follows the same rule and is always a
video of its own, never joined to the film of the operation.

| Need | Python side (no picture) | Picture (Remotion) |
|---|---|---|
| **Long YouTube video** (1920x1080, 4K final) | `docfilm` skill: shots.json → `python -m src.films.docfilm …` | **`DocFilm`**, cover `DocCover` |
| **Short** (1080x1920, YouTube Shorts and Instagram), by itself or cut from a film | the same, `"format": "short"`, or the film's `shorts` list | **`DocShort`**, cover `DocShortCover` |
| Rebuild an already-voiced explainer (resolved storyboard + its audio) | none: the narration is reused bit-exact | **MedKit** `MedExplainer` (`./medialab remotion export/render`, §2b) |
| Dubbing a foreign video | `./medialab init` / `run` (`docs/DUBBING.md`) | cover `DubCover`, words of the original's picture `DubLabel`, subtitle plates `SubtitleCard` |

Start from the worked example `templates/<youtube|shorts>/<style>/<style>.json`; the two folders never mix, and every
style has both (`uv run python -m src.films.templates build|index`).
All of them share the same voices and takes: TTS always goes through `create_tts_engine()` (see `docs/MODEL_SELECTION.md`).
Never instantiate an engine class; respect the active model (`./medialab models`).

## 2. Working in Remotion (studio/)
- Load the Remotion plugin skills (`remotion-best-practices` router, `remotion-markup` for effects/lottie/transitions/light-leaks/fonts).
- Every animation must be driven by `useCurrentFrame()` / `interpolate()` / `spring()`. No CSS animations, GSAP or time-based libraries: they break frame-accurate rendering.
- Reusable effects live in `studio/src/shared/FxKit.tsx`: `LottieAsset`, `LightLeakOverlay`, `DrawPath`, `NoiseDrift`, `HandUnderline`, `HandHighlight`, `HandCircle`. Smoke test: `node scripts/ci-smoke.mjs out/ci-smoke` (every style's cover and every scene, in both formats).
- Installed packages (all pinned to the same Remotion version): effects, lottie, google-fonts, paths, shapes, motion-blur, layout-utils, rough-notation, gif, media, captions, noise, transitions, media-utils, three (3D, only for a key scene, `src/three/`, never imported by the DocFilm bundle). Upgrade only with `npx remotion upgrade`.
- Fonts: Uzbek Cyrillic needs `ў қ ғ ҳ`: load Google fonts with `subsets: ["cyrillic", "cyrillic-ext", "latin"]` and check those letters in a rendered frame.
  Only firm sans faces, weight 500 and up: never a thin, curly, serif or handwritten one (owner, 2026-12-25; `tests/test_film_kit.py`).
- Lottie objects: put `.json` files in `studio/public/lottie/` and use `<LottieAsset file="x.json" />`. Check the license of every downloaded animation (LottieFiles free animations use the Lottie Simple License). New Lottie animations can be generated with the LottieFiles `creator-mcp` server (user signs in via `/mcp`).
- Ready components: Element libraries are registered in `studio/remotion.config.ts` (Remotion Elements, Remocn, snapcn). Install one with `npx remotion elements use <element-page-url> --composition <id>`, then review the copied code before use.
- First render after a change can exceed the default 30 s load timeout (font download, bundling): pass `--timeout=60000`.

## 2b. Rebuild an existing explainer in Remotion (MedKit), fastest path
Use when a Python-rendered film should be rebuilt "in Remotion". Do not write new TSX per film: the templates exist.
1. `./medialab remotion export <job>/storyboard.json --audio <finished video.mp4> --name <job>` → props + audio stream-copied. **Never re-voice**.
2. Stills check: render one frame per scene at 75% (`npx remotion still src/index.ts MedExplainer f.png --frame=N --scale=0.5`), tile them, look at layout and ў қ ғ ҳ.
3. Full 1080p `--draft` (≈3 min) → `detect_video_flicker` + `remotion_medkit.freeze_spans`; fix, then once: `./medialab remotion render <job> --project <project> --title "<title>" --concurrency 7 --audio-source <finished video>` (background, 12-15 min for 220 s at 4K) → `~/Downloads/medialab/<project>/<title>/<title>.mp4` (` (new)` if taken), cover `<title>.jpg` beside it. Give `--project` to drafts too: it decides the end card. Drafts/pending/REJECTED stay in `data/jobs/remotion/<job>/`.
   Cloud option: add `--lambda` (run `./medialab remotion lambda-deploy` after template changes; check `aws lambda get-account-settings` first, a 10-Lambda limit is not faster than the Mac).
4. If QA rejects: flicker → soften motion in that transition/scene; freeze ≥ 4 s → add idle motion (float, shine) to that template. Check the fix with `--frames A-B` + `VideoBuilder.detect_video_flicker` before a full re-render.
5. Only touch templates when a storyboard needs a scene type/art the kit lacks: add it to `studio/src/medkit/` **and** `SUPPORTED_SCENES`, then `uv run python -m pytest tests/test_remotion_medkit.py`.

Polish fields per scene (`visual`): `emphasis` (heading key word to highlight; set it, the auto pick can land on a verb), `lottie` (one meaningful Lottie by the badge), `transition` (push/rise/split/iris). New Lottie objects: build with creator-mcp (`creator_exec` → `export(file,"lottie")` → `creator_download_file` → `curl -L` into `studio/public/lottie/`).
Motion identity lives in `ui/kit.tsx` (`EASE`, `QUICK/STANDARD/SLOW`, `useReveal`, `useFocus`, `FocusTitle`): change it there, never per template.

Map: `studio/src/medkit/` = `theme.ts` (palette, fonts), `util.ts` (easing, shapes), `ui/kit.tsx` (useScene/useReveal/usePop, Backdrop, Header, Card, Pictogram, Tag), `art/heroes.tsx` (SVG art), `scenes/templates.tsx` (7 templates), `MedExplainer.tsx` (composition, timing, transitions, audio). Python side: `src/films/remotion_medkit.py`. Recipe: docs/CLI_AND_WORKFLOWS.md Recipe 14.

## 2c. Cover and clinic end card
**Clinic end card** (the clinic's projects only): every film ends with `ClinicCard` in the film's own theme, fully voiced by the film's voice (`src/films/clinic_card.py`), 6 s reading hold, the film's own music continuing (no new music). It follows the project, in the project's script; contact data only from `studio/src/medkit/brand.ts`.

Every video, film or Short, has its own cover, made of its own scenes and named after it (`docfilm cover`). No A/B sets, no title or topic line along the top. A film made of real footage merges at least two real pictures with a fade (`cover.photo` and its `front`); each of its Shorts has ONE real picture that shows by itself what the Short is about (`cover.photo` alone; owner, 2026-12-25). Never the patient's face or a private part, never removed tissue, blood or the inside of the body (owner, 2026-12-27: clean objects only, and none of them touching a face); every other film has a drawn one. Its question names the topic, claims only what the film says, and stops the eye: large type, one large expressive person.
A MedKit film's cover: `./medialab remotion thumbnail --variant <layout> --video <film>` → `<film>.jpg` beside it, embedded into it (`studio/src/medkit/Thumbnail.tsx`, default layout `question`). Its four layouts are written for the prostate films (Cyrillic, pill `ПРОСТАТА БЕЗИ АДЕНОМАСИ`, ribbon `HoLEP АМАЛИЁТИ`): another topic needs its own layout.

## 2d. Where things go
- **The owner's own videos to work on:** `~/Downloads/medialab/<project>/input/` (a file, or a folder of clips that belong together). The folder names the project: look there first and do not ask which one. They are originals: only read them; the owner deletes them there.
- **Being made:** `data/jobs/<job>/` (spec, texts, takes, drafts) and `studio/public/jobs/<job>/` (what Remotion reads). Neither is committed.
- **Finished:** straight to Downloads (`OUTPUT_DIR`, src/core/config.py), every file named by the title only: a film in `~/Downloads/medialab/<project>/<title>/`, every Short in `~/Downloads/medialab/<project>/shorts/<title>/`. A long video always brings `<title>.srt`, its subtitles for YouTube (owner, 2026-12-25); they are never in its picture.
- **After the owner says it is finished:** `docfilm clean <job> --finished` deletes the whole job. The repo keeps only what makes new videos: no specs, texts, takes or records of finished ones. The voiced clinic card (`clinic_card/` in both job folders) stays.
- Never clean, tidy or delete anything in the Downloads folder from code: the owner moves and deletes files there. `input/` too.

## 2e. Style references (Pinterest and saved pictures/clips)
The owner collects looks they like in `references/<name>/` (pictures, clips) or on their Pinterest boards
(`./medialab refs pinterest [--board B]`: official API, own token, originals at full size; pins.json has each pin's
title, link, dominant colour and size) or YouTube (`./medialab refs youtube <url> [--name N] [--start --end] [--playlist]`:
up to 4K SDR, VP9/AV1 turned into HEVC + AAC so QuickTime plays it, 12 stills in `<title>_frames/`, source in
videos.json). `src/media/references.py`, `src/media/youtube.py`, `references/README.md`.
1. `./medialab refs` → Read every picture of the set the owner names; for a clip `./medialab refs frames <clip>` and
   Read the stills (motion, cuts, pacing).
2. Write down the look in a few lines: palette (hex; pins.json `dominant_color`), type (weight, size, case), layout
   and margins, surfaces (cards, glass, paper), motion (easing, speed, transitions), sound if a clip.
3. Map it onto what exists first (one of the 12 styles, a scene, an object, a MedKit template); build a new
   template or effect in studio/ only for what is missing. "Like X" = resemble, never copy (memory): calm clinic look
   rules still hold.
4. Never put a reference's pixels in a video, cover or studio/public (other people's work; the repo is public;
   `tests/test_references.py` guards it). Draw everything in Remotion.
5. Render stills and compare them side by side with the reference.

## 3. Motion design
Apply the `motion-design` skill (LottieFiles, `.claude/skills/motion-design/`): purposeful motion, easing tables, choreography, one personality per video. Keep the canvas clean: no subtitles in a long video's picture (they are its `.srt`), no subscribe CTAs; Shorts carry captions synced to the voice.
