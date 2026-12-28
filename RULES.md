# RULES: what the owner has decided

Read this file whole before any work, at the start of every session and of every video. `CLAUDE.md` loads it by itself. It is
the one place for the owner's rules: a rule that stands only in a chat or in an agent's memory does not exist.

* **The newest word of the owner wins**, over this file too: change the rule here the same day, commit and push it.
* **How to do a thing** is not here: `docs/` and `.claude/skills/` say it, each section names where.
* Where a skill, a habit or a document differs from this file, this file wins.
* **Each project has its own rules** in `projects/<project>/RULES.md` (section 9); this file holds what is common to all.
* What must not be public (the clinic's own answers, the state of a video being made) stands in `RULES.private.md` beside this
  file and beside each project's: git-ignored, only on the owner's Mac, loaded by `CLAUDE.md` in the same way. Same duty: read
  them, keep them true.

## 1. Start of a session

1. Read this file, `RULES.private.md`, the rules of the project (section 9) and [TODO.md](TODO.md). `git fetch`, rebase on `origin/main`, `git status`.
2. Which project? The folder says it: the owner's videos wait in `~/Downloads/medialab/<project>/input/`. Ask only if nothing says it.
3. Which kind of work? Read its section below and load its skills: a new video or Short → 3, 4, 5, 6; a foreign video → 7; filmed
   material → 8; the project's own → 9; the kit's code → 11.

## 2. Working with the owner

1. Talk to them in Uzbek (Latin), short and in plain words. No quizzes: what quality decides, decide yourself.
2. Ask only what is theirs to decide: engine and voice of a video, style, approval of a draft, spending credits, deleting.
3. Never idle: beside a long render do the light work; when a job ends, look at its result at once. End a turn only when all
   that is left waits for the owner or for a running job, and say which one and until when.
4. Agents, all skills and full effort are allowed. Roles and limits: `medialab-video` skill, §0d.
5. Say what is true: "ready" only after the finished file was checked, weak spots named by minute and second, "4K" only after `ffprobe`.
6. An instruction about one thing does not switch the other rules off.
7. "Like X" means resemble X, never copy it. If a wish can be read two ways, show a still or a folder tree first.
8. A sample is made when the owner asks for one. They judge a voice by ear, and their ear beats every measurement.

## 3. Every video

1. **Two kinds only:** a long YouTube video (16:9) and a Short (9:16). Short in time and upright = a Short, without a wide copy.
   Long in time or filmed wide = a long video. The owner is not asked about it.
2. **Four projects, one script each** ([projects/README.md](projects/README.md)): `prostataadenomasi` is Cyrillic everywhere the viewer
   reads; `yangizamonurologiya`, `shakhzodtojiev` and `tizimmuhandisi` are Latin. Every spec names its `"project"`.
3. **Silent first, voice last.** Script and picture are approved silent; the voice is paid for once.
4. **Every installed video skill is used in every video** and its result checked by you: the table in `medialab-video`, §0c.
5. **Facts have sources.** No number without one; health goes through `medical-fact-check`. Add nothing the owner did not say
   about a device, a price or a method.
6. **Finals are 4K**, films, Shorts and clips cut from 1080p alike. Drafts stay 1080p.
7. **Every render is looked at frame by frame** before it is reported: flicker, stale, doubled or empty frames, every cut, one
   whole turn of the corner logo.
8. **A long video has no subtitles in its picture.** It comes with `<title>.srt` for YouTube, read through before hand-over. A
   Short always has captions in its picture.
9. **Title:** the topic in a few words, about 30 characters, at most 50; no dash with an addition, no ":", "/" or "|". The same
   title names folder, files and upload. (A dub: section 7.)
10. **New Uzbek letters** (Ö Ğ Ş Ç) come into force about 21 April 2027: ask before the first Latin video meant for a later date.

## 4. Picture and sound

1. **Remotion draws everything**: motion, text, effects, covers. Python never draws a frame.
2. **Clean, calm, modern**, like an Apple keynote: one soft glow at most. No neon glow, glitch, shake, white flash, particles, or
   extruded 3D letters.
3. **Nothing without a meaning:** no coloured bands, waves or lines along the edges, no ornament a viewer could ask about.
4. **Fonts:** firm sans faces, weight 500 and up. No serif, handwritten, thin or curly face anywhere.
5. **Style by the topic**, one of the 12, never one per channel and never the last one again; each Short of a film has its own.
   A new style is built for both formats at once; the two template folders never mix.
6. **A new disease gets its own objects, animations and people.** Only the house style is shared, never another film's scenes.
7. **SVG is the base.** Three.js only in the one or two scenes where an object turns, opens or is flown through.
8. **Corner logo:** flat and still, one clean turn now and then; no shadow, halo, ring or shine. None in Shorts.
9. **Sounds** few and soft, each on something seen.
10. **References** (`references/`, Pinterest by its official API, YouTube) are only looked at; their pixels never enter a video.

## 5. Covers

1. The cover names the topic itself (the disease, the operation) and uses the video's own pictures. No strip with the title.
2. A drawn film: one large, expressive person breaking out of the frame and a large question.
3. A film of real footage: at least two real pictures melting into each other on a light page, few large words, the chip
   «Haqiqiy operatsiya». No hard cut-outs on a dark page, no plain drawing.
4. An operation: the surgeon at work, hands on the instrument, gown, cap, mask over the nose, eyes open, face free; beside them the sick
   organ as a clean 3D model. The words name the operation, not a side topic. No frame serves two covers.
5. Never removed tissue, blood or the inside of a body on a cover, nor anything touching a face.
6. A Short's cover: one main picture that tells the Short; for an operation the rules of 4 hold. Words that make curious, not
   the title again. All covers of one film share one typeface.

## 6. Shorts

1. They are made after their film is approved; every film gets its own, never two films or patients in one.
2. A Short's name is interesting, never a label such as "patient's opinion", and never the film's exact name.
3. The title at the top is centred, in the film's typeface. The first frame is complete and shows the topic.
4. Everything a Short needs comes with it: captions, cover, text, 4K. One `<title>.txt` serves YouTube and Instagram, no hashtags.

## 7. Dubbing a foreign video

How: [docs/DUBBING.md](docs/DUBBING.md). Many more dubs will come: whatever one job teaches goes into the kit, not into its folder.

1. **The meaning stays whole.** Every line says what the original says: no term swapped for a general word (`algoritm` is not
   `usul`), no fact, number or "perhaps" dropped, nothing added. Not for the voice and not for the timing.
2. **Natural Uzbek**, as a person here would say it, not a word-for-word copy.
3. **Title, description, cover and the words in the picture** are translated in full (title up to 100 characters).
4. **No original speech under the dub**, only its music and sounds.
5. **The words belong to the picture of that very moment.** A sentence is heard when its picture is seen; no line starts more
   than 0.4 s late.
6. **Loanwords as Uzbeks say them:** the unstressed `o` is an `a` (`kampyutir`, `algaritm`), an `a` is clear (`virtual`, written
   `virtuel` for the voice). Each word goes into the word base once, for all videos.
7. **On the screen and in the subtitles the official spelling** (`kompyuter`, `algoritm`, `virtual`).
8. **A key word sounds the same everywhere:** every place of it is checked, a garbled one is voiced again.
9. **The speaker's own adult voice:** no childlike pitch, no stretching, no pitch shift.
10. Before the final every line is read beside its original once more, and the finished file is heard from start to end.

## 8. Filmed material

1. Files in `input/` are only read; the owner deletes them there. Nothing filmed, no voice of a doctor or patient, leaves this computer.
2. A real person is only cut, reframed and colour-corrected, never altered. A patient's face and private parts are covered, hardly
   noticeably. A name readable on clothing is melted away and never written down.
3. Footage on one side, drawings or key words on the other, joined by a soft fade; no blurred sides, ever.
4. The doctor's own voice is heard, and a narrator beside it. One film = one patient; do not guess who is on a clip.
5. Tissue in a film: once, short, from an ordinary distance, never close up, never the first picture.
6. A patient's review is a video of its own, never joined to the operation. Only what the patient really said.
7. The Short of a footage film is made of real pictures only.

## 9. Each project has its own rules

1. What stands in this file holds for every project. What holds for one project only stands in that project's own file and wins there:

   | Project | Its rules | Read also |
   |---|---|---|
   | `prostataadenomasi` | [projects/prostataadenomasi/RULES.md](projects/prostataadenomasi/RULES.md) | [projects/CLINIC_RULES.md](projects/CLINIC_RULES.md) |
   | `yangizamonurologiya` | [projects/yangizamonurologiya/RULES.md](projects/yangizamonurologiya/RULES.md) | [projects/CLINIC_RULES.md](projects/CLINIC_RULES.md) |
   | `tizimmuhandisi` | [projects/tizimmuhandisi/RULES.md](projects/tizimmuhandisi/RULES.md) | |
   | `shakhzodtojiev` | [projects/shakhzodtojiev/RULES.md](projects/shakhzodtojiev/RULES.md) | |

2. Read the file of the project before its video is begun, and once more before its final. A rule of one project is never carried
   into another on your own.
3. What a doctor or the owner says about one project's videos goes into that project's file the same day; what must not be
   public into `RULES.private.md` beside it.

## 10. Voice

1. The owner picks engine and voice for every video; the default is never changed. The voice "Rustamjon" is never offered.
2. The voice model always gets **Latin** text with numbers as words, in the Cyrillic project too.
3. Local voices: no pitch shift, no fine-tuning, no slowing, no even tempo by stretching; all were tried and refused by ear. A
   weak line gets more takes, another word order or a full stop. They are clones of real people: not for commercial use without consent.
4. **Every `r` is heard**, before another consonant too (`buyruq`, `tartib`, `harf`). A take that swallows one is replaced
   (`voice_lines` checks it).
5. Perfect is not reachable, but every line of every video is worked on for itself: the best take, names and rare words tried
   before the voicing, weak spots told to the owner.

## 11. The repository

1. **Only `main`.** Fetch and rebase first, no force-push, no branches; deleting a remote branch needs the owner's yes.
2. **Every finished piece of kit work is pushed** the same day, with all documents it touches, after ruff, types and tests; then
   follow CI until it is green.
3. **The repository is public.** Before each commit read the staged list: no footage, videos, voices, patients' pictures, names,
   keys, and no titles or scripts of unpublished videos (new words in `uz_proven_words.json` too).
4. **English** for every file, folder, id, message, document and commit. Uzbek is only what the audience sees or hears.
5. **Only what makes new videos stays.** Once the owner calls a video and its Shorts finished, everything of it is deleted
   (`docfilm clean <job> --finished`); the clinic card, templates and voices stay. Not before: takes cost credits.
6. Hardware, versions, settings and measured speeds stand in [docs/INSTALLATION_AND_HARDWARE.md](docs/INSTALLATION_AND_HARDWARE.md) §1.1,
   changed in the same commit as the thing itself.

## 12. Downloads and this computer

1. **Finished videos live only in `~/Downloads/medialab/<project>/`**: a film in `<title>/`, a Short in `shorts/<title>/`; in it
   `<title>.mp4`, `.jpg` (also embedded), `.txt`, and `.srt` for a long video.
2. **Nothing there is ever cleaned, moved or restored.** A video that is gone was uploaded and deleted by the owner: normal. Uploading is
   the owner's work.
3. 8 GB of memory: one heavy job at a time. The GPU is used wherever it was measured to be faster.
4. A long render needs the lid open and the charger in: tell the owner, with the time. Afterwards read the exit code and the date of
   the file before saying "done".

## 13. Adding or changing a rule

1. The day the owner says it, without being asked: one line in the right section, the reason if it is not plain. For one project
   only: into that project's file (section 9).
2. Contradicts an older rule: replace that one, do not keep both. A rule a program can check gets a check or a test.
3. Private or about one video: `RULES.private.md`, the project's own one for its facts. Then commit and push (`tests/test_rules.py` guards the form).
