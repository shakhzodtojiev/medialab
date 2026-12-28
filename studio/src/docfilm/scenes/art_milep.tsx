/**
 * Illustrations of an enlarged prostate and of its removal from within, by laser through a thin instrument (MiLEP): the
 * gland cut open from the front with the bladder above it, at every stage of the operation; its place in the body; the tube
 * above the pubic bone and its bag, while the way out is closed; the injection after which the lower body feels no pain;
 * the kernel that comes out of a walnut while the shell stays; the round ends of the instruments beside a pencil.
 */
import { getLength } from "@remotion/paths";
import React, { useId } from "react";
import { random } from "remotion";
import { ArtProps, Flow, pointAt } from "./art_kit";
import { Pointer } from "./art_staghorn";
import { Tag } from "./art_ureter";
import { INOUT, clamp, useBeat, useNamed } from "./ui";

const mixN = (a: number, b: number, t: number) => a + (b - a) * t;
type Pt = [number, number];

// ------------------------------------------------------------------ the prostate, cut open from the front (about 59 px to 1 cm)
const CX = 400, FLOOR = 664, OUT = 940;
/** the bladder's hollow; `n` half the width of its way out */
const hollow = (n: number) => `M 400 46 C 536 46 612 112 606 192 C 601 256 540 296 482 316 C ${462 + n * 0.1} 324 ${CX + n + 8} 332 ${CX + n} 372 L ${CX - n} 372 C ${CX - n - 8} 332 ${338 - n * 0.1} 324 318 316 C 260 296 199 256 194 192 C 188 112 264 46 400 46 Z`;
/** a chestnut `w` wide to each side, from `t` down to `b` */
const chestnut = (w: number, t: number, b: number) => {
  const h = b - t, half = (s: number) => [`C ${CX + s * w * 0.6} ${t - h * 0.05} ${CX + s * w} ${t + h * 0.13} ${CX + s * w} ${t + h * 0.46}`, `C ${CX + s * w} ${t + h * 0.82} ${CX + s * w * 0.5} ${b} ${CX} ${b}`];
  const h2 = [`C ${CX - w * 0.5} ${b} ${CX - w} ${t + h * 0.82} ${CX - w} ${t + h * 0.46}`, `C ${CX - w} ${t + h * 0.13} ${CX - w * 0.6} ${t - h * 0.05} ${CX} ${t}`];
  return `M ${CX} ${t} ${half(1).join(" ")} ${h2.join(" ")} Z`;
};
/** the border of the right lobe with the shell, from its lower end up; the left one is its mirror */
const border = (u: number, w: number, t: number, b: number) => {
  const x = CX + u / 2, X = CX + w, h = b - t;
  return `M ${x} ${b} C ${mixN(x, X, 0.52)} ${b} ${X} ${t + h * 0.8} ${X} ${t + h * 0.45} C ${X} ${t + h * 0.1} ${mixN(x, X, 0.55)} ${t - h * 0.05} ${x} ${t + h * 0.03}`;
};
const lobe = (u: number, w: number, t: number, b: number) => `${border(u, w, t, b)} C ${CX + u / 2 - 3} ${mixN(t, b, 0.3)} ${CX + u / 2 - 3} ${mixN(t, b, 0.7)} ${CX + u / 2} ${b} Z`;

type State = { g: number; level: number; flow: number; tip: number; cutR: number; cutL: number; lift: number; eat: number; gone: number; cath: number };
const BASE: State = { g: 1, level: 0.86, flow: 0, tip: OUT, cutR: 0, cutL: 0, lift: 0, eat: 0, gone: 0, cath: 0 };
/** where the instrument's end stands: at the lower end of the gland, in its middle, in the bladder */
const APEX = 650, PUSH = 440, BLADDER = 262;
/** Each stage: what the picture shows when it is done; it moves there from the stage before it. */
/** `soon` / `late`: a part that is done at this share of the stage, or begins at it; `even`: at one speed, as a laser works. */
const STAGES: Record<string, { was: Partial<State>; now: Partial<State>; from?: number; to?: number; soon?: Partial<State>; late?: Partial<State>; even?: boolean }> = {
  healthy: { was: { g: 0, level: 0.7, flow: 1 }, now: { g: 0, level: 0.34, flow: 1 }, from: 0.02, to: 1 },
  grow: { was: { g: 0, level: 0.5, flow: 1 }, now: { level: 0.86 }, from: 0.08, to: 0.82 },
  full: { was: {}, now: {} },
  enter: { was: {}, now: { tip: APEX }, from: 0.1, to: 0.66 },
  cut: { was: { tip: APEX }, now: { tip: APEX, cutR: 1 }, from: 0.1, to: 0.92, even: true },
  cutboth: { was: { tip: APEX, cutR: 1 }, now: { tip: APEX, cutR: 1, cutL: 1 }, from: 0.08, to: 0.9, even: true },
  lift: { was: { tip: APEX, cutR: 1, cutL: 1 }, now: { tip: PUSH, cutR: 1, cutL: 1, lift: 1 }, from: 0.08, to: 0.82 },
  morcel: { was: { tip: PUSH, cutR: 1, cutL: 1, lift: 1 }, now: { tip: BLADDER, cutR: 1, cutL: 1, lift: 1, eat: 1 }, from: 0.02, to: 0.97, soon: { tip: 0.2 }, late: { eat: 0.16 }, even: true },
  open: { was: { gone: 1, level: 0.86 }, now: { gone: 1, level: 0.3, flow: 1 }, from: 0.04, to: 0.98 },
  catheter: { was: { gone: 1, level: 0.6 }, now: { gone: 1, level: 0.12, cath: 1 }, from: 0.06, to: 0.6 },
  healed: { was: { g: 0.42, gone: 1, level: 0.8, flow: 1 }, now: { g: 0.3, gone: 1, level: 0.3, flow: 1 }, from: 0.02, to: 1 },
};
export const MILEP_STAGES = Object.keys(STAGES);

/** the lobes of the grown gland, their border, and the places a morcellator bites, nearest to its end first */
const U_IN = 44, W_IN = 180, T_IN = 316, B_IN = 640;
const EDGE = border(U_IN, W_IN, T_IN, B_IN), EDGE_LEN = getLength(EDGE), MID: Pt = [CX + 98, 474];
/** where the right lobe comes to lie in the bladder */
const REST = { x: 478, y: 184, a: 20, z: 0.64 };
const BITES = (() => {
  const at = Array.from({ length: 60 }, (_, i) => { const c = i % 6, row = Math.floor(i / 6); return { x: CX + 14 + c * 34 + 10 * random(`mx${i}`), y: T_IN - 6 + row * 36 + 10 * random(`my${i}`), r: 36 + 12 * random(`mr${i}`) }; });
  const a = (REST.a * Math.PI) / 180, far = at.map((q) => { const dx = (q.x - MID[0]) * REST.z, dy = (q.y - MID[1]) * REST.z; return Math.hypot(REST.x + dx * Math.cos(a) - dy * Math.sin(a) - CX, REST.y + dx * Math.sin(a) + dy * Math.cos(a) - BLADDER); });
  const near = Math.min(...far), span = Math.max(...far) - near;
  return at.map((q, i) => ({ ...q, u: (far[i] - near) / span }));
})();
/** knots of the overgrown tissue */
const KNOTS: [number, number, number, number][] = [[0.5, 0.2, 0.3, 0.13], [0.72, 0.42, 0.25, 0.15], [0.3, 0.46, 0.25, 0.14], [0.56, 0.68, 0.32, 0.13], [0.24, 0.8, 0.2, 0.1]];

