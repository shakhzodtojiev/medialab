# Project registry — design (2026-12-14)

## Intent

The owner wants one place in the repo that keeps everything about every video project, past and future, so an old
project can be looked up and reused later (its script, facts and sources, voice, publishing data). The old job folders
in `data/jobs/` were lost because `data/` is not committed; only the two DocFilm scripts in `examples/docfilm/`
survived. The registry must therefore live in a committed folder.

## Goals

- A `projects/` folder with one table (`projects/README.md`) listing every video project.
- One folder per project holding everything that survives of it: `PROJECT.md`, `shots.json`, `RESEARCH.md` when it
  exists.
- Every new video gets its row and folder when it is finished, as a required step in the video skills.

## Non-goals

- Rendered videos, audio and other large files are not stored here (they stay in `data/`).
- No database, script or CLI command: plain Markdown and the existing JSON.

## Decided by the owner

- **Project name = the video's own title**, exactly as on screen (the `title` field of `shots.json`).
- **All registry content is in Cyrillic Uzbek**, like the videos: the table (headers included), `PROJECT.md`, and the
  YouTube title, description and tags written there. Texts that exist only in Latin (the YouTube description of both
  films, the YouTube title of the "old vs modern" film) are transliterated to Cyrillic.
- **Folder names are the Cyrillic titles too** (option A), e.g.
  `projects/Простата аденомаси — эски ва замонавий даволаш усуллари/`. This is an owner-approved exception to the
  English-only naming rule, for project folders only. Everything else (the `projects/` folder itself, `README.md`,
  `PROJECT.md`, `shots.json`, `RESEARCH.md`, code and docs) stays English.

## Approaches

1. **Move the example films into `projects/`** (chosen): each project has everything in one place; the 4 references
   to `examples/docfilm/` (docfilm skill, README, docs/CLI_AND_WORKFLOWS.md, studio/scripts/ci-smoke.mjs) are updated.
2. Keep `examples/docfilm/` and link to it from the registry: no file moves, but a project's files sit in two places.
3. Copy the files into `projects/`: duplicates that drift apart over time. Rejected.

## Layout

```
projects/
├── README.md     ← the table (Cyrillic): № | Номи | Тури | Мавзу | Сана | Овоз | Ҳолат | YouTube
├── Простата аденомаси — эски ва замонавий даволаш усуллари/
│   ├── PROJECT.md
│   ├── shots.json
│   ├── SCRIPT.md
│   └── RESEARCH.md
└── Простата аденомасини лазер билан даволаш — ХОЛЕП ва МИЛЕП/
    ├── PROJECT.md
    ├── shots.json
    ├── SCRIPT.md
    └── RESEARCH.md
```

`PROJECT.md` (Cyrillic): title, type, topic, dates, voice and engine, length, status, YouTube link, YouTube
title/description/tags, goal, what was made (chapters, reel, cover), sources, lessons learned. Unknown fields stay
`—` until the owner supplies them (publishing dates, links, voice, views).

## Builder's calls (owner may correct)

- Row numbers (№) live in the table only, not in folder names, so folder name = title exactly.
- Characters a folder name cannot hold (`/`, `:`) are replaced with `-`; nothing else in the title changes.
- `shots.json` is kept byte-for-byte as the film was made (its Latin YouTube texts included); the Cyrillic versions
  live in `PROJECT.md`.
- `RESEARCH.md` keeps its current content (English table of facts and sources) since it records the research as done.
- The `docfilm` and `medialab-video` skills get a final step: add the row and folder to `projects/` when a video is
  finished.
