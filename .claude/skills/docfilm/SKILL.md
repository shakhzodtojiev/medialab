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
   decides (they watch `templates/`). Nothing on the page that says nothing: no coloured bands, waves, rules or tape along the
   top and bottom, no skyline or doodle behind the words (owner, 2026-12-27: "what are the coloured
   lines above and below for"). For films of real footage and the clinic: `lumen` with every shot `"era": "modern"` (white, airy) is the safe
   choice; `paper` is not used there again. Before the draft, look at six stills and ask of every shape "what is it for?".
3. **Research** → `data/jobs/<job>/RESEARCH.md` (fact table `| F1 | fact | source with PMID or link |`) or `sources` in the
   spec. PubMed: `uv run python -m src.qa.source_check search "<words>"`, `show <pmid>` (the abstract), then `check <job>`
   (every PMID is real, of that paper, not retracted; numbers its abstract lacks). No number without a source; say what kind
   of evidence it is ("kuzatuv, isbot emas"). Health: `medical-fact-check`.
4. **Story** → copy the template's JSON to `data/jobs/<job>/shots.json` (`name` = the folder's name) + `SCRIPT.md`
   (Uzbek: `uzbek-writing`). Hook in the first sentence, one thought per scene, a question for the comments at the end.
   Several shots in a row about one drawing: `"keep": true` from the second on, so it stands and only the words change
   (SCENES.md, "A drawing that stands"); a story told on one standing stage reads as a film, a new picture per sentence as slides.
5. `uv run python -m src.films.docfilm check <job>`: `[check]` = names, the scenes' parameters (from SCENES.md),
   script, spelling, titles, clinic rules, voice text;
   `[craft]` = pace, first frame, amount of text, empty phrases, variety of scenes, sources. Fix every line, do not argue with it.
6. `stills <job> --k 0.5,0.9` → read `data/jobs/remotion/<job>/sheet_*.png`; fix overlaps (no line over text).
7. `render <job>`: the silent draft (estimated timing, the style's music, flicker + freeze + colour QA, and no filmed picture standing still under the words). Look at it frame by frame
   around every cut. The owner reviews this one, with the cover's preview (`cover <job>`).
8. `check: true` claims approved, engine and voice chosen by the owner → `voice <job>` (one take per line) → re-voice only
   real slips with `voice <job> --redo id,id` (names/abbreviations flagged by the ASR are usually ASR limits). The judge
   scores the whole line and may keep the wrong one of two takes: the other stays beside it (`<id>.spare.wav`). Before you call a
   flagged word a slip or a limit, cut it out with a word on each side and transcribe that. ElevenLabs spells capitals out
   ("te-u-er"): an abbreviation said as a word goes into `READ_AS_WORDS` (elevenlabs_engine.py), the text keeps its capitals.
9. After voicing `render <job>` once more: the voiced draft, looked at like the first. Then `render <job> --final` (it mixes by itself):
   4K, every frame compared with that draft, −14 LUFS / −1 dBTP, with its cover and text, in
   `~/Downloads/medialab/<project>/<title>/`, a Short in `<project>/shorts/<title>/`: `<title>.mp4`, `.jpg` (embedded;
   a Short opens with it for 0.5 s), `.txt`, and for a long video `.srt`. `mix`, `cover`, `description` and `subtitles` redo
   one part.
10. **Clean up** once the owner says the video and its Shorts are finished: `clean <job> --finished` deletes the whole job;
    the repo keeps nothing of a finished video. Before that, plain `clean <job>` removes only what can be rebuilt without
    voice credits. Delete this session's scratch files too. Never touch Downloads.

A draft takes 1-2 min for a Short and 2-3 min per minute of film; a 4K final about three times that: run them in the
background, one at a time, and read the end of the log: a render that stopped at `[timing]` has made no file, whatever its
exit code says after a pipe. The number of tabs is set (`TABS`): more are slower on this Mac and spoil frames.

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
* `narration` is always Latin with numbers as words, in every project: a voice model reads Cyrillic wrong (owner, 2026-12-27).
  `check` stops Cyrillic there, and `voice_text` (src/voice/tts/base.py) turns into Latin whatever any other command sends.

## The upload's text
`<title>.txt`: the title, `description` (intro), a film's chapter timestamps from the chapters' `yt` names, the clinic's
text in a clinic project, the sources (`sources` or RESEARCH.md), `tags`; no hashtags. One text serves a Short on YouTube
and Instagram; written by hand in `data/jobs/<job>/shorts/<title>.txt` it wins over the generated one.

## Subtitles of a long video: a file, always (owner, 2026-12-25)
The picture of a long video carries no subtitles; every long video brings them as `<title>.srt` beside it, in the project's
script. `render --final` writes it, `subtitles <job>` writes it again (0 credits). Read it once from top to bottom
before the hand-over: spelling, where the lines break, the filmed person's words. Tell the owner how to add it: YouTube
Studio → the video → Subtitles → Uzbek → upload file → with timing. A Short keeps its captions in the picture and gets no file.

## Cover
Each video's ONE cover, the `cover` block: `title` or `lines` (few words, very large, naming the topic itself: «Buyrak toshi kimda ko‘p
uchraydi?»), an `answer` chip under them with an `icon`, `tag`, `layout`, `frame`, and `art` or `photo`. It must stop the eye. No line with the
title or the topic along the top, on films and Shorts alike (owner, 2026-12-24): leave `brand` out. `cover <job>` writes a preview into the job's
work folder until the video is finished; look at it full size and 360 px wide, and show it to the owner together with the draft.
* **A drawn film:** `art` from the video's own scenes: one large person whose face and pose show the problem, breaking out of the frame
  (`art.popOut`), or the topic's object.
