---
name: medialab-video
description: How to make or change a video in this Medialab project. All picture, motion effects and thumbnails are Remotion only (PROJECT_RULES Rule 0); Python only voices, times, mixes and QA-checks. Picks the Remotion composition (MedKit, FootageExplainer, studio), the TTS model, motion effects (FxKit, Lottie, Remotion Elements), local vs Remotion Lambda rendering and the mandatory Uzbek QC. Use for any request to create, re-voice, animate, rebuild in Remotion, add motion effects/objects to, or render a video here.
---

# Making videos in Medialab

## 0. Owner rule: Remotion for everything you see, Python for everything else (PROJECT_RULES Rule 0)
Every picture, animation, motion effect, overlay, intro/outro and **thumbnail** is made in Remotion, using all the
Remotion/motion skills and MCP servers (`remotion-best-practices`, `remotion-markup`, `motion-design`, `creator-mcp`).
Python never draws or animates a frame (no PIL/OpenCV/MoviePy, no `AnimationEngine` picture, no `thumbnail_generator`,
`video_overlay`, `subtitle_cards`: legacy, frozen). Python keeps its own place: CLI/orchestration, ASR, linguistics,
TTS + Uzbek-ASR QC, storyboard timing, stems/mix/master, props export, ffmpeg mux, QA gates, inpainting/upscale of real footage.

## 1. Pick the Remotion composition
| Need | Python side (no picture) | Picture (Remotion) |
|---|---|---|
| Medical/explainer film from a storyboard | write, voice, QC and time the storyboard (`./medialab animate storyboard.json` only for voice/timing, job scripts in `data/jobs/<job>/extended/`) | **MedKit** `MedExplainer` (`./medialab remotion export/render`, §2b) |
| Existing silent footage to voice and animate | `footage/build_footage.py voice mix export` | **`FootageExplainer`** (`--composition FootageExplainer`, Rule 14.10) |
| Viral Shorts/Reels, intros, rich motion design | voice/mix if needed | studio compositions + FxKit (`npx remotion render src/index.ts <CompositionId> out.mp4 --timeout=60000`) |
| Any cover / thumbnail | none | `./medialab remotion thumbnail` (`MedThumbnail`, Rule 8.6) |

Both share the same voices and takes: TTS always goes through `create_tts_engine()` (see `docs/MODEL_SELECTION.md`).
Never instantiate an engine class; respect the active model (`./medialab models`).

## 2. Remotion rules (studio/)
- Load the Remotion plugin skills (`remotion-best-practices` router, `remotion-markup` for effects/lottie/transitions/light-leaks/fonts).
- Every animation must be driven by `useCurrentFrame()` / `interpolate()` / `spring()`. No CSS animations, GSAP or time-based libraries: they break frame-accurate rendering.
- Reusable effects live in `studio/src/components/FxKit.tsx`: `LottieAsset`, `LightLeakOverlay`, `DrawPath`, `NoiseDrift`, `HandUnderline`, `HandHighlight`, `HandCircle`. `studio/src/compositions/FxShowcase.tsx` (id `FxShowcase9x16`) shows each one and is the smoke test.
- Installed packages (all pinned to the same Remotion version): effects, lottie, google-fonts, paths, shapes, motion-blur, layout-utils, rough-notation, gif, media, captions, noise, transitions, media-utils. Upgrade only with `npx remotion upgrade`.
- Fonts: Uzbek Cyrillic needs `ў қ ғ ҳ`: load Google fonts with `subsets: ["cyrillic", "cyrillic-ext", "latin"]` and check those letters in a rendered frame.
- Lottie objects: put `.json` files in `studio/public/lottie/` and use `<LottieAsset file="x.json" />`. Check the license of every downloaded animation (LottieFiles free animations use the Lottie Simple License). New Lottie animations can be generated with the LottieFiles `creator-mcp` server (user signs in via `/mcp`).
- Ready components: Element libraries are registered in `studio/remotion.config.ts` (Remotion Elements, Remocn, snapcn). Install one with `npx remotion elements use <element-page-url> --composition <id>`, then review the copied code before use.
- First render after a change can exceed the default 30 s load timeout (font download, bundling): pass `--timeout=60000`.