const Lobe: React.FC<{ d: string; u: number; w: number; t: number; b: number; id: string; bites?: number }> = ({ d, u, w, t, b, id, bites = 0 }) => {
  const x = CX + u / 2, W = CX + w - x, h = b - t;
  return (
    <g mask={bites > 0 ? `url(#${id}m)` : undefined}>
      <defs>
        <clipPath id={`${id}c`}><path d={d} /></clipPath>
        {bites > 0 ? <mask id={`${id}m`} maskUnits="userSpaceOnUse" x={300} y={200} width={400} height={560}><rect x={300} y={200} width={400} height={560} fill="#ffffff" />{BITES.map((q, i) => { const e = clamp((bites * 1.14 - q.u) / 0.14); return e > 0 ? <circle key={i} cx={q.x} cy={q.y} r={q.r * e} fill="#000000" /> : null; })}</mask> : null}
      </defs>
      <path d={d} fill="url(#mpLobe)" stroke="#a8662c" strokeWidth={5} strokeLinejoin="round" />
      <g clipPath={`url(#${id}c)`}>
        {W > 60 ? KNOTS.map(([a, q, rx, ry], i) => (
          <g key={i} transform={`translate(${x + W * a} ${t + h * q}) rotate(${-14 + i * 11})`}>
            <ellipse rx={W * rx} ry={h * ry} fill="url(#mpKnot)" stroke="#cf9450" strokeWidth={2.5} strokeOpacity={0.6} />
            <path d={`M ${-W * rx * 0.62} ${-h * ry * 0.2} C ${-W * rx * 0.4} ${-h * ry * 0.72} ${W * rx * 0.1} ${-h * ry * 0.8} ${W * rx * 0.4} ${-h * ry * 0.6}`} fill="none" stroke="#fff6df" strokeWidth={6} strokeLinecap="round" opacity={0.6} />
          </g>
        )) : null}
      </g>
    </g>
  );
};

const Defs: React.FC = () => (
  <defs>
    <linearGradient id="mpWall" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#f7ad97" /><stop offset="0.55" stopColor="#e2745b" /><stop offset="1" stopColor="#b6472f" /></linearGradient>
    <linearGradient id="mpLining" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#ffe3d7" /><stop offset="1" stopColor="#ffc9b4" /></linearGradient>
    <linearGradient id="mpUrine" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#ffe9a8" /><stop offset="1" stopColor="#f4c653" /></linearGradient>
    <linearGradient id="mpUrineLow" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#f4c653" /><stop offset="1" stopColor="#eebb45" /></linearGradient>
    <linearGradient id="mpShell" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#f39a76" /><stop offset="0.6" stopColor="#d4603f" /><stop offset="1" stopColor="#a63f24" /></linearGradient>
    <radialGradient id="mpBed" cx="0.5" cy="0.5" r="0.62"><stop offset="0" stopColor="#ffc7b0" /><stop offset="0.7" stopColor="#f39c80" /><stop offset="1" stopColor="#cc5b40" /></radialGradient>
    <linearGradient id="mpLobe" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#fff0c9" /><stop offset="0.6" stopColor="#f6cf87" /><stop offset="1" stopColor="#d99f52" /></linearGradient>
    <radialGradient id="mpKnot" cx="0.38" cy="0.3" r="0.85"><stop offset="0" stopColor="#fff3d3" /><stop offset="0.6" stopColor="#f8d694" /><stop offset="1" stopColor="#dda75c" /></radialGradient>
    <linearGradient id="mpSteel" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stopColor="#77838f" /><stop offset="0.28" stopColor="#f7f9fb" /><stop offset="0.6" stopColor="#c3ccd5" /><stop offset="1" stopColor="#6b7783" /></linearGradient>
    <radialGradient id="mpLight"><stop offset="0" stopColor="#ffffff" stopOpacity={1} /><stop offset="0.3" stopColor="#c8ffb0" stopOpacity={0.8} /><stop offset="1" stopColor="#6dff5c" stopOpacity={0} /></radialGradient>
    <linearGradient id="mpFade" gradientUnits="userSpaceOnUse" x1={0} y1={740} x2={0} y2={840}><stop offset="0" stopColor="#ffffff" /><stop offset="1" stopColor="#000000" /></linearGradient>
    <mask id="mpEnd" maskUnits="userSpaceOnUse" x={200} y={0} width={400} height={860}><rect x={200} y={0} width={400} height={860} fill="url(#mpFade)" /></mask>
  </defs>
);