* **A film of real footage:** at least two real pictures in one, so the cover tells the whole film (owner, 2026-12-25). `photo` {`src`, `x`, `y`,
  `zoom`, `size`, `foot`: 1 = the lower edge stays whole} is the doctor on their side, melting into the page towards the words; `photo.front` {`src`, `cx`, `cy`,
  `w`, `h`, `soft`, `x`, `y`, `zoom`} is the object, melting into the doctor's picture. What the owner wants to see (2026-12-26):
  - **the words name the operation done in the film** (owner, 2026-12-28), never a side topic of the patient's story: a prostate operation whose patient
    also had a stone names the prostate, not the stone; the description and the tags begin with it too;
  - **the sick organ may stand beside the surgeon as a clean model** (owner, 2026-12-28: the adenoma in place of an ultrasound monitor few can read): lit and
    three-dimensional, no blood, one object, clear of the words; a flat drawing beside a photograph looks like a cartoon, a real specimen is never shown.
    The film's Short follows both rules, with a frame of its own. The adenoma is ready: `AdenomaModel` in `studio/src/three/`;
  - **one light, calm picture, not a collage** (owner, 2026-12-27, who sent back cut-outs pasted on a dark page): `"era": "modern"`, the pictures melt into
    each other and into the page; tidy what lies in the background; the object's most striking part stands near; no red warning text, stained
    apron or old cloth in view; at most four lines of words, one word marked, and the page calm behind them. Two or three clips composed in
    `cover/layers.py` of the job into one transparent PNG (`photo.size` 2670: its left 750 px lie outside the cover) give the cleanest melt.
  - **an operation's cover shows the surgeon at work** (owner, 2026-12-28): gown and cap, both hands on the instrument, looking at the monitor; a doctor
    who only talks to the camera was sent back. Search every clip, those of the clinic's other operations too (then say so to the owner), and never
    put the same frame on two covers. The room behind goes out of focus and light, the monitor of this operation stands where the surgeon looks;
  - **the doctor's eyes are open and nothing lies over the face.** Go through the clip frame by frame for that moment, lift the shadows; the
    object's field ends before the face begins. The mask sits over the nose: a mask under the nose is the first thing people write about, so take
    another moment, and in the film a second where the face is not the subject;
  - **the object is clearly seen:** taken from the clip where it is nearest and sharpest, not from the wide one, and as much of it as fits;
    neighbouring frames laid over each other add detail. Only the colour may be calmed (bright blood), nothing is painted. No label, barcode or name in it;
  - **the object is pleasant to look at:** never removed tissue, blood or the inside of the body, least of all beside a face (owner, 2026-12-27:
    "there must be no unpleasant pictures like this"). Clean things tell the same: the lit laser, its screen, an instrument, a stone. Cut out along its own edges
    (a PNG with a clear background, its foot and far side melting away) it stands between the words and the doctor: `"words": 690` keeps the words
    to that width, and the doctor's picture gets a `size` of about 800. Look at the gap between the object and the face: they never touch.
    Or it stands behind the doctor's shoulder, which makes one scene of the two pictures: take the doctor's outline out of the object's PNG and lay a
    soft shadow under both. Go round every edge at full size: nothing of the old room is left between an arm and the body, and nothing (a cable, a
    strap) ends in the air, it goes round an edge or out of the frame;
  - **it says that the operation is real:** `"answer": "Haqiqiy operatsiya", "icon": "video"`;
  - **the words catch the eye:** surprise or one open question («Bitta buyrakdan shuncha tosh!»), never the title again.
  Of the patient only what the picture is about, never the face or a private part (`blur_region`). A photo beats a video frame.
