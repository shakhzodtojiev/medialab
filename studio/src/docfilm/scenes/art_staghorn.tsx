/**
 * Illustrations of a staghorn stone, one that branches into the cups of the kidney, and of its removal through a small hole
 * in the back: the same kidney at every stage, the stone on a ruler, the sea coral it is named after, the patient on the
 * table. The kidney lies as on the clinic's own scans and X-rays: the spine would be on the right, the way in is from below left.
 */
import { getLength } from "@remotion/paths";
import React, { useId } from "react";
import { random } from "remotion";
import { look } from "../theme";
import { ArtProps, Flow, pointAt } from "./art_kit";
import { Stone, Tag } from "./art_ureter";
import { INOUT, clamp, useBeat } from "./ui";

const mixN = (a: number, b: number, t: number) => a + (b - a) * t;
type Pt = [number, number];

// ------------------------------------------------------------------ the stone: a body and its arms
type Arm = { d: string; w: number; len: number; bumps: { u: number; off: number; r: number }[] };
const arm = (d: string, w: number, bumps: [number, number, number][]): Arm => ({ d, w, len: getLength(d), bumps: bumps.map(([u, off, r]) => ({ u, off, r })) });
const HEART: Pt = [418, 446];
const ARMS: Arm[] = [
  arm("M 418 446 C 424 372 372 300 374 206", 46, [[0.18, -24, 34], [0.34, 22, 27], [0.5, -20, 25], [0.66, 16, 24], [0.82, -13, 23], [1, 4, 29]]),
  arm("M 418 446 C 350 436 318 372 262 330", 38, [[0.2, 22, 28], [0.42, -17, 24], [0.62, 15, 22], [0.82, -10, 20], [1, 0, 26]]),
  arm("M 418 446 C 380 500 344 516 300 550", 42, [[0.22, 26, 32], [0.45, -20, 26], [0.68, 16, 22], [1, 0, 27]]),
];
const LUMPS: [number, number, number][] = [[418, 440, 58], [448, 470, 42], [398, 486, 46], [372, 452, 42], [440, 404, 40]];
/** a point beside the arm */
const beside = (a: Arm, u: number, off: number) => {
  const q = pointAt(a.d, u * a.len, a.len), z = pointAt(a.d, Math.min(a.len, u * a.len + 3), a.len), y = pointAt(a.d, Math.max(0, u * a.len - 3), a.len);
  const dx = z.x - y.x, dy = z.y - y.y, l = Math.hypot(dx, dy) || 1;
  return [q.x - (dy / l) * off, q.y + (dx / l) * off] as Pt;
};
const BUMPS = ARMS.flatMap((a) => a.bumps.map((b) => { const [x, y] = beside(a, b.u, b.off); return { x, y, r: b.r, u: b.u }; }));
/** where the laser starts, and in which order it takes the stone away */
const ENTRY: Pt = [300, 550];
const BITES = [...ARMS.flatMap((a) => Array.from({ length: 9 }, (_, i) => beside(a, i / 8, 0))), ...LUMPS.map(([x, y]) => [x, y] as Pt), ...BUMPS.map((b) => [b.x, b.y] as Pt)]
  .map(([x, y], i) => ({ x: x + 10 * (random(`bx${i}`) - 0.5), y: y + 10 * (random(`by${i}`) - 0.5), r: 46 + 14 * random(`br${i}`), u: Math.hypot(x - ENTRY[0], y - ENTRY[1]) / 362 }));

