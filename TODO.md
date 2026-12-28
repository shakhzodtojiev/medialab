# TODO: hand-off between the cloud session and the Mac

For the Claude Code session that runs on the owner's Mac. Read the whole file, do the open items from the top, tick each
one with its date and result, then commit and push. Answer the owner in Uzbek. This repository is public: no keys, no
scripts of unpublished videos and nothing private goes in here.

## Who does what (agreed 2026-12-25)

| Where | Work |
| :--- | :--- |
| Cloud session | Code, tests, new scenes and styles; topic research, script, `shots.json`, PubMed check; stills and covers |
| Mac session | 1080p draft, voice, final 4K render, dubbing |

A video's job folder (`data/jobs/<job>/`) is git-ignored, so the cloud session sends it to the owner as a zip in the
chat. The owner unpacks it into `data/jobs/` on the Mac.

## Open: on the Mac

- [x] **Bring the clone up to date.** `git status` first: if there is uncommitted work, show it to the owner and leave it
      alone. Then `git pull --ff-only`. *2026-12-28: the Mac had uncommitted work on the kit; it was rebased onto `main`, and
      the owner asked for all of it to be pushed.*
- [ ] **Delete the old branch `feat/voice-choice` from GitHub.** *2026-12-28: it still stands at the commit below; waits for the
      owner's yes in the Mac session.* The owner asked for it on 2026-12-25; the cloud session's
      proxy does not allow deleting a branch.
  - Check it has not moved: `git ls-remote --heads origin feat/voice-choice` must print
    `29cd3301745e03bb0cb617dfb543e822965b7554`. If it prints another commit, stop and ask the owner. If it prints
    nothing, the branch is already gone: tick this item.
  - `git push origin --delete feat/voice-choice`
  - If the Mac has a local copy at the same commit: `git branch -D feat/voice-choice`
  - It holds one commit that is not in `main` (engine and voice per video). `main` has its own `engine` and `voice`
    fields for ElevenLabs and VoiceLab. Only the branch could voice a DocFilm with the local Navoiy-TTS.
- [x] **Run the three test files the cloud and CI skip**, because they need the local models:
      `uv run pytest -q tests/test_ai_inpaint.py tests/test_navoiy_engine.py tests/test_transcriber.py`.
      Report failures to the owner before changing code. *2026-12-28: 15 passed.*
- [x] **List the unfinished videos.** `./medialab status` and `data/jobs/`: tell the owner in the chat what each one still
      needs. Do not write their titles here, and delete nothing. *2026-12-28: none; the owner called every video finished and
      their jobs were removed.*

## For every video that comes from the cloud

1. `uv run python -m src.films.docfilm check <job>`
2. `uv run python -m src.films.docfilm render <job>`: the silent draft; the owner approves it.
3. `elevenlabs user subscription get`: enough credits? Ask the owner before spending them.
4. `uv run python -m src.films.docfilm voice <job>`
5. `uv run python -m src.films.docfilm render <job> --final`
6. Only when the owner says the video is finished: `uv run python -m src.films.docfilm clean <job> --finished`

## Done

- 2026-12-25, cloud: dependencies installed; 535 Python tests and the type check pass; stills render in the cloud.
- 2026-12-28, Mac: films of real footage, YouTube subtitles, 3D scenes and clean covers added to the kit; every document
  brought up to date. From now on the Mac session pushes each finished piece of work with its documents.
- 2026-12-28, Mac: dubbing keeps the original speech quietly under the Uzbek voice, writes names in their own spelling in the
  subtitles, brings the upload's text along and redraws the words of the picture in Uzbek (`docs/DUBBING.md`, section 4).
