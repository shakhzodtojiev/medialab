/**
 * The one place where beat timing lives. beats.tsx animates with these numbers and fx.tsx puts sounds and
 * visual effects on exactly the same frames, so a stamp, a numeral or a chat message is heard when it is seen.
 */
import type { Beat, ViralSpec } from "./types";

/** seconds of a beat: its own `dur`, else estimated from what is said / shown */
export const beatSec = (b: Beat): number => {
  if (b.dur) return b.dur;
  const words = (s?: string) => (s ?? "").split(/\s+/).filter(Boolean).length;
  switch (b.type) {
    case "chat": return 1.5 + (b.messages ?? []).reduce((a, m) => a + 1 + words(m.text) * 0.32, 0);
    case "versus": return 3 + (b.rows ?? []).length * 1.8;
    case "split": return 7;
    case "slider": return Math.max(7, 1.2 + words(b.say ?? b.text) * 0.36);
    case "quiz": return 4.5;
    case "result": return 5;
    // a short end card (long outros lose viewers); voiced, the voice sets it
    case "cta": return 4.5;
    case "stat": return 5;
    default: return Math.max(2.8, 1.2 + words(b.say ?? b.text) * 0.36);
  }
};

export type Placed = { b: Beat; from: number; dur: number };
export const layout = (spec: ViralSpec, fps: number): Placed[] => {
  let at = 0;
  return spec.beats.map((b) => {
    const dur = Math.round(beatSec(b) * fps);
    const r = { b, from: at, dur };
    at += dur;
    return r;
  });
};

/** when the kinetic headline of a beat starts (frames) and the gap between words */
export const words = (b: Beat, dur: number, typeAnim: boolean): { at: number; per: number } => {
  switch (b.type) {
    case "hook": return { at: 4, per: typeAnim ? 4 : 3 };
    case "point": return { at: 7, per: 3 };
    case "stat": return { at: Math.round(dur * 0.3), per: 2 };
    case "myth": case "fact": return { at: 5, per: 3 };
    case "time": return { at: 10, per: 3 };
    case "quiz": return { at: 6, per: 2 };
    case "result": return { at: Math.round(dur * 0.3), per: 3 };
    case "art": return { at: 3, per: 3 };
    case "cta": case "versus": return { at: 2, per: 3 };
    default: return { at: 4, per: 3 };
  }
};

/** beat-progress moments (0..1) shared by animation and sound */
export const T = {
  statCount: [0.05, 0.45] as const,
  mythStamp: 0.42,
  factTick: 8, // frames
  splitDivider: [0.38, 0.52] as const,
  splitArrow: 0.5,
  vsBadge: 6, // frames
  quizTimer: [0.15, 0.95] as const,
  resultNeedle: [0.1, 0.5] as const,
  resultPill: 0.55,
  ctaPhone: 0.15,
  /** chat message i of n appears at this beat progress */
  msgAt: (i: number, n: number) => 0.04 + (i * 0.8) / Math.max(1, n),
  /** a doctor's answer shows typing dots for this much progress before it */
  typing: 0.07,
  /** versus row i of n lands */
  rowAt: (i: number, n: number) => 0.18 + (i * 0.62) / Math.max(1, n),
};
