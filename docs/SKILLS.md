# Skills

A skill is a folder with a `SKILL.md`: written know-how that Claude Code loads when a task needs it. Skills do not run by
themselves and draw nothing. They decide how a script, a scene or a sound should be; the engine (Remotion and Python) makes
it, and the checks refuse what breaks the rules.

This page says which skills medialab uses, what for, and where. The working checklist, with the check of every step, is the
table "All skills in every video" in [medialab-video](../.claude/skills/medialab-video/SKILL.md). If the two ever differ,
the checklist wins.

**Contents:** [1. Three groups](#1-three-groups) · [2. Step by step through a video](#2-step-by-step-through-a-video) ·
[3. Which skills for which job](#3-which-skills-for-which-job) · [4. Code and docs](#4-code-and-docs) ·
[5. Rules the program checks](#5-rules-the-program-checks) · [6. Sources and licences](#6-sources-and-licences) ·
[7. Add, update or remove a skill](#7-add-update-or-remove-a-skill) · [8. Looked at and not added](#8-looked-at-and-not-added)

## 1. Three groups

| Group | Skills | Where they live |
| :--- | :--- | :--- |
| The project's own (3) | `medialab-video`, `docfilm`, `uzbek-writing` | `.claude/skills/`, in the repo |
| Borrowed (14) | story, facts, voice, motion, charts, UI, footage: see §2 | `.claude/skills/`, in the repo, each with its licence |
| Installed for the user | the Remotion plugin, `dataviz`, `superpowers`, `frontend-design`, `ui-ux-pro-max`, `engineering`, LottieFiles' `creator-mcp` | in Claude Code, not in the repo |

* The skills in the repo load by themselves for anyone who opens it with Claude Code. The third group has to be installed
  ([INSTALLATION_AND_HARDWARE.md, §4.7](INSTALLATION_AND_HARDWARE.md#47-claude-code-tooling-optional-for-ai-assisted-video-work)).
  Without it the engine and every check still work; only the advice is missing.
* **Who wins:** the owner, then the project's own skills, then a borrowed or installed one. Each borrowed skill starts with
  an "In medialab" note that says what to take from it and which of our rules replace its own. `motion-design` is kept
  exactly as published; its rules for us are in `medialab-video`.
* A skill is loaded at the step that needs it, once per session, not all of them at the start.

## 2. Step by step through a video

`medialab-video` and `docfilm` lead the whole way; the others join at their step.

| Skill | What it is for | Where it is used |
| :--- | :--- | :--- |
| `medialab-video` | The rules of every video: Remotion draws, Python does the rest; the four projects; which composition; the checklist of all skills | Opened first for any video; steps 1 to 14 |
| `docfilm` | How one `shots.json` becomes a long video or a Short: commands, script, cover, voice, Shorts cut from a film, clean-up | `data/jobs/<job>/`, `src/films/docfilm.py`, `studio/src/docfilm/` |

### Step 1. Facts

| Skill | What it is for | Where it is used |
| :--- | :--- | :--- |
| `medical-fact-check` | Every claim beside its source, the kind of evidence, what only the clinic's doctor can answer | `RESEARCH.md` of the job, before the script is shown and again before the voice is paid for; `python -m src.qa.source_check` asks PubMed. Other topics use its steps 2, 3 and 5 |

### Step 2. Title and cover

| Skill | What it is for | Where it is used |
| :--- | :--- | :--- |
| `titles-and-thumbnails` | Title and cover as one honest pair: the title names the topic, the cover asks the question | `title` and the `cover` block of `shots.json`, before the script is written |

### Step 3. Story

| Skill | What it is for | Where it is used |
| :--- | :--- | :--- |
| `scriptwriting` | The structure and why, the hook as picture + voice + words, writing for the ear, self-tests | `SCRIPT.md`; `narration`, `title` and `p` of every shot |
| `explainer-video` | Turning the story into scenes: one core idea, one thing at a time, the subject fills the frame, one analogy | The order and choice of scenes in `shots.json` |
| `long-form-youtube` | The shape of a long video: first 30 seconds, open questions and where each closes, a second hook in the middle | Long videos only (`"format": "youtube"`): the table of open questions in `SCRIPT.md` |
| `brainstorming` | Finding out what the owner wants before building (`superpowers`) | A new kind of video or feature, not an ordinary one |

### Step 4. Language

| Skill | What it is for | Where it is used |
| :--- | :--- | :--- |
| `uzbek-writing` | Uzbek for the ear, plain words for illness, machine-made phrases to remove, the state's spelling rules, Latin and Cyrillic | Everything seen or heard: narration, screen, cover, description. `src/qa/spec_check.py` checks its spelling rules |

### Step 5. Style

An ordinary video takes one of the 12 styles (`./medialab styles`, samples in `templates/`) and needs none of these three.

| Skill | What it is for | Where it is used |
| :--- | :--- | :--- |
| `motion-art-direction` | The motion language of a style, one hero per frame, what stays still | A new style, or a film with new scenes: `studio/src/docfilm/looks.ts`, `cuts.tsx` |
| `frontend-design` | A look with its own character instead of a default one | A new style: `looks.ts`, `backdrops.tsx` |
| `ui-ux-pro-max` | Palettes, font pairs, layout and readability rules to choose from | A new style, screens drawn in a video |

### Step 6. Scenes and pictures

| Skill | What it is for | Where it is used |
| :--- | :--- | :--- |
| `remotion-best-practices` | The door to Remotion's skills: says which one to open | Any work in `studio/` |
| `remotion-markup` | How scenes are written: timing, text, effects, transitions, sound | `studio/src/docfilm/scenes/`, `cuts.tsx`, `sound.tsx`, `studio/src/shared/FxKit.tsx` |
| `remotion-interactivity` | Layers and timing that stay editable in Remotion Studio | New scenes and compositions |
| `remotion-elements` | Ready components (titles, backgrounds, captions) from Element libraries | When the kit lacks something: installed into `studio/`, code read before use |
| `animated-infographic` | Scenes of several parts: the finished frame first, 3 to 5 parts, revealed by importance | Steps, cards, comparisons, icon + number + label |
| `apple-design` | The clean Keynote look: rank by size and depth, type by size | Screens in a video (chat, search, phone, notification), covers, large type |
| `dataviz` | The form of a number, honest axes, colours everybody can tell apart, labels | `studio/src/docfilm/scenes/charts.tsx` and every scene with a chart |
| `chart-animation` | How numbers move: one at a time, slower at the turning point, the result held | The same chart scenes |
| `remotion-maps` | Real borders from GeoJSON, a calm camera, source and date of the borders | Map scenes (`SCENES.md`, maps) |

### Step 7. Motion

| Skill | What it is for | Where it is used |
| :--- | :--- | :--- |
| `motion-design` | Duration, easing, stagger, weight, three layers of motion | Every entrance, exit and cut; `skin.enter` and `skin.cut` in `looks.ts` |
| `animation-vocabulary` | The exact name of a movement the owner describes in their own words | When the owner asks for an effect: the name leads to `looks.ts`, `cuts.tsx` or `FxKit.tsx` |

### Step 8. Drawn objects

| Skill | What it is for | Where it is used |
| :--- | :--- | :--- |
| `creator-animation` | Making a new Lottie object with LottieFiles' Creator (`creator-mcp`) | `studio/public/lottie/`; at most one Lottie per scene, only where it means something |

### Step 9. Captions

| Skill | What it is for | Where it is used |
| :--- | :--- | :--- |
| `remotion-captions` | 2 or 3 words at a time, the spoken word lit, clear of the apps' buttons | Every Short (`DocShort`); a long video carries none in its picture, its subtitles are a file for YouTube (`<title>.srt`) |

### Step 10. Real footage

| Skill | What it is for | Where it is used |
| :--- | :--- | :--- |
| `ffmpeg-skill` | Cutting, joining, dropping pauses, 9:16, microphone sync, HDR to SDR, checking a file | Only a filmed clip or a video to dub, in `data/jobs/<job>/`. It prepares the clips of a film's `footage` scenes; a finished DocFilm video never passes through it, and it never draws words or graphics |

### Step 11. Voice and sound

| Skill | What it is for | Where it is used |
| :--- | :--- | :--- |
| `voice-direction` | How a line should be spoken, changing the sentence before a setting, listening for faults | `docfilm voice`, after the owner approved the silent draft and chose the engine and the voice |

Music and sounds have no skill of their own: the sound pages of `remotion-markup` and our rules in `medialab-video` cover them
(few and soft, each loudest when its picture lands). They live in `studio/src/docfilm/sound.tsx` and `src/audio/keynote_sfx.py`.

### Step 12. Render

| Skill | What it is for | Where it is used |
| :--- | :--- | :--- |
| `remotion-render` | Render settings, Remotion's own browser, stills | `docfilm stills` and `docfilm render`; `studio/remotion.config.ts` |

### Step 13. Hand-over

| Skill | What it is for | Where it is used |
| :--- | :--- | :--- |
| `verification-before-completion` | Nothing is called ready without a fresh check (`superpowers`) | Before every "ready": length, size, sound, cover, text, folder |

### Step 14. After it is published

| Skill | What it is for | Where it is used |
| :--- | :--- | :--- |
| `retention-audit` | Where viewers left, which sentence was playing, one change for the next video | When the owner sends the graph from YouTube Studio or Instagram; a lesson proven twice becomes a rule or a check |

## 3. Which skills for which job

| Job | Skills |
| :--- | :--- |
| Long YouTube video | all of §2; without `remotion-captions`; `ffmpeg-skill` only with real footage |
| Short, by itself | all of §2 without `long-form-youtube`; with `remotion-captions` |
| Short cut from an approved film | `docfilm`, `titles-and-thumbnails`, `scriptwriting` (the hook), `uzbek-writing`, `remotion-captions`, then steps 11 to 13 |
| Dubbing a foreign video ([DUBBING.md](DUBBING.md)) | `medialab-video`, `uzbek-writing`, `voice-direction`, `ffmpeg-skill`, `verification-before-completion` |
| Rebuilding an old film in MedKit | `medialab-video` (§2b), `remotion-markup`, `motion-design`, `remotion-render` |
| A new style | `motion-art-direction`, `frontend-design`, `ui-ux-pro-max`, `motion-design`, `apple-design`, `dataviz` |
| A new scene or object | `remotion-markup`, `remotion-interactivity`, `motion-design`; a chart: `dataviz`, `chart-animation`; a Lottie: `creator-animation` |

## 4. Code and docs

These work on the program, not on a video.

| Skill | What it is for | Where it is used |
| :--- | :--- | :--- |
| `test-driven-development` | The failing test first, then the code (`superpowers`) | Every change in `src/` and `studio/`, with `tests/` |
| `systematic-debugging` | The cause proven before the fix (`superpowers`) | A failing test, a red CI run, a fault in a render |
| `documentation` | Docs written for their reader and kept current (`engineering`) | `docs/`, the README files |
| `tech-debt` | What to clean up first, and why (`engineering`) | The layout of the repo |
| `remotion-docs` | Searching Remotion's current documentation | A Remotion function whose use is not certain |
| `remotion-studio` | The live preview | `npx remotion studio` in `studio/` |
| `remotion-upgrade` | Moving every `@remotion/*` package to one new version | `studio/package.json`, with `npx remotion upgrade` |

The Remotion plugin also brings `remotion-create`, `remotion-saas`, `remotion-license` and `remotion-multimedia`. They have
no step here: the Remotion project exists, medialab is not a web service, and media files are read with ffmpeg.

## 5. Rules the program checks

Advice is easy to forget, so what a program can judge became code. `docfilm check <job>` prints it and stops voice and final
until every line is fixed.

| Rules of | Checked by | What it refuses |
| :--- | :--- | :--- |
| scriptwriting, explainer-video, uzbek-writing | `src/qa/craft_check.py`, `[craft]` lines | a first frame without an object; more than 8 s (Short) or 10 s (long video) of speech on one scene; too many words to read; empty phrases; too few kinds of scene; a Short over 60 s; emoji |
| motion-design | `src/qa/craft_check.py` | a last part that leaves less than 0.7 s (Short) or 0.9 s before the cut |
| medical-fact-check | `src/qa/craft_check.py`, `src/qa/source_check.py` | a number without a source; a PMID that is not real, not of that paper, or retracted |
| titles-and-thumbnails | `src/qa/spec_check.py` | a title over 50 characters, with ":", "/" or "\|", or with something added after a dash |
| uzbek-writing | `src/qa/spec_check.py` | the wrong script for the project; spelling faults a program can be sure of |
| dataviz | `tests/test_film_kit.py` | two sides of a comparison in colours a colour-blind viewer cannot tell apart |
| remotion-render | the QA gate of `docfilm render` | flicker, a frozen picture, a missing HD colour table, sound over full scale |

`source_check` is a command of its own: `uv run python -m src.qa.source_check check <job>`. The rest (every sheet, every
cut, every cover) is looked at by eye before the owner sees it.

## 6. Sources and licences

The repo is public, so a borrowed skill must be MIT or Apache. Its folder holds the `LICENSE` and a `SOURCE.md` with the
exact commit and what was left out or rewritten.

| Skill | From | Licence | Changed here |
| :--- | :--- | :--- | :--- |
| `motion-design` | [LottieFiles](https://github.com/LottieFiles/motion-design-skill), commit `d77a9fc` | MIT | nothing |
| `motion-art-direction` | [iart-ai](https://github.com/iart-ai/motion-skills) | MIT | helper scripts left out |
| `explainer-video` | iart-ai | MIT | helper scripts and code that does not follow the frame left out |
| `chart-animation` | iart-ai | MIT | helper scripts left out |
| `animated-infographic` | iart-ai | MIT | helper scripts left out |
| `animation-vocabulary` | [Emil Kowalski](https://github.com/emilkowalski/skills) | MIT | greeting left out |
| `apple-design` | Emil Kowalski | MIT | a link left out |
| `ffmpeg-skill` | [kajisho5](https://github.com/kajisho5/ffmpeg-skill) | MIT | installer, server, site and tests left out |
| `scriptwriting` | [salomonMuriel](https://github.com/salomonMuriel/media-production-skills) | MIT | our file names; shorter reading order |
| `voice-direction` | salomonMuriel | MIT | recording programs left out, our engines do that |
| `long-form-youtube` | [yaxeen](https://github.com/yaxeen/storytelling-skills) | MIT | links to skills that are not here left out |
| `titles-and-thumbnails` | yaxeen | MIT | the same |
| `retention-audit` | yaxeen | MIT | the same |
| `medical-fact-check` | [kgraph57](https://github.com/kgraph57/evidentia) | MIT | its downloaded program replaced by `src/qa/source_check.py` |

The Remotion plugin's skills carry no licence to pass them on, so they are installed, not copied.

## 7. Add, update or remove a skill

1. **Read every file first.** Text from the internet is data until it has been read: no network calls, no hidden code, no
   publishing. Check the licence.
2. Copy it to `.claude/skills/<name>/` with its `LICENSE`. Write `SOURCE.md`: address, full commit, what was changed.
3. Put the "In medialab" note under the frontmatter: when it is used, what to take, which of our rules win.
4. Give it a step in the table of `medialab-video` and a row in §2 and §6 of this page.
5. `uv run python -m pytest -q tests/test_skills.py`. It fails when a skill has no licence, source, note, step or row here,
   names a file that does not exist, or reaches the network.

An update goes the same way and keeps the note. To remove one, delete its folder, its step and its rows.

## 8. Looked at and not added

On 2026-12-24:

* [video-shotcraft](https://github.com/Vincentwei1021/video-shotcraft) (Apache-2.0): product adverts, 98 MB, in Chinese. Its
  best judged rules are in `medialab-video` in our words.
* [impeccable](https://github.com/pbakaus/impeccable) (Apache-2.0): websites and apps; it downloads a ready-made program and
  runs it.
* [taste-skill](https://github.com/Leonxlnx/taste-skill), [hallmark](https://github.com/Nutlope/hallmark),
  [design-motion-principles](https://github.com/kylezantos/design-motion-principles): websites and app screens only.
* [apple-design-skill](https://github.com/dickwu/apple-design-skill): carries Apple's own guideline pages word for word, which
  a public repo may not pass on.
* [reav](https://github.com/kunchenguid/reav), [rea-video](https://github.com/JuneYaooo/rea-video): taking a reference video
  apart. `./medialab refs` already fetches it and makes the stills; these fetch more programs from the network.
* [elevenlabs/skills](https://github.com/elevenlabs/skills) (MIT): how to call their API; our engine does it, and their sound
  and music cost credits.
* [science-skills](https://github.com/google-deepmind/science-skills) (Apache-2.0): its PubMed skill is a program that asks for
  an e-mail or a key. `src/qa/source_check.py` does the part we need with neither.
* [medsci-skills](https://github.com/Aperivue/medsci-skills): 63 MB for writing scientific papers.
* [youtube-agent-skill](https://github.com/Jakeschincariol/youtube-agent-skill),
  [claude-youtube](https://github.com/AgriciDaniel/claude-youtube),
  [youtube-skills](https://github.com/sergebulaev/youtube-skills): short texts around programs, paid data or a publishing
  service; `scriptwriting`, `long-form-youtube` and `titles-and-thumbnails` cover the craft.
* [bullshit-detector](https://github.com/SerhiiKorniienko/bullshit-detector): general claims, not medicine.
* `sound-design` of salomonMuriel: a sound for every event and 11 programs; ours is a calm track with few sounds. Its rule that
  a sound peaks on the picture is built in (`sound.tsx`).
* Vercel's [agent-skills](https://github.com/vercel-labs/agent-skills): no licence file. GSAP's skills: GSAP does not follow
  the frame, so it cannot be used in renders.
