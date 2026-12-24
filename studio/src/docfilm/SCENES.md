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
- `kicker` is a line of small type above the title, `note` a line of small type below the picture.
- Other keys of a shot: `era` `archive` (the style's dark or old page) | `modern`; `hour` 0..24 (the sky of **dusk**);
  `side` `"a"` | `"b"` | `"both"` (which half of **arena** speaks); `cut` (`true`: the style's own cut into this
  shot, `false`: a quiet one; without it the kit decides, see below); `sfx` `[{"at": 0.3, "s": "tap"}]` (sounds of a catalogue object; scenes have their own); `zoom`, `dx`, `dy` (a
  catalogue object in a Short: 1.1 by default, wide ones need 0.65-0.9).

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
| recap | what to remember, ticked one by one | `items["…" or {t, icon, tone}]` (≤ 4) |
| outro | the last thought and one question for the comments | `icon`, `tone`, `ask` |
| bars | horizontal bars | `items[{label, v, text, hi}]`, `unit`, `max`, `log`, `d`, `labelW`, `note` |
| columns | standing columns, `jump` shows how many times more | `items[{label, v, text, hi}]`, `unit`, `max`, `d`, `jump`, `note` |
| line | a value over time | `points[[x, y]]`, `x0`, `x1`, `min`, `max`, `step`, `smooth`, `area`, `unit`, `d`, `yd`, `xt[]`, `yt[]`, `marks[{x, t, up, c: bad / good}]` |
| share | a ring filling to a share | `v`, `unit`, `d`, `label`, `rest` |
| people | groups of people, some of them marked | `groups[{label, total, mark, text, good}]` |
| epochs | years on a road | `items[{year, t, icon, hi}]` |
| versus | two sides compared row by row | `a`, `b` (names), `rows[{label, a, b, win: a / b}]` |
| grid | cards of facts | `items[{icon, n, t, tone}]` (≤ 6) |
| steps | what to do, step by step | `items[{icon, t, d}]` (≤ 5) |
| duel | two rivals and their numbers, the better one wins | `a`, `b` `{name, v or text, note, art, icon}`, `unit`, `pre`, `d`, `win` a / b, `reveal` (0.62) |
| score | rounds of a match, the points add up | `a`, `b`, `rounds[{t, win: a / b / both}]` |
| crack | passwords and how long each one holds | `items[{pw, note, text, tone: bad / mid / good}]` |
| picture | one illustration fills the scene | `art`, `note` |
| callouts | an illustration with named parts | `art`, `parts[{t, d, x, y}]` (x, y in % of the drawing) |
| swap | before and after under a moving slider | `a`, `b` `{art, label, bg}`, `from` (0.26) |
| mistake | a mistake with its number, what it costs, what is right | `num`, `art`, `text`, `unit`, `right` |
| map | a map of a real place (below) | `geo`, `view`, `to`, `layers[]`, `tags[]`, `places[]`, `big{n, from, unit, d, label, at}` |
| clock | the hours of a day | `hour`, `from`, `sleep[2]` (23, 7), `label`, `note`, `marks[{h, icon}]` |

## Illustrations

`"art": "ship"` or `"art": {"kind": "glasses", "p": {"n": 8}, "s": 1.1, "x": 0, "y": 0}` (`s` size, `x` `y` shift in px).
A catalogue object works as `art` too (`{"kind": "urinaryTract", "p": {…}}`). Covers use the same names.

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
| journal | a page of a scientific journal | `name` |
| login | a sign-in form | `pw`, `level` 1..3, `need`, `tag` |
| cardOut | a bank card and the notes leaving it | `name`, `cur` |
| stature | one person in the morning and in the evening | `text`, `a`, `b` |
| curve | a curve that draws itself | `pts[[x, y]]`, `xt[]`, `mark{x, t}`, `icon` |

A new illustration = a component in `scenes/art_data.tsx` (or its own file) on an 800 x 800 field, colours from the
style's palette (`pal`), registered in `ARTS…`, plus a row here (`tests/test_film_kit.py` compares the two).

## Icons

Lucide icons under these names (`scenes/icons.tsx`), only in scenes; catalogue objects have their own sets.

`activity` `alert` `apple` `award` `baby` `bank` `bed` `bone` `book` `brain` `calendar` `call` `camera` `card` `check`
`clock` `coffee` `cross` `cup` `dna` `doctor` `down` `drop` `drops` `ear` `eye` `file` `fish` `flame` `flask` `food`
`gift` `globe` `hand` `handshake` `hat` `heart` `home` `idea` `key` `leaf` `link` `lock` `message` `microscope` `milk`
`money` `moon` `mountain` `mute` `news` `phone` `pill` `pin` `pressure` `question` `quote` `radio` `ruler` `safe`
`scale` `search` `shield` `ship` `shirt` `skull` `smartphone` `soup` `spark` `sport` `star` `steps` `sun` `sunrise`
`syringe` `talk` `temperature` `timer` `trophy` `up` `user` `users` `water` `waves` `wheat` `wind` `zap`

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
  light (`era`), quiet ones between other shots; consecutive shots of one catalogue object keep it on the stage.
- **Sound** (`sound.tsx`): every scene names its few sounds; the style's track runs below and gives way to the voice.
- **Captions** (Shorts): two or three words a page in the project's script, the spoken word lit.
- **Checks** (`docfilm check`): unknown names, script, titles, and the craft rules of `src/qa/craft_check.py`.