/** `grow` 0..1: from a grain to the whole cast; `eat` 0..1: how much of it the laser has taken. */
const Staghorn: React.FC<{ grow: number; eat?: number }> = ({ grow, eat = 0 }) => {
  const id = useId().replace(/:/g, "");
  const body = clamp(grow / 0.45), out = clamp((grow - 0.25) / 0.75);
  const shape = (extra: number, fill: string) => (
    <g fill={fill} stroke={fill} strokeLinecap="round" strokeLinejoin="round">
      {out > 0.01 ? ARMS.map((a, i) => <path key={i} d={a.d} fill="none" strokeWidth={a.w * (0.55 + 0.45 * out) + extra * 2} strokeDasharray={`${a.len * out} ${a.len * 2}`} />) : null}
      <g stroke="none">
        {LUMPS.map(([x, y, r], i) => <circle key={i} cx={mixN(HEART[0], x, body)} cy={mixN(HEART[1], y, body)} r={Math.max(9, r * body) + extra} />)}
        {BUMPS.map((b, i) => { const e = clamp((out - b.u * 0.86) / 0.14); return e > 0 ? <circle key={i} cx={b.x} cy={b.y} r={b.r * e + extra} /> : null; })}
      </g>
    </g>
  );
  return (
    <g mask={eat > 0 ? `url(#${id})` : undefined}>
      <defs>
        <linearGradient id="shStone" gradientUnits="userSpaceOnUse" x1={250} y1={200} x2={480} y2={560}><stop offset="0" stopColor="#f4d08a" /><stop offset="0.5" stopColor="#d79a45" /><stop offset="1" stopColor="#a4651f" /></linearGradient>
        {eat > 0 ? (
          <mask id={id} maskUnits="userSpaceOnUse" x={0} y={0} width={800} height={800}>
            <rect width={800} height={800} fill="#ffffff" />
            {BITES.map((b, i) => { const e = clamp((eat * 1.16 - b.u) / 0.16); return e > 0 ? <circle key={i} cx={b.x} cy={b.y} r={b.r * e} fill="#000000" /> : null; })}
          </mask>
        ) : null}
      </defs>
      {shape(4, "#6b3f10")}
      {shape(0, "url(#shStone)")}
      {/* the light on its knobs, and the dark between them */}
      <g fill="none" strokeLinecap="round">
        {[...BUMPS.map((b) => ({ ...b, e: clamp((out - b.u * 0.86) / 0.14) })), ...LUMPS.map(([x, y, r]) => ({ x, y, r, e: body }))].map((b, i) => b.e > 0.3 ? (
          <g key={i} opacity={(b.e - 0.3) / 0.7}>
            <path d={`M ${b.x - b.r * 0.62} ${b.y - b.r * 0.12} A ${b.r * 0.66} ${b.r * 0.66} 0 0 1 ${b.x + b.r * 0.12} ${b.y - b.r * 0.62}`} stroke="#fff0c8" strokeWidth={b.r * 0.15} opacity={0.7} />
            <path d={`M ${b.x + b.r * 0.6} ${b.y + b.r * 0.2} A ${b.r * 0.66} ${b.r * 0.66} 0 0 1 ${b.x - b.r * 0.1} ${b.y + b.r * 0.62}`} stroke="#7a4714" strokeWidth={b.r * 0.12} opacity={0.4} />
          </g>
        ) : null)}
      </g>
    </g>
  );
};

// ------------------------------------------------------------------ the kidney around it
const BODY = "M 456 92 C 300 16 118 130 104 352 C 92 584 236 756 414 708 C 506 682 524 602 490 532 C 466 482 468 432 496 384 C 538 312 566 146 456 92 Z";
const CUPS: Pt[] = [[374, 190], [226, 296], [196, 442], [252, 588], [386, 630]];
const URETER = "M 428 456 C 536 462 582 520 586 610 C 590 700 578 770 574 870";
const way = ([x, y]: Pt) => `M ${HEART[0]} ${HEART[1]} C ${mixN(HEART[0], x, 0.35)} ${mixN(HEART[1], y, 0.16)} ${mixN(HEART[0], x, 0.62)} ${mixN(HEART[1], y, 0.7)} ${x} ${y}`;
const WAYS = CUPS.map(way);
/** the straight way in, from outside through the skin and the lower cup to the middle of the hollow */
const A: Pt = [-40, 844], B: Pt = [424, 436];
const on = (u: number): Pt => [mixN(A[0], B[0], u), mixN(A[1], B[1], u)];
const LINE = `M ${A[0]} ${A[1]} L ${B[0]} ${B[1]}`, OUTWARD = `M ${B[0]} ${B[1]} L ${A[0]} ${A[1]}`, LINE_LEN = getLength(LINE), AIM = (Math.atan2(B[1] - A[1], B[0] - A[0]) * 180) / Math.PI;
const URETER_LEN = getLength(URETER);

const SKIN = "M -96 622 C 6 676 104 790 142 916";

