# Owner requirements and decisions (complete record)

Everything the owner asked for, decided or rejected while making the clinic films (2026-12-04 … 2026-12-11).
Read this before any new film, cover, reel or YouTube text. Short version: `CLAUDE.md`. Engineering rules:
`PROJECT_RULES.md`. How-to: `.claude/skills/docfilm/SKILL.md`, `studio/src/docfilm/CATALOG.md`.
Quotes are the owner's own words (Uzbek).

---

## 1. Purpose and audience
- The films serve the owner's clinic **Янги Замон урология тиббиёт маркази** (Navoiy; chief doctor Aziz aka).
- **Main problem (2026-12-11):** the clinic performs MiLEP and HoLEP, but people do not know it because the clinic
  never advertised on social networks. Navoiy patients travel to the Fergana valley (≈ 625 km) and Tashkent
  (≈ 445 km), losing time and money. Every film must make clear, more than once, that **MiLEP/HoLEP is done in
  Navoiy** and that travelling is unnecessary (time, money, road, relatives).
- Audience: older Uzbek Muslim men with prostate adenoma (BPH), mostly local. Show their daily life (day AND night,
  tahorat/namoz, juma, to'y/ma'raka, the road); respectful, never shaming ("uyaladigan narsa emas"); every man
  should see himself.

## 2. Honesty (owner rule 2026-12-11, verbatim)
> "Videoda aniq boshqa clinica nomi aytilmasin, va raqamlar aniq bo'lsin, hichqanday yolg'on yoki xatoliklar
> bo'lmasin, maqsadimiz xalqni aldamasdan chin dildan sof xizmat qilish bo'lishi kerak"

- No other clinic's name; no other Uzbek clinic's or city's results (that sends patients away).
- Every number exact and sourced (PubMed, checked against the abstract itself, with the source's exact wording:
  "operations" not "patients"). When studies disagree, say so. No prices unless the owner gives them.
- Sources go into the YouTube description, never on screen.
- **Confirmed by the owner, usable without asking again:** (1) Yangi Zamon performs MiLEP and HoLEP in Navoiy;
  (2) everything from examination to operation is in one place; (3) its urologists are experienced;
  (4) there are conditions to stay and be treated, no need to go elsewhere.
- **Not confirmed:** "Навоийда илк бор" / "first in Navoiy". Never claim it. No doctor names or numbers yet
  (a separate film about the doctors is planned).
- Claims marked `check: true` in shots.json go to the owner / Aziz aka before voicing.

## 3. Language and names
- Everything the viewer reads is **Cyrillic** (2026-12-11): screen text, titles, covers, captions, folder and file
  names, YouTube title, description, chapters, tags. HoLEP → ХОЛЕП, MiLEP → МИЛЕП, YouTube → Ютуб.
  Only scientific sources (authors, journals, PMIDs, URLs) stay Latin.
- Narration (TTS input) is Latin, numbers written as words, short sentences, plain words, one even tempo; hard
  words are rephrased (e.g. avoid "transuretral rezeksiya", "golmiy", "kateter", "fiziologik").
