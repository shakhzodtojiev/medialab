/**
 * The moving edge of a "clip" cut: along it the new scene uncovers the old one (a page turns, a lens opens, columns drop, a
 * drop spreads). The scenes (cuts.tsx) and the footage under them (scenes/footage.tsx) change along the same edge.
 */
import type React from "react";
import { Easing } from "remotion";
import { BLOB_Y, blobRadius } from "./backdrops";
import type { Skin } from "./theme";

export const clamp = (x: number, lo = 0, hi = 1) => Math.max(lo, Math.min(hi, x));
export const INOUT = Easing.bezier(0.6, 0, 0.2, 1);
export type Cut = Skin["cut"];

export const columnEdge = (t: number, W: number, H: number, n: number) => {
  const at = (c: number) => INOUT(clamp((t * 1.5 - (c / n) * 0.5) / 1)) * H * 1.01;
  const w = W / n;
  const steps = Array.from({ length: n }, (_, c) => ({ x: c * w, y: at(c), w }));
  const top = [`0 0`, `${W}px 0`];
  const line: string[] = [];
  for (let c = n - 1; c >= 0; c--) line.push(`${(steps[c].x + w).toFixed(1)}px ${steps[c].y.toFixed(1)}px`, `${steps[c].x.toFixed(1)}px ${steps[c].y.toFixed(1)}px`);
  return { steps, above: `polygon(${[...top, ...line].join(",")})`, below: `polygon(${[...line, `0 ${H}px`, `${W}px ${H}px`].join(",")})` };
};
export const cols = (v: boolean) => (v ? 4 : 7);
export const pageLine = (t: number, len: number) => len * (1 - INOUT(clamp(t)) * 1.02);
export const scopeR = (t: number, W: number, H: number) => INOUT(clamp(t)) * (Math.hypot(W, H) / 2) * 1.03;

/** A "clip" cut at 0..1 of its time: what of the new layer is already uncovered… */
export const edgeIn = (cut: Cut, e: number, W: number, H: number): React.CSSProperties => {
  switch (cut) {
    case "page": return { clipPath: H > W ? `inset(${pageLine(e, H).toFixed(1)}px 0 0 0)` : `inset(0 0 0 ${pageLine(e, W).toFixed(1)}px)` };
    case "scope": return { clipPath: `circle(${scopeR(e, W, H).toFixed(1)}px at 50% 50%)` };
    case "columns": return { clipPath: columnEdge(e, W, H, cols(H > W)).above };
    case "blob": return { clipPath: `circle(${blobRadius(e, W, H).toFixed(1)}px at 50% ${BLOB_Y * 100}%)` };
    default: return {};
  }
};
/** …and what is left of the old one. */
export const edgeOut = (cut: Cut, x: number, W: number, H: number): React.CSSProperties => {
  const inv = (r: number, cy: string) => { const g = `radial-gradient(circle at 50% ${cy}, transparent ${(r - 0.7).toFixed(1)}px, black ${(r + 0.7).toFixed(1)}px)`; return { WebkitMaskImage: g, maskImage: g }; };
  switch (cut) {
    case "page": return { clipPath: H > W ? `inset(0 0 ${(H - pageLine(x, H)).toFixed(1)}px 0)` : `inset(0 ${(W - pageLine(x, W)).toFixed(1)}px 0 0)` };
    case "scope": return inv(scopeR(x, W, H), "50%");
    case "columns": return { clipPath: columnEdge(x, W, H, cols(H > W)).below };
    case "blob": return inv(blobRadius(x, W, H), `${BLOB_Y * 100}%`);
    default: return {};
  }
};
