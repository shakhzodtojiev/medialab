# Scenes

A video is a list of shots; one spoken sentence = one shot = one scene. A shot's `kind` is a **scene** of this page (it
fills the frame, title included) or an **object** of [CATALOG.md](CATALOG.md) (a drawing that stands under the shot's
title). Every scene works in all 12 styles, in a YouTube video (1920 x 1080) and in a Short (1080 x 1920); the same shot
is laid out again for each. The worked examples are the specs in `templates/youtube/<style>/` and `templates/shorts/<style>/`.

```json
{"id": "dengiz", "chapter": "qurish", "era": "archive", "kind": "line", "title": "Suv yuzasi *88 foizga* kamaydi",
 "p": {"points": [[1960, 67.5], [1987, 40.5], [2009, 8.4]], "min": 0, "max": 80, "unit": "ming km²"},
 "narration": "Yigirma yetti yilda suv yuzasining qirq foizi yo'qoldi."}
```

- `title`: at most two lines; `*key words*` get the style's marker, colour or box. Numbers are digits on the screen and
  words in `narration` (always Latin with `'`; the screen follows the project's script).
- Every list may have `at`: `[0.1, 0.4, 0.7]` = when each item enters, as a share of the scene (default: spread evenly
  while the sentence is spoken). Put it where the voice says the item.
- `docfilm check` reads the table below: a parameter or a field that is not in it is stopped before the render. A new
  parameter of a scene therefore goes into the table too.
- `kicker` is a line of small type above the title, `note` a line of small type below the picture, in the scenes whose row
  names them.
- Other keys of a shot: `era` `archive` (the style's dark or old page) | `modern`; `hour` 0..24 (the sky of **dusk**);
  `side` `"a"` | `"b"` | `"both"` (which half of **arena** speaks); `cut` (`true`: the style's own cut into this
  shot, `false`: a quiet one; without it the kit decides, see below); `sfx` `[{"at": 0.3, "s": "tap"}]` (sounds of a catalogue object; scenes have their own); `zoom`, `dx`, `dy` (a
  catalogue object in a Short: 1.1 by default, wide ones need 0.65-0.9); `hold` (seconds the picture stays after its
  sentence: real footage or a drawing worth a longer look).

## Scenes

| kind | what the viewer sees | `p` |
|---|---|---|
| open | the hook: a question in huge type beside one illustration, complete in the first frame | `kicker`, `art`, `note` |
| part | a chapter begins: its number and name | `num`, `note` |
| big | one number counts up in huge type | `n`, `from`, `d` (decimals), `pre`, `unit`, `label`, `sec` (1.2), `art` |
| say | one strong sentence with an icon | `icon`, `tone` accent / alt / good / bad, `by`, `note` |
| myth | a wrong belief is crossed out, the fact takes its place | `kicker`, `myth`, `fact`, `labels[2]`, `turn` (0.42) |
| study | a study as a paper: where, when, how many took part, what came out | `kicker`, `icon`, `where`, `year`, `n`, `nUnit`, `dots` (people drawn), `result`, `art`, `facts[[number, text]]` (≤ 3) |
| chat | a conversation on a phone | `name`, `status`, `icon`, `color`, `msgs[{t, me, time, link, bad}]` |
| quiz | a question, a timer, the right answer | `kicker`, `options[]` (≤ 4), `right` (index), `reveal` (0.6), `fact` |
| recap | what to remember, ticked one by one | `kicker`, `items["…" or {t, icon, tone}]` (≤ 4) |
| outro | the last thought and one question for the comments | `icon`, `tone`, `ask` |
| bars | horizontal bars | `kicker`, `items[{label, v, text, hi}]`, `unit`, `max`, `log`, `d`, `labelW`, `note` |
| columns | standing columns, `jump` shows how many times more | `kicker`, `items[{label, v, text, hi}]`, `unit`, `max`, `d`, `jump`, `note` |
| line | a value over time | `kicker`, `points[[x, y]]`, `x0`, `x1`, `min`, `max`, `step`, `smooth`, `area`, `unit`, `d`, `yd`, `xt[]`, `yt[]`, `marks[{x, t, up, c: bad / good}]` |
| share | a ring filling to a share | `kicker`, `v`, `unit`, `d`, `label`, `rest`, `at` (0.1: when the number is said) |
| people | groups of people, some of them marked | `kicker`, `groups[{label, total, mark, text, good}]`, `note` |
| epochs | years on a road | `kicker`, `items[{year, t, icon, hi}]` |
| versus | two sides compared row by row | `kicker`, `a`, `b` (names), `rows[{label, a, b, win: a / b / both}]` (both: alike, neither side is lit) |
| grid | cards of facts | `kicker`, `items[{icon, n, t, tone}]` (≤ 6) |
| steps | what to do, step by step | `kicker`, `items[{icon, t, d}]` (≤ 5), `note` |
| duel | two rivals and their numbers, the better one wins | `kicker`, `a`, `b` `{name, v or text, note, art, icon}`, `unit`, `pre`, `d`, `win` a / b, `reveal` (0.62) |
| score | rounds of a match, the points add up | `kicker`, `a`, `b`, `rounds[{t, win: a / b / both}]` |
| crack | passwords and how long each one holds | `kicker`, `items[{pw, note, text, tone: bad / mid / good}]` |
| picture | one illustration fills the scene | `art`, `keep` (below), `note` |
| callouts | an illustration with named parts | `kicker`, `art`, `parts[{t, d, x, y}]` (x, y in % of the drawing) |
| swap | before and after under a moving slider | `kicker`, `a`, `b` `{art, label, bg}`, `from` (0.26) |
| mistake | a mistake with its number, what it costs, what is right | `num`, `art`, `text`, `unit`, `right` |
| map | a map of a real place (below) | `geo`, `view`, `to`, `layers[]`, `tags[]`, `places[]`, `big{n, from, unit, d, label, at}` |
| footage | real filmed footage on one side, its edge melting into the page; words and a drawing on the other (below) | `kicker`, `clip`, `from`, `rate` (1), `x`, `y` (50, 50), `zoom` (1), `wide`, `full`, `wall`, `down`, `tagX` (Shorts), `side` left / right, `art`, `keep`, `items[{icon, t, tone}]`, `tag`, `marks[{t, keys, to}]`, `view{marks, name, clip, from, rate}`, `note` |
| clock | the hours of a day | `hour`, `from`, `sleep[2]` (23, 7), `label`, `note`, `marks[{h, icon}]` |

### Footage

`"clip": "jobs/<job>/<file>.mp4"` is a file of `studio/public` (30 fps, SDR, bt709; never committed, patients blurred first
with `src/media/privacy_blur.py`). `from` is the second it starts at; the next shot of the same clip without a `from` runs
on without a cut. `x`, `y` (in %) say which part of the picture stays when it is cropped, `zoom` 1.3 goes nearer, `wide`
gives the footage two thirds of the frame. The footage stays where it is while words and drawing change; `keep` leaves the
drawing standing too (below, "A drawing that stands"). Before a scene without footage it goes away with the old words, because the
next title often stands in its place. `tag` is a small caption on the footage. A clip too short for its sentences stops the render. `rate` below 1 slows it: each filmed picture melts into the next one, so nothing stutters. Leave
it at 1 wherever the clip is long enough; slow the moment worth seeing down to 0.6 or less. Under about 0.5, or where something
moves fast, a moving thing shows twice: make a slow clip of that moment (the pictures in between are drawn from its motion) and
play it at rate 1: `uv run python -m src.media.slow_motion studio/public/jobs/<job>/<clip>.mp4 <from> <to> <seconds> <name>`. `to` ends
before a cut or a change of the phone's lens; look at every picture of it. Marks and `view` go by the new clip's seconds.

`full` (Shorts only): a clip filmed upright fills the whole frame, title and captions stand on it, nothing is drawn;
two such pictures melt into one another in every style, the last one into the clinic's card (no strips, sheets or lines run over them); for a
Short made of real pictures alone (then the style's own drawings, such as the dusk sky's moon and town, stay away too; so
they do behind a cover's `photo`). With `view` the round picture stands large in the middle, the room behind it darker.
A person filmed before a bright wall: `"wall": "#f2f4ef"` (the wall's own colour, measured above their heads) with the shot's
`"era": "modern"`. The wall goes on above the clip, which begins `down` px lower (250), and the face stays free under the title.
The words are dark and nothing is shaded; in a style whose words stay light by day (dusk) the wall gets the shade of the other clips. `tagX` (50): where `who` stands, in % of the width: under the one who speaks.

`marks` name what the viewer should see on the footage: a ring with a word that follows the thing. `keys`:
`[[second of the clip, x %, y %, radius %], …]` of the clip's picture (not of the cropped one), read off its frames every half
second or so; it is there from the first key to the last. `to`: the side its name stands on (right). One mark at a time.

`"view": true` (or `{"marks": […]}`, in % of the round picture) stands in the place of the drawing: the endoscope's round
picture on the operating room's screen, taken out of the same clip, large and still, in step with the footage. First
`uv run python -m src.media.screen_view studio/public/jobs/<job>/<clip>.mp4` finds it in every frame (`<clip>.view.json`). With a `clip`
(and `from`, `rate`) of its own it shows another screen than the footage: the camera's picture beside the ultrasound's; `name`
says which one it is.

**The filmed person speaks.** A shot with `"live": {"from": 24.1, "to": 33.2}` (seconds of its clip) and `"who": "Shifokor"` is
said by the person in the clip: `narration` holds their very words, lips and words stay together, nothing is voiced or paid.
The footage names them (a microphone and `who`, before the `tag`) when they begin to speak, for at least four seconds. Say in the
first title who speaks too («Shifokor bemor haqida»): a doctor in his own clothes is taken for the patient.
Over a drawing give the clip in `live` too: `{"clip": "jobs/<job>/<file>.mp4", "from": …, "to": …}`. Two such sentences in a row keep
the person's own pause.

## Illustrations

`"art": "ship"` or `"art": {"kind": "glasses", "p": {"n": 8}, "s": 1.1, "x": 0, "y": 0}` (`s` size, `x` `y` shift in px).
A catalogue object works as `art` too (`{"kind": "urinaryTract", "p": {…}}`). Covers use the same names.

**A drawing that stands.** `"keep": true` in the `p` of a `picture` or `footage` shot whose neighbour before it shows the same
drawing in the same place: at the cut only the words leave and come, the drawing goes on (its camera, its sway, its state)
instead of fading out and in again. Use it wherever two or more shots in a row tell one thing about one drawing; that is how an
explanation stays a film and does not become slides. `bladderStone` goes on from the stage it was in, `laserReach` lets the old
places grow dim, `laserOut` and `tubeBag` take up what the shot before left; a name both shots give stays, the others leave
with the words. `docfilm check` stops a `keep` where nothing stands (another drawing, size, side, chapter or page).

| art | what is drawn | `p` |
|---|---|---|
| xrayHand | the bones of a hand on a glass plate | `scan` |
| crookes | the glass tube of 1895 and its light | `on`, `bare` |
| kidney | a cut kidney | |
| nephron | one filter of the kidney | |
| glasses | glasses of water filling | `n`, `cols`, `fill`, `grow` |
| ship | a ship standing on dry sand | |
| joint | a finger joint and its bubble | `pull` |
| palm | an open hand cut out of paper | `skin`, `flip`, `sleeve`, `quiet` |
| bpSeat | a person whose blood pressure is measured | `err` talk / legs / arm / cloth / back / bladder, `plus` |
| sleeper | a sleeping person | |
| brainWash | brain tissue through a lens, washed in sleep | |
| newspaper | a front page | `name`, `date`, `right`, `head`, `size`, `big`, `unit` |
| lock | a padlock | `open`, `dots` |
| phoneMsg | a phone with a message | `name`, `sub`, `head`, `lines[]`, `cta` |
| piyola | a cup of green tea | |
| coffeeCup | a cup of coffee | |
| cups | tea against coffee on one table | `ask` |
| skeleton | a thinking skeleton | `ask` |
| bottles | big water bottles filling one after another | `n`, `cols`, `text` |
| dots | a field of dots, some lit | `n`, `hi`, `note` |
| persons | people filling a field | `n`, `note` (whom one figure stands for) |
| dial | a stopwatch or a clock face running to a value | `v`, `max` 60 / 12, `unit`, `watch` |
| clockRun | a wall clock whose hands run from one time of the day to another: the minute hand's first round is marked pale, what goes over it strong; the running time stands below | `from`, `to` ("14:44", "15:59") |
| journal | a page of a scientific journal | `name` |
| login | a sign-in form | `pw`, `level` 1..3, `need`, `tag` |
| cardOut | a bank card and the notes leaving it | `name`, `cur` |
| stature | one person in the morning and in the evening | `text`, `a`, `b` |
| ureterStone | kidney, ureter and bladder: a stone gets stuck and is removed through the natural way | `stage` flow / stuck / swell / still / bladder / opening / reach / laser / grains / stent / stentin / catheter / clear, `inKidney` (stones in the kidney too), `labels{kidney, ureter, width, bladder, stone, stent, catheter}` |
| scopeView | the round picture the surgeon sees in the ureter | `stage` way / stone / fibre / laser / basket, `labels{stone, fibre, basket}` |
| ureteroscope | the instrument and its tip enlarged | `labels{eye, light, channel}`, `water`, `keep` |
| tablePatient | a covered patient on the table, legs in holders | `numb`, `band`, `labels{awake, numb, holder, band}` |
| duplexKidney | a kidney cut open beside the skin of the side, its hollow single or doubled: stones are removed through a small hole | `stage` where / parts / double / twin / scan / puncture / tube / rigid / pullone / blocked / flex / basket / pulltwo / look / drain / clear, `numbers`, `skin` (false: without it), `labels{kidney, first, second, tube, probe, drain}` |
| twoScopes | the straight scope and the one whose tip bends | `only` flex, `labels{rigid, flex}` |
| staghornKidney | a kidney cut open, its hollow filled by a stone with arms, and the stone's removal from below left through a small hole | `stage` clean / grow / full / needle / sheath / scope / laser / wash / contrast / tube / clear, `skin` (the skin of the back; by itself only where an instrument goes through it), `labels{kidney, cup, stone, pelvis, ureter, way}` |
| stoneRuler | the same stone lying on a ruler, below it the ureter to the same scale | `cm` (4.5), `ureterAt` (0.4), `labels{stone, ureter}` |
| coral | a branch of sea coral under water | |
| pronePatient | a covered patient lying face down, the X-ray device around the table | `ray`, `labels{head, back, xray}` |
| prostateCut | the prostate cut open from the front, the bladder above it, and an adenoma's removal through a thin instrument | `stage` healthy / grow / full / enter / cut / cutboth / lift / morcel / open / catheter / healed, `labels{bladder, prostate, lobe, shell, urethra, scope, catheter, balloon}` |
| prostateWhere | a mannequin in shorts, the camera goes nearer to the bladder and the prostate | `at` (0.3: when it goes), `zoom`, `stage`, `labels{bladder, prostate, urethra}` |
| tubeBag | the same mannequin with a tube above the pubic bone: the prostate has closed the way, the urine runs into a bag on the thigh | `at` (0.1: when the tube comes), `from`, `to` (0.06, 0.5: how full the bag is), `labels{tube, bag}` |
| waistDown | the same mannequin from behind: an injection in the lower back, from there down no pain | `at` (0.3), `labels{back, numb}` |
| walnut | the kernel comes out of a walnut, the shell stays | `at` (0.18), `labels{shell, kernel}` (a word, or two lines) |
| threeEnds | round instruments and a pencil seen from the end, to one scale | `items[{d (mm), t, text, pencil, hi}]`, `at[]` |
| laserCart | a surgical laser on wheels: its light leaves by a thin fibre, whose end is enlarged | `labels{weight, fibre}` (a word, or two lines), `at[2]` (0.06, 0.52), `alone` (the machine by itself), `pump` (0..1: when it begins to draw tissue off) |
| laserDepth | a laser fibre under water above tissue: how deep its light and its warmth go | `labels{light, warm, fibre, water}`, `at[2]` (0.3, 0.62) |
| laserBeat | the flashes of one second, lit one after another round a dial | `n` (40), `from`, `to`, `labels{unit, time}` |
| laserReach | kidneys, ureters, bladder, prostate and urethra, and the places a laser's fibre reaches | `items[{at: kidney / ureter / bladder / neck / prostate / urethra, t, from}]`, `was[]` (places told in the shots before) |
| laserOut | the freed tissue afloat in the bladder, then above its way out, which is much narrower; with `take` the remover comes up that way and carries the tissue off in small pieces | `labels{piece, way, tool}` (`piece`: a word, or two lines), `at[2]` (0.08, 0.5), `take[2]` (from, to: the tissue grows smaller) |
| orangeCut | an orange cut across, its peel the prostate's shell, its inside the adenoma: a wire loop scrapes the inside out in pieces and a part stays (TURP), a laser fibre goes round and the inside comes out whole (HoLEP), or both results side by side | `way` whole / scrape / peel / pair, `from`, `to` (0.08, 0.82: when the work is done), `labels{peel, flesh}` or, for a pair, `labels{left, right}` (a word, or two lines), `at` (whole, scrape: `[0.4, 0.7]`, when the names come; pair: 0.4, when the right one comes) |
| bladderStone | the bladder cut open above an enlarged prostate: urine that stays, salts that settle, the stone, its removal, the same again while the way is narrow; the way pressed shut; a tube through the belly's skin and its bag, and the tube out again; the laser that frees the adenoma, its pieces taken out, the open way | `stage` still / rest / grains / grow / form / stone / out / empty / again / shut / tube / bag / untube / laser / lift / take / open / free, `from`, `to` (its share of the scene), `tubed` (this patient has the tube already), `labels{bladder, rest, stone, gland, tube, bag}`, `at` (when they come) |
| kettle | a kettle cut open: the water boils down and is filled up again, the white crust on its bottom grows | `times` (3), `from`, `to` (0.04, 1: the crust), `at` (0.45: its name), `labels{water, crust}` |
| glandScale | a balance: healthy glands land on one side one after another until they weigh as much as the one with an adenoma on the other | `n` (5, at most 5), `each`, `big` ("20 г", "105 г"), `labels{left, right}`, `at[]` |
| guideMan | the man a patient's guide speaks to, past sixty, his head above the picture's edge: awake on the edge of his bed at night, or by the window in the morning with a cup of tea | `mood` tired / calm, `time` ("03:10") |
| careRoad | a patient's whole way with six stations (sign, doctor, tests, treatment, operation, home); he goes from one to another, what lies behind him is lit | `from`, `at` (0..5), `all` (the whole way lit, without him), `names[6]` |
| voidDiary | the bladder diary: a page filled row by row, the night rows marked | `rows[[time, drunk, came, night]]`, `labels{title, days[3], time, drunk, came, example}` |
| askSheet | the questions for the doctor on one sheet, numbered; those not said yet are empty lines | `items[]` (a question, or its two lines), `n` (5), `from`, `to` (how many stand at the start and at the end), `at[]` |
| visit | the man and a doctor at a desk: a question, an answer (one of them left out: the other stands alone) | `q`, `a` (lines), `at[2]` (0.06, 0.42) |
| scanRest | the ultrasound's screen: a full bladder, then what stays in it, measured; the prostate below | `labels{rest, gland}` |
| flowCurve | the paper of the flow test: a high short hill, and a low long one when the way is narrow | `at` (0.48: the second), `labels{free, tight, speed, time}` (a word, or two lines) |
| glandPair | a large gland whose way is open beside a small one that shuts it | `at` (0.42: the second), `labels{big, small}` (two lines) |
| curve | a curve that draws itself | `pts[[x, y]]`, `xt[]`, `mark{x, t}`, `icon` |

A new illustration = a component in `scenes/art_data.tsx` (or its own file) on an 800 x 800 field, colours from the
style's palette (`pal`), registered in `ARTS…`, plus a row here (`tests/test_film_kit.py` compares the two).

## Icons

Lucide icons under these names (`scenes/icons.tsx`), in scenes and before the answer on a cover; catalogue objects have their own sets.

`activity` `alert` `apple` `award` `baby` `bank` `bed` `bone` `book` `brain` `calendar` `call` `camera` `card` `check`
`clock` `coffee` `cross` `cup` `dna` `doctor` `down` `drop` `drops` `ear` `eye` `file` `fish` `flame` `flask` `food`
`gift` `globe` `hand` `handshake` `hat` `heart` `home` `idea` `key` `leaf` `link` `lock` `message` `mic` `microscope` `milk`
`money` `moon` `mountain` `mute` `news` `phone` `pill` `pin` `pressure` `question` `quote` `radio` `ruler` `safe`
`scale` `search` `shield` `ship` `shirt` `skull` `smartphone` `soup` `spark` `sport` `star` `steps` `sun` `sunrise`
`syringe` `talk` `temperature` `timer` `trophy` `up` `user` `users` `video` `water` `waves` `wheat` `wind` `zap`

## Maps

`studio/public/geo/<geo>.json` holds real shapes in degrees, so a map is exact, needs no key and renders without the
internet:

```json
{"view": [57.2, 43, 62.9, 47.2],
 "shapes": {"sea1960": {"type": "area", "rings": [[[58.1, 45.2], [58.3, 45.4]]]}, "amu": {"type": "line", "rings": []}},
 "places": [{"t": "Mo‘ynoq", "at": [59.02, 43.77]}]}
```

- `view` `[west, south, east, north]` of the frame; `to` moves the camera there during the scene.
- `layers[{id, c, at, out, w, o, dash}]`: shapes from the bottom up; `c` water / dry / land / accent / alt / red / green /
  line, `at` when it draws in, `out` when it fades, `w` line width (an area with `w` is an outline).
- `tags[{t, at: [lon, lat], from, c: "ink", size}]`: names on the map; `places[]`: pins of the file's places.
- Shapes come from [Natural Earth](https://www.naturalearthdata.com/) (public domain; its name goes into the video's
  sources), cut to the area and simplified. `aral` is there: sea1960, south, north, amu, syr, dam, uz, kz, tm.

## What the engine does by itself

- **Style** (`looks.ts`, `theme.ts`, `backdrops.tsx`, `scenery.ts`): typefaces, colours, page, title mark, cards, motion,
  and the scenery that changes with the story (dusk's hour, arena's sides, confetti's colours).
- **Cuts** (`cuts.tsx`): each style's own cut, with its sound, where the chapter changes and where the page turns from dark to
  light (`era`), quiet ones between other shots; consecutive shots of one catalogue object, or with `keep`, leave the drawing
  on the stage.
- **Sound** (`sound.tsx`): every scene names its few sounds; the style's track runs below and gives way to the voice.
- **Captions** (Shorts): two or three words a page in the project's script, the spoken word lit.
- **Checks** (`docfilm check`): unknown names, script, titles, and the craft rules of `src/qa/craft_check.py`.
