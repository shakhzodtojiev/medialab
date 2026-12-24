---
name: docfilm
description: Make a new video with DocFilm, a long YouTube video or a Short, from one shots.json (one sentence = one animated scene, 12 styles, the project's script, clinic end card for the clinic's projects), and the Shorts cut from a finished film. Use for any request for a new video, film, documentary or Short, or to change/re-voice/re-render one. Only a shots.json is written per video; the kit, pipeline, scenes and objects are reused.
---

# DocFilm: one video = one shots.json

Two kinds of video, one way to make them: `"format": "youtube"` (default, 1920x1080) or `"short"` (1080x1920). Same 12
styles, same scenes, same commands. Spend tokens on the story, not on code: **do not read the TSX**. Read
`studio/src/docfilm/SCENES.md` (scenes, illustrations, icons, maps), `CATALOG.md` (objects) and the worked example of the
chosen style and format, `templates/<youtube|shorts>/<style>/<style>.json`; `templates/README.md` says which template
shows which scene. Write code only if nothing fits a sentence. A film about a new disease gets its own objects and
characters, made for it.

**Before you start, open the skill checklist in `medialab-video` ("All skills in every video") and work through it.**

## Steps
1. **Project first.** Which of the four is it for (`projects/README.md`)? Ask if it is not clear. `"project": "<name>"`
   decides the script, the clinic's branding and the folder in Downloads; there is no script or clinic setting per video.
2. **Style.** By the topic, never one per channel and never the last one again: `./medialab styles`. Propose, the owner
   decides (they watch `templates/`).
3. **Research** → `data/jobs/<job>/RESEARCH.md` (fact table `| F1 | fact | source with PMID or link |`) or `sources` in the
   spec. PubMed: `uv run python -m src.qa.source_check search "<words>"`, `show <pmid>` (the abstract), then `check <job>`
   (every PMID is real, of that paper, not retracted; numbers its abstract lacks). No number without a source; say what kind
   of evidence it is ("kuzatuv, isbot emas"). Health: `medical-fact-check`.
4. **Story** → copy the template's JSON to `data/jobs/<job>/shots.json` (`name` = the folder's name) + `SCRIPT.md`
   (Uzbek: `uzbek-writing`). Hook in the first sentence, one thought per scene, a question for the comments at the end.
5. `uv run python -m src.films.docfilm check <job>`: `[check]` = names, the scenes' parameters (from SCENES.md),
   script, spelling, titles, clinic rules, voice text;
   `[craft]` = pace, first frame, amount of text, empty phrases, variety of scenes, sources. Fix every line, do not argue with it.
6. `stills <job> --k 0.5,0.9` → read `data/jobs/remotion/<job>/sheet_*.png`; fix overlaps (no line over text).
7. `render <job>`: the silent draft (estimated timing, the style's music, flicker + freeze + colour QA). Look at it frame by frame
   around every cut. The owner reviews this one.
8. `check: true` claims approved, engine and voice chosen by the owner → `voice <job>` (one take per line) → re-voice only
   real slips with `voice <job> --redo id,id` (names/abbreviations flagged by the ASR are usually ASR limits).
9. `render <job> --final` (it mixes by itself): 4K behind the QA, −14 LUFS / −1 dBTP, with its cover and text, in
   `~/Downloads/medialab/<project>/<title>/`, a Short in `<project>/shorts/<title>/`: `<title>.mp4`, `.jpg` (embedded;
   a Short opens with it for 0.5 s), `.txt`. `mix`, `cover` and `description` redo one part.
10. **Clean up** once the owner says the video and its Shorts are finished: `clean <job> --finished` deletes the whole job;
    the repo keeps nothing of a finished video. Before that, plain `clean <job>` removes only what can be rebuilt without
    voice credits. Delete this session's scratch files too. Never touch Downloads.

A draft takes 20-80 s for a Short and 2-3 min per minute of film; a 4K final about four times that: run them in the
background, one at a time.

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

## The upload's text
`<title>.txt`: the title, `description` (intro), a film's chapter timestamps from the chapters' `yt` names, the clinic's
text in a clinic project, the sources (`sources` or RESEARCH.md), `tags`; no hashtags. One text serves a Short on YouTube
and Instagram; written by hand in `data/jobs/<job>/shorts/<title>.txt` it wins over the generated one.

## Cover
Each video's ONE cover, the `cover` block: `title` or `lines` (a large question that names the topic itself: «Buyrak toshi
kimda ko‘p uchraydi?»), `answer` chip, `tag`, `layout`, `frame`, `art` (any illustration or object). It must stop the eye: one large person whose
face and pose show the problem, breaking out of the frame (`art.popOut`), or the topic's object; the art comes from the
video's own scenes. No line with the title or the topic along the top, on films and Shorts alike (owner, 2026-12-24): leave
`brand` out.

