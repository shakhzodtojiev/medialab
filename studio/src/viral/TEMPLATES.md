# Viral templates (7)

Every template renders in the clean **keynote look with modern motion by default** (sections below): the owner
chose it on 2026-12-15 and kept these 7 templates (sunburst, glitch and bokeh were removed the same day). A new
story format is added as a new template when a video needs one. `"look": "classic"` brings back a template's own
older look, `"vfx": false` turns the motion off.

A sample video of each template (its worked example below) is in `templates/shorts/<name>/` (repo root;
`uv run python -m src.films.templates build --kind shorts`).

Each template is one look + one story format, and each has its own **unique style name**. Choose a look by that
name only: `"style": "neon"` in the spec, Studio ids `neon-reel` … The names of every style of the project
(DocFilm's `golden` too) are in `studio/styles.json`; `./medialab styles` lists them, `./medialab styles <name>`
shows one with its render commands. Old specs with `"template": "top3"` still render; an unknown name stops the
render with the list of names.

One spec (`ViralSpec`, see `types.ts`) renders four ways:

| Studio id | what | size (render with `--scale 2` for 4K) |
|---|---|---|
| `<name>-reel` | vertical video (Instagram, Shorts, TikTok) | 1080×1920 → 2160×3840 |
| `<name>-film` | horizontal video (YouTube) | 1920×1080 → 3840×2160 |
| `<name>-cover` | YouTube cover | 1920×1080 → 3840×2160 |
| `<name>-reelcover` | reel cover | 1080×1920 → 2160×3840 |

| nn | style name | format | key colours (keynote) | signature beats | classic look |
|---|---|---|---|---|---|
| 01 | **neon** | Top 3 | green #30d158 → #64d2ff | `point` with `n` 3→2→1 = giant numerals | synthwave grid + neon sun, Tektur, whip cut |
| 02 | **paper** | Myth and fact | purple #bf5af2 → #ff6fd8 | `myth` (“АФСОНА” stamp) → `fact` (green tick) | paper + halftone, Onest, stamp words, slam cut |
| 03 | **messenger** | The patient asks | blue #0a84ff → #64d2ff | `chat` (`messages` q/a) | messenger, Inter, bubbles type in |
| 04 | **dusk** | One day | orange #ff9f0a → #ffd60a | `time` (flipping clock; `night: true`), `stat` | sky that turns to night, Golos, dissolve |
| 05 | **hazard** | 3 mistakes | red #ff453a → #ff9f0a | `point` with `n` = “ХАТО №n” + red ✕ | hazard tape, Oswald, slam words |
| 06 | **arena** | A or B | indigo #5e5ce6 → #64d2ff | `versus` (columns + rows), `slider` | red/blue diagonal, Exo 2 italic, VS badge |
| 07 | **confetti** | Check yourself | teal #64d2ff → #0a84ff | `quiz` (“ҲА”/“ЙЎҚ”, timer) → `result` (gauge) | purple→pink + confetti, Nunito, bounce cut |

Quoted Cyrillic words are on-screen text. The key colours are the template's default pair (`KEY` in `styles.ts`); `accent` / `accent2` in a spec override them.

Every beat type works in every template (the look follows the template), and every video ends with `cta`
(phone and address from `medkit/brand.ts`). Any DocFilm object (`docfilm/CATALOG.md`) can be put in a beat as
`art: { kind, p, zoom }`.

## Keynote look (default)
Every spec gets a clean Apple look over its template (`keynoteOf` in `styles.ts`): a black stage
with one soft, slowly breathing glow of the key colour, Inter with tight tracking, flat bold type with the key word
in a gradient, still rounded widget cards (#1c1c1e, hairline edge), an iMessage-style chat, a gradient phone button,
fades only; no particles, glints, neon lines, 3D extrusion or bounces. Premium touches (owner, 2026-12-15): the stage
shimmers (three colour pools drift and fade in and out, a faint wide sheen crosses every 12 s), a fine 90 px grid (1 px white lines at 9.5 %) drifts
down slowly and fades out towards the edges, a still film grain (7 %) gives the black some texture, headlines carry a
soft white bloom, and the gradient key word, big numbers, numbered discs, VS winners, answer bubbles and the phone
button glow softly and breathe. `accent` / `accent2` override the key colour pair
(Apple system colours: orange #ff9f0a→#ffd60a, purple #bf5af2→#ff6fd8, indigo #5e5ce6→#64d2ff, blue #0a84ff→#64d2ff,
red #ff453a→#ff9f0a, green #30d158→#64d2ff, teal #64d2ff→#0a84ff). The template keeps its story format (myth/fact,
VS, chat, quiz, clock, numbered points). The owner chose this on 2026-12-15 after finding
the neon and 3D looks "unpleasant and distracting": Apple widgets / Keynote, very clean and modern.

## Modern motion over the keynote look (`vfx`, vfx.tsx, on by default)
All on unless `"vfx": false` (or a pick such as `{ "paper": true, … }`): the current viral effects, tuned soft (owner 2026-12-15: any effect
is fine if it is pleasant and modern):
- **words**: blur-rise word-by-word reveal, the key word lands with a small pop
- **marker**: one continuous marker bar under each run of key words, a hand-drawn ring around stat numbers (not on struck myths)
- **paper**: a torn-paper sheet in the key colours sweeps over every other cut
- **moves**: the other cuts take turns: zoom-through, a calm push (short slide), circle mask
- **parallax**: the object inside its card pushes in slowly (no 3D tilt: it made fine lines shimmer)
- **light**: a light leak tinted to the key colour over the clinic call only (the owner disliked the wash over the opening)
- **quiet opening**: the first beat has no intro hit, no light wash and no bloom on frame 0 (owner, 2026-12-15)
- **punch**: zoom pulse + light bloom on numbers, VS and the phone (cues in fx.tsx `FX_KEY`; works with `fx: false`);
  no shake and no full-frame CSS filters

Render lessons (owner saw flicker, 2026-12-15): the paper sheet is pure SVG, because a CSS `clip-path: path()` +
`filter` layer stayed stale in one of the parallel render tabs and flashed back every 7th frame; underlines are
plain bars (a dashed SVG stroke with `non-scaling-stroke` drew in pieces); the backdrop grid stands still (a 1 px grid
moving by 0.25 px a frame shimmers); no `backdrop-filter` and no filter switched on in the middle of a beat (a myth
card vanished for one frame). Check every render frame by frame: single-frame spikes and frozen frames.

Sounds under `vfx`: the **keynote pack**, real recorded sounds from Mixkit (free commercial licence, no attribution),
one per role, placed on the event they belong to: paper rip on paper cuts, a whoosh per cut kind (zoom / whip / mask),
pop on key words, marker stroke, tap on timers and rows, impact on numbers / VS, slider swipe, chat pops,
a soft tap (not a phone ring: the owner disliked it) and a sparkle on the clinic call. The paper rip is candidate B
(Mixkit #1530). Background music is Mixkit too (Stock Music Free License): `--music <id>` fetches a track to
`studio/public/music/mixkit_<id>.mp3`, a spec uses it with `"music": "music/mixkit_<id>.mp3"`. Build it with `uv run python -m src.audio.keynote_sfx` (`--audition` writes a
page with every candidate to data/jobs/sfx_audition/); the first id per role in `CANDIDATES` is the one used.

Rules from the 2026-12-15 research (`docs/research/short-form-trends-2026.md`):
- **First frame**: the opening beat stands complete on frame 0 (title, pill and object); only its key word pops and
  gets its marker in the first half second. Give every hook an `art` object: a striking first frame keeps more
  viewers than text alone.
- **Safe zones**: key text and the phone stay inside x 120-960, y 270-1250 of 1080x1920 (the apps' header, caption
  and buttons cover the rest); cards may reach y 1450. Check with `node scripts/viral-stills.mjs --safe <dir> <spec>`
  (red = covered, yellow line = lowest card edge; on the reel cover: the band Instagram's 3:4 grid keeps).
- **Ending**: the clinic card is 4.5 s and carries one soft share line (`"share": "Бу видеони отангизга юборинг"`,
  "send this video to your father").
- **Sound**: in the modern look two different sounds less than 0.4 s apart do not both play (the weightier one
  stays: cut > landing > beat event > accent), one key-word pop per beat, hits one frame early.

## Voice and captions synced to it
The voice comes last (silent first): `uv run python -m src.films.viral_voice` voices every beat's `say`
(ElevenLabs, one take each, the same Farruh voice and tempo as the films; a take of the very same sentence from any
job is reused for free), times the beats from the takes (the hook speaks at once, then LEAD 0.3 s after each cut and
a 0.3 s breath; a beat never runs shorter than its picture needs) and finds every word's own start and end in its
take by ElevenLabs forced alignment of the known text (`src/voice/forced_align.py`; a few credits a video, kept
beside the take so mixing again is free). The voiced
spec gets `captions`: Cyrillic, 2-3 words a page (a clause end closes a page; no lone words; "Янги Замон" is never
split), on a soft dark pill in the band y 1335-1435, x 120-960; the word being said lights up in the key colour.
With captions the beats are scaled to 0.9 from the top so they end above the band (`captions.tsx`).
```
uv run python -m src.films.viral_voice preview <name> [--render]   # silent: estimated timing and captions
uv run python -m src.films.viral_voice voice   <name> [--redo 2,5] # ask the owner which voice first
uv run python -m src.films.viral_voice mix     <name>              # real timing + word-synced captions
uv run python -m src.films.viral_voice render  <name> [--final [--folder shorts]]   # -14 LUFS / -1 dBTP, QA; final 4K
```
The source spec (`studio/public/viral/<name>.json`) is never changed: the voiced or preview spec and the voice
track go to `studio/public/jobs/viral_<name>/`, the takes and drafts to `data/jobs/viral_<name>/`, the final to
`~/Downloads/medialab/<title>/<title>.mp4` (a series: `--folder "<series>"` puts every Short in one folder, file name = title;
series 1 is `~/Downloads/medialab/shorts/`). A final render also copies the source spec to the project registry,
`projects/<series or title>/<title>.json`.

New beat `slider`: a before/after slider over two objects (`left` / `right` with `label`, `text`, `art`); the
divider shows the left object, sweeps to the right one and rests in the middle.

## Classic look: dark neon (`look: "classic"`)
Before the keynote default every template was dark: a near-black base with drifting neon light
pools (`Aurora`), a vignette and the template's own signature drawn in neon (rays, synthwave grid, red/green light
streaks, dark-mode messenger, neon dusk with a ringed sun and horizon line, glowing hazard tape, red-vs-blue arena
split by a light line, glowing confetti). Cards (myth, quiz, chat, clock, object panels) are dark glass with a neon
edge. The owner asked for "modern dark background and neon", not light or flat colour backgrounds.

## Classic look: 3D finish (after DocFilm's golden style)
In the classic look every template carries the DocFilm finish: extruded 3D type in the style's `edge` colour
(`extrude()` in `parts.tsx`), highlights as 3D slabs with a light glint (`shineBg()`), DocFilm objects (`art`) on a
floating 3D card with a lit rim, gloss and a ground shadow, 3D numerals, coins and phone button, and slow glowing
particles in the accent (`Sparkles`). `art` works in `hook`, `point`, `stat` (without `grid`), `myth`/`fact`,
`quiz`, `time`, `split` and `art` beats: give most beats a meaningful object.

## Make a new video
1. Copy a sample from `samples.ts` into `studio/public/viral/<name>.json`, set `style` to the look you want and change
   `title`, `beats`, `cover`.
   `*word*` = highlighted word. `dur` (seconds) per beat comes from the voice later (`viral_voice mix`); without it
   it is estimated.
   Optional `audio` / `music` = files in `studio/public`.
2. Preview: `npx remotion studio` (folder Viral-NN-<name>), or `node scripts/viral-preview.mjs <out-dir> <name>`.
3. Render (from `studio/`):
   ```
   npx remotion render src/index.ts neon-reel out/reel.mp4 --props=public/viral/<name>.json --scale 2
   npx remotion still  src/index.ts neon-reelcover out/reel.jpg --props=public/viral/<name>.json --scale 2
   ```
   The `style` name in the spec picks the look, so any composition id renders any style's spec in its orientation
   (`neon-reel` with `"style": "paper"` is a paper reel).

## Sound and visual effects (on by default)
Every animation event has its own sound and effect, on the same frame (`timing.ts` drives both the animation and
`fx.tsx`). In the classic look: intro hit, whoosh on every cut, a hit on each *highlighted* word, numeral slam, counter ticks + landing
boom, АФСОНА stamp, correct ding, error buzzer, chat ping + typing clicks, clock ticks, night pad, before/after
sweep, VS hit, comparison rows, quiz timer ticks, result fanfare + confetti, phone ring on the clinic card.

In the default keynote look every template plays the keynote pack (above) and the soft punch effects instead. The
table is the classic look:

| style | sound character | visual effects |
|---|---|---|
| neon | lasers, synth sweeps | neon light streak, rings, shake on 3-2-1 |
| paper | page flips, marker swipes, heavy stamp | paper shakes on the stamp, burst on facts |
| messenger | notification pings, bubbles, key clicks | pulse on each message |
| dusk | clock ticks, morning chime, night pad | light streak |
| hazard | alarm, slams, buzzer | red alarm flash + shake on every mistake |
| arena | fighting-game hits | white flash + shake + ring on VS, pulse per row |
| confetti | game-show dings, ticks, fanfare | confetti on intro and result |

Classic sounds are synthesised (no samples, no licences): `uv run python -m src.audio.viral_sfx` writes
`studio/public/sfx/viral/<template>/<role>.wav`. In the spec: `sfx: false` / `fx: false` turn them off (`fx: false` also calms the cuts: no shake or
white flash; the clinic's videos use it, the owner finds jolting effects unpleasant),
`sfxVolume` sets the level (default 1, 0.55 under a voice).

## Fonts
Every font was checked for Uzbek Cyrillic letters Қ Ғ Ҳ Ў. Unbounded, Rubik, Manrope, Jura and Comfortaa lack
some of them: do not use them for on-screen text.
