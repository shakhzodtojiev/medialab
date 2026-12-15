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

## 1. Pick the Remotion composition
| Need | Python side (no picture) | Picture (Remotion) |
|---|---|---|
| **Documentary film for the clinic (default for new films)** | `docfilm` skill: shots.json → `python -m src.films.docfilm …` | **`DocFilm`**, cover `DocCover`, Instagram reel `DocReel` |
| Rebuild an already-voiced explainer (resolved storyboard + its audio) | none: the narration is reused bit-exact | **MedKit** `MedExplainer` (`./medialab remotion export/render`, §2b) |
| Viral Shorts/Reels and covers | `python -m src.films.viral_voice preview/voice/mix/render <name>` (voice last, captions synced word by word) | **7 viral templates** (keynote look + modern motion by default) `studio/src/viral/` (`TEMPLATES.md`), chosen by unique style name (`studio/styles.json`, `./medialab styles`): `neon-reel` … `confetti-reelcover`, spec `"style": "<name>"`; sounds `uv run python -m src.audio.viral_sfx` |
| Any cover / thumbnail | none | `./medialab remotion thumbnail` (`MedThumbnail`) |

Both share the same voices and takes: TTS always goes through `create_tts_engine()` (see `docs/MODEL_SELECTION.md`).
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
3. Full 1080p `--draft` (≈3 min) → `detect_video_flicker` + `remotion_medkit.freeze_spans`; fix, then once: `./medialab remotion render <job> --title "<publish title>" --concurrency 7 --audio-source <finished video>` (background, 12-15 min for 220 s at 4K) → `~/Downloads/medialab/<title>/<title>.mp4` (one folder per film; ` (new)` if taken), cover `<title>.jpg` beside it. Drafts/pending/REJECTED stay in `data/jobs/remotion/<job>/`.
   Cloud option: add `--lambda` (run `./medialab remotion lambda-deploy` after template changes; check `aws lambda get-account-settings` first, a 10-Lambda limit is not faster than the Mac).
4. If QA rejects: flicker → soften motion in that transition/scene; freeze ≥ 4 s → add idle motion (float, shine) to that template. Check the fix with `--frames A-B` + `VideoBuilder.detect_video_flicker` before a full re-render.
5. Only touch templates when a storyboard needs a scene type/art the kit lacks: add it to `studio/src/medkit/` **and** `SUPPORTED_SCENES`, then `uv run python -m pytest tests/test_remotion_medkit.py`.

Polish fields per scene (`visual`): `emphasis` (heading key word to highlight; set it, the auto pick can land on a verb), `lottie` (one meaningful Lottie by the badge), `transition` (push/rise/split/iris). New Lottie objects: build with creator-mcp (`creator_exec` → `export(file,"lottie")` → `creator_download_file` → `curl -L` into `studio/public/lottie/`).
Motion identity lives in `ui/kit.tsx` (`EASE`, `QUICK/STANDARD/SLOW`, `useReveal`, `useFocus`, `FocusTitle`): change it there, never per template.

Map: `studio/src/medkit/` = `theme.ts` (palette, fonts), `util.ts` (easing, shapes), `ui/kit.tsx` (useScene/useReveal/usePop, Backdrop, Header, Card, Pictogram, Tag), `art/heroes.tsx` (SVG art), `scenes/templates.tsx` (7 templates), `MedExplainer.tsx` (composition, timing, transitions, audio). Python side: `src/films/remotion_medkit.py`. Recipe: docs/CLI_AND_WORKFLOWS.md Recipe 22.

## 2c. Cover and clinic end card
**Clinic end card**: every film ends with `ClinicCard` in the film's own theme, fully voiced by the same ElevenLabs voice (`src/films/clinic_card.py`), 6 s reading hold, the film's own music continuing (no new music) (on by default in `MedExplainer`/`DocFilm`; contact data only from `studio/src/medkit/brand.ts`).

Film cover with the MedKit template: `./medialab remotion thumbnail --variant <layout> --video <film>` → `<film>.jpg` in the film's folder (each film its own cover, named after it), embedded into that film automatically (`studio/src/medkit/Thumbnail.tsx`, default layout `question`). No A/B sets, no PIL covers, no footage frames. Topic first, claims only from the storyboard, own art only. Audience: older men; huge Cyrillic type; text + art in one centred row with even margins. HoLEP channel brand: pill `ПРОСТАТА БЕЗИ АДЕНОМАСИ`, no logo, ribbon `HoLEP АМАЛИЁТИ`.

## 2c½. Finished videos land in Downloads
Every pipeline writes its finals straight to `~/Downloads/medialab/<project>/` (`OUTPUT_DIR`, src/core/config.py),
every file named by the title only; there is no ~/Downloads/medialab. Drafts, pending and rejected renders stay in data/jobs.
Never clean, tidy or delete anything in the Downloads folder from code: the owner moves and deletes files there.

## 2d. Register every finished video
When a video is finished (any workflow), add it to the project registry `projects/`: a folder named exactly
the video's Cyrillic title with `PROJECT.md` (all in Cyrillic) and the files it was made from, plus its row in
`projects/README.md`. Old job folders in `data/` are not committed and get lost; `projects/` is the record.

## 3. Motion design
Apply the `motion-design` skill (LottieFiles, `.claude/skills/motion-design/`): purposeful motion, easing tables, choreography, one personality per film. Keep the canvas clean: no unsolicited subtitles or subscribe CTAs (Shorts and reels do carry captions synced to the voice).