type State = { grow: number; eat: number; needle: number; sheath: number; scope: number; wash: number; dark: number; drain: number; flow: number };
const BASE: State = { grow: 0, eat: 0, needle: 0, sheath: 0, scope: 0, wash: 0, dark: 0, drain: 0, flow: 0 };
/** Each stage: what the picture shows when it is done; it moves there from the stage before it. */
const STAGES: Record<string, { was: Partial<State>; now: Partial<State>; from?: number; to?: number }> = {
  clean: { was: { flow: 1 }, now: { flow: 1 } },
  grow: { was: { grow: 0.04, flow: 1 }, now: { grow: 1 }, from: 0.06, to: 0.86 },
  full: { was: { grow: 1 }, now: { grow: 1 } },
  needle: { was: { grow: 1 }, now: { grow: 1, needle: 1 }, to: 0.7 },
  sheath: { was: { grow: 1, needle: 1 }, now: { grow: 1, sheath: 1 }, to: 0.64 },
  scope: { was: { grow: 1, sheath: 1 }, now: { grow: 1, sheath: 1, scope: 1 }, to: 0.6 },
  laser: { was: { grow: 1, sheath: 1, scope: 1 }, now: { grow: 1, sheath: 1, scope: 1, eat: 0.56 }, from: 0.12, to: 0.94 },
  wash: { was: { grow: 1, sheath: 1, eat: 0.56 }, now: { grow: 1, sheath: 1, eat: 1, wash: 1 }, from: 0.05, to: 0.86 },
  contrast: { was: { sheath: 1 }, now: { sheath: 1, dark: 1 }, to: 0.6 },
  tube: { was: { sheath: 1, flow: 1 }, now: { drain: 1, flow: 1 }, to: 0.6 },
  clear: { was: { flow: 1 }, now: { flow: 1 } },
};
export const STAGHORN_STAGES = Object.keys(STAGES);

/** A line from a part of the drawing to its name. */
export const Pointer: React.FC<{ from: Pt; to: Pt; o: number; c: string; t: string; ink: string; end?: boolean; mid?: boolean; dy?: number }> = ({ from, to, o, c, t, ink, end, mid, dy = 16 }) => (
  <g opacity={o}>
    <path d={`M ${from[0]} ${from[1]} L ${mixN(from[0], to[0], o)} ${mixN(from[1], to[1], o)}`} stroke={c} strokeWidth={5} strokeLinecap="round" />
    <circle cx={from[0]} cy={from[1]} r={8} fill={c} />
    <Tag t={t} x={to[0] + (mid ? 0 : end ? -14 : 14)} y={to[1] + dy} end={end} mid={mid} o={1} c={ink} size={48} />
  </g>
);

