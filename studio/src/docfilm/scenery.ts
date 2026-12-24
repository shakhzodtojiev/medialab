/**
 * What the backdrop of a style needs to know about the video besides the era: which scene is on (confetti changes its
 * colour every scene), the hour of the day (dusk: the sky follows it) and whose side the scene is on (arena: blue
 * against orange). The root compositions compute it once per frame from the shots.
 */
import { createContext, useContext } from "react";
import { Easing } from "remotion";
import type { Shot } from "./kit";

export type Scenery = {
  /** scene on screen and the one before it */
  i: number; prev: number;
  /** 0..1: how far the change from `prev` to `i` has come */
  into: number;
  /** hours, may run past 24 (26 = two in the morning) */
  hour: number;
  /** the blue side's share of the frame, 0..1 */
  side: number;
};
export const SceneryCtx = createContext<Scenery>({ i: 0, prev: 0, into: 1, hour: 22, side: 0.5 });
export const useScenery = () => useContext(SceneryCtx);

/** In a scene of one side the border only cuts a corner of the frame: it never runs behind the words. */
export const SIDES: Record<string, number> = { a: 0.995, b: 0.005, both: 0.5 };
/** Scenes that show both corners at once; the other scenes stand in one corner's colour, or on `side` of the shot (a, b, both, or 0..1). */
const BOTH = new Set(["duel", "swap", "score"]);
const SMOOTH = Easing.bezier(0.45, 0, 0.2, 1);
const clamp = (x: number) => Math.max(0, Math.min(1, x));

/** `cuts` = the cut into every shot (cuts.tsx): the scenery changes with it, behind the cover when something covers the frame. */
export function makeScenery(shots: Shot[], fps: number, cuts: { kind: string; frames: number }[]) {
  // the hour a scene ends at; a scene without one keeps the last
  // (1.5 in a spec = half past one at night = 25.5: the sky runs on, never back)
  const late = (q: number) => (q < 12 ? q + 24 : q);
  let h = late(shots.find((s) => s.hour != null)?.hour ?? 21);
  const hours = shots.map((s) => (h = s.hour == null ? h : late(s.hour)));
  let last = 0.08;
  const sides = shots.map((s) => {
    if (s.side != null) return typeof s.side === "number" ? s.side : SIDES[s.side] ?? 0.5;
    if (BOTH.has(s.kind)) return 0.5;
    last = last > 0.5 ? SIDES.b : SIDES.a;
    return last;
  });
  const span = shots.map((s, i) => { const at = Math.round(s.start * fps), c = cuts[i]; return c?.kind === "over" ? [at - 1, 1] : [at, Math.max(8, c?.frames ?? 8)]; });
  return (gf: number): Scenery => {
    const t = gf / fps;
    let i = shots.length - 1;
    while (i > 0 && gf < span[i][0]) i--;
    const s = shots[i];
    if (!s) return { i: 0, prev: 0, into: 1, hour: h, side: 0.5 };
    const prev = Math.max(0, i - 1);
    const into = i === 0 ? 1 : clamp((gf - span[i][0]) / span[i][1]);
    const k = clamp((t - s.start) / Math.max(0.01, s.end - s.start));
    const from = i === 0 ? hours[0] - 0.35 : hours[prev];
    return { i, prev, into, hour: from + (hours[i] - from) * SMOOTH(k), side: sides[prev] + (sides[i] - sides[prev]) * SMOOTH(into) };
  };
}
