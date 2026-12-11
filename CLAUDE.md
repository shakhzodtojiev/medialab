# Medialab: start here (read first in every new chat)

Medialab makes Uzbek medical videos for the owner's urology clinic channel. This file is loaded automatically;
the full list of the owner's requirements and decisions is in **`docs/OWNER_REQUIREMENTS.md`** (read it before any
new film, cover, reel or YouTube text). Mandatory engineering rules: `PROJECT_RULES.md` (Rule 0 first).

## Who and why
- Owner writes in Uzbek (Latin script). **Answer in Uzbek (Latin)**, short, with one clear recommendation; no
  long option lists. The owner wants more result for fewer tokens: reuse the kit, do not re-read TSX.
- Clinic: **ЯНГИ ЗАМОН УРОЛОГИЯ ТИББИЁТ МАРКАЗИ**, Navoiy (chief doctor: Aziz aka). Contacts only from
  `studio/src/medkit/brand.ts` (+998 99 504-03-03, yangizamon.uz, Karmana, Beshtut ko'chasi 7A).
- Goal of every film: Navoiy patients learn that **MiLEP and HoLEP are done in Navoiy** at Yangi Zamon, so they
  stop travelling to Tashkent (≈ 445 km) or the Fergana valley (≈ 625 km).
- Audience: older Uzbek Muslim men with prostate problems. Respectful, never shaming.

## Non-negotiable owner rules (details in docs/OWNER_REQUIREMENTS.md)
1. **Honesty:** no other clinic named, no other Uzbek clinic's/city's results, every number exact and sourced
   (PubMed), no overstated claims, no prices unless the owner gives them. Confirmed facts usable without asking:
   Yangi Zamon does MiLEP and HoLEP; examination to operation in one place; experienced urologists.
   NOT confirmed: "Navoiyda ilk bor" / "first in Navoiy" (never claim it).
2. **Cyrillic everywhere the viewer reads:** screen text, titles, covers, folder/file names, YouTube title,
   description, tags (HoLEP/MiLEP → ХОЛЕП/МИЛЕП). Narration text for TTS stays Latin, numbers as words.
3. **Picture = Remotion only** (`studio/`); Python only voices, times, mixes, checks (PROJECT_RULES Rule 0).
4. **Review order:** script + stills + silent 1080p draft → owner OK → voice (Farruh) → 1080p draft with voice →
   owner OK → 4K final. Never chain voice → 4K. Spend ElevenLabs credits only on approved text.
5. **No repeats between films:** new wording, new objects, a cover that looks different. Never "see previous video".
6. **One cover per film**, Remotion, the older patient in his situation + a huge second-person question.
7. Every film ends with the voiced clinic end card; clinic mentioned 3-5 times mid-film; logo coin top right in films,
   **no logo in reels**.
8. Ask before deleting; deleted things go to the macOS Trash, never `rm -rf` of owner data. Commit only when asked.

## How to make the next film (cheap path)
- Use the **`docfilm` skill** (`.claude/skills/docfilm/SKILL.md`). Write only `data/jobs/<job>/shots.json`
  (+ `RESEARCH.md`, `SSENARIY.md`), pick object kinds from `studio/src/docfilm/CATALOG.md`.
- Worked examples: `templates/docfilm/*.shots.json` (both finished films: hook, chapters, `cover`, `reel` blocks)
  and `templates/docfilm/holep_lazer_davolash.RESEARCH.md` (sourced fact table).
- Pipeline: `uv run python -m src.animation.docfilm check|timing|stills|voice|mix|render [--final]|cover|description|reel [--stills] [--final] <job>`.
- Output: `data/output/<title>/` = `<title>.mp4` (4K), `<title>.jpg`, `<title> — Ютуб.txt`,
  `<title> — текшириш.txt`, `<title> — Инстаграм рилс.mp4` (4K vertical 2160×3840).
- Clinic end card takes (Farruh voice) are shared: `data/jobs/clinic_card/audio/elevenlabs_farruh/` (0 credits).
- Renders take 10-25 min: run them in the background, check QA (flicker/freeze) before reporting.
- One chat per film (owner 2026-12-11): long chats get summarised and lose detail.

## State (2026-12-11)
- Delivered and closed: "Простата аденомаси — эски ва замонавий даволаш усуллари" and
  "Простата аденомасини лазер билан даволаш — ХОЛЕП ва МИЛЕП" (films, covers, YouTube texts, Instagram reels,
  all 4K). The owner keeps them in `~/Downloads`; job data was moved to the Trash. Do not work on them again.
- Kept workflows: DocFilm (main), MedKit explainers, viral Shorts compositions, Uzbek dubbing pipeline,
  local TTS models. Legacy Python picture code stays only because these workflows import it (do not extend it).
- Open: YouTube custom thumbnails need phone verification, which fails for the owner for weeks (see
  docs/OWNER_REQUIREMENTS.md §9). Uncommitted work: DocFilm kit, reels, docs (commit only when the owner says).