const StaghornKidney: React.FC<ArtProps> = ({ p, tx }) => {
  const { frame, k, P, go } = useBeat();
  const stage: string = p.stage ?? "full", q = STAGES[stage];
  if (!q) throw new Error(`staghornKidney: no stage '${p.stage}'. Stages: ${STAGHORN_STAGES.join(", ")}`);
  const from = q.from ?? 0.1, g = INOUT(clamp((k - from) / ((q.to ?? 0.62) - from)));
  const was = { ...BASE, ...q.was }, now = { ...BASE, ...q.now };
  const s = Object.fromEntries(Object.keys(BASE).map((n) => [n, mixN(was[n as keyof State], now[n as keyof State], g)])) as State;
  const L = p.labels ?? {}, fluid = `color-mix(in srgb, #2f3b49 ${Math.round(100 * s.dark)}%, #fbdf94)`, edge = `color-mix(in srgb, #1b242e ${Math.round(100 * s.dark)}%, #dda53c)`;
  const needle = on(s.needle * 0.66), sheath = on(mixN(0.1, 0.72, s.sheath)), mouth = on(0.1);
  const tip = on(s.scope * 0.8), firing = stage === "laser" ? clamp((k - 0.08) / 0.08) * clamp((0.98 - k) / 0.04) : 0, beat = 0.6 + 0.4 * Math.sin(frame / 5);
  const far = on(0.8 + 0.09), through = [q.was, q.now].some((x) => x.needle || x.sheath || x.scope || x.drain);
  return (
    <>
      <defs>
        <linearGradient id="shK" x1="1" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#f08a72" /><stop offset="0.6" stopColor="#d2583f" /><stop offset="1" stopColor="#9c3323" /></linearGradient>
        <linearGradient id="shIn" x1="1" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#ffc9b5" /><stop offset="1" stopColor="#ee957d" /></linearGradient>
        <linearGradient id="shWall" x1="0" y1="0" x2="1" y2="0.3"><stop offset="0" stopColor="#ffb09a" /><stop offset="1" stopColor="#e07a62" /></linearGradient>
        <linearGradient id="shSkin" x1="0" y1="1" x2="1" y2="0"><stop offset="0" stopColor="#eab089" /><stop offset="0.7" stopColor="#f3c6a5" /><stop offset="1" stopColor="#d98f6c" /></linearGradient>
        <linearGradient id="shFade" gradientUnits="userSpaceOnUse" x1={-96} y1={596} x2={176} y2={916}><stop offset="0" stopColor="#000000" /><stop offset="0.3" stopColor="#ffffff" /><stop offset="0.7" stopColor="#ffffff" /><stop offset="1" stopColor="#000000" /></linearGradient>
        <mask id="shEnds" maskUnits="userSpaceOnUse" x={-200} y={500} width={460} height={520}><rect x={-200} y={500} width={460} height={520} fill="url(#shFade)" /></mask>
        <radialGradient id="shLight"><stop offset="0" stopColor="#ffffff" stopOpacity={0.95} /><stop offset="0.4" stopColor="#bfe6ff" stopOpacity={0.55} /><stop offset="1" stopColor="#7cc8ff" stopOpacity={0} /></radialGradient>
        <linearGradient id="usStone" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#f0c069" /><stop offset="1" stopColor="#a86a1e" /></linearGradient>
      </defs>
      {/* the skin of the back, where something goes through it */}
      {p.skin ?? through ? <g mask="url(#shEnds)"><path d={SKIN} fill="none" stroke="#c77f5c" strokeWidth={56} /><path d={SKIN} fill="none" stroke="url(#shSkin)" strokeWidth={48} /><path d={SKIN} fill="none" stroke="#fbe3cf" strokeWidth={10} transform="translate(-10 9)" opacity={0.8} /></g> : null}
      {/* the ureter */}
      <path d={URETER} fill="none" stroke="#d46a52" strokeWidth={48} strokeLinecap="round" /><path d={URETER} fill="none" stroke="url(#shWall)" strokeWidth={42} strokeLinecap="round" /><path d={URETER} fill="none" stroke="#fbdf94" strokeWidth={22} strokeLinecap="round" />
      {s.dark > 0.02 ? <path d={URETER} fill="none" stroke="#2f3b49" strokeWidth={24} strokeLinecap="round" strokeDasharray={`${URETER_LEN * clamp((s.dark - 0.3) / 0.7)} ${URETER_LEN * 2}`} /> : null}
      {/* the kidney, cut open */}
      <path d={BODY} fill="url(#shK)" stroke="#8d2c1e" strokeWidth={4} /><path d={BODY} fill="url(#shIn)" transform="translate(33 40) scale(0.9)" />
      {CUPS.map((c, i) => { const a = (Math.atan2(c[1] - 440, c[0] - 400) * 180) / Math.PI; return <path key={i} d="M 6 -36 C 42 -54 76 -36 86 0 C 76 36 42 54 6 36 Z" transform={`translate(${c[0]} ${c[1]}) rotate(${a.toFixed(1)})`} fill="#c9523b" opacity={0.8} />; })}
      {/* its hollow: the cups and the funnel in the middle */}
      {[1, 0].map((pass) => { const c = pass ? edge : fluid, x = pass * 10; return (
        <g key={pass} stroke={c} fill={c} strokeLinecap="round" strokeLinejoin="round">
          <path d="M 372 398 C 410 360 470 372 486 430 C 498 462 500 480 482 486 C 440 520 396 536 362 500 C 338 470 346 424 372 398 Z" strokeWidth={x + 14} />
          {WAYS.map((d, i) => <path key={i} d={d} strokeWidth={48 + x} fill="none" />)}
          {CUPS.map((z, i) => <circle key={i} cx={z[0]} cy={z[1]} r={37 + x / 2} stroke="none" />)}
        </g>
      ); })}
      {s.flow > 0.01 ? <g opacity={s.flow}>{WAYS.map((d, i) => <Flow key={i} d={`M ${CUPS[i][0]} ${CUPS[i][1]} L ${HEART[0]} ${HEART[1]} L 470 458`} n={4} r={6.5} c="#fffbe8" speed={1.3} o={0.95} />)}<Flow d={URETER} n={6} r={6.5} c="#fffbe8" speed={1.3} o={0.95} /></g> : null}
      {s.grow > 0.01 && s.eat < 0.999 ? <Staghorn grow={s.grow} eat={s.eat} /> : null}
      {/* the dust round the laser */}
      {firing > 0 ? Array.from({ length: 16 }, (_, i) => { const t = (frame * 0.013 + random(`du${i}`)) % 1, a = random(`da${i}`) * 6.28, r = 20 + t * 105; return <circle key={i} cx={far[0] + Math.cos(a) * r} cy={far[1] + Math.sin(a) * r * 0.8} r={3 + 4 * random(`dr${i}`)} fill="#c98a35" stroke="#6b3f10" strokeWidth={1} opacity={firing * 0.9 * (1 - t) * clamp(t / 0.1)} />; }) : null}
      {/* the needle, with the pink grip of the real one */}
      {s.needle > 0.01 ? (
        <g opacity={clamp(s.needle * 4)}>
          <line x1={A[0]} y1={A[1]} x2={needle[0]} y2={needle[1]} stroke="#4b5561" strokeWidth={11} strokeLinecap="round" /><line x1={A[0]} y1={A[1]} x2={needle[0]} y2={needle[1]} stroke="#eef2f6" strokeWidth={5} strokeLinecap="round" />
          <g transform={`translate(${on(s.needle * 0.66 - 0.62)[0]} ${on(s.needle * 0.66 - 0.62)[1]}) rotate(${AIM})`}><rect x={-34} y={-15} width={52} height={30} rx={7} fill="#f2617a" stroke="#a92f47" strokeWidth={3} /><rect x={18} y={-9} width={14} height={18} rx={4} fill="#f7a3b1" /></g>
        </g>
      ) : null}
      {/* the straight scope and the laser's thin fibre */}
      {s.scope > 0.01 ? (
        <g opacity={clamp(s.scope * 6)}>
          <line x1={far[0]} y1={far[1]} x2={tip[0]} y2={tip[1]} stroke="#2f7bea" strokeWidth={8} strokeLinecap="round" opacity={clamp((s.scope - 0.9) / 0.1)} />
          <line x1={A[0]} y1={A[1]} x2={tip[0]} y2={tip[1]} stroke="#4f5965" strokeWidth={26} strokeLinecap="round" /><line x1={A[0]} y1={A[1]} x2={tip[0]} y2={tip[1]} stroke="#dfe4ea" strokeWidth={18} strokeLinecap="round" /><line x1={A[0]} y1={A[1] - 6} x2={tip[0] + 4} y2={tip[1] - 6} stroke="#ffffff" strokeWidth={4} strokeLinecap="round" opacity={0.8} />
          {firing > 0 ? <circle cx={far[0]} cy={far[1]} r={46 + 10 * beat} fill="url(#shLight)" opacity={firing * (0.7 + 0.3 * beat)} /> : null}
        </g>
      ) : null}
      {/* the tube that keeps the way open: what goes through it is seen */}
      {s.sheath > 0.01 ? (
        <g opacity={clamp(s.sheath * 4)}>
          <line x1={mouth[0]} y1={mouth[1]} x2={sheath[0]} y2={sheath[1]} stroke="#20465c" strokeWidth={58} opacity={0.9} /><line x1={mouth[0]} y1={mouth[1]} x2={sheath[0]} y2={sheath[1]} stroke="#cfe8f4" strokeWidth={48} opacity={s.scope > 0.05 ? 0.35 : 0.95} />
          <g transform={`translate(${mouth[0]} ${mouth[1]}) rotate(${AIM})`}><rect x={-10} y={-42} width={22} height={84} rx={9} fill="#2f7fa3" stroke="#174256" strokeWidth={3} /></g>
        </g>
      ) : null}
      {s.sheath > 0.3 && s.scope > 0.05 ? <g><line x1={on(0.13)[0]} y1={on(0.13)[1]} x2={on(Math.min(0.72, s.scope * 0.8))[0]} y2={on(Math.min(0.72, s.scope * 0.8))[1]} stroke="#dfe4ea" strokeWidth={18} opacity={0.9} /></g> : null}
      {s.wash > 0.01 ? Array.from({ length: 11 }, (_, i) => { const t = (frame * 0.0052 + i / 11) % 1, z = pointAt(OUTWARD, t * LINE_LEN, LINE_LEN), n = (random(`wa${i}`) - 0.5) * 24; return <Stone key={i} x={z.x + n * 0.66} y={z.y + n * 0.75} r={8 + 8 * random(`wr${i}`)} seed={`sw${i}`} turn={frame * (1 + random(`wt${i}`)) + i * 40} o={clamp(s.wash * 5) * clamp(t / 0.08) * clamp((1 - t) / 0.06)} />; }) : null}
      {/* a soft tube left for some days, its balloon holds it */}
      {s.drain > 0.01 ? (() => { const e = on(mixN(0, 0.94, s.drain)), b = on(0.84), r = 46 * clamp((s.drain - 0.86) / 0.14); return (
        <g>
          <circle cx={b[0]} cy={b[1]} r={r} fill="#6fc7d8" opacity={0.72} stroke="#0f6d7a" strokeWidth={r > 1 ? 4 : 0} />
          <line x1={A[0]} y1={A[1]} x2={e[0]} y2={e[1]} stroke="#0f6d7a" strokeWidth={22} strokeLinecap="round" /><line x1={A[0]} y1={A[1]} x2={e[0]} y2={e[1]} stroke="#35c3cf" strokeWidth={14} strokeLinecap="round" /><line x1={A[0]} y1={A[1] - 3} x2={e[0]} y2={e[1] - 3} stroke="#c9fbff" strokeWidth={4} strokeLinecap="round" opacity={0.85} />
          {r > 6 ? <path d={`M ${b[0] - r * 0.5} ${b[1] - r * 0.42} A ${r * 0.66} ${r * 0.66} 0 0 1 ${b[0] + r * 0.1} ${b[1] - r * 0.66}`} fill="none" stroke="#ffffff" strokeWidth={6} strokeLinecap="round" opacity={0.8} /> : null}
        </g>
      ); })() : null}
      {/* names */}
      {L.kidney ? <Tag t={tx(L.kidney)} x={300} y={32} mid o={go(0.1, 0.5)} c={P.ink} size={48} /> : null}
      {L.cup ? <Pointer from={[CUPS[0][0] + 22, CUPS[0][1]]} to={[596, 150]} o={go(0.2, 0.5)} c={P.accent} t={tx(L.cup)} ink={P.ink} /> : null}
      {L.stone ? <Pointer from={[448, 420]} to={[596, 300]} o={go(0.3, 0.5)} c={P.accent} t={tx(L.stone)} ink={P.ink} /> : null}
      {L.pelvis ? <Pointer from={[462, 440]} to={[596, 330]} o={go(0.3, 0.5)} c={P.accent} t={tx(L.pelvis)} ink={P.ink} /> : null}
      {L.ureter ? <Pointer from={[588, 650]} to={[640, 650]} o={go(0.5, 0.5)} c={P.accent} t={tx(L.ureter)} ink={P.ink} /> : null}
      {L.way ? <Pointer from={[on(0.36)[0] + 16, on(0.36)[1] + 24]} to={[240, 800]} o={go(0.4, 0.5)} c={P.accent} t={tx(L.way)} ink={P.ink} /> : null}
    </>
  );
};