* **A Short of such a film:** ONE real picture that shows by itself what the Short is about (the needle in the back for «og‘riydimi?») and the words
  (owner, 2026-12-25). They tell what happens and leave one thing open («Buyrak toshi yashirinib oldi» + «Oddiy asbob yetmadi»). The Shorts of
  one film take the film cover's letters, all in one size: `"letters": {"of": "<the film's style>", "size": 94}`; page and colours stay each Short's own.

## Clinic
Never promise a treatment the clinic does not offer: which methods it has, and for which sizes or stages, comes from its
doctor, not from the papers. Ask when the notes do not say.
Only in the clinic's projects (`check` stops the rest): the logo top right in films, still and without any shadow or glow, one turn
every 24 s (`"logo": null` turns it off; keep the top-right 160x160 px of every shot free), the voiced end card after a film, `clinic*` kinds. A clinic Short
ends on a `clinicCall` line with its own `endPill`; it becomes the vertical clinic card. Calm and kind: no open-surgery
comparison, soft sounds.

## Real footage beside the drawings (kind `footage`)
The filmed clip stands on one side, its edge melts into the ground, and the other side explains the same moment (`art`,
`items`, `note`). Parameters: SCENES.md. An operation or a patient's story is told this way, in long videos and Shorts.
1. The owner's files are in `~/Downloads/medialab/<project>/input/` (read only, the owner deletes them). Copy them to
   `data/jobs/<job>/footage/`; never commit, publish or upload a clip or a still of a patient.
