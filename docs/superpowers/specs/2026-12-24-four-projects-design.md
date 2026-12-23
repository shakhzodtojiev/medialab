# Four projects: design as built (2026-12-24)

Replaces the registry of finished videos of 2026-12-14. The rules in daily use are in
[projects/README.md](../../../projects/README.md); this note records why they are what they are.

## Intent

The owner runs four projects (YouTube channels) and must see at a glance which video belongs to which. Each project
publishes in one script only, and only two of them are the clinic's. Before this, the script was a flag in every film that
was easy to forget, the clinic's logo, end card and contacts were added to every video, finished videos lay in one flat
list, and the repository kept the specs, texts and voice takes of videos that were long finished.

## Decided by the owner (chat, 2026-12-23/24)

- The projects: `yangizamonurologiya` (Latin), `prostataadenomasi` (Cyrillic only), `shakhzodtojiev` (Latin),
  `tizimmuhandisi` (Latin).
- Finished videos in Downloads: a film in `<project>/<title>/`, every Short in `<project>/shorts/<Short title>/`, whether it
  was cut from a film or not. No series names or numbers.
- Titles are short and exact, the topic alone, nothing added after a dash: «Buyrak toshi va siydik rangi».
- The repository keeps only templates and what is needed to make new videos. Finished videos and data about them do not
  stay.

## Approaches

1. **A field in the spec** (chosen): `"project": "<name>"`, with the project's settings in `projects/<name>/project.json`.
   One mechanism for every kind of video: film, Short, dubbing, MedKit. A missing or unknown name stops the first command,
   so it cannot be forgotten.
2. **The folder decides:** specs live in `projects/<project>/<title>/`. This was the first design. It fell away when the
   owner asked for no finished videos in the repository: without a registry these folders would hold only work in progress,
   and changing a title would mean moving a folder.
3. **Field and folder both.** Rejected: two sources for one fact.

## Design

- **Settings:** `project.json` holds `script` (`latin` or `cyrillic`) and `clinic` (`true` or `false`). Read by
  `src/core/projects.py`, which also gives the folders in Downloads. A new project is a new `project.json`.
- **Script:** decides on-screen texts, covers, captions, subtitles, descriptions, the logo file and the clinic card's text.
  The voice text stays Latin everywhere; Cyrillic captions are made from it. The checks stop a text in the wrong script.
- **Clinic:** logo, end card, contacts, description text, clinic scenes and Farruh as the default voice. In the other
  projects none of them can appear and each spec names its own voice.
- **Title:** at most 50 characters; `:`, `/`, `|` and an addition after a dash are refused. It names the folder, the files,
  the cover and the first line of the text.
- **Checks** (`src/qa/spec_check.py`) run before voice credits are spent and before anything is published.
- **Work files** of a video live in `data/jobs/<job>/` and `studio/public/jobs/<job>/`, both ignored by git. Once the owner
  says the video is finished, `clean <job> --finished` deletes them all.
- **Downloads** is the owner's folder: the code writes finished files there and never moves, renames or deletes any.

## Not done

- Branding for `shakhzodtojiev` and `tizimmuhandisi`: until the owner provides a logo, their videos carry none.
- Merging `data/jobs/remotion/<job>/` into the job folder.