const Gland: React.FC<{ s: State; stage: string }> = ({ s, stage }) => {
  const { frame, k } = useBeat();
  const id = useId().replace(/:/g, "");
  const up = mixN(100, 0, s.g), W = mixN(120, 214, s.g), T = 344 + up, shell = mixN(64, 34, s.g), inside = clamp((FLOOR - s.tip) / 40);
  const empty = clamp(s.gone + s.lift), wide = clamp(s.gone + s.lift * 3.4), slit = clamp(1 - s.gone - s.lift * 7);
  const u = mixN(mixN(38, 9, s.g), U_IN, s.lift > 0 || s.cutR > 0 ? 1 : inside), w = W - shell, t = mixN(T + 30, T_IN, s.g), b = mixN(FLOOR - 46, B_IN, s.g);
  const neck = Math.max(u / 2, mixN(u / 2, mixN(34, 96, s.g), wide), s.cath > 0 ? 40 : 0), bed = chestnut(w, t + mixN(4, 14, s.g), b);
  const inner = hollow(neck), wall = mixN(20, 32, s.g * (1 - s.gone * 0.4)), surface = mixN(330, 66, s.level) + 3 * Math.sin(frame / 17);
  const R = lobe(u, w, t, b), cutting = stage === "cut" || stage === "cutboth", left = stage === "cutboth";
  const at = left ? s.cutL : s.cutR, spot = pointAt(EDGE, at * EDGE_LEN, EDGE_LEN), aim: Pt = [left ? 800 - spot.x : spot.x, spot.y];
  const firing = cutting ? clamp((k - 0.06) / 0.05) * clamp((0.97 - k) / 0.03) : 0, beat = 0.5 + 0.5 * Math.sin(frame / 4);
  // the instrument leans a little towards the place it works at; it turns about the ring of muscle under the gland
  const lean = cutting ? clamp((aim[0] - CX) / 190, -1, 1) * 3 * clamp(k / 0.08) : 0;
  const fibre = cutting ? `M ${CX} ${s.tip + 8} L ${Array.from({ length: 31 }, (_, i) => { const q = pointAt(EDGE, (i / 30) * at * EDGE_LEN, EDGE_LEN); return `${(left ? 800 - q.x : q.x).toFixed(1)} ${q.y.toFixed(1)}`; }).join(" L ")}` : "";
  // a lobe that is free goes up into the bladder, first the right one, then the left
  const ride = (e: number) => { const q = INOUT(clamp(e)), v = 1 - q; return { x: v * v * MID[0] + 2 * v * q * (CX + 34) + q * q * REST.x, y: v * v * MID[1] + 2 * v * q * 318 + q * q * REST.y, a: REST.a * INOUT(clamp((q - 0.25) / 0.75)), z: mixN(1, REST.z, q) }; };
  const r1 = ride(s.lift / 0.62), r2 = ride((s.lift - 0.38) / 0.62), float = s.lift >= 1 ? 4 * Math.sin(frame / 24) : 0;
  const place = (r: typeof r1, sway: number) => `translate(${(r.x - 34 * s.eat).toFixed(2)} ${(r.y + sway + 34 * s.eat).toFixed(2)}) rotate(${r.a.toFixed(2)}) scale(${r.z.toFixed(4)}) translate(${-MID[0]} ${-MID[1]})`;
  const tube = (c: string, wide: number, o = 1) => <line x1={CX} y1={FLOOR - 16} x2={CX} y2={860} stroke={c} strokeWidth={wide} opacity={o} />;
  const tubeW = Math.max(26, u * 0.8, inside * 44, s.cath * 40);
  return (
    <>
      <Defs />
      {/* the bladder: its wall, its lining, the urine in it */}
      <g transform={`translate(0 ${up.toFixed(2)})`}>
        <path d={inner} fill="none" stroke="#8f3220" strokeWidth={wall * 2 + 8} strokeLinejoin="round" /><path d={inner} fill="none" stroke="url(#mpWall)" strokeWidth={wall * 2} strokeLinejoin="round" />
        <path d={inner} fill="url(#mpLining)" />
        <clipPath id={`${id}b`}><path d={inner} /></clipPath>
        <g clipPath={`url(#${id}b)`}><path d={`M 150 ${surface} Q 275 ${surface - 7 * Math.sin(frame / 21)} 400 ${surface} T 650 ${surface} L 650 400 L 150 400 Z`} fill="url(#mpUrine)" /><path d={`M 150 ${surface} Q 275 ${surface - 7 * Math.sin(frame / 21)} 400 ${surface} T 650 ${surface}`} fill="none" stroke="#fffbe8" strokeWidth={5} opacity={0.9} /></g>
        <path d="M 236 176 C 240 122 286 86 338 76" fill="none" stroke="#ffffff" strokeWidth={9} strokeLinecap="round" opacity={0.6} />
      </g>
      {/* the way out below: the ring of muscle and the canal */}
      <g mask="url(#mpEnd)">{tube("#8f3220", tubeW + 32)}{tube("url(#mpWall)", tubeW + 24)}{tube("#e2745b", tubeW + 24)}{tube("#ffc9b4", tubeW)}{s.flow > 0.02 ? tube("#f7d067", tubeW * 0.62, s.flow) : null}</g>
      {/* the shell of the gland, which stays */}
      <path d={chestnut(W, T, FLOOR)} fill="url(#mpShell)" stroke="#8a2f1b" strokeWidth={5} />
      <path d={`M ${CX - W * 0.86} ${mixN(T, FLOOR, 0.56)} C ${CX - W * 0.93} ${mixN(T, FLOOR, 0.3)} ${CX - W * 0.72} ${mixN(T, FLOOR, 0.1)} ${CX - W * 0.42} ${mixN(T, FLOOR, 0.05)}`} fill="none" stroke="#ffd0ba" strokeWidth={8} strokeLinecap="round" opacity={0.75} />
      <path d={bed} fill="url(#mpBed)" stroke="#8a2f1b" strokeWidth={4} />
      {/* the way through it: a tube, a slit, or the wide space after the operation */}
      {empty > 0.02 ? <path d={`M ${CX - neck} ${T - 14} L ${CX + neck} ${T - 14} C ${CX + neck + 6} ${T + 30} ${CX + w * 0.86} ${mixN(t, b, 0.2)} ${CX + w * 0.84} ${mixN(t, b, 0.48)} C ${CX + w * 0.8} ${mixN(t, b, 0.8)} ${CX + w * 0.36} ${b - 14} ${CX + 15} ${FLOOR + 6} L ${CX - 15} ${FLOOR + 6} C ${CX - w * 0.36} ${b - 14} ${CX - w * 0.8} ${mixN(t, b, 0.8)} ${CX - w * 0.84} ${mixN(t, b, 0.48)} C ${CX - w * 0.86} ${mixN(t, b, 0.2)} ${CX - neck - 6} ${T + 30} ${CX - neck} ${T - 14} Z`} fill={s.gone > 0.5 ? "url(#mpUrineLow)" : "url(#mpLining)"} opacity={empty * (s.gone > 0.5 ? 1 : 0.5)} /> : null}
      {slit > 0.01 ? <><path d={`M ${CX} ${T - 20} L ${CX} ${FLOOR + 10}`} stroke="#7c2c1b" strokeWidth={u + 8} opacity={slit} /><path d={`M ${CX} ${T - 22} L ${CX} ${FLOOR + 14}`} stroke={s.flow > 0.4 ? "#f7d067" : "#ffc9b4"} strokeWidth={Math.max(5, u - 4)} opacity={slit} /></> : null}
      {/* the overgrown tissue */}
      {s.gone < 0.5 && s.eat < 0.999 ? (
        <>
          <g transform={s.lift > 0 ? place(r1, float) : undefined}><Lobe d={R} u={u} w={w} t={t} b={b} id={`${id}r`} bites={s.eat} /></g>
          <g transform="translate(800 0) scale(-1 1)"><g transform={s.lift > 0 ? place(r2, -float) : undefined}><Lobe d={R} u={u} w={w} t={t} b={b} id={`${id}l`} bites={s.eat} /></g></g>
          {s.lift < 0.02 && s.cutR > 0.004 ? [["", s.cutR], ["translate(800 0) scale(-1 1)", s.cutL]].map(([tf, e], i) => (e as number) > 0.004 ? (
            <g key={i} transform={(tf as string) || undefined} fill="none" strokeLinecap="round"><path d={EDGE} stroke="#5c1d10" strokeWidth={18} strokeDasharray={`${(e as number) * EDGE_LEN} ${EDGE_LEN * 2}`} /></g>
          ) : null) : null}
        </>
      ) : null}
      {/* the ring of muscle that holds the urine */}
      {[-1, 1].map((q) => <g key={q} transform={`translate(${CX + q * (tubeW / 2 + 24)} 706)`}><ellipse rx={30} ry={21} fill="#c94b35" stroke="#7e2617" strokeWidth={4} />{[-9, 0, 9].map((y) => <path key={y} d={`M -19 ${y * 0.9} Q 0 ${y * 0.9 - 5} 19 ${y * 0.9}`} fill="none" stroke="#ff9f86" strokeWidth={3} strokeLinecap="round" />)}</g>)}
      {/* the thin instrument and, out of its end, the blue fibre of the laser */}
      {s.tip < OUT - 4 ? (
        <g>
          {cutting ? <g fill="none" strokeLinecap="round" strokeLinejoin="round"><path d={fibre} stroke="#173f86" strokeWidth={12} /><path d={fibre} stroke="#6fb0ff" strokeWidth={7} /></g> : null}
          <g transform={`rotate(${lean.toFixed(3)} ${CX} 706)`}>
            <g mask="url(#mpEnd)"><rect x={CX - 21} y={s.tip} width={42} height={Math.max(0, 900 - s.tip)} rx={14} fill="#46515d" /><rect x={CX - 18} y={s.tip + 3} width={36} height={Math.max(0, 900 - s.tip)} rx={11} fill="url(#mpSteel)" /></g>
            <g mask="url(#mpEnd)"><ellipse cx={CX} cy={s.tip + 9} rx={13} ry={6} fill="#1d2630" /><circle cx={CX - 4} cy={s.tip + 8} r={3.4} fill="#e8fbff" /></g>
            {s.eat > 0.001 ? <g mask="url(#mpEnd)"><rect x={CX - 7} y={s.tip + 24} width={14} height={600} rx={7} fill="#26303a" /><Flow d={`M ${CX} ${s.tip + 26} L ${CX} 850`} n={15} r={5.6} c="#ffdf9e" speed={4.6} o={clamp(s.eat * 12) * clamp((0.999 - s.eat) * 30)} /></g> : null}
          </g>
          {firing > 0 ? <><circle cx={aim[0]} cy={aim[1]} r={40 + 8 * beat} fill="url(#mpLight)" opacity={firing * (0.75 + 0.25 * beat)} />{Array.from({ length: 7 }, (_, i) => { const q = (frame * 0.022 + random(`sp${i}`)) % 1, a = random(`sa${i}`) * 6.28; return <circle key={i} cx={aim[0] + Math.cos(a) * (10 + q * 46)} cy={aim[1] + Math.sin(a) * (10 + q * 40)} r={3.6 * (1 - q) + 1} fill="#ffffff" opacity={firing * (1 - q) * 0.9} />; })}</> : null}
        </g>
      ) : null}
      {/* a soft tube for a while; a small balloon keeps it in the bladder */}
      {s.cath > 0.01 ? (() => { const y = mixN(900, 214 + up, INOUT(clamp(s.cath / 0.72))), r = 46 * INOUT(clamp((s.cath - 0.72) / 0.28)); return (
        <g>
          <circle cx={CX} cy={278 + up} r={r} fill="#8fd8ea" opacity={0.82} stroke="#0f6d7a" strokeWidth={r > 1 ? 4 : 0} />
          <g mask="url(#mpEnd)"><line x1={CX} y1={860} x2={CX} y2={y} stroke="#0f6d7a" strokeWidth={30} strokeLinecap="round" /><line x1={CX} y1={860} x2={CX} y2={y} stroke="#4fcad6" strokeWidth={22} strokeLinecap="round" /><line x1={CX} y1={860} x2={CX} y2={y + 14} stroke="#f7d067" strokeWidth={9} strokeLinecap="round" opacity={clamp((s.cath - 0.8) / 0.2)} /></g>
          {s.cath > 0.9 ? <Flow d={`M ${CX} ${y + 20} L ${CX} 800`} n={9} r={4.6} c="#fffbe8" speed={2} o={clamp((s.cath - 0.9) / 0.1)} /> : null}
          {r > 8 ? <path d={`M ${CX - r * 0.58} ${278 + up - r * 0.36} A ${r * 0.68} ${r * 0.68} 0 0 1 ${CX - r * 0.1} ${278 + up - r * 0.68}`} fill="none" stroke="#ffffff" strokeWidth={6} strokeLinecap="round" opacity={0.85} /> : null}
        </g>
      ); })() : null}
      {s.flow > 0.03 && s.tip > OUT - 5 ? <Flow d={`M ${CX} ${262 + up} L ${CX} 836`} n={11} r={Math.min(8, Math.max(3.4, u * 0.17 + empty * 6))} c="#fffdf2" speed={mixN(0.8, 3.4, Math.max(1 - s.g, s.gone))} o={s.flow * 0.95} /> : null}
    </>
  );
};

