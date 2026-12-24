# DocFilm object catalogue

Objects: drawings that stand under the shot's title. Whole scenes (hooks, charts, chats, maps, quizzes, steps) are in
[SCENES.md](SCENES.md): look there first, they lay themselves out in both formats. Read these two pages, not the TSX, when
writing a video's `shots.json`. One shot = one spoken sentence = one `kind`.
Stage 1600 × 700 under the headline; in a Short the stage is scaled (`zoom`, `dx`, `dy`). Labels default to the first film
(prostate, old vs modern surgery); pass params to change them.
Text: on screen in the project's script (`"project"` in shots.json, see `projects/README.md`). In a Latin project the
Cyrillic default labels turn Latin by themselves (`T`/`Text3D`; raw `<text>` uses `<Tx>`). Narration is always Latin.
Motion comes from shot progress (draws in while the voice speaks).

## Styles
`"style"` at the top of shots.json picks one of the 12 looks (studio/styles.json, samples of each in both formats:
templates/); every kind below works in all of them. A style changes palettes, fonts, backdrop, headline, cards, cuts,
sound and cover; objects take their colours from `P` (the palette), so never hard-code a colour that should follow the
style.

## Shot fields
`id` (unique, any string) · `chapter` (an id from `chapters`) · `era`: `archive` (the style's dark or old page) | `modern`
· `narration` (Latin, numbers as words) · `kind` · `title` (headline in the project's script, at most 60 characters in a
film and 45 in a Short, `*key words*` marked; skipped for chapter, titleTimeline, laserWrite, calendar) · `p` (params
below) · optional `lottie` (file in studio/public/lottie, max one, only when it means something) + `lottiePos: "left"` ·
`src` (source, goes to the YouTube description, never on screen) · `check: true` (the claim must be approved).
Top level: `name` (= the folder data/jobs/<name>/), `format` ("youtube" default, or "short"), `project`, `title` (the
topic alone, at most 50 characters; it names the folder and the files), `style`, `fps: 30`, `chapters: [{id, label, yt}]`
(`label` shown in the pill, "" = none; `yt` = its name in the YouTube text), `timeline: [{year, label}]` for the mini
timeline, `cover`, `shorts` (the Shorts cut from a film), `description` + `tags`, `sources`, optional `music`, `sfx`,
`engine`, `voice`. The whole list: `src/films/docfilm.py`; how to use them: the docfilm skill.

## Structure
| kind | what you see | p |
|---|---|---|
| chapter | big 3D numeral + chapter name, mini timeline | `num` "I" (omit for an unnumbered chapter), `name`, `full`, `year`, `active` (timeline index), `noTimeline` |
| titleTimeline | film title + the timeline of years drawing in | `title`, `sweep` |
| calendar | old wall calendar pages flipping to a year, laser line behind | `year`, `to`, `laser` |
| clipping | aged newspaper clipping with a red year stamp | `kicker`, `headline`, `lines[]`, `stamp` |
| blueprint | patent-style blueprint of an instrument | – |
| globe | 3D globe: `spread` arcs from a point, or a pin | `mode` "spread" (else a pin), `lon`, `lat`, `label` |
| book | open book with turning year pages ("still being studied") | `years[]` |
| question | big gold "?" Lottie + question text | `text` |
| doctor | doctor + patient, "decide with your urologist" | – |
| laserWrite | words written by a laser beam (clinic / method names) | `words[]`, `kicker`, `foot` (default "НАВОИЙ", "" = none) |
| table | comparison table, cells flip in (≤ 4 rows) | `cols[]` (data columns only, no empty first), `rows[{name, cells[[text, "bad"/"mid"/"good"/"muted"]]}]`, `hi` (gold last N cols, 2) |

## Numbers and comparisons
| kind | what you see | p |
|---|---|---|
| counter | big 3D number counts up + dots row | `to`, `unit`, `dots`, `dotsLabel`, `years` |
| peopleGrid | 100 person icons, N marked | `total`, `mark` |
| twoGrids | two person grids side by side | `left`/`right`: `{label, total, mark}` |
| splitGrid | a group split into two arms | `total`, `labels[2]` |
| dots1000 | 1000 dots, some red, some fade away | `red`, `fade` |
| ring | progress ring to a %, green/red legend | `value`, `labels[2]` (legend; default reoperation) |
| gauge | dial with threshold | `max`, `value`, `threshold`, `unit` |
| scale | balance scale, two pans | `labels[2]`, `drops[2]`, `tilt` |
| clocks | clock faces of hours saved | `items[{label, h}]` |
| stopwatch | stopwatch Lottie + "+N min" bars | `plus`, `labels[2]` |
| bedCounter | hospital bed + day counter | `to`, `plus` (shows "+"), `catheter` |
| learning | learning curve with a gold band a–b | `from`, `to` |
| converge | two lines converging over time | `a[]`, `b[]`, `x[]` labels, `labels[2]` |
| shrink | number shrinking from → to (%) | `from`, `to`, `labels[2]` |
| flow | flow-rate bars equal in both arms | `value`, `labels[2]` |
| tanks | two liquid tanks, litres | `items[{label, v}]` |
| sizes | instrument diameters (Fr / mm) | `items[{fr, mm}]` |
| clinics | row of clinics, N tagged | `n`, `tagged`, `tag` |
| growth | gland grows over years, +% | `years`, `rate` (% per year) |
| delay | rising "later = harder" curve, green → red | – |
| halfMen | row of men, every 2nd lights up, % | `n` |

## Anatomy and procedures
| kind | what you see | p |
|---|---|---|
| squeeze | enlarged gland pinching the urethra, slow flow | – |
| incision | lower-abdomen incision line | – |
| bloodDrop | big blood drop filling | – |
| pathway | instrument path through the urethra (no cut) | `tool` "laser" (else loop) |
| loopCut | electric loop slicing tissue | – |
| section | cross-section: partial (turp) or full removal | `mode` "turp" (else full removal) |
| orange | peeling an orange = enucleation along the capsule | – |
| morcellation | tissue minced and suctioned in the bladder | – |
| urethra | thinner instrument stretches the urethra less | – |
| fluid | irrigation fluid absorbed into blood | – |
| fluids | two irrigation fluids compared | `left`/`right`: `{label, liquid}` |
| retention | bladder overfills, red alarm, catheter drains | – |
| stairs | descending steps with icons (complications) | `steps[4]` |

## Daily life (character: older man in a doppi, `Man` in life.tsx)
| kind | what you see | p |
|---|---|---|
| dayNight | 24-h dial, sun/moon, drops round the clock | `hours[]` |
| dayFreq | day timeline 07–21 with WC trips, "N МАРТА" | `trips[]` (hours) |
| urgency | bladder alarm, man hurries to the WC door | – |
| nightWake | bed, sleep bar broken by wake-ups | `wakes[]` (hours after midnight, -2..6) |
| dribble | tap metaphor: stream weakens to drips, % meter | – |
| ablution | ablution jug pours; ✓ turns to ✗ after a drop | – |
| reWudu | prayer rug, 1-2-3 jugs, worried thought | – |
| mosque | Friday prayer row, one man leaves, gap stays | – |
| gathering | dastarkhan, one guest stands up and leaves, ×3 | – |
| whereWc | city map, pulsing WC pins, "where is the WC?" | – |
| road | bus on a long road, km counter, worry bubble | – |
| checklist | gold mirror with the man + ticked symptom list | `items[]` (≤ 6) |
| patient | big expressive old man on the bed edge at night, hand on belly, red pain glow, clock, WC sign (covers, hook) | `time` "03:00", `day`, `mood` "calm" (relieved morning, smiling, no pain), `thought` "scalpel" (fear-of-surgery bubble), `thoughtSide` "right", `scene` "road" (roadside + sign to Тошкент/Фарғона km, travel bag; `to[{label, km}]`), `layer` "bg"/"fg" (cover pop-out) |

## Adding a new kind
Write it in `life.tsx` (or a new file) with the helpers exported from `objects.tsx` (`Svg`, `T` text with halo,
`Text3D`, `Glow`, `Draw`, `Drop`, `Person`, `Man`) and `useSpan()` / `usePopAt()` from `kit.tsx`; colours only from
`useShot().P` (gold = `P.shine`). Register it in the file's `*_OBJECTS` map, add a row here. Rules: no line may
cross text (`T` draws a halo), keep the top-left/right corners free for the Lottie badge, fades only.

## Kidney stones (stone.tsx, 2026-12-18)
| kind | shows | params |
|---|---|---|
| urinaryTract | both kidneys, ureters, bladder (labels on the right side); the left side carries the story | `stone` "kidney" (lower calyx) / "ureter" / "none", `pain` (flank glow + colic arrow to the groin), `flow` (urine drops; stopped above a ureter stone), `swell` (blocked, swollen kidney), `tool` "rigid" / "flexible" / "pcnl" (route draws in, laser breaks the stone at the tip; `laser: false` = route only), `stent` (double-J stent draws in), `passing` (stone travels into the bladder), `labels` (default true), `chips[]` (right side), `tone` |
| stoneLaser | OR monitor, camera view of a stone | `stage` find (approach) / laser (fiber, flashes, cracks, fragments) / dust (stone turns to dust and washes away) / basket (wire basket draws a fragment out) / clear (free flow), `chips[]`, `tone` |

## Kidney stones: own cast and scenes (kidney_people.tsx + kidney.tsx, 2026-12-19)
Made for this disease only: a new disease gets its own objects, not the older films' scenes (owner, 2026-12-19).
Cast (`who`): aziza (young woman), malika (woman, headscarf), rano (older woman), dilnoza (young woman), javlon (young man),
bahrom (heavy man, beard), said (older man, glasses), timur (man), doctor, doctorF (woman doctor, white headscarf).
| kind | shows | params |
|---|---|---|
| colic | night room: person bent with a hand on the flank, pain pulsing, window, bed, bedside clock | `who`, `time`, `chips[]`, `layer` "bg" (room) / "fg" (person + pain; cover pop-out) |
| crowd | eleven different people, one lights up with a stone badge | `n`, `mark`, `label` |
| menWomen | a man and a woman, their shares count up | `items[{who, v, label}]`, `note` |
| heat | sun, thermometer to 30 °C, person wiping sweat, "+N%" | `temp`, `plus`, `label`, `who` |
| consult | patient and urologist at a desk, ultrasound screen, question/answer bubbles | `patient`, `doctor`, `q`, `a`, `tone`, `mood`, `screen` |
| redFlags | person with three red call-outs (head, bladder, flank) | `who`, `items[3]` |
| spinal | patient lying calm, spine drawn, lower body numb (blue), chip | `who`, `chip` |
| stoneBelt | globe curve with a warm belt of stones, pins | `pins[{label, x 0..1}]`, `band` |
| contents | stepping stones with chapter numerals | `items[{num, label}]` |
| crystals | beaker: water falls, urine darkens, grains clump into crystals; numbered steps | `chips[3]` |
| kidneyZoom | cut kidney, crystals stick in the lower calyx, stone grows, months bar | `label` |
| risks | risk cards with drawn art | `items[{k: water/heat/weight/sugar, label}]` |
| recur | years axis, stones return with % | `points[{at, v}]`, `note` |
| stoneLab | stone -> lab analyser -> composition report | `labels[3]` |
| sizeRuler | stones by size on a ruler, pass-rate rings | `items[{mm, label, v}]`, `hi[]`, `hiColor`, `note` |
| diagnosis | numbered cards: complaint, ultrasound, lab, CT | `items[{k: talk/us/lab/ct, label}]` |
| milestones | three history medallions, one active | `items[{year, place, k: skin/wave/laser}]`, `active` |
| evidence | 31 papers, patients counter, outcome bars | `trials`, `patients`, `bars[{label, v, hi}]`, `note` |
| bodyRoutes | body outline: route up the urinary tract vs small opening | `items[2]` |
| noIncision | person with a green check over the flank + chips | `who`, `chips[]` |
| laserUnit | laser console (power readouts) + fibre breaking a stone | `power[]`, `name` |
| durations | stopwatch(es) with a small or staghorn stone | `items[{t, label, size: small/coral}]` |
| years | year chips light up, people gather, optional counter | `from`, `to`, `label`, `counter`, `total`, `unit` |
| stentDays | 30 day cells, stent days fill, 7 and 30 marked; `out` adds removal + home | `stage` in/out, `from`, `to`, `band`, `end` |
| homeTime | hospital -> home, person walks, clock + label | `label`, `who` |
| waterDay | glasses fill through the day (+ extra in the heat) | `hot`, `label`, `hotLabel` |
| waterJars | two jars, stones fall in, % above | `items[{label, v, tone}]`, `note` |
| checkup | 12-month dial (6-month marks) + what is checked | `items[{k: urine/us/water, label}]` |
| sizeGuide | summary rows: size -> method -> skin | `rows[{size, r, coral, method, skin, tone}]` |
| clinicPlace | clinic building with the logo, city pin, service chips | `city`, `items[]` |

## Kidney stones: more scenes (kidney_more.tsx, 2026-12-19)
| kind | what | params |
|---|---|---|
| sizeTease | hook: small stone ✓, big stone ✗, glowing "yours?" stone between | `items[2]` {mm, chip}, `ask` |
| ageSex | women vs men split bars per age group, a woman and a man at the sides | `groups[]` {age, f (women %)}, `labels[2]`, `note` |
| colicPressure | why colic hurts: stone blocks the ureter, pelvis fills, kidney swells, squeeze rings, pressure gauge | `chips[2]` |
| stoneTypes | donut of stone types + rows with each type's own-looking stone | `items[]` {k: oxalate/phosphate/uric/struvite, label, v}, `total`, `unit` |
| mythCard | myth card → "wrong" stamp → fact card; number badge | `n`, `myth`, `truth` ("\|" = new line), `icons[2]` (milk/calm/soda/us/tea/plate), `tags[3]` |
| dietPlate | plate in the middle, four foods with verdict chips, optional big stat | `items[]` {k: salt/meat/milk/veg, label, tone red/green}, `stat`, `statLabel` |
| drinks | risk change per drink: red bars up, green bars down | `items[]` {k: soda/cola/tea, label, v (%)}, `note` |
| urineColor | six cups pale → dark amber, drop marker slides to pale, "enough"/"drink more" brackets | `labels[2]` |
`milestones` also takes `sweep: true`: the items light one after another across one shot (whole history in one sentence).

## Clinic (name, phone and experienced doctors mentioned mid-film where it fits)
| kind | shows | params |
|---|---|---|
| clinicCall | big clinic logo + name + gold phone pill (typed in, ringing icon); no headline | `name` [2 lines], `phone` (default brand.ts), `sub` |
| clinicTeam | three doctors in white coats + ticked chips | `items[]` (≤ 2) |
| clinicCare | logo in the centre, services on a ring ("everything in one place") | `items[]` {icon: scan/lab/laser/bed/care, label}, `banner` (null = none) |
Only in the clinic's projects: `check` stops these kinds elsewhere. The corner logo hides itself on clinic* shots. Phone in narration as words: "to'qson to'qqiz, besh yuz to'rt, nol uch, nol uch".

## Patient journey (care.tsx, 2026-12-10)
| kind | shows | params |
|---|---|---|
| icons | 1–4 round icon cards, staggered; tone gold / green (✓ badges) / red (pulsing, ! badges) | `items[{icon, label ("|" = line break), at}]`, `tone`, `banner` |
| journey | road with markers lit one by one (time above, icon, label below) | `items[{at, label, icon}]`, `upto`, `from` (already lit) |
| travel | map: Navoiy pin, roads with km to far cities; `away` = red roads + bus, `home` = roads crossed out, Navoiy glows with the clinic logo | `mode`, `home{label, sub, x, y}`, `to[{label, km, x, y}]` (default by road: Тошкент ≈ 445 км, Фарғона ≈ 625 км) |
| surgeryBed | patient asleep under the lamp, monitor heartbeat, Zzz, chip | `chip` (default "ОҒРИҚ СЕЗИЛМАЙДИ") |
Icons (ICON in care.tsx): scan laser bed care heart lab urine blood drop flow pill calendar clock water weight noLift work
walk fire wc shield family ok thermo ban bolt exercise catheter home stone germ doctor mosque bus money.

## Second-film objects (story.tsx, 2026-12-11): use these so a new film does not repeat an earlier film's frames
| kind | shows | params |
|---|---|---|
| report | research report card: kicker, headline, rows fill in one by one, magnifier, red "ИЛМИЙ ТАДҚИҚОТ" stamp | `kicker`, `head`, `rows[{label, value, tone good/bad/mid/muted}]` (≤ 4), `hi` (row index), `stamp` |
| endoscope | OR monitor with the camera view inside the urethra | `stage` narrow / enter / laser / morcel / clear, `chips[]`, `tone` (chip colour red/green) |
| crossSection | two urethra cross-sections around a thick and a thin instrument | `mode` "tools" / "stretch", `items[{fr, mm, label}]`, `tags[2]` |
| askDoctor | patient asks (bubble), doctor answers (bubble) | `q`, `a` ("|" = line break), `tone` (answer border green/red/gold) |
peopleGrid also takes `color` "green" / "gold" (default red).