// ------------------------------------------------------------------ the stone on a ruler
const CM = 138;
const StoneRuler: React.FC<ArtProps> = ({ p, tx }) => {
  const { k, P, go } = useBeat();
  const cm = p.cm ?? 4.5, L = p.labels ?? {}, x0 = 60, y0 = 452, g = INOUT(clamp((k - 0.06) / 0.4)), w = cm * CM * g;
  const drop = INOUT(clamp((k - 0.02) / 0.16)), tube = go(p.ureterAt ?? 0.4, 0.6);
  return (
    <>
      <defs><linearGradient id="srR" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#ffe7a6" /><stop offset="1" stopColor="#f1c155" /></linearGradient></defs>
      {/* the stone lies on its side: its long arm to the right */}
      <g opacity={drop} transform={`translate(0 ${(1 - drop) * -30})`}><ellipse cx={x0 + (cm * CM) / 2} cy={y0 - 8} rx={cm * CM * 0.46} ry={15} fill="#000000" opacity={0.16} /><g transform={`translate(${x0 + (cm * CM) / 2} ${y0 - 162}) rotate(82) scale(1.5) translate(-374 -380)`}><Staghorn grow={1} /></g></g>
      <rect x={20} y={y0} width={760} height={118} rx={14} fill="url(#srR)" stroke="#8a5a06" strokeWidth={4} />
      {Array.from({ length: 51 }, (_, i) => <line key={i} x1={x0 + (i * CM) / 10} x2={x0 + (i * CM) / 10} y1={y0 + 4} y2={y0 + (i % 10 ? (i % 5 ? 24 : 36) : 50)} stroke="#4b3205" strokeWidth={i % 10 ? 3 : 5} />)}
      {Array.from({ length: 6 }, (_, i) => <text key={i} x={x0 + i * CM} y={y0 + 98} textAnchor="middle" fontFamily={look().fonts.head} fontWeight={800} fontSize={42} fill="#4b3205">{i}</text>)}
      <rect x={x0} y={y0 - 9} width={w} height={14} rx={7} fill="#e4572e" />
      {L.stone ? <Tag t={tx(L.stone)} x={x0 + (cm * CM) / 2} y={62} mid o={go(0.26, 0.5)} c={P.ink} size={56} /> : null}
      {/* beside it, to the same scale, the way out */}
      <g opacity={tube} transform={`translate(0 ${(1 - tube) * 18})`}>
        <rect x={x0} y={650} width={640} height={62} rx={31} fill="#e07a62" stroke="#b34a34" strokeWidth={4} /><rect x={x0} y={656} width={640} height={48} rx={24} fill="#fbdf94" />
        <Flow d={`M ${x0 + 14} 680 L ${x0 + 630} 680`} n={9} r={6.5} c="#fffbe8" speed={1.4} o={0.95} />
        {L.ureter ? <Tag t={tx(L.ureter)} x={x0 + 320} y={778} mid o={1} c={P.ink} size={52} /> : null}
      </g>
    </>
  );
};