const useStage = (name: string) => {
  const { k } = useBeat();
  const q = STAGES[name];
  if (!q) throw new Error(`prostateCut: no stage '${name}'. Stages: ${MILEP_STAGES.join(", ")}`);
  const from = q.from ?? 0.1, run = clamp((k - from) / ((q.to ?? 0.62) - from)), g = q.even ? run : INOUT(run);
  const was = { ...BASE, ...q.was }, now = { ...BASE, ...q.now };
  const share = (n: keyof State) => { const late = q.late?.[n] ?? 0; return clamp((g - late) / ((q.soon?.[n] ?? 1) - late)); };
  return Object.fromEntries((Object.keys(BASE) as (keyof State)[]).map((n) => [n, mixN(was[n], now[n], share(n))])) as State;
};

const ProstateCut: React.FC<ArtProps> = ({ p, tx }) => {
  const { P, go } = useBeat();
  const stage: string = p.stage ?? "full", s = useStage(stage), L = p.labels ?? {};
  const W = mixN(120, 214, s.g), up = mixN(100, 0, s.g);
  const named = useNamed();
  const name = (at: number, from: Pt, to: Pt, t: string, end = false) => <Pointer from={from} to={to} o={named(t, go(at, 0.5))} c={P.accent} t={tx(t)} ink={P.ink} end={end} />;
  return (
    <>
      <Gland s={s} stage={stage} />
      {L.bladder ? <Tag t={tx(L.bladder)} x={CX} y={186 + up} mid o={named(L.bladder, go(0.12, 0.5))} c="#4a2a10" size={46} /> : null}
      {L.prostate ? name(0.26, [CX + W - 14, 500], [CX + W + 54, 452], L.prostate) : null}
      {L.lobe ? (stage === "lift" ? name(0.84, [CX + 74, REST.y + 34], [CX + W + 54, 330], L.lobe) : name(0.3, [CX + 120, 520], [CX + W + 54, 560], L.lobe)) : null}
      {L.shell ? name(0.36, [CX - W + 16, 540], [CX - W - 48, 600], L.shell, true) : null}
      {L.urethra ? name(0.44, [CX + 12, 772], [CX + 92, 772], L.urethra) : null}
      {L.scope ? name(0.44, [CX + 14, 776], [CX + 92, 776], L.scope) : null}
      {L.catheter ? name(0.6, [CX + 12, 776], [CX + 92, 776], L.catheter) : null}
      {L.balloon ? name(0.7, [CX + 40, 268], [CX + 232, 268], L.balloon) : null}
    </>
  );
};

