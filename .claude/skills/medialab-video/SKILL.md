---
name: medialab-video
description: How to make or change a video in this medialab project. All picture, motion effects and thumbnails are Remotion only; Python only voices, times, mixes and QA-checks. Picks the Remotion composition (viral templates, DocFilm, MedKit), the TTS model, motion effects (FxKit, Lottie, Remotion Elements), local vs Remotion Lambda rendering and the mandatory Uzbek QC. Use for any request to create, re-voice, animate, rebuild in Remotion, add motion effects/objects to, or render a video here.
---

# Making videos in medialab

## 0. Remotion for everything you see, Python for everything else
Every picture, animation, motion effect, overlay, intro/outro and **thumbnail** is made in Remotion, using all the
Remotion/motion skills and MCP servers (`remotion-best-practices`, `remotion-markup`, `motion-design`, `creator-mcp`).
Python never draws or animates a frame (no PIL/OpenCV/MoviePy; `tests/test_remotion_only.py` enforces it). Dubbing
covers and subtitle plates are Remotion too (`DubCover`, `SubtitleCard`, via `src/remotion/`). Python keeps its own place: CLI/orchestration, ASR, linguistics,
TTS + Uzbek-ASR QC, storyboard timing, stems/mix/master, props export, ffmpeg mux, QA gates, inpainting/upscale of real footage.

## 0b. Which project, and the title
Every video belongs to one of four projects (`projects/README.md`): `yangizamonurologiya` (Latin, clinic),
`prostataadenomasi` (Cyrillic, clinic), `shakhzodtojiev` and `tizimmuhandisi` (Latin, not the clinic's). Ask which one if
it is not clear, and write `"project": "<name>"` in the spec. The code takes the script, the clinic's logo, contacts, end
card and default voice, and the Downloads folder from it; never set them per video. Outside the clinic's projects nothing
of the clinic may appear.
The title is the topic alone, in a few words (about 30 characters, at most 50): «Buyrak toshi va siydik rangi». Nothing
added after a dash, no ":", "/" or "|". One title everywhere: folder, files, cover file, text. The checks stop the rest.

## 1. Pick the Remotion composition
| Need | Python side (no picture) | Picture (Remotion) |
|---|---|---|
| **Documentary film (default for new films) and the Shorts cut from it** | `docfilm` skill: shots.json → `python -m src.films.docfilm …` | **`DocFilm`**, cover `DocCover`, Shorts `DocReel` + `DocReelCover` |
| Rebuild an already-voiced explainer (resolved storyboard + its audio) | none: the narration is reused bit-exact | **MedKit** `MedExplainer` (`./medialab remotion export/render`, §2b) |
| Viral Shorts/Reels and covers | `data/jobs/viral_<name>/short.json` → `python -m src.films.viral_voice check/preview/voice/mix/render <name>` (voice last, captions synced word by word); `render --final` writes `~/Downloads/medialab/<project>/shorts/<title>/`: `<title>.mp4`, its thumbnail `<title>.jpg` (the `<style>-reelcover` still, also the video's first 0.5 s and embedded; `cover` redoes it) and its one text `<title>.txt` (YouTube + Instagram, no hashtags), written in the job folder (`deliver` copies it again after an edit) | **7 viral templates** (keynote look + modern motion by default) `studio/src/viral/` (`TEMPLATES.md`), chosen by unique style name (`studio/styles.json`, `./medialab styles`): `neon-reel` … `confetti-reelcover`, spec `"style": "<name>"`; sounds `uv run python -m src.audio.keynote_sfx` |
| Dubbing a foreign video | `./medialab init` / `run` (`docs/DUBBING.md`) | cover `DubCover`, subtitle plates `SubtitleCard` |

All of them share the same voices and takes: TTS always goes through `create_tts_engine()` (see `docs/MODEL_SELECTION.md`).
Never instantiate an engine class; respect the active model (`./medialab models`).

## 2. Working in Remotion (studio/)
- Load the Remotion plugin skills (`remotion-best-practices` router, `remotion-markup` for effects/lottie/transitions/light-leaks/fonts).
- Every animation must be driven by `useCurrentFrame()` / `interpolate()` / `spring()`. No CSS animations, GSAP or time-based libraries: they break frame-accurate rendering.
- Reusable effects live in `studio/src/shared/FxKit.tsx`: `LottieAsset`, `LightLeakOverlay`, `DrawPath`, `NoiseDrift`, `HandUnderline`, `HandHighlight`, `HandCircle`. Smoke test: `node scripts/viral-preview.mjs out/preview` (stills of all 7 viral templates).
- Installed packages (all pinned to the same Remotion version): effects, lottie, google-fonts, paths, shapes, motion-blur, layout-utils, rough-notation, gif, media, captions, noise, transitions, media-utils. Upgrade only with `npx remotion upgrade`.
- Fonts: Uzbek Cyrillic needs `ў қ ғ ҳ`: load Google fonts with `subsets: ["cyrillic", "cyrillic-ext", "latin"]` and check those letters in a rendered frame.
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

Every film has its own cover, made of its own scenes and named after it (`docfilm cover`). No A/B sets, no footage frames, no title strip. It names the topic, claims only what the film says, and stops the eye: large type, one large expressive person.
A MedKit film's cover: `./medialab remotion thumbnail --variant <layout> --video <film>` → `<film>.jpg` beside it, embedded into it (`studio/src/medkit/Thumbnail.tsx`, default layout `question`). Its four layouts are written for the prostate films (Cyrillic, pill `ПРОСТАТА БЕЗИ АДЕНОМАСИ`, ribbon `HoLEP АМАЛИЁТИ`): another topic needs its own layout.

## 2d. Where things go
- **Being made:** `data/jobs/<job>/` (spec, texts, takes, drafts) and `studio/public/jobs/<job>/` (what Remotion reads). Neither is committed.
- **Finished:** straight to Downloads (`OUTPUT_DIR`, src/core/config.py), every file named by the title only: a film in `~/Downloads/medialab/<project>/<title>/`, every Short in `~/Downloads/medialab/<project>/shorts/<title>/`.
- **After the owner says it is finished:** `clean <job> --finished` (docfilm, viral_voice) deletes the whole job. The repo keeps only what makes new videos: no specs, texts, takes or records of finished ones. The voiced clinic card (`clinic_card/` in both job folders) stays.
- Never clean, tidy or delete anything in the Downloads folder from code: the owner moves and deletes files there.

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
3. Map it onto what exists first (a viral style + `look`/`vfx`, a DocFilm kind, a MedKit template); build a new
   template or effect in studio/ only for what is missing. "Like X" = resemble, never copy (memory): calm clinic look
   rules still hold.
4. Never put a reference's pixels in a video, cover or studio/public (other people's work; the repo is public;
   `tests/test_references.py` guards it). Draw everything in Remotion.
5. Render stills and compare them side by side with the reference.

## 3. Motion design
Apply the `motion-design` skill (LottieFiles, `.claude/skills/motion-design/`): purposeful motion, easing tables, choreography, one personality per film. Keep the canvas clean: no unsolicited subtitles or subscribe CTAs (Shorts and reels do carry captions synced to the voice).