## 2b. Rebuild an existing explainer in Remotion (MedKit), fastest path
Use when the owner wants a Python-rendered film "in Remotion". Do not write new TSX per film: the templates exist.
1. `./medialab remotion export <job>/storyboard.json --audio <finished video.mp4> --name <job>` → props + audio stream-copied. **Never re-voice** (Rule 14.2).
2. Stills check: render one frame per scene at 75% (`npx remotion still src/index.ts MedExplainer f.png --frame=N --scale=0.5`), tile them, look at layout and ў қ ғ ҳ.
3. Full 1080p `--draft` (≈3 min) → `detect_video_flicker` + `remotion_medkit.freeze_spans`; fix, then once: `./medialab remotion render <job> --title "<publish title>" --concurrency 7 --audio-source <finished video>` (background, 12-15 min for 220 s at 4K) → `data/output/<title>.mp4` (` (yangi)` if taken; the owner picks), cover from `data/output/<title>.jpg`. Drafts/pending/REJECTED stay in `data/jobs/remotion/<job>/` (Rule 5.1).
   Cloud option: add `--lambda` (run `./medialab remotion lambda-deploy` after template changes; check `aws lambda get-account-settings` first, a 10-Lambda limit is not faster than the Mac).
4. If QA rejects: flicker → soften motion in that transition/scene; freeze ≥ 4 s → add idle motion (float, shine) to that template. Check the fix with `--frames A-B` + `VideoBuilder.detect_video_flicker` before a full re-render.
5. Only touch templates when a storyboard needs a scene type/art the kit lacks: add it to `studio/src/medkit/` **and** `SUPPORTED_SCENES`, then `uv run python -m pytest tests/test_remotion_medkit.py`.

Polish fields per scene (`visual`): `emphasis` (heading key word to highlight; set it, the auto pick can land on a verb), `lottie` (one meaningful Lottie by the badge), `transition` (push/rise/split/iris). New Lottie objects: build with creator-mcp (`creator_exec` → `export(file,"lottie")` → `creator_download_file` → `curl -L` into `studio/public/lottie/`).
Motion identity lives in `ui/kit.tsx` (`EASE`, `QUICK/STANDARD/SLOW`, `useReveal`, `useFocus`, `FocusTitle`): change it there, never per template.

Map: `studio/src/medkit/` = `theme.ts` (palette, fonts), `util.ts` (easing, shapes), `ui/kit.tsx` (useScene/useReveal/usePop, Backdrop, Header, Card, Pictogram, Tag), `art/heroes.tsx` (SVG art), `scenes/templates.tsx` (7 templates), `MedExplainer.tsx` (composition, timing, transitions, audio). Python side: `src/animation/remotion_medkit.py`. Rules: PROJECT_RULES §14; recipe: docs/CLI_AND_WORKFLOWS.md Recipe 22.

## 2c. Cover: one thumbnail, Remotion only
**Voicing + animating existing footage** (Rule 14.10): use the `FootageExplainer` composition (job script `footage/build_footage.py voice|mix|export`, overlays in `overlays.json`, render with `--composition FootageExplainer`). Place every callout on the exact word/object the narration names; check stills at each callout before the draft.

**Clinic end card** (Rule 8.7): every film ends with `ClinicCard` in the film's own theme, fully voiced by the same ElevenLabs voice (`src/animation/clinic_card.py`), 6 s reading hold, the film's own music continuing (no new music) (on by default in `MedExplainer`/`FootageExplainer`; contact data only from `studio/src/medkit/brand.ts`, the owner's words). Put `CLINIC_DESCRIPTION` under every video. No contact bars mid-film.

Every film gets **one** cover (PROJECT_RULES Rule 8.6), made with the MedKit template: `./medialab remotion thumbnail --variant <layout> --video <film>` → `data/output/<film>.jpg` (each film its own cover, named after it), embedded into that film automatically (`studio/src/medkit/Thumbnail.tsx`, default layout `savol`). No A/B sets, no PIL covers, no footage frames. Topic first, claims only from the storyboard, own art only. Audience: older men; huge Cyrillic type; text + art in one centred row with even margins. HoLEP channel brand: pill `ПРОСТАТА БЕЗИ АДЕНОМАСИ`, no logo, ribbon `HoLEP АМАЛИЁТИ`.

## 3. Motion design
Apply the `motion-design` skill (LottieFiles, `.claude/skills/motion-design/`): purposeful motion, easing tables, choreography, one personality per film. Keep the canvas clean: no unsolicited subtitles or subscribe CTAs (PROJECT_RULES Rule 4).

## 4. Before delivering
- On-screen text in Cyrillic, narration in Latin, one even tempo (PROJECT_RULES Rules 6.4-6.5).
- Audit 100 % of frames for foreign-text leaks after any mask/visual change (Rule 13, `src/visual_qa.py`).
- Re-voice only new or changed sentences; reuse QC'd takes.
- Output: finished media land in `data/output/` automatically, nothing else (Rule 5.1); under the owner's names (Rule 5). Today: `Prostata adenomasini lazer bilan davolash — HoLEP.mp4` + `.jpg` and `HoLEP amaliyoti qanday o'tadi.mp4` + `.jpg` (both with the clinic end card, covers embedded). Re-render audio sources: `studio/public/jobs/<job>/audio_clinic.m4a` / `audio.m4a`.
