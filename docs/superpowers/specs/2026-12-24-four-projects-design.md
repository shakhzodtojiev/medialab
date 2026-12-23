# Four projects: registry, delivery and script rules — design (2026-12-24)

Follows [2026-12-14-project-registry-design.md](2026-12-14-project-registry-design.md), which created `projects/`.

## Intent

The owner runs four projects (YouTube channels) and must see at a glance which video belongs to which, both in the
repo registry and in `~/Downloads/medialab/`. Each project publishes in one script only, and only the two clinic
projects carry the clinic's branding. Today both places are flat lists of titles. The script is a per-film flag
(`"script": "latin"`) that is easy to forget, the clinic logo, end card and text are added to every film, and a video's
spec lives in two places that can drift apart.

| Project | Script | Clinic (Yangi Zamon urologiya, Navoiy) |
|---|---|---|
| `yangizamonurologiya` | Latin | yes |
| `prostataadenomasi` | Cyrillic | yes |
| `shakhzodtojiev` | Latin | no |
| `tizimmuhandisi` | Latin | no |

## Goals

1. `projects/` and `~/Downloads/medialab/` are grouped by project: `<project>/<title>/`. A film's Shorts sit in
   `<project>/<film>/<Short title>/`. Shorts not cut from a film sit in `<project>/shorts/<title>/`.
2. A video belongs to the project whose folder holds its spec. The script and the clinic branding come from that
   project's settings, not from flags in each video.
3. Checks stop a video whose visible text is in the wrong script for its project.
4. The clinic logo, clinic end card, clinic text and clinic kinds appear only in the clinic projects.
5. Each video has exactly one spec, in `projects/`. `data/jobs/` and `studio/public/` hold only generated files.
6. Three small items from the earlier list of structure improvements are folded in: item 4 (`.gitignore`), item 2
   (the film's old `reel` block) and item 3 (path rules in one table).

## Non-goals

- Nothing in `~/Downloads/medialab/` is moved, renamed or deleted from code: it is the owner's folder. Existing
  folders stay where they are. The owner moves them, or asks once explicitly.
- Approved videos are not re-rendered or re-voiced.
- Items 5 (merge `data/jobs/remotion/` into the job folder), 6 (local TTS models) and 7 (split large files) of the
  earlier list.
- No branding for `shakhzodtojiev` and `tizimmuhandisi` until the owner provides a logo.

## Anti-goals (failure even if it "works")

- The clinic's logo, phone card or Farruh voice showing up on the owner's personal or engineering channel.
- A check that rewrites the text of approved videos by itself.
- `docfilm render <job> --final` failing for an approved film after the move.
- Folder names that need explaining.

## Decided by the owner (chat, 2026-12-23/24)

- The four projects and their scripts (table above).
- A film's Shorts live in folders named by their own titles inside the film folder (2026-12-23).
- The folder for Shorts not cut from a film is named just `shorts`. There is no series level, and no series names or
  numbers (2026-12-24, «Shorts — 1-серия» renamed to «Shorts»).
- The structure work starts after the seven kidney-stone Shorts are delivered. The owner asked "Loyiha bo'yicha
  ishlarni ham qilamizmi keyin". This is read as yes, and the owner may correct it.

## Approaches

1. **The folder decides** (chosen). Specs live in `projects/<project>/…`. The pipeline finds a spec by its id, and the
   project is its parent folder. The owner sees the grouping directly, and nothing per video can be forgotten.
2. **A field decides.** Each spec carries `"project": "<name>"` and `projects/` stays flat. Rejected: the folders do not
   show the project, and the field can be forgotten the same way `"script"` is today.
3. **Folder and field both.** Rejected: two sources for one fact.

## Design

### Layout

```
projects/
  README.md                       the four projects: script, clinic, link to each project's table
  <project>/
    project.json                  {"script": "latin" | "cyrillic", "clinic": true | false}
    README.md                     this project's video table, in the project's script
    <film title>/                 shots.json, SCRIPT.md, RESEARCH.md, PROJECT.md, shorts/<Short title>.txt
    shorts/                       PROJECT.md, <title>.json (spec), <title>.txt (description)

~/Downloads/medialab/<project>/
  <film title>/<film title>.mp4 .jpg .txt
  <film title>/<Short title>/<Short title>.mp4 .jpg .txt
  shorts/<title>/<title>.mp4 .jpg .txt
```

The project folder names are the owner's channel handles. Video folders keep the rule "folder = the video's title in
its project's script".

### Finding a spec

- DocFilm: `docfilm <cmd> <job>` reads the one `projects/*/*/shots.json` whose `name` equals `<job>`. No match or
  several matches stop with the paths. `data/jobs/<job>/` keeps the voice takes, `takes.json`, QC files and mix wavs.
- Shorts: `viral_voice <cmd> <name>` reads the one `projects/*/shorts/*.json` whose `name` equals `<name>`. The
  `--folder` option goes away, because the folder is always the project's `shorts/`. Renders keep copying the spec to
  `studio/public/jobs/viral_<name>/spec.json`. `studio/public/viral/` is removed, and `tests/test_viral_specs.py`,
  `TEMPLATES.md` and `src/remotion/styles.py` point at the registry instead.
- `src/films/templates.py` reads the registry the same way: `projects/*/*/shots.json` and `projects/*/shorts/*.json`.
- A new video starts as `projects/<project>/<working title>/shots.json` or `projects/<project>/shorts/<title>.json`.
  Changing the title renames the folder or file, and the id (`name`) stays the same.
- A check stops when a video folder's name (or a Short's file name) differs from the spec's `title`.

### Project settings (`project.json`)

- `script` decides the on-screen script, the logo file, the clinic card text (`CLINIC` / `CLINIC_LATIN`), the
  description conversion (`to_cyr` for Cyrillic), and the caption script. It replaces `"script"` in shots.json.
  `check` stops if a spec still carries a `script` that disagrees.
