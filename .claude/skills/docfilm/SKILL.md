---
name: docfilm
description: Make a new documentary / explainer film in the owner's favourite premium gold DocFilm style (one sentence = one animated scene, hook first, Farruh voice, clinic end card). Use for any request for a new documentary, a film like "eski va zamonaviy usullar", or to change/re-voice/re-render a DocFilm job. Only a shots.json is written per film; the kit, pipeline and object catalogue are reused.
---

# DocFilm: new film = one shots.json

The owner loves this style (2026-12-09) and will make many films in it. Spend tokens on the story, not on code:
**do not read the TSX**. Read only `studio/src/docfilm/CATALOG.md` (kinds + params) and an existing job's
`templates/docfilm/*.shots.json` (the two finished films, incl. `cover` and `reel` blocks) as the worked examples. Write code only if no kind fits a sentence
(then follow "Adding a new kind" in the catalogue).
All owner requirements (honesty, Cyrillic, covers, reels, YouTube texts): `docs/OWNER_REQUIREMENTS.md`.

## Steps
1. Research (PubMed E-utilities with curl) → `data/jobs/<job>/RESEARCH.md` (fact table with PMIDs).
2. Write `data/jobs/<job>/shots.json` (+ `SSENARIY.md` for the owner, Uzbek): story first, see the rules below.
3. `uv run python -m src.animation.docfilm check <job>` (kinds exist, no digits, no TTS hard words), then `timing <job>`.
4. `stills <job> --k 0.5,0.9` → read `data/jobs/remotion/<name>/sheet_*.png`; fix overlaps (no line over text).
5. Owner approves `check: true` claims → `voice <job>` (one take per line) → re-voice only real slips with
   `voice <job> --redo id,id` (names/abbreviations flagged by the ASR are usually ASR limits, not voice errors).
6. `mix <job>` (vocals + clinic card + the channel's procedural score, −14 LUFS) → `render <job>` (1080p draft +
   flicker/freeze QA) → owner OK → `render <job> --final` (4K, QA-gated, data/output/<title>/<title>.mp4: one folder per film) →
   `cover <job>` (the ONE cover from the `cover` block: question lines, answer chip, tag, art = any catalogue kind;
   embedded into the film) → `description <job>` (YOUTUBE.txt: `description` intro, chapter timestamps from `yt`
   names, sources from RESEARCH.md, clinic text; also writes data/output/<title>/<title> — Ютуб.txt with `ytTitle`,
   description and `tags`, and <title> — текшириш.txt: `check` claims + `listen` lines with timestamps).
   Publish title: no ":" (macOS file names), use " — ".
   **All in Cyrillic (owner 2026-12-11):** `title` (= folder/file names) and `ytTitle` in Cyrillic, HoLEP/MiLEP as
   ХОЛЕП/МИЛЕП; `description` turns the description, chapters, tags and to-do list into Cyrillic (`to_cyr`); only
   the sources (authors, journals, PMIDs, URLs) stay Latin.
Renders take 10–20 min: run them in the background.

## Story rules (owner, 2026-12-09)
- **Hook first (≈ 25 s):** 4–5 second-person questions the viewer recognises himself in ("…turasizmi?"), then
  "siz yolg'iz emassiz" + one striking number, then why waiting is bad. Then the turn + promise ("Bu videoda…").
- Audience: older Uzbek Muslim men. Show daily life (day AND night, tahorat/namoz, juma, to'y/ma'raka, travel);
  respectful, never shaming ("uyaladigan narsa emas"). Every man should see himself.