// ------------------------------------------------------------------ where it lies: the camera comes nearer through a mannequin in shorts
const SIDE = "M 400 -860 L 1236 -860 C 1212 -560 1246 -300 1352 0 C 1456 280 1482 520 1470 800 C 1456 1160 1372 1560 1312 1980 L 572 1980 C 560 1560 520 1240 468 1010 C 446 962 420 944 400 940";
const PLACE = `${SIDE} C 380 944 354 962 332 1010 C 280 1240 240 1560 228 1980 L -512 1980 C -572 1560 -656 1160 -670 800 C -682 520 -656 280 -552 0 C -446 -300 -412 -560 -436 -860 Z`;
/** From the waist to the thighs, in shorts; `back`: seen from behind; `veil` 0..1: how far down the body has gone numb. */
const Mannequin: React.FC<{ id: string; back?: boolean; veil?: number }> = ({ id, back, veil = 0 }) => {
  const { frame } = useBeat();
  const edge = mixN(-190, 2060, veil);
  return (
    <>
      <defs>
        <linearGradient id={`${id}s`} x1="0" y1="0" x2="1" y2="0"><stop offset="0" stopColor="#d99a75" /><stop offset="0.3" stopColor="#f6cfb2" /><stop offset="0.7" stopColor="#f1c2a1" /><stop offset="1" stopColor="#c98560" /></linearGradient>
        <linearGradient id={`${id}c`} x1="0" y1="0" x2="1" y2="0"><stop offset="0" stopColor="#24507c" /><stop offset="0.35" stopColor="#4a8cc4" /><stop offset="1" stopColor="#1d4468" /></linearGradient>
        <linearGradient id={`${id}f`} x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#000000" /><stop offset="0.16" stopColor="#ffffff" /><stop offset="0.86" stopColor="#ffffff" /><stop offset="1" stopColor="#000000" /></linearGradient>
        <linearGradient id={`${id}v`} gradientUnits="userSpaceOnUse" x1={0} y1={edge - 240} x2={0} y2={edge}><stop offset="0" stopColor="#7fd6ff" stopOpacity={0.62} /><stop offset="1" stopColor="#7fd6ff" stopOpacity={0.3} /></linearGradient>
        <clipPath id={`${id}b`}><path d={PLACE} /></clipPath>
        <mask id={`${id}m`} maskUnits="userSpaceOnUse" x={-800} y={-860} width={2400} height={2840}><rect x={-800} y={-860} width={2400} height={2840} fill={`url(#${id}f)`} /></mask>
      </defs>
      <g mask={`url(#${id}m)`}>
        <path d={PLACE} fill={`url(#${id}s)`} stroke="#a9694a" strokeWidth={8} />
        {back ? (
          <g fill="none" stroke="#b9785a" strokeLinecap="round">
            <path d="M 400 -860 C 392 -600 408 -330 400 60" strokeWidth={26} opacity={0.5} />
            {Array.from({ length: 8 }, (_, i) => <ellipse key={i} cx={400} cy={-770 + i * 104} rx={30} ry={20} fill="#ffe3cf" strokeWidth={7} opacity={0.8} />)}
            <path d="M 60 -520 C 150 -330 150 -190 96 -60" strokeWidth={12} opacity={0.4} /><path d="M 740 -520 C 650 -330 650 -190 704 -60" strokeWidth={12} opacity={0.4} />
          </g>
        ) : <path d="M 400 -470 q -14 26 0 46 q 14 -20 0 -46" fill="#b9785a" />}
        <g clipPath={`url(#${id}b)`}>
          <path d="M -760 70 C -200 150 1000 150 1560 70 L 1560 1420 L 520 1450 L 400 1010 L 280 1450 L -760 1420 Z" fill={`url(#${id}c)`} /><path d="M -760 70 C -200 150 1000 150 1560 70" transform="translate(0 38)" fill="none" stroke="#a9d2f2" strokeWidth={56} opacity={0.55} />
          {veil > 0.002 ? <><rect x={-800} y={-190} width={2400} height={Math.max(0, edge + 190)} fill={`url(#${id}v)`} /><path d={`M -800 ${edge} Q -500 ${edge + 34 * Math.sin(frame / 12)} -200 ${edge} T 400 ${edge} T 1000 ${edge} T 1600 ${edge}`} fill="none" stroke="#e6f8ff" strokeWidth={20} opacity={0.85 * clamp((1 - veil) * 8)} /></> : null}
        </g>
      </g>
    </>
  );
};
const ProstateWhere: React.FC<ArtProps> = ({ p, tx }) => {
  const { frame, k, P, go } = useBeat();
  const id = useId().replace(/:/g, ""), at = p.at ?? 0.3;
  const near = INOUT(clamp((k - at) / 0.34)), z = mixN(0.335, p.zoom ?? 1, near), s = useStage(p.stage ?? "healthy"), L = p.labels ?? {}, ring = clamp(1 - near * 3) * (0.55 + 0.45 * Math.sin(frame / 11));
  return (
    <>
      <g transform={`translate(400 400) scale(${z.toFixed(4)}) translate(-400 -420)`}>
        {near < 0.92 ? <g opacity={1 - clamp((near - 0.3) / 0.5)}><Mannequin id={id} /><circle cx={400} cy={400} r={470} fill="#ffffff" opacity={0.92 * clamp(1 - near * 2.2)} /></g> : null}
        <Gland s={s} stage={p.stage ?? "healthy"} />
        {ring > 0.01 ? <circle cx={400} cy={400} r={470} fill="none" stroke={P.accent} strokeWidth={22} opacity={ring} /> : null}
      </g>
      {L.bladder ? <Tag t={tx(L.bladder)} x={CX} y={166 + 100 * (1 - s.g)} mid o={go(at + 0.32, 0.5)} c="#4a2a10" size={46} /> : null}
      {L.prostate ? <Pointer from={[CX + 104, 500]} to={[CX + 190, 460]} o={go(at + 0.38, 0.5)} c={P.accent} t={tx(L.prostate)} ink={P.ink} /> : null}
      {L.urethra ? <Pointer from={[CX + 12, 752]} to={[CX + 92, 752]} o={go(at + 0.46, 0.5)} c={P.accent} t={tx(L.urethra)} ink={P.ink} /> : null}
    </>
  );
};