- `clinic: true` turns on the logo coin (`brand/logo_<script>.png`), the clinic end card and its audio in `mix`,
  `CLINIC_DESCRIPTION` in descriptions, and the rule that a reel ends on `clinicCall`.
- `clinic: false` turns all of that off. DocFilm already honours `clinic: false` (`DocFilm.tsx`); Python must pass it
  and skip the card audio. Checks stop on the clinic kinds (`clinicCall`, `clinicTeam`, `clinicCare`) and on a Short's
  clinic `cta` beat. The spec must name its `voice`, so the code's Farruh default is never used for these projects.

### Script check (what the viewer sees)

- **Latin project:** no Cyrillic letter in any spec string except `src` (sources). This covers on-screen text, titles,
  description and tags.
- **Cyrillic project:** no Latin word in on-screen strings. Some strings are skipped, for different reasons:
  - The voice text (`narration`, `say`) is Latin by design.
  - The YouTube inputs the pipeline converts (`yt`, `ytTitle`, `description`, `tags`) are skipped here and checked
    after `to_cyr` instead.
  - Sources (`src`) and enum parameters (one lowercase identifier, e.g. `left`, `artLeft`, `red`) are skipped.
  - Roman numerals (I, II, IV…) are allowed.
- The check runs in `docfilm check` and before `viral_voice voice` and `render`.
- Known hit today: the cover mark «VS» of «Простата аденомаси — электр ҳалқа ёки лазер». It is reported to the owner
  and not changed (approved video).

### Delivery

- Every path into `~/Downloads/medialab/` goes through one helper in `src/core/config.py`, so the rule lives in one
  place:
  - DocFilm film, cover and description: `OUTPUT/<project>/<title>/`.
  - DocFilm reels: `OUTPUT/<project>/<title>/<Short title>/`.
  - Shorts: `OUTPUT/<project>/shorts/<title>/`.
  - MedKit renders and dubbing: an optional `--project` places the final in `OUTPUT/<project>/<title>/`. Without it,
    they behave as today.

### Old `reel` block (item 2)

- A film's `reel` block becomes an entry of `reels` with its own `title`, so there is one code path and no
  `<film>/<film>/` folder.
- Old film reels get their title when they are rendered again. The owner picks it. Until then `--reel all` skips an
  entry without a title and says so.

### Paths in one table (item 3)

- `README.md` gets one "Where things live" table covering `projects/`, `data/jobs/`, `studio/public/jobs/` and
  Downloads.
- These docs link to that table instead of repeating paths: `docs/CLI_AND_WORKFLOWS.md`, `docs/DEVELOPER_MANUAL.md`,
  the docfilm and medialab-video skills, and `TEMPLATES.md`.
- A test fails when a doc still names an old path: `~/Downloads/medialab/shorts/`, `data/jobs/<job>/shots.json`,
  `studio/public/viral/` or `"script": "latin"`.

### `.gitignore` (item 4)

- Ignore `studio/public/jobs/*` except the tracked `studio/public/jobs/clinic_card/`.
- Ignore `data/voices/*/sample_*.wav`.

### Migration (one commit, `git mv` so history follows)

1. Create the four project folders, each with `project.json` and `README.md`.
2. Move the registered folders:
   - «Buyrak toshini lazer bilan maydalash» → `yangizamonurologiya/`.
   - The two prostate films and `shorts/` → `prostataadenomasi/`.
3. Fold in the working copies, all verified identical on 2026-12-24:
   - Add `name` to each Short spec in `prostataadenomasi/shorts/`, then drop the seven `studio/public/viral/*.json`.
   - Drop `data/jobs/kidney_stones_laser/{shots.json,SCRIPT.md,RESEARCH.md}`.
   - The prostate films have no working copy left. Today they cannot be re-rendered at all, and after this change
     they can.
   - Stop and ask if any copy differs at migration time.
4. Remove `"script": "latin"` from the kidney film, since the project decides it.
5. Split `projects/README.md` into the four-project index plus one table per project.
6. Al-Xorazmiy (`Nega algoritm so'zi aynan «algoritm» deb ataladi? | Al-Xorazmiy merosi`, dubbing, 2026-12-01) is
   registered under the project the owner names. Until then it is not registered.

## Testing

- Unit tests cover:
  - Spec lookup with one, none and two matches.
  - Settings driving the logo, end card, description and captions.
  - The script check: a Latin project with one Cyrillic letter stops; a Cyrillic project with «VS» stops; Roman
    numerals and voice text pass.
  - `OUTPUT` paths for a film, a reel and a Short in each project.
  - A non-clinic project: no card audio, `clinicCall` stops, a missing `voice` stops.
- Existing tests are moved to the new paths. The full suite passes (222 before).
- Smoke:
  - `docfilm check` passes for all three films.
  - `docfilm reel kidney_stones_laser --stills` renders.
  - `viral_voice preview kidney_stone_quiz` renders.
  - `npx tsc --noEmit` passes if studio/ changes.
- The migration runs only after no render is running, because each render re-bundles studio/ and copies texts from
  projects/.

## Calls made without the owner (listed in chat for checking)

- `project.json` per project holds `script` and `clinic`, and each project gets its own `README.md` table.
- Non-clinic projects must name a voice in every spec.
- MedKit and dubbing take an optional `--project`.
- The Cyrillic check skips voice text, converted YouTube inputs, sources, enums and Roman numerals.
- Approved videos stay as they are even when the check flags them.
- Old film reels get titles when they are rendered again.

## Open (owner)

- Which project «Al-Xorazmiy merosi» belongs to: `shakhzodtojiev` or `tizimmuhandisi`.
