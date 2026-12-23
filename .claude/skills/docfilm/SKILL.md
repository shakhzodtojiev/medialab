---
name: docfilm
description: Make a new documentary / explainer film with DocFilm (one sentence = one animated scene, hook first, five styles, the project's script, clinic end card for the clinic's projects) and the Shorts cut from it. Use for any request for a new documentary, a film like the "old vs modern methods" example (eski va zamonaviy usullar), or to change/re-voice/re-render a DocFilm job. Only a shots.json is written per film; the kit, pipeline and object catalogue are reused.
---

# DocFilm: new film = one shots.json

Spend tokens on the story, not on code:
**do not read the TSX**. Read only `studio/src/docfilm/CATALOG.md` (kinds + params) and the worked example
`templates/youtube/sampler.json` (16 shots, a `cover` and a Short in `reels`). Write code only if no kind fits a
sentence (then follow "Adding a new kind" in the catalogue). A film about a new disease gets its own objects and
characters, made for it.

## Steps
1. **Project first.** Which of the four is it for (`projects/README.md`)? Ask if it is not clear. `"project": "<name>"`
   in shots.json decides the script, the clinic's branding and the folder in Downloads; there is no script or clinic
   setting per film.
2. Research (PubMed E-utilities with curl) → `data/jobs/<job>/RESEARCH.md` (fact table with PMIDs).
3. Write `data/jobs/<job>/shots.json` (+ `SCRIPT.md`, Uzbek): story first. `name` = the folder's name.
4. `uv run python -m src.films.docfilm check <job>` (kinds, title, script, clinic rules, no digits, no TTS hard words),
   then `timing <job>`.
5. `stills <job> --k 0.5,0.9` → read `data/jobs/remotion/<job>/sheet_*.png`; fix overlaps (no line over text).
6. `check: true` claims approved, engine and voice chosen by the owner → `voice <job>` (one take per line) → re-voice
   only real slips with `voice <job> --redo id,id` (names/abbreviations flagged by the ASR are usually ASR limits, not
   voice errors).
