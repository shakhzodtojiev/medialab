---
name: docfilm
description: Make a new documentary / explainer film in the premium gold DocFilm style (one sentence = one animated scene, hook first, Farruh voice, clinic end card). Use for any request for a new documentary, a film like the "old vs modern methods" example (eski va zamonaviy usullar), or to change/re-voice/re-render a DocFilm job. Only a shots.json is written per film; the kit, pipeline and object catalogue are reused.
---

# DocFilm: new film = one shots.json

Spend tokens on the story, not on code:
**do not read the TSX**. Read only `studio/src/docfilm/CATALOG.md` (kinds + params) and a finished film's
`projects/<title>/shots.json` (see the table in `projects/README.md`; incl. `cover` and `reel` blocks) as the worked examples. Write code only if no kind fits a sentence
(then follow "Adding a new kind" in the catalogue).

## Steps
1. Research (PubMed E-utilities with curl) → `data/jobs/<job>/RESEARCH.md` (fact table with PMIDs).
2. Write `data/jobs/<job>/shots.json` (+ `SCRIPT.md`, Uzbek): story first.
3. `uv run python -m src.films.docfilm check <job>` (kinds exist, no digits, no TTS hard words), then `timing <job>`.
4. `stills <job> --k 0.5,0.9` → read `data/jobs/remotion/<name>/sheet_*.png`; fix overlaps (no line over text).
5. `check: true` claims approved → `voice <job>` (one take per line) → re-voice only real slips with
   `voice <job> --redo id,id` (names/abbreviations flagged by the ASR are usually ASR limits, not voice errors).