// ------------------------------------------------------------------ the sea coral the stone is named after
type Twig = { x: number; y: number; a: number; len: number; w: number; deep: number };
const TWIGS: Twig[] = (() => {
  const out: Twig[] = [];
  const grow = (x: number, y: number, a: number, len: number, w: number, deep: number, id: string) => {
    out.push({ x, y, a, len, w, deep });
    if (deep === 4) return;
    const ex = x + Math.sin(a) * len, ey = y - Math.cos(a) * len;
    const n = deep === 0 ? 3 : 2;
    for (let i = 0; i < n; i++) grow(ex, ey, a + (i - (n - 1) / 2) * (deep === 0 ? 0.74 : 0.8) + (random(`${id}${i}`) - 0.5) * 0.3, len * (0.74 + 0.12 * random(`${id}l${i}`)), w * 0.78, deep + 1, `${id}${i}`);
  };
  grow(400, 700, 0, 150, 58, 0, "co");
  return out;
})();
const Coral: React.FC<ArtProps> = () => {
  const { frame, k } = useBeat();
  const g = INOUT(clamp(k / 0.3)), id = useId().replace(/:/g, "");
  const sway = (t: Twig): Pt => { const h = (700 - t.y) / 600; return [t.x + Math.sin(frame / 34 + h * 1.6) * 9 * h, t.y]; };
  const seg = (t: Twig): [Pt, Pt] => { const a = sway(t), ex = t.x + Math.sin(t.a) * t.len, ey = t.y - Math.cos(t.a) * t.len; return [a, sway({ ...t, x: ex, y: ey })]; };
  const draw = (extra: number, c: string, shift = 0) => TWIGS.map((t, i) => { const e = clamp(g * 5 - t.deep * 0.8), [a, b] = seg(t); return e > 0 ? <line key={i} x1={a[0] + shift} y1={a[1] + shift} x2={mixN(a[0], b[0], e) + shift} y2={mixN(a[1], b[1], e) + shift} stroke={c} strokeWidth={t.w * (extra < 0 ? 0.2 : 1) + Math.max(0, extra)} strokeLinecap="round" /> : null; });
  return (
    <>
      <defs>
        <radialGradient id={`${id}s`} cx="0.5" cy="0.2" r="0.9"><stop offset="0" stopColor="#8fe0ee" /><stop offset="0.55" stopColor="#2f9fc4" /><stop offset="1" stopColor="#0f5d86" /></radialGradient>
        <clipPath id={`${id}c`}><circle cx={400} cy={400} r={372} /></clipPath>
      </defs>
      <circle cx={400} cy={400} r={384} fill="#ffffff" />
      <g clipPath={`url(#${id}c)`}>
        <rect width={800} height={800} fill={`url(#${id}s)`} />
        {[0, 1, 2].map((i) => <path key={i} d={`M ${190 + i * 190} -20 L ${100 + i * 210} 800 L ${220 + i * 210} 800 L ${250 + i * 190} -20 Z`} fill="#ffffff" opacity={0.07 + 0.03 * Math.sin(frame / 40 + i * 2)} />)}
        <path d="M 0 716 C 150 676 280 700 400 690 C 540 680 660 712 800 690 L 800 820 L 0 820 Z" fill="#f0d9a4" /><path d="M 0 740 C 200 712 380 736 520 722 C 640 712 720 728 800 720 L 800 820 L 0 820 Z" fill="#dcbd7c" />
        {draw(9, "#8e2f20")}{draw(0, "#f0785a")}{draw(-1, "#ffc2a8", -7)}
        {Array.from({ length: 9 }, (_, i) => { const t = (frame * 0.0036 + random(`cb${i}`)) % 1; return <circle key={i} cx={90 + 640 * random(`cx${i}`) + Math.sin(frame / 20 + i) * 8} cy={760 - t * 780} r={5 + 9 * random(`cr${i}`)} fill="none" stroke="#e9fbff" strokeWidth={3} opacity={0.75 * clamp(t / 0.1)} />; })}
      </g>
    </>
  );
};

