/**
 * How one scene gives way to the next. Every style has one signature cut (a page turns, sheets of paper sweep over, the
 * tape runs across…) for the places that matter: a new chapter, the turn from the dark page to the light one (a Short has
 * one chapter, so this is where its cut is seen), or `"cut": true` on a shot. Between scenes of the same
 * chapter the cut is quiet: the old scene leaves just before the new one starts, so two texts never overlap.
 * Three kinds of signature cut:
 *   mix   the old scene leaves and the new one follows it at once, moving the same way (dissolve, push, swipe, drift);
 *         the old words are gone before the new ones show
 *   clip  the new scene uncovers the old one along an edge (page, scope, columns, blob)
 *   over  something covers the frame, the scene changes behind it (tiles, sheets, stripes, halves)
 * Two shots of the same catalogue object need no cut: the object holds while its content changes.
 */
import React from "react";
import { AbsoluteFill, Easing, random, useCurrentFrame, useVideoConfig } from "remotion";
import { BLOB_Y, blobRadius } from "./backdrops";
import type { Shot } from "./kit";
import { SCENES } from "./scenes";
import { Skin, look } from "./theme";

const clamp = (x: number, lo = 0, hi = 1) => Math.max(lo, Math.min(hi, x));
const INOUT = Easing.bezier(0.6, 0, 0.2, 1);
const OUT = Easing.bezier(0.16, 1, 0.3, 1);
const IN = Easing.bezier(0.5, 0, 0.9, 0.5);

type Cut = Skin["cut"];
const KIND: Record<Cut, "mix" | "clip" | "over"> = {
  dissolve: "mix", push: "mix", swipe: "mix", drift: "mix", page: "clip", scope: "clip", columns: "clip", blob: "clip",
  tiles: "over", sheets: "over", stripes: "over", halves: "over",
};
/** seconds of the signature cut in a film (a Short is a third quicker) */
const SEC: Record<Cut, number> = {
  dissolve: 0.7, push: 0.7, swipe: 0.6, drift: 0.9, page: 0.9, scope: 0.8, columns: 0.8, blob: 0.7, tiles: 0.9, sheets: 1, stripes: 0.8, halves: 0.9,
};
/** these styles change the same way at every scene: the change is part of the look */
const ALWAYS = new Set<Cut>(["push", "swipe", "drift", "blob", "dissolve"]);
/** seconds the old scene needs to leave at a quiet cut */
const QUIET = 0.22;
const LEAVE: Partial<Record<Cut, { x?: number; y?: number; s?: number }>> = {
  page: { x: -60 }, scope: { s: 1.05 }, columns: { y: -50 }, tiles: { x: -70 }, sheets: { y: 70 }, stripes: { x: -110 }, halves: { x: -110 },
};

export type CutPlan = { kind: "none" | "quiet" | "hold" | "mix" | "clip" | "over"; cut: Cut; frames: number };
/** seconds the new state of a held object needs to cover the old one, then the old one fades below it */
const HOLD = { over: 0.3, below: 0.5 };
/** The page a shot opens on and the one it leaves: "burn" starts on the old page and ends on the new one. */
const opens = (s: Shot) => s.era !== "archive" && s.era !== "burn", leaves = (s: Shot) => s.era !== "archive";
/** Shot `i` is a place that matters: it gets the style's signature cut and its sound. */
export const isTurn = (shots: Shot[], i: number) => i > 0 && (shots[i].cut === true || shots[i].kind === "part" || shots[i].chapter !== shots[i - 1].chapter || opens(shots[i]) !== leaves(shots[i - 1]));
/** The cut into shot `i`. */
export function planCut(shots: Shot[], i: number, fps: number, vertical: boolean): CutPlan {
  const cut = look().skin.cut;
  if (i <= 0 || i >= shots.length) return { kind: "none", cut, frames: 0 };
  const s = shots[i];
  if (s.kind === shots[i - 1].kind && !SCENES[s.kind] && s.cut !== true) return { kind: "hold", cut, frames: Math.round((HOLD.over + HOLD.below) * fps) };
  const strong = s.cut ?? (ALWAYS.has(cut) || isTurn(shots, i) || s.kind.startsWith("clinic"));
  if (!strong) return { kind: "quiet", cut, frames: Math.round(QUIET * fps) };
  return { kind: KIND[cut], cut, frames: Math.round(SEC[cut] * (vertical ? 0.72 : 1) * fps) };
}

