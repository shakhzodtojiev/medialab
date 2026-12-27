# Templates

Two kinds of video, two folders that never mix: `youtube/` holds the long videos (1920x1080), `shorts/` the Shorts
(1080x1920). The same 12 styles are in both. Watch them, then name the style for a new video by its **unique name**
("make it in the dusk style"): chosen per video, by its topic, in every project.

The covers and the specs are in git, the sample videos are not: their links work on the computer where `build` (below)
made them.

| style | what it is for | its story | long | short | best for |
|---|---|---|---|---|---|
| **golden** | History of an idea or a method, then and now | Rentgen nuri qanday topilgan? | [long YouTube video](youtube/golden/golden.mp4) 1:38 | [Short](shorts/golden/golden.mp4) 0:35 | the history of a discovery or a method, old and modern ways compared, a flagship story |
| **lumen** | How something works, step by step | Buyrak qonni qanday tozalaydi? | [long YouTube video](youtube/lumen/lumen.mp4) 1:16 | [Short](shorts/lumen/lumen.mp4) 0:33 | how an organ or a device works, a process step by step, one clear number at a time |
| **notebook** | A popular rule checked against the facts | Kuniga 8 stakan suv shartmi? | [long YouTube video](youtube/notebook/notebook.mp4) 1:18 | [Short](shorts/notebook/notebook.mp4) 0:32 | advice and habits, food and water, is this popular rule true? |
| **atlas** | Places, bodies and changes shown on a plate | Orol dengizi nega qurigan? | [long YouTube video](youtube/atlas/atlas.mp4) 1:09 | [Short](shorts/atlas/atlas.mp4) 0:32 | maps and geography, anatomy, how something changed over the years |
| **editorial** | A story told by research and numbers | Inson umri qanday uzaydi? | [long YouTube video](youtube/editorial/editorial.mp4) 1:14 | [Short](shorts/editorial/editorial.mp4) 0:28 | research and statistics, people and society, news explained |
| **neon** | Security and technology, or a list counting to the worst | Eng xavfli 3 ta parol xatosi | [long YouTube video](youtube/neon/neon.mp4) 1:08 | [Short](shorts/neon/neon.mp4) 0:29 | technology and passwords, a top three, settings and steps on a screen |
| **paper** | A myth, the experiment, the answer | Barmoq qirsillatish zararlimi? | [long YouTube video](youtube/paper/paper.mp4) 1:02 | [Short](shorts/paper/paper.mp4) 0:25 | myth or fact, experiments, curious everyday questions |
| **messenger** | A conversation that shows the problem and the way out | Yutuq xabari nega xavfli? | [long YouTube video](youtube/messenger/messenger.mp4) 1:05 | [Short](shorts/messenger/messenger.mp4) 0:31 | fraud and safety on the phone, questions and answers, what to write, what not to write |
| **dusk** | One day or one night, hour by hour | Tunda tanangizda nima bo‘ladi? | [long YouTube video](youtube/dusk/dusk.mp4) 1:02 | [Short](shorts/dusk/dusk.mp4) 0:28 | sleep and the body clock, a day hour by hour, quiet, calming topics |
| **hazard** | Mistakes and how to avoid them | Bosim o‘lchashdagi 5 ta xato | [long YouTube video](youtube/hazard/hazard.mp4) 1:03 | [Short](shorts/hazard/hazard.mp4) 0:27 | mistakes to avoid, safety rules, before and after a correction |
| **arena** | Two sides, round by round, and a verdict | Choy yoki qahva? | [long YouTube video](youtube/arena/arena.mp4) 0:55 | [Short](shorts/arena/arena.mp4) 0:22 | A or B, comparing two methods or products, rounds with a score |
| **confetti** | A quiz the viewer answers | Tanangizni bilasizmi? | [long YouTube video](youtube/confetti/confetti.mp4) 1:05 | [Short](shorts/confetti/confetti.mp4) 0:22 | quizzes, test yourself, facts for the whole family |

## A new video from a template

Each folder holds the sample (`<style>.mp4`, local), its cover (`<style>.jpg`) and `<style>.json`: the complete spec it is
made from, with real facts and their sources. Copy that JSON to `data/jobs/<job>/shots.json`, give it the job's name, the
project and the new story; `./medialab styles <style>` prints the commands. Every scene: `studio/src/docfilm/SCENES.md`.

Where to see a scene in use:

| scene | templates |
|---|---|
| `bars` | neon, hazard |
| `big` | golden, lumen, editorial, neon |
| `callouts` | golden, lumen, hazard |
| `chat` | messenger |
| `clock` | dusk |
| `columns` | lumen, notebook, atlas, messenger |
| `crack` | neon |
| `duel` | arena |
| `epochs` | golden |
| `grid` | lumen, notebook, messenger, dusk |
| `line` | atlas, editorial |
| `map` | atlas |
| `mistake` | neon, hazard |
| `myth` | notebook, editorial, paper |
| `open` | golden, lumen, notebook, atlas |
| `outro` | golden, lumen, notebook, atlas |
| `part` | golden, notebook, atlas, editorial |
| `people` | notebook, editorial, paper |
| `picture` | golden, paper, dusk |
| `quiz` | confetti |
| `recap` | golden, lumen, notebook, atlas |
| `say` | golden, lumen, paper, arena |
| `score` | arena |
| `share` | lumen, messenger, confetti |
| `steps` | neon, messenger, hazard |
| `study` | notebook, editorial, paper, dusk |
| `versus` | golden, paper, notebook |

## Covers and looks

| style | long | short | look |
|---|---|---|---|
| **golden** | ![golden](youtube/golden/golden.jpg) | ![golden](shorts/golden/golden.jpg) | Warm black with polished gold for the past, ivory with rich gold for today; round, heavy Nunito titles, gold-lit key words, a slowly turning gold rim, soft dissolves |
| **lumen** | ![lumen](youtube/lumen/lumen.jpg) | ![lumen](shorts/lumen/lumen.jpg) | Graphite turning to white like an Apple keynote; Inter, one blue accent, soft light pools; words rise out of a mask, scenes push |
| **notebook** | ![notebook](youtube/notebook/notebook.jpg) | ![notebook](shorts/notebook/notebook.jpg) | Aged paper turning to a clean page; heavy, friendly titles, highlighter key words, taped cards, a red margin; lines draw themselves, pages turn |
| **atlas** | ![atlas](youtube/atlas/atlas.jpg) | ![atlas](shorts/atlas/atlas.jpg) | Deep navy turning to a pale plate with contour lines, ruler ticks and crop marks; Golos capitals, bracketed key words; the lens opens on the next scene |
| **editorial** | ![editorial](youtube/editorial/editorial.jpg) | ![editorial](shorts/editorial/editorial.jpg) | Black print turning to newsprint; heavy Golos headlines, red rules, halftone corners; columns fold from scene to scene |
| **neon** | ![neon](youtube/neon/neon.jpg) | ![neon](shorts/neon/neon.jpg) | Deep indigo turning to violet, a calm dot matrix, Onest with a cyan-violet gradient, typed titles, window-like cards; tiles change the scene (no glow) |
| **paper** | ![paper](youtube/paper/paper.jpg) | ![paper](shorts/paper/paper.jpg) | Layers of cut paper in teal turning to cream; Montserrat, yellow paper strips, cards that drop in and settle, sheets that slide over |
| **messenger** | ![messenger](youtube/messenger/messenger.jpg) | ![messenger](shorts/messenger/messenger.jpg) | Chat wallpaper from dark to pastel, message bubbles, typing dots, blue pills, Inter; scenes swipe up like a chat |
| **dusk** | ![dusk](youtube/dusk/dusk.jpg) | ![dusk](shorts/dusk/dusk.jpg) | A sky that follows the hour: sunset, stars, the moon on its path, dawn over a small town; Golos, warm key words, frosted cards, slow drifting cuts |
| **hazard** | ![hazard](youtube/hazard/hazard.jpg) | ![hazard](shorts/hazard/hazard.jpg) | Near-black turning to safety yellow, warning tape along the edges, Oswald capitals, sign-shaped cards; titles stamp in, stripes wipe the scene |
| **arena** | ![arena](youtube/arena/arena.jpg) | ![arena](shorts/arena/arena.jpg) | A blue and an orange corner with a diagonal that moves to whoever is ahead; Exo 2 italic, slanted cards, a score board; halves slide past each other |
| **confetti** | ![confetti](youtube/confetti/confetti.jpg) | ![confetti](shorts/confetti/confetti.jpg) | A new bright colour for every question with big soft shapes; Nunito, white answer cards, a short countdown, light confetti; a growing circle opens the next question |

## Rebuild

```bash
uv run python -m src.films.templates build                              # every sample, both formats
uv run python -m src.films.templates build --only atlas --kind shorts   # one of them
uv run python -m src.films.templates index                              # this page
```

Samples have no voice (no credits): the timing is estimated from the narration, the style's own music and sounds play.
A new style gets both of its templates the day it is added (`tests/test_templates.py`).