// ------------------------------------------------------------------ the patient lies face down, the X-ray device around the table
const PronePatient: React.FC<ArtProps> = ({ p, tx }) => {
  const { frame, P, go } = useBeat();
  const L = p.labels ?? {}, breath = 3 * Math.sin(frame / 26), ray = p.ray ? go(0.3, 0.6) : 0;
  return (
    <>
      <defs>
        <linearGradient id="ppD" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#6fb0ee" /><stop offset="1" stopColor="#2f74bf" /></linearGradient>
        <linearGradient id="ppM" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#ffffff" /><stop offset="1" stopColor="#c4ced8" /></linearGradient>
        <linearGradient id="ppR" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#7cc8ff" stopOpacity={0.5} /><stop offset="1" stopColor="#7cc8ff" stopOpacity={0.12} /></linearGradient>
      </defs>
      {/* the device: an arc with a head above the table and one below it */}
      <path d="M 500 172 C 836 150 856 700 508 716" fill="none" stroke="#8a97a5" strokeWidth={50} strokeLinecap="round" /><path d="M 500 172 C 836 150 856 700 508 716" fill="none" stroke="url(#ppM)" strokeWidth={40} strokeLinecap="round" />
      {ray > 0 ? <path d="M 400 206 L 520 206 L 556 660 L 364 660 Z" fill="url(#ppR)" opacity={ray * (0.75 + 0.25 * Math.sin(frame / 12))} /> : null}
      <path d="M 362 108 L 558 108 L 546 206 L 374 206 Z" fill="url(#ppM)" stroke="#8a97a5" strokeWidth={4} strokeLinejoin="round" /><rect x={384} y={206} width={152} height={18} rx={8} fill="#5d6b79" />
      <rect x={394} y={660} width={132} height={86} rx={14} fill="url(#ppM)" stroke="#8a97a5" strokeWidth={4} />
      {/* the table */}
      <rect x={20} y={560} width={720} height={34} rx={14} fill="#39434f" /><rect x={20} y={532} width={720} height={36} rx={16} fill="#5b6775" /><rect x={150} y={594} width={52} height={190} fill="#8a97a5" /><rect x={96} y={770} width={160} height={24} rx={10} fill="#5d6b79" />
      {/* the head on a soft pillow, face down; the arm in front */}
      <path d="M 34 500 C 40 470 180 466 190 498 L 194 534 L 30 534 Z" fill="#f4ecd4" stroke="#cbbd95" strokeWidth={3} />
      <path d="M 78 470 C 66 412 112 372 160 384 C 200 394 214 436 200 478 C 186 502 96 504 78 470 Z" fill="#f0bd98" stroke="#c98a63" strokeWidth={3} /><path d="M 74 452 C 62 398 110 358 162 368 C 204 378 220 414 210 448 C 168 424 116 428 74 452 Z" fill="#23406b" /><path d="M 76 454 C 116 430 168 426 210 450" fill="none" stroke="#17304f" strokeWidth={7} strokeLinecap="round" />
      {/* the covered body, and the window over the back */}
      <path d={`M 186 534 C 178 452 214 412 268 ${404 + breath} C 350 ${382 + breath} 420 ${392 + breath} 500 ${404 + breath} C 590 ${392 + breath} 640 440 742 474 C 760 484 756 534 742 534 Z`} fill="url(#ppD)" stroke="#1f5c9c" strokeWidth={4} strokeLinejoin="round" />
      <path d={`M 396 ${391 + breath} C 432 ${391 + breath} 474 ${398 + breath} 520 ${403 + breath} L 516 ${430 + breath} C 476 ${436 + breath} 436 ${432 + breath} 402 ${424 + breath} Z`} fill="#f3c6a5" stroke="#1f5c9c" strokeWidth={4} strokeLinejoin="round" />
      <g fill="none" stroke="#1f5c9c" strokeWidth={4} strokeLinecap="round" opacity={0.55}><path d="M 250 446 C 262 478 262 504 254 526" /><path d="M 570 446 C 584 474 588 500 582 526" /><path d="M 660 482 C 668 498 668 512 664 526" /></g>
      <circle cx={460} cy={412 + breath} r={11 + 2 * Math.sin(frame / 9)} fill="#e4572e" stroke="#ffffff" strokeWidth={4} opacity={go(0.3, 0.4)} />
      {L.head ? <Tag t={tx(L.head)} x={150} y={326} mid o={go(0.14, 0.5)} c={P.ink} size={44} /> : null}
      {L.back ? <Pointer from={[448, 408]} to={[300, 268]} o={go(0.34, 0.5)} c={P.accent} t={tx(L.back)} ink={P.ink} mid dy={-14} /> : null}
      {L.xray ? <Tag t={tx(L.xray)} x={460} y={74} mid o={go(0.5, 0.5)} c={P.ink} size={48} /> : null}
    </>
  );
};

export const ARTS_STAGHORN: Record<string, React.FC<ArtProps>> = {
  staghornKidney: StaghornKidney, stoneRuler: StoneRuler, coral: Coral, pronePatient: PronePatient,
};