const columnEdge = (t: number, W: number, H: number, n: number) => {
  const at = (c: number) => INOUT(clamp((t * 1.5 - (c / n) * 0.5) / 1)) * H * 1.01;
  const w = W / n;
  const steps = Array.from({ length: n }, (_, c) => ({ x: c * w, y: at(c), w }));
  const top = [`0 0`, `${W}px 0`];
  const line: string[] = [];
  for (let c = n - 1; c >= 0; c--) line.push(`${(steps[c].x + w).toFixed(1)}px ${steps[c].y.toFixed(1)}px`, `${steps[c].x.toFixed(1)}px ${steps[c].y.toFixed(1)}px`);
  return { steps, above: `polygon(${[...top, ...line].join(",")})`, below: `polygon(${[...line, `0 ${H}px`, `${W}px ${H}px`].join(",")})` };
};
const cols = (v: boolean) => (v ? 4 : 7);
const pageLine = (t: number, len: number) => len * (1 - INOUT(clamp(t)) * 1.02);
const scopeR = (t: number, W: number, H: number) => INOUT(clamp(t)) * (Math.hypot(W, H) / 2) * 1.03;

/** The layer of one scene: how it comes in at `enter` and leaves at `exit`. */
export const SceneLayer: React.FC<{ durFrames: number; enter: CutPlan; exit: CutPlan; children: React.ReactNode }> = ({ durFrames, enter, exit, children }) => {
  const frame = useCurrentFrame();
  const { width: W, height: H } = useVideoConfig();
  const v = H > W;
  let st: React.CSSProperties = {};
  const e = enter.kind === "mix" || enter.kind === "clip" ? clamp(frame / enter.frames) : 1;
  if (e < 1) {
    switch (enter.cut) {
      case "dissolve": st = { opacity: OUT(clamp((e - 0.36) / 0.64)), scale: String(1.025 - 0.025 * OUT(e)) }; break;
      case "push": st = { opacity: clamp((e - 0.27) / 0.28), translate: `${((1 - OUT(e)) * W * 0.42).toFixed(1)}px 0` }; break;
      case "swipe": st = { opacity: clamp((e - 0.27) / 0.28), translate: `0 ${((1 - OUT(e)) * H * 0.3).toFixed(1)}px` }; break;
      case "drift": st = { opacity: clamp((e - 0.4) / 0.45), translate: `0 ${((1 - OUT(e)) * 70).toFixed(1)}px` }; break;
      case "page": st = { clipPath: v ? `inset(${pageLine(e, H).toFixed(1)}px 0 0 0)` : `inset(0 0 0 ${pageLine(e, W).toFixed(1)}px)` }; break;
      case "scope": st = { clipPath: `circle(${scopeR(e, W, H).toFixed(1)}px at 50% 50%)` }; break;
      case "columns": st = { clipPath: columnEdge(e, W, H, cols(v)).above }; break;
      case "blob": st = { clipPath: `circle(${blobRadius(e, W, H).toFixed(1)}px at 50% ${BLOB_Y * 100}%)` }; break;
    }
  }
  if (enter.kind === "hold") st = { opacity: INOUT(clamp(frame / (enter.frames * HOLD.over / (HOLD.over + HOLD.below)))) };
  if (exit.kind === "hold") {
    const x = frame - durFrames - (exit.frames * HOLD.over) / (HOLD.over + HOLD.below);
    if (x > 0) st = { opacity: 1 - INOUT(clamp(x / ((exit.frames * HOLD.below) / (HOLD.over + HOLD.below)))) };
  } else if (exit.kind === "quiet") {
    const x = clamp((frame - (durFrames - exit.frames)) / exit.frames);
    const q = LEAVE[exit.cut] ?? { y: -40 };
    if (x > 0) st = { opacity: 1 - x * x, translate: `${((q.x ?? 0) * IN(x)).toFixed(1)}px ${((q.y ?? 0) * IN(x)).toFixed(1)}px`, scale: String(1 + ((q.s ?? 1) - 1) * IN(x)) };
  } else if (exit.kind === "mix" || exit.kind === "clip") {
    const x = clamp((frame - durFrames) / exit.frames);
    if (x > 0) {
      const inv = (r: number, cy: string) => { const g = `radial-gradient(circle at 50% ${cy}, transparent ${(r - 0.7).toFixed(1)}px, black ${(r + 0.7).toFixed(1)}px)`; return { WebkitMaskImage: g, maskImage: g }; };
      switch (exit.cut) {
        case "dissolve": st = { opacity: 1 - INOUT(clamp(x / 0.4)) }; break;
        case "push": st = { opacity: 1 - clamp(x / 0.3), translate: `${(-INOUT(x) * W * 0.3).toFixed(1)}px 0` }; break;
        case "swipe": st = { opacity: 1 - clamp(x / 0.3), translate: `0 ${(-INOUT(x) * H * 0.24).toFixed(1)}px` }; break;
        case "drift": st = { opacity: 1 - clamp(x / 0.42), translate: `0 ${(-IN(x) * 90).toFixed(1)}px` }; break;
        case "page": st = { clipPath: v ? `inset(0 0 ${(H - pageLine(x, H)).toFixed(1)}px 0)` : `inset(0 ${(W - pageLine(x, W)).toFixed(1)}px 0 0)` }; break;
        case "scope": st = inv(scopeR(x, W, H), "50%"); break;
        case "columns": st = { clipPath: columnEdge(x, W, H, cols(v)).below }; break;
        case "blob": st = inv(blobRadius(x, W, H), `${BLOB_Y * 100}%`); break;
      }
    }
  }
  return <AbsoluteFill style={st}>{children}</AbsoluteFill>;
};