## Clinic
Never promise a treatment the clinic does not offer: which methods it has, and for which sizes or stages, comes from its
doctor, not from the papers. Ask when the notes do not say.
Only in the clinic's projects (`check` stops the rest): the logo as a 3D coin top right in films (`"logo": null` turns it
off; keep the top-right 160x160 px of every shot free), the voiced end card after a film, `clinic*` kinds. A clinic Short
ends on a `clinicCall` line with its own `endPill`; it becomes the vertical clinic card. Calm and kind: no open-surgery
comparison, soft sounds.

## Voice and credits
Ask the owner for the engine and the voice before every video. The clinic's voice is Farruh: ElevenLabs `eleven_v4`
(`9TwIsobDB8LwfbmaVTlt`, the default in the clinic's projects) or, when ElevenLabs credits run out, the same speaker on
VoiceLab (`"engine": "voicelab", "voice": "voice_nAjmViMRQm1qQxVuYSdHeuKk"`); one engine per video. The other projects
name their `voice` in shots.json, Farruh never speaks for them.
`voice` first copies any QC'd take of the very same sentence from other jobs (0 credits); unchanged lines are reused for
free. ElevenLabs ≈ 1 credit per character; a 7-min film ≈ 6 000 credits + ≈ 600 for redo. Check
`elevenlabs user subscription get` before voicing.

## Music and sounds
A film has the channel's own procedural score under the voice, a Short its style's track (`"music": "score" | "style" |
"music/mixkit_<id>.mp3" | false`). Every scene names its few sounds itself; `"sfx": false` turns them off. On a new
computer: `uv run python -m src.audio.keynote_sfx --music`.

## Shorts cut from a film (`shorts`)
Only after the owner approves the film; they pick the topics. 45-60 s. `shorts` in shots.json is a list, one per Short:
`{"name": "size" (English id), "title": "<short title>", "style": "<own look>", "shots": [ids, last = a clinicCall line in
a clinic project], "lines": [own sentences the film does not say, e.g. a hook: full shot objects with new ids],
"description", "tags", "endPill", "cover", "zoom": 0.66 (catalogue objects are 1600 px wide, 0.66 fits 1080; narrow ones
take 1.0 in "override"), "override": {"id": {"zoom": 0.7, "dx": 0, "dy": 0}}}`.
* Every command works on them with `--short <name>[,<name>]` or `--short all`: `render <job> --short size`, then `--final`.
  The film's takes are reused; a Short's own `lines` are voiced once by `voice <job>` and never enter the film.
* **Title:** its own, never the film's exact name; the words of its cover work well.
* **Story:** a hook question first, the solution, where it is done, then the clinicCall line. Shorts of one film do not
  repeat each other's scenes.
* **Style:** its own per Short, by topic, never two in a row alike (owner, 2026-12-23: "Nega birxil fonda").
* **Framing** (catalogue objects only; scenes lay themselves out): consecutive shots of the same object keep one zoom, dx
  and dy (`check` stops otherwise: two framings show it twice in the dissolve). Keep labels ≥ 85 px from the side edges:
  objects with call-outs on one side (urinaryTract chips, dietPlate stat, heat "+N%", sizeTease, mythCard pair) take zoom
  ~0.6-0.63 and a `dx` (stage px, + moves the object left).
* **Logo:** no logo coin in Shorts (the apps show the profile picture); it appears only on the closing clinic card.
* **Captions** (every Short): 2-3 words in the project's script, the spoken word highlighted; a voiced Short is timed word
  by word with ElevenLabs forced alignment (a few credits per sentence once, cached beside the take).

## Rules for every Short
* The topic (a disease by its name) is said in the first sentence and stands in the first frame, which is complete at
  once with its object: a striking first frame keeps more viewers than text alone.
* Key text stays inside x 80-1000, y 156-1296; captions use y 1345-1505; the apps' buttons and caption cover the rest.
* No emoji stickers. Never say or write that a urologist answers when the voice is AI.

## Publishing (research: `docs/research/short-form-trends-2026.md`)
* A Short's one 4K file goes to YouTube Shorts, Instagram Reels and Telegram, without another app's watermark. Its cover is
  also the first 0.5 s, so YouTube's "select a frame" and Instagram's first frame can show it; the JPG can be uploaded
  too. Instagram's grid cuts it to 3:4: keep the cover's text inside y 240-1680.
* **AI voice:** turn on the "made with AI" label on Instagram and YouTube. The local clones of real people only with that
  person's consent.
* **Advertising law:** in the state language; a paid post carries "Reklama"; no drug names, patient testimonials,
  "guaranteed cure" or "the best clinic".
* **Measure:** Skip Rate (Instagram), "Viewed vs swiped away" (YouTube); test two openings with Trial Reels.

## Changing the kit
A new scene goes into `studio/src/docfilm/scenes/`, a new object into CATALOG's rules, a new style into `looks.ts` +
`backdrops.tsx` + `studio/styles.json` + both templates. Each must work in every style and in both formats
(`tests/test_film_kit.py`, `tests/test_templates.py`, `node scripts/ci-smoke.mjs out/ci-smoke` from studio/). Colours from
the palette, frame-driven motion, no line ever crossing text, max one meaningful Lottie per shot.