2. Watch everything, one still a second. HDR to SDR first: `avconvert --preset Preset1920x1080 --source <MOV> --output <mp4>`
   (on a Mac; `ffmpeg-skill`'s `color.py --to-sdr` needs an ffmpeg with zscale).
3. **Privacy before anything else:** a patient's face and private parts are blurred softly, by places written by hand from
   the stills: `uv run python -m src.media.privacy_blur <clip> <regions.json> <out.mp4>` (blue cloth stays sharp). Look at
   the blurred copy twice a second, wherever the camera moves four times. Only blurred copies go to
   `studio/public/jobs/<job>/`; crop (`zoom`, `x`, `y`) what is blurred out of the frame where the picture allows it.
   A name counts too: on a cap, a badge, a board, a screen. Sewn on blue cloth it melts with a region that has `"cloth": true`.
   Bright red on an endoscope's screen is calmed, not hidden: `huesaturation=colors=r+m:saturation=-0.3:lightness=1` in ffmpeg.
4. A clip runs on from shot to shot by itself, `from` jumps, `hold` gives a picture seconds after its sentence.
5. What a clip seems to show (an instrument, a size, a patient's history) is `check: true` until the doctor confirms it.
   Two patients are never told as one.
6. **The filmed person speaks for themself.** When the doctor explains on camera, use their own sentence (`live`, `who`):
   it is worth more than ours, costs nothing and is heard already in the draft. The narrator says what they do not.
   * Transcribe on this computer only; nothing filmed goes to a service. The words in `narration` are the person's own,
     without the fillers; a part you cannot make out is cut out of `live`, never guessed.
   * **Listen for names.** A patient's name, or a word that may be one, never gets into a `live` cut or a caption.
   * What was heard is `check: true`: the owner reads the sentences and confirms them.
   * The voice is cleaned and levelled (`src/media/live_voice.py`), never changed in words, pitch or speed.
7. The screen of an operating room is small in the frame: `view` shows its round picture large (SCENES.md). A `mark` only
   where the thing stands still long enough to read its name; look at the clip every quarter second first. A moment of a
   second or less that the sentence is about becomes a slow clip (`src.media.slow_motion`, SCENES.md), not `rate` 0.2: a hand that opens a cup or
   sets the laser is a good first picture. Removed tissue is shown once and short, in the doctor's hand from an ordinary distance, never close up and never
   first (owner, 2026-12-27). Where `src.media.screen_view` finds no round picture (it touches the monitor's frame),
   `zoom` with `marks` does the same work. A drawing alone in its scene stands at `s` 1.05, `x` -90, so its labels stay inside.
8. What no camera saw (the way through the ureter) may be one 3D clip: its own composition in `studio/src/three/`, rendered
   once with `npx remotion render src/three/index.ts <id> public/jobs/<job>/<name>.mp4 --gl=angle --concurrency=2`, then an
   ordinary `footage` clip with the tag "3D chizma", so that nobody takes it for the operation.
9. **A patient's review as a long video** is made the same way (owner, 2026-12-26): an upright clip never gets blurred sides. It
   stands on one side, and the other side shows the patient's own key words, a few and large, as they are said, or an object
   or animation of what they speak of. Not the running text: that is the `.srt`.

10. **What fresh eyes found in a finished draft (2026-12-27), look for it in every film:** a doctor in his own clothes is taken for the
   patient (the first title says who speaks); a face mirrored in a dark monitor; a machine's unset date (1999) that makes the operation look old;
   a tube the story has put in and the next drawing has not (`tubed`); two round things side by side look like eyes; clocks on the clips run
   forwards from shot to shot; a chapter's name that contradicts the title under it; a sign of the illness told right after the operation
   sounds like what the operation does; the number on the screen is the one the voice says, in the same words.

**Patients:** whoever is on footage the owner gives has agreed to the video (owner, 2026-12-26): do not ask. An operated
patient's face and private parts are covered all the same, and names are never written. A point of medicine the doctor has
not confirmed gets a wording that is true either way; ask only when there is none.

## Voice and credits
Ask the owner for the engine and the voice before every video. The clinic's voice is Farruh: ElevenLabs `eleven_v4`
(`9TwIsobDB8LwfbmaVTlt`, the default in the clinic's projects) or, when ElevenLabs credits run out, the same speaker on
VoiceLab (`"engine": "voicelab", "voice": "voice_nAjmViMRQm1qQxVuYSdHeuKk"`); one engine per video. ElevenLabs credits that are about to expire are used up
first: a Short's own `lines` of a VoiceLab film take `"engine": "elevenlabs"` each (owner, 2026-12-31; both services measured as
one speaker: same pitch, tempo and tone), the mix brings them to one loudness. The other projects
name their `voice` in shots.json, Farruh never speaks for them.
`voice` first copies any QC'd take of the very same sentence from other jobs (0 credits); unchanged lines are reused for
free. ElevenLabs ≈ 1 credit per character; a 7-min film ≈ 6 000 credits + ≈ 600 for redo. Check
`elevenlabs user subscription get` before voicing; `voice` keeps 300 credits back for second takes (`--reserve N`).

## Music and sounds
A film has the channel's own procedural score under the voice, a Short its style's track (`"music": "score" | "style" |
"music/mixkit_<id>.mp3" | false`). Every scene names its few sounds itself; `"sfx": false` turns them off. On a new
computer: `uv run python -m src.audio.keynote_sfx --music`.

## Shorts cut from a film (`shorts`)
Every film gets Shorts of its own, and a Short tells only its own film: never two films, operations or patients joined in one
(owner, 2026-12-27). Only after the owner approves the film; they pick the topics. 45-60 s. `shorts` in shots.json is a list, one per Short:
`{"name": "size" (English id), "title": "<short title>", "style": "<own look>", "shots": [ids, last = a clinicCall line in
a clinic project], "lines": [own sentences the film does not say, e.g. a hook: full shot objects with new ids],
"description", "tags", "endPill", "cover", "zoom": 0.66 (catalogue objects are 1600 px wide, 0.66 fits 1080; narrow ones
take 1.0 in "override"), "override": {"id": {"zoom": 0.7, "dx": 0, "dy": 0}}}`.
* Every command works on them with `--short <name>[,<name>]` or `--short all`: `render <job> --short size`, then `--final`.
  The film's takes are reused; a Short's own `lines` are voiced once by `voice <job>` and never enter the film.
* **Title:** its own, never the film's exact name; the words of its cover work well.
* **Story:** a hook question first, the solution, where it is done, then the clinicCall line. Shorts of one film do not
  repeat each other's scenes.
* **Style:** its own per Short, by topic, never two in a row alike (owner, 2026-12-23: "why are they all on the same background").
* **Framing** (catalogue objects only; scenes lay themselves out): consecutive shots of the same object keep one zoom, dx
  and dy (`check` stops otherwise: two framings show it twice in the dissolve). Keep labels ≥ 85 px from the side edges:
  objects with call-outs on one side (urinaryTract chips, dietPlate stat, heat "+N%", sizeTease, mythCard pair) take zoom
  ~0.6-0.63 and a `dx` (stage px, + moves the object left).
* **Logo:** no logo coin in Shorts (the apps show the profile picture); it appears only on the closing clinic card.
* **Captions** (every Short, never a long video, footage films too: owner, 2026-12-24): 2-3 words in the project's script, the spoken word highlighted; a voiced Short is timed word
  by word with ElevenLabs forced alignment (about 3 credits per sentence once, cached beside the take; without credits this Mac
  finds the times, to a tenth of a second).

## Rules for every Short
* **Titles** stand centred at the top. The Shorts of one film set them in the film's title face (`letters` in props, by itself; another
  style: `"letters": "<style>"` in the Short); captions, colours and page stay the Short's own (owner, 2026-12-25). Cover words are centred too.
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
the palette, frame-driven motion, no line ever crossing text (a backdrop's own edge neither: in a film the chapter's name stands
at y 64-90 and a title begins at 129, so an edge runs between them; what drifts is counted with its drift), max one meaningful
Lottie per shot.