/** What the signature cut draws on top; plays from `cutFrom` for `plan.frames`. `m` is the page now, `was` the page the
 * cut began on: what fills the frame keeps its colours to the end, it must not change them half way. */
export const CutOverlay: React.FC<{ plan: CutPlan; m: number; was: number; i: number }> = ({ plan, m, was, i }) => {
  const frame = useCurrentFrame();
  const { width: W, height: H } = useVideoConfig();
  const t = clamp((frame + 0.5) / plan.frames);
  const D = OVERLAYS[plan.cut];
  return D ? <AbsoluteFill style={{ overflow: "hidden" }}><D t={t} W={W} H={H} m={m} was={was} i={i} /></AbsoluteFill> : null;
};
/** First frame of the overlay: an "over" cut is centred on the change, the others start with it. */
export const cutFrom = (plan: CutPlan, at: number) => (plan.kind === "over" ? at - Math.round(plan.frames / 2) : at);

type OverP = { t: number; W: number; H: number; m: number; was: number; i: number };
/** 0 -> 1 while covering (first half), 1 -> 0 while uncovering */
const cover = (t: number, delay = 0, span = 1) => (t < 0.5 ? OUT(clamp((t * 2 - delay) / span)) : 1 - IN(clamp(((t - 0.5) * 2 - delay) / span)));