/** The way out is closed: a tube goes through the skin above the pubic bone into the bladder, and the urine runs into a bag on the thigh. */
const LINE = "M 400 -128 C 470 -236 690 -230 850 -110 C 1010 10 1062 250 1062 470 C 1062 640 1050 780 1050 930", LINE_LEN = getLength(LINE);
const POUCH = "M 912 940 L 1188 940 C 1222 940 1240 962 1240 994 L 1240 1400 C 1240 1462 1200 1494 1146 1494 L 954 1494 C 900 1494 860 1462 860 1400 L 860 994 C 860 962 878 940 912 940 Z";
const TubeBag: React.FC<ArtProps> = ({ p, tx }) => {
  const { frame, k, P, go } = useBeat();
  const id = useId().replace(/:/g, ""), L = p.labels ?? {}, at: number = p.at ?? 0.1, there = at < 0, named = useNamed();
  const run = there ? 1 : INOUT(clamp((k - at) / 0.26)), full = mixN(p.from ?? 0.06, p.to ?? 0.5, there ? clamp(k / 0.98) : clamp((k - at - 0.22) / (0.98 - at - 0.22))), y = mixN(1486, 1010, full) + 4 * Math.sin(frame / 15);
  const s: State = { ...BASE, level: mixN(0.92, 0.5, full) };
  return (
    <>
      <g transform="translate(330 400) scale(0.335) translate(-400 -420)">
        <Mannequin id={id} />
        <defs>
          <clipPath id={`${id}w`}><circle cx={400} cy={400} r={470} /></clipPath><clipPath id={`${id}p`}><path d={POUCH} /></clipPath><clipPath id={`${id}g`}><path d={PLACE} /></clipPath>
        </defs>
        <circle cx={400} cy={400} r={470} fill="#ffffff" opacity={0.94} />
        <g clipPath={`url(#${id}w)`}>
          <Gland s={s} stage="full" />
          <path d="M 400 -128 C 392 -60 404 20 400 118" fill="none" stroke="#4f7f9f" strokeWidth={46} strokeLinecap="round" opacity={run} /><path d="M 400 -128 C 392 -60 404 20 400 118" fill="none" stroke="#eef7fd" strokeWidth={30} strokeLinecap="round" opacity={run} />
        </g>
        <circle cx={400} cy={400} r={470} fill="none" stroke={P.accent} strokeWidth={20} />
        {/* the closed way, inside the gland */}
        <g transform="translate(400 500)" opacity={there ? 1 : go(0.03, 0.4)}><circle r={62} fill="#e5484d" stroke="#ffffff" strokeWidth={14} /><path d="M -24 -24 L 24 24 M 24 -24 L -24 24" stroke="#ffffff" strokeWidth={17} strokeLinecap="round" /></g>
        {/* two bands hold the bag on the thigh */}
        <g clipPath={`url(#${id}g)`} opacity={clamp(run * 3)}>{[1056, 1392].map((v) => <g key={v}><path d={`M 470 ${v + 24} C 760 ${v + 60} 1180 ${v + 40} 1500 ${v - 30}`} fill="none" stroke="#15324f" strokeOpacity={0.35} strokeWidth={76} /><path d={`M 470 ${v + 14} C 760 ${v + 50} 1180 ${v + 30} 1500 ${v - 40}`} fill="none" stroke="#f4f7fa" strokeWidth={62} /></g>)}</g>
        <g opacity={clamp(run * 3)}>
          <path d={POUCH} fill="#f3fbff" fillOpacity={0.93} />
          <g clipPath={`url(#${id}p)`}><path d={`M 840 ${y} Q 950 ${y - 12 * Math.sin(frame / 11)} 1050 ${y} T 1260 ${y} L 1260 1520 L 840 1520 Z`} fill="#f4c653" /><path d={`M 840 ${y} Q 950 ${y - 12 * Math.sin(frame / 11)} 1050 ${y} T 1260 ${y}`} fill="none" stroke="#ffe9a8" strokeWidth={14} /></g>
          <g stroke="#5f8aa6" strokeWidth={9} strokeLinecap="round">{[0, 1, 2, 3, 4].map((i) => <line key={i} x1={892} y1={1080 + i * 84} x2={i % 2 ? 934 : 958} y2={1080 + i * 84} />)}</g>
          <path d={POUCH} fill="none" stroke="#5f8aa6" strokeWidth={18} strokeLinejoin="round" /><path d="M 1186 1000 L 1186 1240" stroke="#ffffff" strokeWidth={18} strokeLinecap="round" opacity={0.8} />
          <rect x={1026} y={1490} width={48} height={64} rx={12} fill="#5f8aa6" /><rect x={1000} y={1540} width={100} height={30} rx={14} fill="#3b6684" />
        </g>
        <path d={LINE} fill="none" stroke="#4f7f9f" strokeWidth={48} strokeLinecap="round" strokeDasharray={LINE_LEN} strokeDashoffset={LINE_LEN * (1 - run)} opacity={clamp(run * 20)} /><path d={LINE} fill="none" stroke="#eef7fd" strokeWidth={32} strokeLinecap="round" strokeDasharray={LINE_LEN} strokeDashoffset={LINE_LEN * (1 - run)} opacity={clamp(run * 20)} />
        {run >= 1 ? <Flow d={LINE} n={13} r={13} c="#f0b93a" speed={5} /> : null}
        {/* the dressing where it goes through the skin */}
        <g transform="translate(400 -128)" opacity={clamp(run * 6)}><rect x={-74} y={-58} width={148} height={116} rx={28} fill="#ffffff" stroke="#c9d6e0" strokeWidth={8} /><circle r={27} fill="#eef7fd" stroke="#4f7f9f" strokeWidth={10} /></g>
      </g>
      {L.tube ? <Pointer from={[472, 206]} to={[640, 120]} o={named(L.tube, go(at + 0.16, 0.5))} c={P.accent} t={tx(L.tube)} ink={P.ink} /> : null}
      {L.bag ? <Pointer from={[606, 660]} to={[694, 660]} o={named(L.bag, go(at + 0.28, 0.5))} c={P.accent} t={tx(L.bag)} ink={P.ink} /> : null}
    </>
  );
};