7. `mix <job>` (vocals + the channel's procedural score + the clinic card in a clinic project, −14 LUFS) → `render <job>`
   (1080p draft + flicker/freeze QA) → OK → `render <job> --final` (4K, QA-gated) → `cover <job>` → `description <job>`.
   All of it lands in `~/Downloads/medialab/<project>/<title>/`: `<title>.mp4`, `.jpg` (embedded too), `.txt`.
8. **Shorts** (below) only after the owner approves the film.
9. **Clean up** once the owner says the film and its Shorts are finished: `clean <job> --finished` deletes the whole job
   (spec, texts, takes, drafts, props); the repo keeps nothing of a finished video. Before that, plain `clean <job>`
   removes only what can be rebuilt without voice credits. Delete this session's scratch files too. Never touch Downloads.
Renders take 10–20 min: run them in the background.

## Title
The topic alone, in a few words (about 30 characters, at most 50): «Buyrak toshi va siydik rangi». Nothing added after a
dash, no ":", "/" or "|"; `check` stops it. The same `title` names the folder, the files and the upload. It is not
printed on the cover.

## Script
* **Latin projects:** on-screen texts (o‘ g‘ with U+2018, ’ for the tutuq), `title`, `description`, `tags`, chapter `yt`
  names, captions: all Uzbek Latin. The kinds' Cyrillic default labels turn Latin by themselves (`docfilm/script.ts`).
* **Cyrillic project:** on-screen texts, `title` and the covers are written in Cyrillic, HoLEP/MiLEP as ХОЛЕП/МИЛЕП.
  `description`, `tags` and `yt` are written in Latin and `description` turns them into Cyrillic (`to_cyr`); only the
  sources (authors, journals, PMIDs, URLs) stay Latin.
* `narration` is always Latin with numbers as words.

## Text for YouTube
`description <job>` writes `<title>.txt`: the title, `description` (intro), chapter timestamps from the chapters' `yt`
names, the sources from RESEARCH.md, the clinic's text in a clinic project, `tags`.

## Cover
The film's ONE cover, the `cover` block: `brand` (the topic in the pill), `lines` (a large question), `answer` chip,
`tag`, `layout`, `frame`, `art` (any catalogue kind). It must stop the eye: one large person whose face and pose show
the problem, breaking out of the frame (`art.popOut`), the art from the film's own scenes, no title strip.

## Clinic logo
In the clinic's projects every DocFilm shows the clinic logo as a 3D coin top right (`BrandLogo.tsx`; `"logo": null`
turns it off). Keep the top-right 160x160 px of every shot free. It stays on chapter cards; it hides only on clinic*
shots and the end card. Other projects never show the logo, the end card or the clinic* kinds (`check` stops them).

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
Ask the owner for the engine and the voice before every video. The clinic's voice is Farruh: ElevenLabs `eleven_v4`
(`9TwIsobDB8LwfbmaVTlt`, the default in the clinic's projects) or, when ElevenLabs credits run out, the same speaker on
VoiceLab (`"engine": "voicelab", "voice": "voice_nAjmViMRQm1qQxVuYSdHeuKk"`); one engine per film. The other projects
name their `voice` in shots.json, Farruh never speaks for them.
`voice` first copies any QC'd take of the very same sentence from other jobs (0 credits); unchanged lines are reused for
free. ElevenLabs ≈ 1 credit per character; a 7-min film ≈ 6 000 credits + ≈ 600 for redo. Check
`elevenlabs user subscription get` before voicing.

## Shorts from the film (`reels`)
Only after the owner approves the film; they pick the topics. 45-60 s, 1080 x 1920, captions in the project's script
(2-3 words, the spoken word highlighted). `reels` in shots.json is a list, one entry per Short:
`{"name": "size" (English id), "title": "<short title>", "style": "<own look>", "shots": [ids, last = a clinicCall line in
a clinic project], "lines": [own sentences the film does not say, e.g. a hook: full shot objects with new ids], "zoom": 0.66
(whole Short; film objects are 1600 px wide, 0.66 fits 1080; narrow ones such as stoneLaser take 1.0 in "override"),
"override": {"id": {"zoom": 0.7, "dx": 0, "dy": 0}}, "endPill": "…", "cover": {brand, lines, answer, tag, frame,
art: {kind, p, scale ~0.4 for wide objects, k}}}`.
* **Title:** its own, never the film's exact name; the words of its cover work well.
* **Story:** a hook question first, the solution, where it is done, then the clinicCall line (it becomes the vertical
  clinic card). Shorts of one film do not repeat each other's scenes.
* **Text:** `data/jobs/<job>/shorts/<title>.txt`, written by hand: SARLAVHA / TAVSIF / TEGLAR (САРЛАВҲА / ТАВСИФ /
  ТЕГЛАР), one text for YouTube and Instagram, no hashtags; `--final` checks it and copies it beside the video.
* **Order:** `reel <job> --reel <name>[,<name>] --silent` (no audio, before voicing) or `--stills` (a sheet + the Short's
  own cover in data/jobs/remotion/<job>/reels/<name>/) → `reel …` (draft + QA) → `reel … --final` (4K vertical 2160×3840):
  `~/Downloads/medialab/<project>/shorts/<title>/` with `<title>.mp4` (opens with its cover), `<title>.jpg` (embedded too)
  and `<title>.txt`. Without `--reel` it makes all of them. The film's takes are reused; a Short's own `lines` are voiced
  once by `voice <job>` with the film's voice and never enter the film.
* **Style:** its own per Short, by topic, never two in a row alike (owner, 2026-12-23: "Nega birxil fonda"); it changes
  the backdrop, fonts, headline and cover.
* **Framing:** consecutive shots of the same object (laser monitor stages, the size ruler, myth cards) keep one camera and
  dissolve on top of each other (no dip to the backdrop: a dip there reads as a blink); headlines still cross-fade. Such
  neighbours need one framing (same zoom/dx/dy, `check` stops otherwise): two zooms double the object in the dissolve.
* **Edges:** keep every label/chip/number >= ~85 px from the side edges of the 1080 frame (Shorts UI, phone bezels):
  objects with call-outs on one side (urinaryTract chips, dietPlate stat, heat "+N%", sizeTease, mythCard pair) take
  zoom ~0.6-0.63 and a `dx` (stage px, + moves the object left) so the label block is balanced; keep the object clear of
  the captions with `dy`; check the drafts' frames at the edges.
* **Logo:** no logo coin in Shorts (the apps show the profile picture); it appears only on the closing clinic card.
* **Captions:** `--final` times them word by word with ElevenLabs forced alignment (src/voice/forced_align.py, a few
  credits per sentence once, cached beside the take); drafts estimate the timing.
Composition: studio/src/docfilm/DocReel.tsx. A Short that is not cut from a film: `viral_voice` (medialab-video skill), or a
job whose one reel lists all its shots.