const OVERLAYS: Partial<Record<Cut, React.FC<OverP>>> = {
  // a sheet of the notebook turns over: its blank back passes over the old page
  page: ({ t, W, H, was }) => {
    const v = H > W;
    const len = v ? H : W;
    const x = pageLine(t, len), free = 2 * x - len;
    const [a, b, c] = was < 0.5 ? ["#d9c496", "#f3e7ca", "#c9b283"] : ["#e2d6ba", "#fdf9ee", "#d5c7a6"];
    const w = Math.max(0, x - free);
    const dir = v ? "0deg" : "270deg";
    const place = (from: number, size: number): React.CSSProperties => (v ? { left: 0, right: 0, top: from, height: size } : { top: 0, bottom: 0, left: from, width: size });
    return (
      <>
        <div style={{ position: "absolute", ...place(x, 90), background: `linear-gradient(${v ? "180deg" : "90deg"}, rgba(50,35,10,0.3), rgba(50,35,10,0))` }} />
        <div style={{ position: "absolute", ...place(free - 46, 46), background: `linear-gradient(${dir}, rgba(50,35,10,0.26), rgba(50,35,10,0))` }} />
        <div style={{ position: "absolute", ...place(free, w), background: `linear-gradient(${dir}, ${c} 0%, ${b} 9%, ${b} 52%, ${a} 90%, ${b} 100%)` }} />
      </>
    );
  },
  // a lens opens over the map
  scope: ({ t, W, H, m }) => {
    const r = scopeR(t, W, H), c = m < 0.5 ? "#5ad1ff" : "#1474d4", o = clamp((1 - t) * 4) * clamp(t * 10);
    return (
      <svg width={W} height={H} style={{ opacity: o }}>
        <circle cx={W / 2} cy={H / 2} r={r} fill="none" stroke={c} strokeWidth={7} />
        <circle cx={W / 2} cy={H / 2} r={r + 22} fill="none" stroke={c} strokeWidth={2} opacity={0.7} />
        {Array.from({ length: 24 }, (_, n) => {
          const a = (n / 24) * Math.PI * 2 + t * 0.5, l = n % 6 ? 16 : 40;
          return <line key={n} x1={W / 2 + Math.cos(a) * (r + 22)} y1={H / 2 + Math.sin(a) * (r + 22)} x2={W / 2 + Math.cos(a) * (r + 22 + l)} y2={H / 2 + Math.sin(a) * (r + 22 + l)} stroke={c} strokeWidth={4} />;
        })}
      </svg>
    );
  },
  // the columns of a newspaper drop one after another
  columns: ({ t, W, H, m }) => {
    const ink = m < 0.5 ? "#f4f1ea" : "#141414";
    return (
      <svg width={W} height={H}>
        {columnEdge(t, W, H, cols(H > W)).steps.map((s, n) => (s.y > 2 && s.y < H ? <g key={n}><rect x={s.x + 3} y={s.y - 8} width={s.w - 6} height={8} fill={n % 3 === 1 ? "#d62828" : ink} /><rect x={s.x + 3} y={s.y + 5} width={s.w - 6} height={2} fill={ink} opacity={0.6} /></g> : null))}
      </svg>
    );
  },
  // squares of light and dark fill the grid and empty it again
  tiles: ({ t, W, H }) => {
    const n = H > W ? 6 : 11, s = W / n, rows = Math.ceil(H / s);
    return (
      <svg width={W} height={H}>
        {Array.from({ length: n * rows }, (_, q) => {
          const c = q % n, r = Math.floor(q / n);
          const d = ((c / n + r / rows) / 2) * 0.62 + random(`ti${q}`) * 0.08;
          const g = cover(t, d, 0.3);
          if (g <= 0.004) return null;
          const z = s * 1.02 * g, z0 = random(`tc${q}`);
          return <rect key={q} x={c * s + s / 2 - z / 2} y={r * s + s / 2 - z / 2} width={z} height={z} rx={(1 - g) * s * 0.4} fill={z0 > 0.93 ? "#5ce1ff" : z0 > 0.86 ? "#8f7bff" : z0 > 0.5 ? "#221f5c" : "#1a1748"} />;
        })}
      </svg>
    );
  },
  // three sheets of coloured paper sweep up and away, one after the other: the last one in is already leaving when the
  // scene changes under the first, so the frame is never plain paper for more than a few frames
  sheets: ({ t, W, H, was }) => {
    const c = was < 0.5 ? ["#ff8f6b", "#ffb703", "#2c7a90"] : ["#1f7a8c", "#f0a868", "#fbf1dc"];
    return (
      <>
        {c.map((f, n) => {
          const a = OUT(clamp((t - n * 0.13) / 0.36)), z = IN(clamp((t - 0.54 + n * 0.1) / 0.46));
          if (a <= 0 || z >= 1) return null;
          const y = (1 - a) * 1.25 * H - z * 1.3 * H;
          return (
            <svg key={n} width={W * 1.24} height={H * 1.24} viewBox="0 0 100 100" preserveAspectRatio="none" style={{ position: "absolute", left: -W * 0.12, top: -H * 0.12, translate: `0 ${y.toFixed(1)}px`, rotate: `${(n - 1) * 2.2 + (1 - a) * (n % 2 ? 5 : -5) - z * 3}deg`, filter: "drop-shadow(0 -6px 16px rgba(10,24,30,0.32))" }}>
              <path d="M 0 1.2 C 14 0 22 2.2 36 1 S 60 0.2 72 1.6 S 92 0.4 100 1.4 L 100 98.6 C 88 99.8 76 98 62 99.2 S 34 98.2 20 99.4 S 6 98.4 0 99.2 Z" fill={f} />
            </svg>
          );
        })}
      </>
    );
  },
  // warning tape is pulled across the frame and off again: only its edges run, its stripes stand still
  // (running stripes turn every point from black to yellow and back at each frame: a strobe)
  stripes: ({ t, W, H }) => {
    const p = 150, lean = H * 0.42, all = W + lean + 80;
    const head = -lean - 40 + all * INOUT(clamp(t / 0.44)), tail = -lean - 40 + all * INOUT(clamp((t - 0.56) / 0.44));
    const slant = (x: number, w: number) => `M ${x + lean} 0 L ${x + w + lean} 0 L ${x + w} ${H} L ${x} ${H} Z`;
    return (
      <svg width={W} height={H}>
        <defs><clipPath id="hzBand"><path d={slant(tail, head - tail)} /></clipPath></defs>
        <g clipPath="url(#hzBand)">
          <rect width={W} height={H} fill="#ffd21f" />
          {Array.from({ length: Math.ceil((W + lean) / p) + 1 }, (_, q) => <path key={q} d={slant(q * p - lean, p / 2)} fill="#161616" />)}
          {t < 0.5 ? <path d={slant(head - 36, 36)} fill="#ffd21f" /> : <path d={slant(tail, 36)} fill="#ffd21f" />}
        </g>
      </svg>
    );
  },
  // the two corners meet and part again
  halves: ({ t, W, H }) => {
    const g = t < 0.5 ? OUT(clamp(t * 2.3)) : 1 - IN(clamp((t - 0.54) / 0.46)), v = H > W, l = v ? 210 : 190;
    const off = (1 - g) * ((v ? H : W) / 2 + l);
    return (
      <svg width={W} height={H}>
        <defs>
          <linearGradient id="ctA" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#2f66f5" /><stop offset="1" stopColor="#1438b0" /></linearGradient>
          <linearGradient id="ctB" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#f4702b" /><stop offset="1" stopColor="#c23f05" /></linearGradient>
        </defs>
        {v ? (
          <>
            <path d={`M 0 ${-off - 60} L ${W} ${-off - 60} L ${W} ${H / 2 - l / 2 - off} L 0 ${H / 2 + l / 2 - off} Z`} fill="url(#ctA)" />
            <path d={`M 0 ${H + off + 60} L ${W} ${H + off + 60} L ${W} ${H / 2 - l / 2 + off} L 0 ${H / 2 + l / 2 + off} Z`} fill="url(#ctB)" />
            <path d={`M -10 ${H / 2 + l / 2 - off} L ${W + 10} ${H / 2 - l / 2 - off}`} stroke="#ffffff" strokeWidth={12} />
          </>
        ) : (
          <>
            <path d={`M ${-off - 60} 0 L ${W / 2 + l / 2 - off} 0 L ${W / 2 - l / 2 - off} ${H} L ${-off - 60} ${H} Z`} fill="url(#ctA)" />
            <path d={`M ${W + off + 60} 0 L ${W / 2 + l / 2 + off} 0 L ${W / 2 - l / 2 + off} ${H} L ${W + off + 60} ${H} Z`} fill="url(#ctB)" />
            <path d={`M ${W / 2 + l / 2 - off} -10 L ${W / 2 - l / 2 - off} ${H + 10}`} stroke="#ffffff" strokeWidth={12} />
          </>
        )}
      </svg>
    );
  },
};