/** An injection in the lower back; from there down the body feels no pain. */
const WaistDown: React.FC<ArtProps> = ({ p, tx }) => {
  const { k, P, go } = useBeat();
  const id = useId().replace(/:/g, ""), at = p.at ?? 0.3, L = p.labels ?? {};
  const come = INOUT(clamp((k - 0.02) / 0.16)) * (1 - INOUT(clamp((k - at - 0.12) / 0.16))), push = clamp((k - 0.18) / Math.max(0.02, at - 0.14)), veil = INOUT(clamp((k - at) / 0.46));
  return (
    <>
      <g transform="translate(400 400) scale(0.335) translate(-400 -420)">
        <Mannequin id={id} back veil={veil} />
        <circle cx={400} cy={-150} r={70} fill="none" stroke={P.accent} strokeWidth={18} opacity={go(0.12, 0.4) * (1 - 0.65 * veil)} />
        {come > 0.01 ? (
          <g opacity={come} transform={`translate(${mixN(980, 440, come)} -150)`}>
            <line x1={-26} y1={0} x2={210} y2={0} stroke="#5b6775" strokeWidth={16} strokeLinecap="round" /><line x1={-26} y1={-2} x2={210} y2={-2} stroke="#eef2f6" strokeWidth={8} strokeLinecap="round" />
            <path d="M 196 -30 L 240 -52 L 240 52 L 196 30 Z" fill="#cfd8e1" stroke="#5b6775" strokeWidth={6} />
            <rect x={240} y={-66} width={330} height={132} rx={22} fill="#f3fbff" stroke="#5b6775" strokeWidth={8} opacity={0.95} /><rect x={248} y={-56} width={mixN(250, 60, push)} height={112} rx={14} fill="#9fdcff" />
            <rect x={mixN(498, 308, push)} y={-58} width={26} height={116} rx={8} fill="#39434f" /><rect x={mixN(524, 334, push)} y={-14} width={150} height={28} fill="#aeb9c4" stroke="#5b6775" strokeWidth={5} /><rect x={mixN(674, 484, push)} y={-62} width={24} height={124} rx={10} fill="#aeb9c4" stroke="#5b6775" strokeWidth={5} />
          </g>
        ) : null}
      </g>
      {L.back ? <Pointer from={[376, 206]} to={[112, 150]} o={go(0.14, 0.5)} c={P.accent} t={tx(L.back)} ink={P.ink} end /> : null}
      {L.numb ? <Tag t={tx(L.numb)} x={400} y={452} mid o={go(at + 0.26, 0.5)} c="#ffffff" size={50} /> : null}
    </>
  );
};

// ------------------------------------------------------------------ a walnut: the kernel comes out, the shell stays
const KERNEL = "M 6 -196 C 40 -232 104 -216 118 -168 C 168 -166 200 -118 182 -76 C 222 -48 224 14 184 38 C 200 86 164 132 118 126 C 104 176 48 196 6 168 C -6 70 -6 -90 6 -196 Z";
const FOLDS = ["M 40 -176 C 74 -166 92 -140 74 -112 C 60 -92 40 -92 28 -78", "M 116 -132 C 146 -116 152 -86 130 -66 C 112 -50 92 -56 80 -36", "M 30 -40 C 70 -52 104 -22 90 12 C 80 36 50 34 40 56", "M 150 -30 C 172 -10 170 18 146 30 C 126 40 116 56 122 76", "M 30 96 C 60 82 92 98 86 128 C 82 146 60 150 46 146"];
const Kernel: React.FC = () => (
  <g>
    <path d="M -26 -60 Q 0 -84 26 -60 L 26 40 Q 0 62 -26 40 Z" fill="#c98f4a" stroke="#7c4d1c" strokeWidth={5} />
    {[1, -1].map((q) => (
      <g key={q} transform={`scale(${q} 1) translate(6 0)`}>
        <path d={KERNEL} fill="url(#wnK)" stroke="#8a5a24" strokeWidth={6} strokeLinejoin="round" />
        {FOLDS.map((d, i) => <path key={i} d={d} fill="none" stroke="#a66f30" strokeWidth={9} strokeLinecap="round" opacity={0.75} />)}
        {FOLDS.map((d, i) => <path key={`l${i}`} d={d} fill="none" stroke="#fff3d6" strokeWidth={5} strokeLinecap="round" opacity={0.85} transform="translate(-6 -8)" />)}
      </g>
    ))}
  </g>
);
const Walnut: React.FC<ArtProps> = ({ p, tx }) => {
  const { frame, k, P, go } = useBeat();
  const L = p.labels ?? {}, e = INOUT(clamp((k - (p.at ?? 0.18)) / 0.42)), rise = Math.sin(Math.PI * e), sway = Math.sin(frame / 30) * 3 * e;
  const shell: Pt = [mixN(400, 176, e), 372], nut: Pt = [mixN(400, 632, e), 372 - rise * 70 + sway], z = mixN(1.12, 0.9, e);
  return (
    <>
      <defs>
        <linearGradient id="wnS" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#d6a468" /><stop offset="0.5" stopColor="#b57a3f" /><stop offset="1" stopColor="#7d4c20" /></linearGradient>
        <radialGradient id="wnH" cx="0.5" cy="0.42" r="0.62"><stop offset="0" stopColor="#8a5a2c" /><stop offset="0.75" stopColor="#a8723c" /><stop offset="1" stopColor="#6e421a" /></radialGradient>
        <linearGradient id="wnK" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#ffeec4" /><stop offset="0.6" stopColor="#efc37c" /><stop offset="1" stopColor="#c98f4a" /></linearGradient>
      </defs>
      <g transform={`translate(${shell[0]} ${shell[1]}) scale(${mixN(1.12, 0.84, e).toFixed(4)})`}>
        <ellipse cx={0} cy={300} rx={210} ry={22} fill="#000000" opacity={0.18} />
        <path d="M 0 -292 C 30 -276 60 -262 96 -248 C 214 -200 272 -84 258 44 C 244 176 130 276 0 284 C -130 276 -244 176 -258 44 C -272 -84 -214 -200 -96 -248 C -60 -262 -30 -276 0 -292 Z" fill="url(#wnS)" stroke="#5f3812" strokeWidth={7} strokeLinejoin="round" />
        <path d="M 0 -244 C 104 -232 214 -160 214 -10 C 214 142 112 236 0 242 C -112 236 -214 142 -214 -10 C -214 -160 -104 -232 0 -244 Z" fill="url(#wnH)" stroke="#e8c08c" strokeWidth={14} />
        <path d="M 0 -226 C -16 -120 14 -40 0 40 C -12 120 10 180 0 226" fill="none" stroke="#d9a868" strokeWidth={13} strokeLinecap="round" opacity={0.85} />
        <g fill="none" stroke="#5f3812" strokeWidth={6} strokeLinecap="round" opacity={0.5}><path d="M -60 -170 C -120 -130 -156 -60 -150 10" /><path d="M 60 -170 C 120 -130 156 -60 150 10" /><path d="M -52 176 C -104 150 -136 104 -146 60" /><path d="M 52 176 C 104 150 136 104 146 60" /></g>
        <path d="M -226 -70 C -214 -148 -166 -202 -112 -224" fill="none" stroke="#ffe3b8" strokeWidth={10} strokeLinecap="round" opacity={0.7} />
      </g>
      <g transform={`translate(${nut[0]} ${nut[1]}) rotate(${(e * 6).toFixed(2)}) scale(${z.toFixed(4)})`}>
        {e > 0.02 ? <ellipse cx={0} cy={262 + rise * 40} rx={170} ry={20} fill="#000000" opacity={0.16 * e} /> : null}
        <g transform="translate(0 12)"><Kernel /></g>
      </g>
      {(["shell", "kernel"] as const).map((n, i) => { const w: string[] = Array.isArray(L[n]) ? L[n] : L[n] ? [L[n]] : []; return w.map((t, j) => <Tag key={`${n}${j}`} t={tx(t)} x={i ? 632 : 176} y={712 + j * 60} mid o={go(j ? 0.7 : 0.5, 0.5)} c={j ? P.accent : P.ink} size={j ? 46 : 52} />); })}
    </>
  );
};

