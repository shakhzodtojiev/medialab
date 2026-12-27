/**
 * What the catalogue objects are drawn with: the shot clock, eased spans and pops, gold paint servers and glow. The
 * full-frame scenes and all titles have their own building blocks (scenes/ui.tsx). All motion is frame-driven
 * (useCurrentFrame/interpolate/spring).
 */
import type { Script } from "./script";
import React, { createContext, useContext } from "react";
import { Easing, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { Pal, look, pal } from "./theme";

export const EASE = Easing.bezier(0.2, 0, 0, 1);
export const clamp = (x: number, lo = 0, hi = 1) => Math.max(lo, Math.min(hi, x));

export type Shot = {
  id: number | string; chapter: string; lottie?: string; lottiePos?: "left" | "right"; era: "archive" | "modern" | "burn"; kind: string; p?: Record<string, any>;
  title?: string; src?: string; check?: boolean; start: number; end: number; speech: [number, number];
  /** dusk: the hour the sky reaches in this scene (26 = two at night) · arena: "a" blue, "b" orange, "both" */
  hour?: number; side?: "a" | "b" | "both" | number;
  /** the style's signature cut into this scene (default: at a new chapter; false = a quiet one) */
  cut?: boolean;
};
export type DocProps = {
  propsFile?: string; name?: string; fps?: number; width?: number; height?: number; durationSec?: number;
  chapters?: { id: string; label: string }[]; timeline?: { year: string; label: string }[];
  audio?: string | null; estimated?: boolean; shots?: Shot[]; clinic?: boolean;
  /** clinic logo file in studio/public (3D coin, top right); null = none */
  logo?: string | null;
  /** on-screen script, from the video's project: "cyrillic" (default) or "latin"; see script.ts */
  script?: Script;
  /** one of the 12 styles, golden by default (looks.ts, studio/styles.json) */
  style?: string;
};

type Clock = { durFrames: number; from: number; eraAt: (globalFrame: number) => number; timeline: { year: string; label: string }[] };
export const ShotClock = createContext<Clock>({ durFrames: 1, from: 0, eraAt: () => 0, timeline: [] });

/** A drawing that stands across a cut (`keep`): only the words change. `stood`: the frames it stood before this shot; `run`: all
 *  the shots it stands in; `before`, `after`: the neighbours that show it too. */
export type Standing = { stood: number; run: Shot[]; before?: Shot; after?: Shot };
export const StandCtx = createContext<Standing>({ stood: 0, run: [] });
/** How the words leave when the drawing stays for the next shot (set in the last frames of a shot). */
export const LeaveCtx = createContext<React.CSSProperties | undefined>(undefined);
/** Inside a standing drawing: frames to add, so what sways goes on swaying. */
export const IdleCtx = createContext(0);

/** Shot progress k (0..1), seconds, and the palette at this frame. */
export function useShot() {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const c = useContext(ShotClock);
  const m = c.eraAt(c.from + frame);
  return { frame, fps, k: clamp(frame / c.durFrames), ts: frame / fps, dur: c.durFrames, m, P: pal(m), timeline: c.timeline };
}

/** Eased 0..1 between shot progress a and b. */
export function useSpan() {
  const { k } = useShot();
  return (a: number, b: number, ease = EASE) => (b <= a ? (k >= b ? 1 : 0) : ease(clamp((k - a) / (b - a))));
}

/** Spring 0..1 (overshoots) starting at shot progress `at`. */
export function usePopAt(at: number, damping = 13) {
  const { frame, fps, dur } = useShot();
  return spring({ frame: frame - Math.round(at * dur), fps, config: { damping, stiffness: 150, mass: 0.7 } });
}

/** Gold paint servers shared by every object SVG (url(#dfGold) on black, url(#dfGoldL) on ivory):
 *  polished gold with a bright highlight that sweeps across the stage every ~3.6 s. */
export const GoldDefs: React.FC = () => {
  const frame = useCurrentFrame();
  const shift = ((frame % 90) / 90) * 3200 - 1100;
  const { dark: d, light: l } = look().grad;
  return (
    <svg width={0} height={0} style={{ position: "absolute" }}>
      <defs>
        <linearGradient id="dfGold" gradientUnits="userSpaceOnUse" x1={-700} y1={-200} x2={700} y2={200} gradientTransform={`translate(${shift} 0)`}>
          {[0, 0.4, 0.5, 0.6, 1].map((o, i) => <stop key={i} offset={o} stopColor={d[i]} />)}
        </linearGradient>
        <linearGradient id="dfGoldL" gradientUnits="userSpaceOnUse" x1={-700} y1={-200} x2={700} y2={200} gradientTransform={`translate(${shift} 0)`}>
          {[0, 0.4, 0.5, 0.6, 1].map((o, i) => <stop key={i} offset={o} stopColor={l[i]} />)}
        </linearGradient>
      </defs>
    </svg>
  );
};

/** Glow for everything on the stage: warm gold bloom on black, soft gold lift on ivory. */
export const glowFilter = (m: number) => look().glow(m);

export { EraBackdrop } from "./backdrops";
export type { Pal };
