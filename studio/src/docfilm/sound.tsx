/**
 * Sound of a video besides the voice: every scene names its few sound moments (scenes/*.tsx `cues`), a signature cut has
 * its own, and the style's music runs underneath, lower while someone speaks. Clear, few sounds: when two different
 * ones fall closer than 0.4 s, only the weightier is played. A sound is loudest when its picture lands: a swell starts
 * that much earlier (SOURCES.json `peak`, measured from the files), a dry hit one frame before.
 * Files: studio/public/sfx/keynote (Mixkit free licence, SOURCES.json; made by src/audio/keynote_sfx.py).
 */
import { Audio } from "@remotion/media";
import React from "react";
import { Sequence, staticFile, useVideoConfig } from "remotion";
import PACK from "../../public/sfx/keynote/SOURCES.json";
import { CutPlan, isTurn } from "./cuts";
import type { Shot } from "./kit";
import type { Cue } from "./scenes/head";
import { Skin, look } from "./theme";

export const VOLUME = {
  bad: 0.6, count: 0.22, cut: 0.45, good: 0.7, hi: 0.4, land: 0.8, marker: 0.35, mask: 0.45, msg: 0.6, night: 0.45, num: 0.85, paper: 0.7, phone: 0.5,
  result: 0.9, row: 0.5, slide: 0.45, sparkle: 0.35, split: 0.6, stamp: 0.9, tap: 0.45, tick: 0.3, typing: 0.22, vs: 0.9, whip: 0.42, zoom: 0.55,
} as const;
export type Sound = keyof typeof VOLUME;

/** The weightier sound wins when two meet. */
const WEIGHT: Sound[] = ["count", "typing", "tick", "hi", "tap", "marker", "sparkle", "slide", "row", "mask", "cut", "whip", "night", "phone", "zoom", "paper", "msg", "split", "bad", "good", "land", "num", "vs", "result", "stamp"];
/** beds under a picture that builds up; they may run into a hit */
const BED = new Set<Sound>(["count", "typing"]);
const CUT_SOUND: Record<Skin["cut"], Sound> = {
  dissolve: "mask", push: "slide", swipe: "slide", drift: "mask", page: "paper", scope: "zoom", columns: "paper", blob: "zoom", tiles: "zoom", sheets: "paper", stripes: "whip", halves: "whip",
};

/** `t`: when the picture lands, in seconds */
type Hit = { t: number; s: Sound; v: number };
export function soundMoments(shots: Shot[], cuesOf: (s: Shot) => Cue[], plans: CutPlan[], fps: number): Hit[] {
  const hits: Hit[] = [];
  shots.forEach((s, i) => {
    const pl = plans[i];
    if (pl && pl.kind !== "none" && pl.kind !== "quiet" && isTurn(shots, i)) {
      const c = CUT_SOUND[pl.cut];
      // a covering cut closes on the change; the others move fastest a third of the way in
      hits.push({ t: s.start + (pl.kind === "over" ? 0 : pl.frames / fps / 3), s: c, v: VOLUME[c] });
    }
    for (const c of cuesOf(s)) hits.push({ t: s.start + c.at * (s.end - s.start) + (c.after ?? 0), s: c.s, v: c.v ?? VOLUME[c.s] });
  });
  hits.sort((a, b) => a.t - b.t);
  const out: Hit[] = [];
  for (const h of hits) {
    const p = [...out].reverse().find((q) => !BED.has(q.s));
    if (!BED.has(h.s) && p && p.s !== h.s && h.t - p.t < 0.4) {
      if (WEIGHT.indexOf(h.s) > WEIGHT.indexOf(p.s)) out[out.indexOf(p)] = h;
      continue;
    }
    out.push(h);
  }
  return out;
}

export const SoundTrack: React.FC<{ hits: Hit[] }> = ({ hits }) => {
  const { fps, durationInFrames } = useVideoConfig();
  return (
    <>
      {hits.map((h, i) => {
        const at = Math.round((h.t - PACK.peak[h.s]) * fps) - 1;
        const from = Math.max(0, at), late = from - at; // no room for the whole swell at the very start: it fades in further on
        return from >= durationInFrames - 2 ? null : (
          <Sequence key={i} name={`sound ${h.s}`} from={from} durationInFrames={Math.min(3 * fps, durationInFrames - from)} layout="none">
            <Audio src={staticFile(`sfx/keynote/${h.s}.wav`)} trimBefore={late > 1 ? late : undefined} volume={late > 1 ? (f) => h.v * Math.min(1, (f + 1) / 5) : h.v} />
          </Sequence>
        );
      })}
    </>
  );
};

/** One track per style, chosen by its pace: quiet for the calm looks, quick for the loud ones (Mixkit free licence). */
export const STYLE_MUSIC: Record<string, string> = {
  golden: "music/mixkit_443.mp3", lumen: "music/mixkit_440.mp3", notebook: "music/mixkit_31.mp3", atlas: "music/mixkit_480.mp3", editorial: "music/mixkit_726.mp3", neon: "music/mixkit_127.mp3",
  paper: "music/mixkit_175.mp3", messenger: "music/mixkit_173.mp3", dusk: "music/mixkit_440.mp3", hazard: "music/mixkit_33.mp3", arena: "music/mixkit_160.mp3", confetti: "music/mixkit_175.mp3",
};
/** The style's own track: 0.34 of its level alone, 0.12 under a voice, in and out softly;
 *  0.05 under a filmed person (`who`): they speak in a noisy room, not into a microphone. */
export const StyleMusic: React.FC<{ shots: Shot[]; voiced: boolean; file?: string }> = ({ shots, voiced, file }) => {
  const { fps, durationInFrames } = useVideoConfig();
  const src = file ?? STYLE_MUSIC[look().name];
  const spans = voiced ? shots.map((s) => [s.start + s.speech[0] * (s.end - s.start), s.start + s.speech[1] * (s.end - s.start), (s as { who?: string }).who ? 0.29 : 0.22]) : [];
  const vol = (f: number) => {
    const t = f / fps;
    const down = Math.max(0, ...spans.map(([a, b, d]) => d * Math.max(0, 1 - (t < a ? a - t : t > b ? t - b : 0) / 0.45)));
    const edge = Math.min(1, f / (0.8 * fps), (durationInFrames - f) / (1.6 * fps));
    return Math.max(0, edge) * (0.34 - down);
  };
  return <Audio src={staticFile(src)} loop volume={vol} />;
};
