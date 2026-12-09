# 🔁 CI/CD: Continuous Integration & Delivery

This document explains how Medialab checks every change automatically (**CI**) and why there is no automatic
deployment (**CD**) today. It also covers how to read results, run the same checks locally, fix the usual
failures, change the pipeline safely, and what a future CD step would have to respect.

* Workflow file: [`.github/workflows/ci.yml`](../.github/workflows/ci.yml)
* Runs: <https://github.com/shakhzodtojiev/medialab/actions>
* Related rules: [PROJECT_RULES.md](../PROJECT_RULES.md) (Rule 0, Rule 5.1, Rule 14.9), [DEVELOPER_MANUAL.md](DEVELOPER_MANUAL.md)

---

## 📌 Table of Contents
1. [What CI and CD mean here](#1-what-ci-and-cd-mean-here)
2. [Current status](#2-current-status)
3. [The CI pipeline](#3-the-ci-pipeline)
4. [What CI deliberately does not do](#4-what-ci-deliberately-does-not-do)
5. [Branch, pull request and merge flow](#5-branch-pull-request-and-merge-flow)
6. [Reading results](#6-reading-results)
7. [Running the same checks locally](#7-running-the-same-checks-locally)
8. [Common failures and fixes](#8-common-failures-and-fixes)
9. [Changing the pipeline](#9-changing-the-pipeline)
10. [CD: why there is none, and what it would take](#10-cd-why-there-is-none-and-what-it-would-take)
11. [Security and privacy](#11-security-and-privacy)
12. [Cost and speed](#12-cost-and-speed)
13. [History](#13-history)

---

## 1. What CI and CD mean here

| Term | Meaning | In Medialab |
| :--- | :--- | :--- |
| **CI** (Continuous Integration) | Every push and pull request is installed from scratch on a clean machine and tested automatically. | ✅ GitHub Actions, workflow `CI`, two jobs. |
| **CD** (Continuous Delivery / Deployment) | Code that passed CI is released or deployed automatically (server, website, cloud bundle, package). | ❌ Not used. Medialab runs on the owner's Mac; films are rendered and published by hand. |

**Why CI matters for this project.**
* **"Works on my machine" is not proof.** The development Mac has every package, model and cache installed.
  A clean runner shows what a fresh checkout really needs (a missing dependency, a folder that only exists
  locally, a test that silently relies on `node_modules`).
* **`main` stays green.** A red check on a pull request is visible before merging, so broken code does not
  reach `main` unnoticed.
* **It costs nothing to keep.** The repository is public, and GitHub Actions minutes for public
  repositories are free.

---

## 2. Current status

| Item | State (2026-12-09) |
| :--- | :--- |
| Workflow | `CI` (`.github/workflows/ci.yml`) |
| Triggers | `push` to `main`, `pull_request` into `main` |
| Jobs | `studio-typecheck`, `python-tests` (run in parallel) |
| Last result on `main` | ✅ success (156 passed, 3 skipped) |
| Typical duration | ≈ 1.5–2 min per run |
| Token permissions | `contents: read` (read-only) |
| Concurrency | one run per branch/PR; a newer push cancels the older run |
| CD | none |

---

## 3. The CI pipeline

Both jobs run on `ubuntu-latest`, in parallel, on every push to `main` and every pull request into `main`.
The workflow token is read-only (`permissions: contents: read`), and a newer push to the same branch cancels
the older run (`concurrency`).

### 3.1 Job `studio-typecheck` (Remotion studio)

| Step | What it does |
| :--- | :--- |
| `actions/checkout@v4` | Checks out the commit. |
| `actions/setup-node@v4` (Node 20, npm cache keyed on `studio/package-lock.json`) | Installs Node and restores the npm cache. |
| `npm ci` (in `studio/`) | Installs the exact versions from `package-lock.json` (fails if the lock file and `package.json` disagree). |
| `npm run typecheck` → `tsc --noEmit` | Type-checks every composition: `MedExplainer`, `FootageExplainer`, `ClinicCard`, `MedThumbnail`, FxKit, the viral templates. |

It catches wrong props, renamed exports, missing imports and API changes after a Remotion upgrade. It does
**not** render video (see §4).

### 3.2 Job `python-tests`

| Step | What it does |
| :--- | :--- |
| `actions/checkout@v4`, `actions/setup-python@v5` (Python 3.11) | Checks out the commit and installs Python. |
| `apt-get install ffmpeg libsndfile1` | Media tools the tests use (probing, muxing, `soundfile`). |
| `pip install … torch torchaudio yt-dlp` (CPU wheels from `download.pytorch.org/whl/cpu`) | Lightweight test dependencies: `pytest numpy scipy soundfile pillow hyperpyyaml huggingface-hub torch torchaudio yt-dlp`. CPU wheels keep the install small and fast. |
| `mkdir -p data/input data/output data/jobs` | Creates the runtime folders. They are git-ignored (never committed) but `tests/test_pipeline.py::test_project_structure` expects them. |
| `pytest -q --ignore=…` | Runs the whole suite except the tests that need downloaded model weights. |

**Excluded test files (need model weights that CI does not download):**

| File | Needs |
| :--- | :--- |
| `tests/test_ai_inpaint.py` | Big-LaMa inpainting weights |
| `tests/test_navoiy_engine.py` | Navoiy-TTS / CosyVoice2 weights |
| `tests/test_transcriber.py` | Whisper / Uzbek ASR weights |

**Tests that skip themselves on CI** (they need the studio's `node_modules`, which the Python job does not install):

| Test | Guard | Covered instead by |
| :--- | :--- | :--- |
| `test_remotion_studio.py::test_remotion_typescript_typecheck` | `skipUnless(studio/node_modules exists)` | the `studio-typecheck` job |
| `test_video_overlay.py::test_init_and_end_to_end_remotion_render_with_offthread_video` | `skipUnless(studio/node_modules exists)` | local runs (needs Chrome headless + a real render) |
| `test_remotion_medkit.py` ffmpeg-dependent class | `skipUnless(HAS_FFMPEG)` | runs on CI (ffmpeg is installed) |

On the development Mac all of these run, because `studio/node_modules` and the models exist there.

---

## 4. What CI deliberately does not do

CI is kept **light, private and free of side effects**:

| Not done on CI | Why |
| :--- | :--- |
| Render films, thumbnails or Remotion stills | Slow (minutes to hours at 4K), needs headless Chrome, fonts and the job's media. Rendering is local (or Remotion Lambda, run by hand). |
| Call ElevenLabs, VoiceLab or any paid API | Costs credits and would need secrets in CI. Voicing always runs locally with the owner's keys. |
| Download model weights (LaMa, CosyVoice2, Whisper, Real-ESRGAN, Demucs) | Gigabytes per run. These tests are excluded (§3.2). |
| Touch footage, narration audio or finished media | The repository is public. Media are git-ignored and never exist on the runner (Rule 5.1, PROJECT_RULES §14.9). |
| Use the GPU / Apple Silicon paths | Runners are CPU-only Linux; the CPU wheels are enough for unit tests. |

---

## 5. Branch, pull request and merge flow

1. Create a branch from `main` (`git switch -c feat/<topic>`).
2. Commit and push the branch; open a pull request into `main`.
3. CI runs on the pull request. Both jobs must be ✅.
4. Merge (`gh pr merge <n> --merge`), then `git switch main && git pull --ff-only` locally.
5. CI runs once more on `main` after the merge.

Commits and pushes are made only when the owner asks (project convention). Nothing is ever merged with a red
check without the owner's explicit decision.

---

## 6. Reading results

```bash
gh pr checks <pr-number>                      # both jobs, pass/fail, links
gh run list --branch <branch> --limit 5       # recent runs
gh run watch <run-id> --exit-status           # wait for a run; non-zero exit on failure
gh run view <run-id> --log-failed             # only the failing steps' logs
```

In the browser: repository → **Actions** → workflow **CI** → the run → the red job → the failing step.

A pull request shows `mergeStateStatus: UNSTABLE` while a check is failing and `CLEAN` when both are green.

---

## 7. Running the same checks locally

```bash
# Python (the full suite runs locally, including the tests CI excludes or skips)
uv run python -m pytest -q tests

# Exactly what CI runs
uv run python -m pytest -q \
  --ignore=tests/test_ai_inpaint.py --ignore=tests/test_navoiy_engine.py --ignore=tests/test_transcriber.py

# Studio type-check (same as the studio-typecheck job)
cd studio && npm ci && npm run typecheck
```

To reproduce a clean-machine failure, use a fresh virtual environment with only the CI packages:

```bash
python3.11 -m venv /tmp/ci-venv && source /tmp/ci-venv/bin/activate
pip install --extra-index-url https://download.pytorch.org/whl/cpu \
  pytest numpy scipy soundfile pillow hyperpyyaml huggingface-hub torch torchaudio yt-dlp
mkdir -p data/input data/output data/jobs
pytest -q --ignore=tests/test_ai_inpaint.py --ignore=tests/test_navoiy_engine.py --ignore=tests/test_transcriber.py
```

---

## 8. Common failures and fixes

| Symptom in the log | Cause | Fix |
| :--- | :--- | :--- |
| `ModuleNotFoundError: No module named 'torchaudio'` during collection (many files fail at once) | A module imports a package at import time that CI does not install (`src/tts/navoiy_engine.py` imports `torchaudio`). | Add the package to the `pip install` line (CPU wheel), or move the import inside the function that needs it. |
| `ModuleNotFoundError: No module named 'yt_dlp'` | Same, for a single test. | Add `yt-dlp` to the install line. |
| `AssertionError: Directory missing: …/data/input` | Runtime folders are git-ignored, so they do not exist on a clean checkout. | Keep the `mkdir -p data/input data/output data/jobs` step. |
| `sh: 1: tsc: not found` or `npx remotion render` fails in `python-tests` | The test needs `studio/node_modules`. | Guard it with `@unittest.skipUnless((ROOT_DIR / "studio" / "node_modules").exists(), …)`; TypeScript is checked by `studio-typecheck`. |
| `npm ci` fails: lock file out of sync | `package.json` changed without updating `package-lock.json`. | Run `npm install` in `studio/` and commit both files. |
| `tsc` errors in `studio-typecheck` | A real type error (wrong prop, removed export). | Run `npm run typecheck` locally and fix the code. |
| A test passes locally but fails on CI | It depends on local state: a model, a file under `data/`, a cache, a macOS-only tool. | Make the test create what it needs in `tmp_path`, mock the model, or exclude/skip it with a clear reason. |

---

## 9. Changing the pipeline

* **New Python dependency used at import time** → add it to the `pip install` line (prefer CPU wheels, no
  GPU builds) and keep the list minimal.
* **New test that needs model weights** → add it to the `--ignore` list or guard it with `skipUnless`
  (model file exists), with a reason string.
* **New test that needs the studio** → guard it with the `studio/node_modules` check; keep type checks in
  `studio-typecheck`.
* **Node / Python versions** → Node 20 and Python 3.11 match the development setup; change both the workflow
  and the docs together.
* **Hardening (enabled 2026-12-09):** the top-level `permissions: contents: read` makes the workflow's
  `GITHUB_TOKEN` read-only, and `concurrency: { group: ci-${{ github.ref }}, cancel-in-progress: true }` cancels
  a still-running check when a newer commit is pushed to the same branch or pull request. Keep both.
* Always open the change as a pull request: the workflow tests its own edit before it reaches `main`.

---

## 10. CD: why there is none, and what it would take

**Why not today.** Medialab is a local production tool. There is no server or website to deploy, films are
rendered on the owner's Mac, and every film is reviewed by the owner before it is published. An automatic
deploy would add risk without saving work.

**What would *never* be automated:**

| Action | Why it stays manual |
| :--- | :--- |
| Uploading films to YouTube/Instagram | The owner reviews every film; some footage is third-party (e.g. Manipal) and needs rights clearance first; clinic contact data must be correct (Rule 8.7). |
| Voicing (ElevenLabs/VoiceLab) | Paid credits and owner-approved voices; keys stay on the Mac. |
| Anything that copies narration audio, footage or finished media off the Mac | Privacy and copyright (Rule 5.1, §14.9). |

**A reasonable future CD candidate: the Remotion Lambda site bundle.** Today it is deployed by hand with
`./medialab remotion lambda-deploy` after template changes (`remotion_medkit.deploy_lambda_site`, which already
leaves `public/jobs/` out because S3 site files are publicly readable). If it were automated, the workflow must:

1. Run only after CI is green on `main`, and only when `studio/**` changed, or by manual trigger (`workflow_dispatch`).
2. Use short-lived AWS credentials via GitHub OIDC (`aws-actions/configure-aws-credentials` with a role limited
   to the Remotion site bucket in `eu-central-1`); never long-lived keys in repository secrets.
3. Bundle the studio **without** `public/jobs/` (same rule as the local command) and never pass audio.
4. Require a manual approval (GitHub *Environment* with a required reviewer = the owner).

Sketch (not enabled; for reference only):

```yaml
# .github/workflows/lambda-site.yml  (NOT ENABLED)
name: Deploy Remotion Lambda site
on:
  workflow_dispatch:
permissions:
  contents: read
  id-token: write          # OIDC to AWS
jobs:
  deploy:
    environment: production  # owner approval required
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with: { node-version: "20", cache: npm, cache-dependency-path: studio/package-lock.json }
      - uses: aws-actions/configure-aws-credentials@v4
        with: { role-to-assume: "<role-arn>", aws-region: eu-central-1 }
      - run: npm ci && rm -rf public/jobs && npx remotion lambda sites create src/index.ts --site-name=<site> --region=eu-central-1
        working-directory: studio
```

Before enabling anything like this, the owner decides; until then CD stays off.

---

## 11. Security and privacy

* **Public repository.** Everything committed is world-readable. Media are git-ignored: `data/output/*`,
  `data/jobs/*/*`, `studio/public/jobs/*/*.{m4a,wav,mp3,aac,mp4,mov}`, `studio/public/jobs/*/footage.*`,
  `studio/public/brand/`. CI never sees footage, voices or finished films.
* **Read-only CI token.** `permissions: contents: read`: the workflow cannot push, tag, comment or change
  repository settings even if a step were compromised.
* **No secrets in CI.** The workflow uses no repository secrets. API keys (`VOICELAB_API_KEY` in `.env`, the
  ElevenLabs credential in the macOS Keychain, AWS profile) stay on the Mac and are never committed or
  printed in logs.
* **Third-party actions** are pinned to major versions from GitHub (`actions/checkout@v4`,
  `actions/setup-node@v4`, `actions/setup-python@v5`).
* Before every push, check the staged diff for media and secrets (`git add -A --dry-run .`,
  then search the diff for keys).

---

## 12. Cost and speed

* Public repository → GitHub-hosted runner minutes are free.
* A full run takes ≈ 1.5–2 minutes (`studio-typecheck` ≈ 20–30 s; `python-tests` ≈ 45–75 s including installs).
* The npm cache (`setup-node` with `cache: npm`) keeps `npm ci` fast; pip installs CPU wheels only.

---

## 13. History

| Date | Change |
| :--- | :--- |
| 2026-12-09 | Hardening: `permissions: contents: read` and `concurrency` (cancel superseded runs); this document added. |
| 2026-12-09 | `main` had been red for 3 commits (`c454fd2`, `808f4ba`, `aa6a8e6`): `torchaudio` and `yt-dlp` were not installed, `data/input` did not exist, and two tests needed `studio/node_modules`. Fixed in PR #1 (`2e9f1de`, `6153ac4`): install `torchaudio yt-dlp`, create the runtime folders, guard studio-dependent tests. CI green since (156 passed, 3 skipped). |
