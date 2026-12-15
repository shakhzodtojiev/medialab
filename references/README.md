# references

Pictures and clips the new videos should look like (Pinterest and elsewhere). Only to look at: their look is
rebuilt in Remotion; their pixels never go into a video. Everything here except this file is git-ignored.

- `references/<name>/` — one folder per idea or per video; drop pictures (.jpg .png .webp .gif) and clips
  (.mp4 .mov) in. Save them at full size: in the Pinterest app use "Download image" (the original upload).
- `./medialab refs` — what is here. `./medialab refs frames <clip>` — stills of a clip.
- `./medialab refs pinterest [--board NAME]` — copies your own Pinterest boards at full size into
  `references/pinterest/<board>/` (official API; `PINTEREST_ACCESS_TOKEN` in `.env`).