// ------------------------------------------------------------------ how thick: a pencil and the two instruments, seen from the end
const MM = 31;
const End: React.FC<{ d: number; fibre: boolean }> = ({ d, fibre }) => {
  const { frame } = useBeat();
  const r = (d * MM) / 2, glow = 0.8 + 0.2 * Math.sin(frame / 13);
  return (
    <g>
      <circle r={r} fill="url(#teSteel)" stroke="#4a5561" strokeWidth={4} /><circle r={r - 15} fill="#10161d" stroke="#8b97a3" strokeWidth={3} />
      <circle cy={-r * 0.3} r={r * 0.4} fill="url(#teLens)" stroke="#aeb9c4" strokeWidth={5} /><path d={`M ${-r * 0.24} ${-r * 0.38} A ${r * 0.28} ${r * 0.28} 0 0 1 ${-r * 0.02} ${-r * 0.56}`} fill="none" stroke="#ffffff" strokeWidth={7} strokeLinecap="round" opacity={0.85} />
      {[-1, 1].map((q) => <path key={q} d={`M ${q * r * 0.56} ${-r * 0.48} A ${r * 0.74} ${r * 0.74} 0 0 ${q > 0 ? 1 : 0} ${q * r * 0.7} ${r * 0.06}`} fill="none" stroke="#fff6cf" strokeWidth={13} strokeLinecap="round" opacity={glow} />)}
      <circle cy={r * 0.46} r={r * 0.25} fill="#05080b" stroke="#8b97a3" strokeWidth={4} />
      {fibre ? <><circle cy={r * 0.46} r={r * 0.13} fill="#3f8cff" stroke="#a9d0ff" strokeWidth={4} /><circle cy={r * 0.46} r={r * 0.045} fill="#d9ffcf" /></> : null}
    </g>
  );
};
const ThreeEnds: React.FC<ArtProps> = ({ p, tx }) => {
  const { P, go, pop } = useBeat();
  const it: { d: number; t: string; text: string; pencil?: boolean; hi?: boolean }[] = p.items ?? [];
  const gap = 46, total = it.reduce((a, q) => a + q.d * MM, 0) + gap * (it.length - 1);
  let x = 400 - total / 2;
  return (
    <>
      <defs>
        <linearGradient id="teSteel" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#ffffff" /><stop offset="0.5" stopColor="#c2cbd4" /><stop offset="1" stopColor="#75818d" /></linearGradient>
        <radialGradient id="teLens" cx="0.36" cy="0.3" r="0.9"><stop offset="0" stopColor="#c9ecff" /><stop offset="0.4" stopColor="#3f7fb5" /><stop offset="1" stopColor="#0c2236" /></radialGradient>
        <linearGradient id="tePaint" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#ffd95c" /><stop offset="1" stopColor="#e89a12" /></linearGradient>
        <radialGradient id="teWood" cx="0.42" cy="0.38" r="0.8"><stop offset="0" stopColor="#f6dcb4" /><stop offset="1" stopColor="#d3a468" /></radialGradient>
      </defs>
      {it.map((q, i) => {
        const w = q.d * MM, cx = x + w / 2, at = p.at?.[i] ?? 0.05 + i * 0.22, e = go(at, 0.6), z = 0.82 + 0.18 * pop(at, 15, 110), r = w / 2; x += w + gap;
        const hex = Array.from({ length: 6 }, (_, n) => { const a = (n * Math.PI) / 3; return `${(Math.cos(a) * r).toFixed(1)} ${(Math.sin(a) * r).toFixed(1)}`; }).join(" L ");
        return (
          <g key={i} opacity={e}>
            <g transform={`translate(${cx} 372) scale(${z.toFixed(4)})`}>
              {q.pencil ? <><path d={`M ${hex} Z`} fill="url(#tePaint)" stroke="#a86a06" strokeWidth={5} strokeLinejoin="round" /><circle r={r * 0.76} fill="url(#teWood)" stroke="#b98a4c" strokeWidth={3} />{[0.62, 0.48].map((c) => <path key={c} d={`M ${-r * c} 0 A ${r * c} ${r * c * 0.94} 0 0 1 ${r * c * 0.7} ${-r * c * 0.7}`} fill="none" stroke="#c4935a" strokeWidth={3} opacity={0.6} />)}<circle r={r * 0.29} fill="#33373d" stroke="#5b6168" strokeWidth={4} /><path d={`M ${-r * 0.14} ${-r * 0.1} L ${r * 0.02} ${-r * 0.18}`} stroke="#9aa3ad" strokeWidth={6} strokeLinecap="round" /></> : <End d={q.d} fibre />}
            </g>
            <g stroke={q.hi ? P.accent : P.muted} strokeWidth={6} strokeLinecap="round"><line x1={cx - r} y1={552} x2={cx + r} y2={552} /><line x1={cx - r} y1={536} x2={cx - r} y2={568} /><line x1={cx + r} y1={536} x2={cx + r} y2={568} /></g>
            <Tag t={tx(q.text)} x={cx} y={636} mid o={1} c={q.hi ? P.accent : P.ink} size={62} />
            <Tag t={tx(q.t)} x={cx} y={694} mid o={1} c={P.ink} size={42} />
          </g>
        );
      })}
    </>
  );
};

export const ARTS_MILEP: Record<string, React.FC<ArtProps>> = {
  prostateCut: ProstateCut, prostateWhere: ProstateWhere, tubeBag: TubeBag, waistDown: WaistDown, walnut: Walnut, threeEnds: ThreeEnds,
};