6. `mix <job>` (vocals + clinic card + the channel's procedural score, −14 LUFS) → `render <job>` (1080p draft +
   flicker/freeze QA) → OK → `render <job> --final` (4K, QA-gated, ~/Downloads/medialab/<title>/<title>.mp4: one folder per film) →
   `cover <job>` (the ONE cover from the `cover` block: question lines, answer chip, tag, art = any catalogue kind;
   embedded into the film) → `description <job>` (YOUTUBE.txt: `description` intro, chapter timestamps from `yt`
   names, sources from RESEARCH.md, clinic text; also writes ~/Downloads/medialab/<title>/<title>.txt with `ytTitle`,
   description and `tags`).
   Publish title: no ":" (macOS file names), use " — ".
   **Script = channel.** Prostatanoma channel (default): all in Cyrillic: `title` (= folder/file names) and `ytTitle`
   in Cyrillic, HoLEP/MiLEP as ХОЛЕП/МИЛЕП; `description` turns the description, chapters and tags into Cyrillic
   (`to_cyr`); only the sources (authors, journals, PMIDs, URLs) stay Latin.
   Yangi Zamon urologiya channel: `"script": "latin"` in shots.json and everything in Uzbek Latin: on-screen texts
   (o‘ g‘ with U+2018, ’ for the tutuq), `title`, `ytTitle`, description, tags, reel captions, the clinic end card
   (`CLINIC_LATIN`). In Downloads every reel/Short has its own folder named by its title right in the film folder (the film's reel titled like the film; owner, 2026-12-23: no `shorts/` level), either script. Cyrillic default labels of kinds turn Latin by themselves
   (studio/src/docfilm/script.ts). Ask which channel a new film is for.
7. **Register the project** (required, last step): add the film to `projects/` — a folder named exactly the
   `title` (in the film's script), holding `PROJECT.md` (in the film's script: type, topic, dates, voice, status, YouTube title,
   description and tags via `to_cyr`, chapters, cover, reel, sources, lessons), `shots.json`, `SCRIPT.md` and `RESEARCH.md`,
   plus its row in the table of `projects/README.md`. Copy the layout of an existing project.
8. **Clean up** (required, after registering): `clean <job>` deletes what the finished film no longer needs
   (data/jobs/remotion/<job>/ drafts, stills, sheets, reel wavs; the mix wavs vocals/master/score; voice_test/).
   It keeps shots.json, the texts, the voice takes + QC + takes.json (credits; later Shorts reuse them) and
   studio/public/jobs/<job>/ (re-render in one command). Delete this session's scratch files too. Never touch Downloads.
Renders take 10–20 min: run them in the background.

## Clinic logo
Every DocFilm shows the clinic logo as a 3D coin top right (`BrandLogo.tsx`, props `logo`, default
`brand/logo_cyrillic.png`, `brand/logo_latin.png` for `"script": "latin"`; `"logo": null` in shots.json turns it off). Keep the top-right 160x160 px of every shot free. It stays on chapter cards;
it hides only on clinic* shots and the end card.

## Style (pick one per film)
Five looks share every catalogue object: `"style"` in shots.json = `golden` (default, below) | `lumen` (clean Apple
keynote, graphite -> white, blue) | `notebook` (doctor's notebook, paper, handwritten headlines, highlighter) | `atlas`
(medical atlas plate, navy -> pale plate, cyan) | `editorial` (magazine, black -> newsprint, serif, red). Samples of
each: templates/youtube/<style>/ (`uv run python -m src.films.templates build --only <style>`). Pick the style per
video by topic and vary it across a channel's videos (never one style per channel); propose it, the owner decides.
Code: studio/src/docfilm/theme.ts (`LOOKS`), backdrops.tsx; a new style = a `Look` + a backdrop + a styles.json entry + its template.

## Look of golden (built into the kit)
Premium black/ivory + bright glowing gold, gold particles/rim/gradient backdrop, fades only (no circle/scan reveals),
no line ever crossing text, max one meaningful Lottie per shot, 3D numerals for big numbers, clinic end card
`premium`, clinic logo coin top right, clinic objects (clinicCall / clinicTeam / clinicCare).

## Voice and credits
ElevenLabs `eleven_v4`, voice Farruh – Confident (`9TwIsobDB8LwfbmaVTlt`, default; `voice` in shots.json overrides).
`voice` first copies any QC'd take of the very same sentence from other jobs (0 credits): reuse proven
sentences word for word when a new film repeats a fact. ≈ 1 credit per character; a 7-min film ≈ 6 000 credits + ≈ 600 for redo. Check `elevenlabs user subscription get`
before voicing; unchanged lines are reused for free.

## Instagram reel
One reel per film, 45-60 s, 1080 x 1920, captions in the film's script (2-3 words, spoken word in gold): `reel` block in shots.json
`{"shots": [ids], "endPill": "…", "override": {"id": {"zoom": 0.7, "dx": 0, "dy": 0}}}` → `docfilm reel <job> --stills`
(one still per line, data/jobs/remotion/<name>/reel_sheet.png) → `reel <job>` (draft + QA) → OK → `reel <job> --final`
(4K vertical 2160×3840, ~/Downloads/medialab/<title>/<title>/<title>.mp4, file names = title only). Takes are reused (no voice credits). Pick a hook question first,
the solution, "Navoiyning o'zida", then the clinicCall line (it becomes the vertical clinic card). Wide objects need a
smaller `zoom` (default 1.1, travel 0.78); keep the object clear of the captions with `dy`. No logo coin in reels
(Instagram shows the profile picture); the logo appears only on the closing clinic card; check every still for clipped labels. Composition: studio/src/docfilm/DocReel.tsx.

## Several Shorts per film (`reels`, 2026-12-23)
Only after the owner approves the film; they pick the topics. `reels` in shots.json is a list, one entry per Short:
`{"name": "size" (English id), "title": "<publish title, film's script, no ':'>", "style": "<own look>", "shots": [ids, last = a clinicCall line],
"lines": [own sentences the film does not say, e.g. a hook: full shot objects with new ids], "zoom": 0.66 (whole Short;
film objects are 1600 px wide, 0.66 fits 1080; narrow ones such as stoneLaser take 1.0 in "override"), "override": {…},
"endPill": "…", "cover": {lines, answer, tag, frame, art: {kind, p, scale ~0.4 for wide objects, k}}}`.
A Short's own `lines` are voiced by `voice <job>` with the film's takes (same engine and voice) and never enter the film.
`reel <job> --reel <name>|a,b|all --stills` (sheet + the Short's own cover in data/jobs/remotion/<job>/reels/<name>/), then
`--reel … ` (draft + QA), then `--reel … --final`: ~/Downloads/medialab/<film>/<title>/ with <title>.mp4 (cover
first 1 s), <title>.jpg (embedded) and <title>.txt, copied from projects/<film>/shorts/<title>.txt (written by hand:
SARLAVHA / TAVSIF / TEGLAR, no hashtags). Keep the Shorts of one film from repeating each other's scenes, and give
each Short its own `style` by topic, never two in a row alike (owner, 2026-12-23: "Nega birxil fonda" — not all on the
film's background); the style changes the backdrop, fonts, headline and cover.
In a Short, consecutive shots of the same object (laser monitor stages, the size ruler, myth cards) keep one camera and
dissolve on top of each other (no dip to the backdrop: a dip there reads as a blink); headlines still cross-fade.
Such neighbours need one framing (same zoom/dx/dy, `check` stops otherwise): two zooms double the object in the dissolve.
Keep every label/chip/number >= ~85 px from the side edges of the 1080 frame (Shorts UI, phone bezels): objects with
call-outs on one side (urinaryTract chips, dietPlate stat, heat "+N%", sizeTease, mythCard pair) take zoom ~0.6-0.63
and a `dx` (stage px, + moves the object left) so the label block is balanced; check the drafts' frames at the edges.
`--final` times a Short's captions word by word with ElevenLabs forced alignment (src/voice/forced_align.py, a few
credits per sentence once, cached beside the take); drafts estimate the timing.