- Plain-language term first, the technical name after (title "Простата аденомасини лазер билан даволаш — ХОЛЕП
  ва МИЛЕП"). In headlines MiLEP may lead ("МИЛЕП энди Навоийда!").
- Clinic/channel names: one font, one weight, ALL CAPS, never a big name plus a small subtitle.
- No ":" in titles (macOS file names); use " — ".

## 4. Story (DocFilm style, owner's favourite since 2026-12-09)
- Documentary, staged, exact data; **one sentence = one scene with its own animated object**.
- **Hook first (≈ 25 s):** 4-5 second-person questions ("…turasizmi?"), "siz yolg'iz emassiz" + one striking
  number, why waiting is bad, then the promise ("Bu videoda…").
- Disease chapter: day AND night symptoms (never "only at night"), what happens if untreated (worse with time).
- Method chapters open with "Birinchi usul — …"; the chapter numeral equals the spoken ordinal.
- Close the circle: "Belgilarni sezsangiz, kechiktirmang".
- No subtitles in the films (asked, then withdrawn 2026-12-09). Reels do have captions (§8).
- **No repeats between films (2026-12-11):** the same audience watches every film. New wording, a different
  object for a recurring fact, never "see our previous video". Clinic call/care cards may repeat.

## 5. Look
- Premium "viral" gold look: warm black / warm ivory backgrounds, moving gold (edge light, rim, particles),
  vivid object colours, glow, 3D gold numerals. Old methods = black + film grain; laser era = bright ivory.
  Red/green only for bad/good numbers. Never the old one-tone navy.
- Cuts are fades only (no circle/iris/scan reveals); chapters fade through a gold bloom.
- Never a line, ring, grid or light streak across text; title-safe margins; one-line headlines.
- Max one meaningful Lottie per shot.

## 6. Clinic presence in every film
- **End card** (voiced by the film's own voice, 6 s reading hold, the film's own music continues): pill
  `ЯНГИ ЗАМОН УРОЛОГИЯ ТИББИЁТ МАРКАЗИ`, "Қўнғироқ қилинг ва консультацияга ёзилинг", phone (largest), site,
  address, QR, "Кунингиз хайрли ўтсин!". Data only from `studio/src/medkit/brand.ts`; never invent contacts.
- **Mid-film mentions (2026-12-10):** 3-5 short voiced lines where the story invites them: clinic name,
  "tajribali urologlar", "yotib davolanish uchun barcha sharoit bor, boshqa joyga borish shart emas", the phone
  said as words ("To'qson to'qqiz. Besh yuz to'rt. Nol uch. Nol uch.").
- **Logo coin** (`brand/logo_kirill.png`) top right in films, a slight float and a spin every ~24 s; hidden on
  clinic shots and the end card. **No logo on covers. No logo coin in Instagram reels** (2026-12-11: Instagram
  shows the profile picture); in reels the logo appears only on the closing clinic card.
- No contact bars mid-film; no "obuna bo'ling / layk bosing" CTAs.
- Under every video, the owner's Latin clinic text (`CLINIC_DESCRIPTION` in brand.ts).

## 7. Covers (thumbnails)
- **One cover per film**, rendered in Remotion only; no A/B sets (rejected), no PIL, no footage frames.
- It shows **the older patient himself in his situation** (doppi, grey beard, worried face, hand on the lower belly),
  big and expressive, next to a huge second-person question; check it at 960 px wide.
- **Each film's cover must look different (2026-12-11, "Thumbnail birxil bo'lmasin"):** new question, new scene,
  different layout (`artLeft`/`artRight`) and frame (`disc`/`arch`). Example: film 2 = road scene with signs
  ТОШКЕНТ 445 КМ / ФАРҒОНА 625 КМ, "ДАВОЛАНИШГА ТОШКЕНТГА БОРАСИЗМИ?" → "МИЛЕП — НАВОИЙНИНГ ЎЗИДА".
- 3840×2160 JPG under 2 MB, embedded into the film file.

## 8. Instagram reels (2026-12-11)
- One reel per film, **45-60 s** (shorter 25-30 s versions were offered and declined), vertical.
- Final in **4K vertical 2160×3840** ("to'liq 4K"); Instagram downscales, the 4K file is the master.
- Cyrillic captions, 2-3 words, the spoken word in gold, above Instagram's bottom UI; headline at the top.
- Reuses the film's approved voice takes (no new voicing, 0 credits). Structure: hook question → solution →
  "Navoiyning o'zida" → clinic call line, which becomes the vertical clinic card with phone and address.
- Objects big and well framed ("kadr o'lchamlari yaxshiroq bo'lsin"), nothing clipped, nothing under captions.
- Pill "ЯНГИ ЗАМОН · НАВОИЙ" centred at the top; no logo coin.
- Suggested Instagram caption: a short question + phone; cover = the first frame (hook question + patient).

## 9. YouTube publishing
- Files per film: `<title> — Ютуб.txt` with sections САРЛАВҲА / ТАВСИФ / ТЕГЛАР (each pasted into its own field),
  chapters ("Мундарижа") and sources ("Манбалар") inside the description.
- Limits: description ≤ 5000 characters, no `<` `>`; tags ≤ 500 characters, comma-separated, **no quotes**.
- Custom thumbnails need YouTube phone verification. For the owner the SMS code never arrives (weeks, everything
  tried). Advice given: another number/operator, VPN off, country Uzbekistan, the primary channel owner account,
  voice call instead of SMS, wait 24 h. Meanwhile the owner uploads without a custom thumbnail and adds it later.
- The channel banner is the owner's own (navy). A banner in the film style was made, then "Banner kerak emas":
  do not make banners.

## 10. Workflow, voice and credits
- **Review order (2026-12-10):** script (SSENARIY.md) + stills + silent 1080p draft → owner approves → voice →
  mix → 1080p draft with voice → owner watches → only then 4K final. The owner stopped a 4K render that started
  straight after voicing.
- Voice: ElevenLabs `eleven_v4`, **Farruh – Confident** (`9TwIsobDB8LwfbmaVTlt`) for DocFilms; Rustamjon for
  the older MedKit films. One take per line; re-voice only lines the Uzbek ASR really flags ("max tejagan holda").
  The ASR always mishears the phone digits; the owner confirmed by ear that the voice is right: do not re-voice it.
- Check credits (`elevenlabs user subscription get`) before voicing; a 7-min film ≈ 6 000 credits.
- Quality: Uzbek ASR `navai-uz/whisper-small-uzbek` for voice QC (never vanilla Whisper); flicker/freeze QA on
  every render; −14 LUFS.

## 11. Files and output
- One folder per film: `data/output/<title>/` with `<title>.mp4`, `.jpg`, `— Ютуб.txt`, `— текшириш.txt`,
  `— Инстаграм рилс.mp4`. Nothing else in data/output (drafts stay in `data/jobs/remotion/<name>/`).
- The owner moves finished films to `~/Downloads` themselves; never touch those copies.
- Finished films are closed: after delivery the owner may ask to delete job data ("faqat componentlarni qoldir").
  Reusable parts stay: the kit, `templates/docfilm/`, shared clinic card takes.

## 12. Working with the owner
- Answer in Uzbek (Latin), short, with one recommendation; the owner prefers to decide on a clear proposal.
- Fewer tokens, more result: reuse components, write only shots.json, do not re-read the TSX.
- **One chat per film** (2026-12-11); important decisions go into this file and memory so a new chat knows them.
- Ask before deleting; deletions go to the macOS Trash. Commit/push only when the owner asks.

## 13. Decision log
| Date | Decision |
|---|---|
| 2026-12-05 | ElevenLabs Starter plan; Uzbek ASR QC; CPU TTS (MPS slower) |
| 2026-12-06 | Picture/motion/covers only in Remotion; MedKit rebuild with the original voice |
| 2026-12-07 | Clinic end card in every film; each film its own cover |
| 2026-12-09 | DocFilm style chosen for all future films; disease chapter + hook; premium gold look; no on-screen sources |
| 2026-12-10 | Review order (draft before 4K); logo coin in films; clinic mentions mid-film; chapter numerals = spoken ordinal |
| 2026-12-11 | Goal "MiLEP is in Navoiy"; honesty rule; no repeats between films; covers must differ; all names Cyrillic; one folder per film; no banner; Instagram reels 45-60 s, no logo, 4K; films closed, job data cleared |