- Explain what happens if untreated (worse with time), with sourced numbers.
- Chapters open with "Birinchi usul — …"; bridges between parts; close the circle: "Belgilarni sezsangiz, kechiktirmang".
- Narration Latin, numbers as words, short sentences, plain words (avoid: transuretral rezeksiya, golmiy, kateter,
  fiziologik, yo'qotiladi; `check` lists more). Screen text Cyrillic. No subtitles, no sources on screen.

## Honesty (owner, 2026-12-11)
Serve people honestly: no other clinic named, no other Uzbek clinic's/city's results; every number and claim checked
against the abstract/page itself (PubMed efetch, the patient leaflet) before voicing, with the exact wording of the
source (e.g. "operations" not "patients", "pathological BPH" not "enlarged"); when studies disagree, say so in one
line. Films exist so Navoiy patients learn MiLEP/HoLEP is done in Navoiy (no need to travel to Tashkent/Fergana).

## No repeats between films (owner, 2026-12-11)
A new film must not replay an earlier film's scenes: no narration copied, no same kind+params for the same fact.
When a fact recurs, say it in new words and show it with a different kind (report, endoscope, crossSection, askDoctor,
icons, journey…). Never say "see our previous video". Before stills, compare narration with the earlier jobs'
shots.json (difflib ratio > 0.8 = rewrite). Clinic call/care cards may repeat, with a different `sub`/items.

## Chapter numbers (owner, 2026-12-10)
A chapter card's numeral equals the ordinal the voice says ("Birinchi usul" -> I). An intro/disease chapter that is not
one of the counted methods has no `num`. `docfilm check` enforces this.

## Clinic logo (owner, 2026-12-10)
Every DocFilm shows the clinic logo as a 3D coin top right (`BrandLogo.tsx`, props `logo`, default
`brand/logo_kirill.png`; `"logo": null` in shots.json turns it off). Keep the top-right 160x160 px of every shot free. It stays on chapter cards;
it hides only on clinic* shots and the end card (owner 2026-12-10).

## Clinic mentions mid-film (owner, 2026-12-10)
3-5 short voiced lines where the story invites them (after "untreated gets worse", after "needs equipment and
experience", after the best method's results, before the end): clinic name, "tajribali urologlar/shifokorlar",
"yotib davolanish uchun barcha sharoit bor, boshqa joyga borish shart emas", and the phone said as words in short
sentences ("To'qson to'qqiz. Besh yuz to'rt. Nol uch. Nol uch."). Kinds: clinicCall / clinicTeam / clinicCare.
The Uzbek ASR always hears "to'qqiz/to'rt" in the phone as "to'rtqiz/to'kt"; the owner confirmed the voice is
correct (2026-12-10), so do not re-voice for that flag.

## Cover rule (owner, 2026-12-09)
The cover shows the **older patient himself in his situation**, big and expressive (kind `patient`: doppi, grey beard,
worried face, hand on the lower belly, red pain glow, 03:00 clock, glowing WC), next to a huge second-person question
the viewer recognises. Check it at 960 px wide: the face and the question must read at that size. New situations
(day, prayer, road…) = new params or a new `patient`-style kind, never a small icon or a diagram alone.
Every film's cover must look different from the earlier ones (owner 2026-12-11): new question, new scene
(`patient` `scene`), and a different `layout` ("artLeft"/"artRight") and `frame` ("disc"/"arch"). Compare with the
earlier films' `cover` blocks in `templates/docfilm/*.shots.json` (film 1: night room + disc, art right;
film 2: road scene + arch, art left) before rendering.

## Look rules (already in the kit; keep them)
Premium black/ivory + bright glowing gold, gold particles/rim/gradient backdrop, fades only (no circle/scan reveals),
no line ever crossing text, max one meaningful Lottie per shot, 3D numerals for big numbers, clinic end card
`premium`, clinic logo coin top right, clinic mentions mid-film (see above).

## Voice and credits
ElevenLabs `eleven_v4`, voice Farruh – Confident (`9TwIsobDB8LwfbmaVTlt`, default; `voice` in shots.json overrides).
`voice` first copies any QC'd take of the very same sentence from other jobs (0 credits): reuse proven
sentences word for word when a new film repeats a fact. ≈ 1 credit per character; a 7-min film ≈ 6 000 credits + ≈ 600 for redo. Check `elevenlabs user subscription get`
before voicing; unchanged lines are reused for free.

## Instagram reel (owner 2026-12-11)
One reel per film, 45-60 s, 1080 x 1920, Cyrillic captions (2-3 words, spoken word in gold): `reel` block in shots.json
`{"shots": [ids], "endPill": "…", "override": {"id": {"zoom": 0.7, "dx": 0, "dy": 0}}}` → `docfilm reel <job> --stills`
(one still per line, data/jobs/remotion/<name>/reel_sheet.png) → `reel <job>` (draft + QA) → owner OK → `reel <job> --final`
(4K vertical 2160×3840, data/output/<title>/<title> — Инстаграм рилс.mp4). Takes are reused (no voice credits). Pick a hook question first,
the solution, "Navoiyning o'zida", then the clinicCall line (it becomes the vertical clinic card). Wide objects need a
smaller `zoom` (default 1.1, travel 0.78); keep the object clear of the captions with `dy`. No logo coin in reels
(owner: Instagram shows the profile picture); the logo appears only on the closing clinic card; check every still for clipped labels. Composition: studio/src/docfilm/DocReel.tsx.
