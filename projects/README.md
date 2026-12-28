# Projects

Every video belongs to one of these four projects (YouTube channels). A video names its project in its spec,
`"project": "<name>"`, and the project decides the rest:

| Project | Script of everything the viewer reads | Clinic (Yangi Zamon urologiya, Navoiy) |
|---|---|---|
| `yangizamonurologiya` | Latin | yes |
| `prostataadenomasi` | Cyrillic | yes |
| `shakhzodtojiev` | Latin | no |
| `tizimmuhandisi` | Latin | no |

The settings are `<project>/project.json`: `{"script": "latin" | "cyrillic", "clinic": true | false}`.

* **Script:** titles, on-screen texts, captions, covers and descriptions. The checks stop a video with a text in the
  wrong script. The voice text (`narration`, `say`) is always Latin, a voice model reads Cyrillic wrong; Cyrillic captions are made from it.
* **Clinic:** the clinic's logo, end card, phone, address, description text and Farruh's voice. Where it is `false`
  none of them can appear, and each spec names its own voice.

## Rules

Each project has its own rules, which win there over the common [RULES.md](../RULES.md):

| Project | Its rules | Also |
|---|---|---|
| `yangizamonurologiya` | [RULES.md](yangizamonurologiya/RULES.md) | [CLINIC_RULES.md](CLINIC_RULES.md) |
| `prostataadenomasi` | [RULES.md](prostataadenomasi/RULES.md) | [CLINIC_RULES.md](CLINIC_RULES.md) |
| `shakhzodtojiev` | [RULES.md](shakhzodtojiev/RULES.md) | |
| `tizimmuhandisi` | [RULES.md](tizimmuhandisi/RULES.md) | |

What a doctor or the owner says about one project's videos is written into that project's file the same day. What must not
be public goes into a git-ignored `RULES.private.md` beside it.

## Finished videos

They go to `~/Downloads/medialab/`, never into the repository:

```text
~/Downloads/medialab/<project>/<film title>/           the film, its cover, its text and its subtitle file
~/Downloads/medialab/<project>/shorts/<Short title>/   every Short of the project, cut from a film or not
```

The title names the folder and every file in it (`<title>.mp4`, `.jpg`, `.txt`; `.srt` holds a long video's subtitles
for YouTube, which are never in its picture). It is short and says the topic alone, at most 50 characters: «Buyrak toshi va
siydik rangi», not «Buyrak toshi va siydik rangi — qancha suv ichish kerak».

The repository keeps only what makes new videos. Once the owner says a video is finished, its spec, texts, voice takes
and drafts are deleted (`clean <job> --finished`).

## Videos to work on

The owner puts their own videos (filmed clips, videos to cut or dub) into the project's `input` folder:

```text
~/Downloads/medialab/<project>/input/                  one video, or a folder of clips that belong together
```

The folder says which project the video is for; it is not asked again. The files there are the originals: they are only
read. The owner deletes them there once the video is finished. Work files go to `data/jobs/<job>/`. Videos taken from YouTube with
`./medialab download` still go to `data/input/`.

## A new project

Add `projects/<name>/project.json` with the two settings and `projects/<name>/RULES.md`, name the rules file in `CLAUDE.md` and
in the table of `RULES.md` §9, and make `~/Downloads/medialab/<name>/input/`. The name is the folder in Downloads.

## Ideas for new videos

* Kidney stone, a patient's own story (clinic): told by a patient who agrees to be filmed. The patient is still to be
  found.
