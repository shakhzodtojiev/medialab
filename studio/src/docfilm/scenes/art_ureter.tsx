/**
 * Illustrations of a stone in the ureter and its removal through the natural way: the kidney, the ureter and the bladder
 * at every stage of the operation, the picture the surgeon sees, the ureteroscope, the patient on the table.
 */
import { getLength } from "@remotion/paths";
import React from "react";
import { random } from "remotion";
import { look } from "../theme";
import { ArtProps, pointAt } from "./art_kit";
import { INOUT, clamp, useBeat } from "./ui";

const mixN = (a: number, b: number, t: number) => a + (b - a) * t;
/** the same number for the same seed, -1..1 */
const rnd = (s: string) => random(s) * 2 - 1;
/** A pebble with `n` corners around (0,0). */
const pebble = (r: number, seed: string, n = 9) => {
  const pts = Array.from({ length: n }, (_, i) => { const a = (i / n) * Math.PI * 2, q = r * (0.84 + 0.2 * random(`${seed}${i}`)); return [Math.cos(a) * q, Math.sin(a) * q * 0.86]; });
  return `M ${pts.map((q) => q.map((c) => c.toFixed(1)).join(" ")).join(" L ")} Z`;
};
export const Stone: React.FC<{ x: number; y: number; r: number; seed: string; o?: number; turn?: number }> = ({ x, y, r, seed, o = 1, turn = 0 }) => (
  <g transform={`translate(${x.toFixed(2)} ${y.toFixed(2)}) rotate(${turn.toFixed(1)})`} opacity={o}>
    <path d={pebble(r, seed)} fill="url(#usStone)" stroke="#6b4312" strokeWidth={Math.max(1.5, r * 0.07)} strokeLinejoin="round" />
    <path d={`M ${-r * 0.52} ${-r * 0.2} L ${-r * 0.1} ${-r * 0.58} L ${r * 0.34} ${-r * 0.4}`} fill="none" stroke="#fff0c2" strokeWidth={r * 0.11} strokeLinecap="round" strokeLinejoin="round" opacity={0.75} />
    <path d={`M ${-r * 0.2} ${r * 0.3} L ${r * 0.18} ${r * 0.02} L ${r * 0.5} ${r * 0.24}`} fill="none" stroke="#7a4c14" strokeWidth={r * 0.08} strokeLinecap="round" strokeLinejoin="round" opacity={0.55} />
  </g>
);
export const Tag: React.FC<{ t: string; x: number; y: number; end?: boolean; o: number; c: string; size?: number; mid?: boolean }> = ({ t, x, y, end, o, c, size = 42, mid }) => (
  <text x={x} y={y} textAnchor={mid ? "middle" : end ? "end" : "start"} fontFamily={look().fonts.head} fontWeight={700} fontSize={size} fill={c} opacity={o}>{t}</text>
);

// ------------------------------------------------------------------ the way of the urine, a stone in it, and its removal
const URETER = "M 306 262 C 372 262 392 330 384 402 C 377 462 392 500 424 540 C 448 570 470 594 496 622";
/** from below, through the urethra and the bladder, to the stone */
const WAY = "M 706 1040 L 622 812 C 606 768 566 704 496 622 C 474 596 452 572 434 550";
const JJ = "M 250 262 C 238 236 268 212 290 228 C 312 244 300 262 324 266 C 376 276 392 336 384 402 C 377 462 392 500 424 540 C 448 570 470 594 496 622 C 520 650 560 664 566 694 C 570 722 532 730 526 704";
const LODGED = 0.7; // the stone's place, as a share of the ureter: its lower third
const LEN = getLength(URETER), WAY_LEN = getLength(WAY), JJ_LEN = getLength(JJ);
/** share of the way at which the scope stands in the bladder, at the ureter's opening, at the stone */
const IN_BLADDER = 0.6, AT_OPENING = 0.79, AT_STONE = 0.965;

/** The outline of the ureter, `w(u)` wide at share u. */
const tube = (w: (u: number) => number) => {
  const N = 44, L: string[] = [], R: string[] = [];
  for (let i = 0; i <= N; i++) {
    const u = i / N, q = pointAt(URETER, u * LEN, LEN), z = pointAt(URETER, Math.min(LEN, u * LEN + 2), LEN), y = pointAt(URETER, Math.max(0, u * LEN - 2), LEN);
    const dx = z.x - y.x, dy = z.y - y.y, l = Math.hypot(dx, dy) || 1, h = w(u) / 2;
    L.push(`${(q.x - (dy / l) * h).toFixed(1)} ${(q.y + (dx / l) * h).toFixed(1)}`);
    R.unshift(`${(q.x + (dy / l) * h).toFixed(1)} ${(q.y - (dx / l) * h).toFixed(1)}`);
  }
  return `M ${L.join(" L ")} L ${R.join(" L ")} Z`;
};

type State = { stone: number; swell: number; scope: number; bits: number; grains: number; stent: number; cath: number; flow: number };
const BASE: State = { stone: 0, swell: 0, scope: 0, bits: 0, grains: 0, stent: 0, cath: 0, flow: 1 };
/** Each stage: what the picture shows when it is done; it moves there from the stage before it. */
const STAGES: Record<string, { was: Partial<State>; now: Partial<State>; from?: number; to?: number }> = {
  flow: { was: {}, now: {} },
  stuck: { was: {}, now: { stone: 1, swell: 0.35, flow: 0 } },
  swell: { was: { stone: 1, swell: 0.35, flow: 0 }, now: { stone: 1, swell: 1, flow: 0 } },
  still: { was: { stone: 1, swell: 1, flow: 0 }, now: { stone: 1, swell: 1, flow: 0 } },
  bladder: { was: { stone: 1, swell: 1, flow: 0 }, now: { stone: 1, swell: 1, flow: 0, scope: IN_BLADDER } },
  opening: { was: { stone: 1, swell: 1, flow: 0, scope: IN_BLADDER }, now: { stone: 1, swell: 1, flow: 0, scope: AT_OPENING } },
  reach: { was: { stone: 1, swell: 1, flow: 0, scope: AT_OPENING }, now: { stone: 1, swell: 1, flow: 0, scope: AT_STONE } },
  laser: { was: { stone: 1, swell: 1, flow: 0, scope: AT_STONE }, now: { stone: 1, swell: 0.8, flow: 0, scope: AT_STONE, bits: 1 }, from: 0.25, to: 0.7 },
  grains: { was: { swell: 0.8, stone: 1, bits: 1 }, now: { swell: 0.25, stone: 1, bits: 1, grains: 1 }, from: 0.05, to: 0.85 },
  stent: { was: { swell: 0.4 }, now: { swell: 0.1, stent: 1 }, to: 0.6 },
  stentin: { was: { swell: 0.1, stent: 1 }, now: { swell: 0, stent: 1 } },
  catheter: { was: { stent: 1 }, now: { stent: 1, cath: 1 }, to: 0.55 },
  clear: { was: { swell: 0.1 }, now: {} },
};
export const URETER_STAGES = Object.keys(STAGES);

const UreterStone: React.FC<ArtProps> = ({ p, tx }) => {
  const { frame, k, P, go, m } = useBeat();
  const q = STAGES[p.stage ?? "flow"];
  if (!q) throw new Error(`ureterStone: no stage '${p.stage}'. Stages: ${URETER_STAGES.join(", ")}`);
  const g = INOUT(clamp((k - (q.from ?? 0.1)) / ((q.to ?? 0.62) - (q.from ?? 0.1))));
  const was = { ...BASE, ...q.was }, now = { ...BASE, ...q.now };
  const s = Object.fromEntries(Object.keys(BASE).map((n) => [n, mixN(was[n as keyof State], now[n as keyof State], g)])) as State;
  const calm = 1 + 0.03 * Math.sin(frame / 14);
  const dark = m < 0.5;
  // the ureter is wider above the stone, where the urine is held back
  const wide = (u: number) => { const above = 1 - clamp((u - (LODGED - 0.07)) / 0.05); return s.swell * above * 30 * calm; };
  const bulge = (u: number) => (was.stone || now.stone ? Math.exp(-(((u - at) / 0.045) ** 2)) * 12 * Math.max(0, 1 - s.grains * 1.4) * Math.min(1, s.stone * 3) : 0);
  // a stone that arrives comes down from the kidney
  const falls = p.stage === "stuck";
  const at = falls ? mixN(0.06, LODGED, g) : LODGED;
  const S = pointAt(URETER, at * LEN, LEN);
  const wall = tube((u) => 46 + wide(u) + bulge(u)), lumen = tube((u) => 26 + wide(u) + bulge(u));
  const tipAt = pointAt(WAY, s.scope * WAY_LEN, WAY_LEN), before = pointAt(WAY, s.scope * WAY_LEN - 24, WAY_LEN);
  const aim = Math.atan2(tipAt.y - before.y, tipAt.x - before.x) * (180 / Math.PI);
  const jj = clamp(s.stent), cath = clamp(s.cath);
  const label = p.labels ?? {};
  const urine = "#f2c14e";
  return (
    <>
      <defs>
        <linearGradient id="usK" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#f08a72" /><stop offset="0.6" stopColor="#d2583f" /><stop offset="1" stopColor="#9c3323" /></linearGradient>
        <linearGradient id="usIn" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#ffc3ae" /><stop offset="1" stopColor="#ee927a" /></linearGradient>
        <linearGradient id="usWall" x1="0" y1="0" x2="1" y2="0.3"><stop offset="0" stopColor="#ffb09a" /><stop offset="1" stopColor="#e07a62" /></linearGradient>
        <linearGradient id="usLum" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#ffe2a0" /><stop offset="1" stopColor="#f6c95c" /></linearGradient>
        <linearGradient id="usStone" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#f0c069" /><stop offset="1" stopColor="#a86a1e" /></linearGradient>
        <linearGradient id="usSteel" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stopColor="#f6f8fb" /><stop offset="0.5" stopColor="#c3cad3" /><stop offset="1" stopColor="#8d96a3" /></linearGradient>
        <radialGradient id="usLight"><stop offset="0" stopColor="#ffffff" stopOpacity={0.95} /><stop offset="0.4" stopColor="#bfe6ff" stopOpacity={0.5} /><stop offset="1" stopColor="#7cc8ff" stopOpacity={0} /></radialGradient>
        <clipPath id="usB"><path d="M 496 612 C 440 648 446 738 540 766 C 566 774 636 776 668 760 C 740 724 736 644 690 604 C 640 566 540 572 496 612 Z" /></clipPath>
      </defs>
      <g transform="translate(38 -14) scale(0.9)">
      {/* kidney, cut open */}
      <path d="M 292 62 C 198 34 112 114 110 236 C 108 362 188 452 278 436 C 330 426 342 372 326 326 C 316 296 318 268 330 238 C 350 184 374 86 292 62 Z" fill="url(#usK)" />
      <path d="M 288 90 C 210 70 140 138 138 238 C 136 342 202 420 274 408 C 314 400 322 360 308 320 C 298 288 300 262 312 230 C 330 180 346 108 288 90 Z" fill="url(#usIn)" />
      {[[212, 138, 38], [172, 206, 8], [172, 284, -22], [222, 352, -52]].map(([x, y, a], i) => (
        <g key={i} transform={`translate(${x} ${y}) rotate(${a})`}><path d="M -30 0 C -26 -26 18 -28 40 -8 L 40 8 C 18 28 -26 26 -30 0 Z" fill="#c9523b" opacity={0.85} /></g>
      ))}
      {/* pelvis: it fills when the way is closed */}
      <g transform={`translate(306 262) scale(${(1 + 0.34 * s.swell * calm).toFixed(3)}) translate(-306 -262)`}>
        <path d="M 318 244 C 292 206 262 214 244 172 C 236 154 214 160 220 180 C 230 212 214 224 196 226 C 178 228 178 250 198 252 C 214 254 216 272 200 290 C 188 304 206 320 222 306 C 234 296 244 304 240 330 C 238 352 262 352 264 330 C 268 300 296 304 318 282 Z" fill="url(#usLum)" stroke="#e0a53a" strokeWidth={5} strokeLinejoin="round" />
      </g>
      {p.inKidney ? [[244, 316, 21], [226, 243, 17], [234, 192, 14]].map(([x, y, r], i) => { const o = go(0.42 + i * 0.05, 0.35); return <Stone key={i} x={x} y={y - 16 * (1 - o)} r={r} seed={`uK${i}`} o={o} turn={i * 40} />; }) : null}
      {/* bladder and the way out */}
      <path d="M 604 756 L 646 756 L 690 880 L 652 894 Z" fill="url(#usWall)" />
      <path d="M 616 752 L 634 752 L 676 884 L 666 888 Z" fill="#c9604a" />
      <path d="M 496 612 C 440 648 446 738 540 766 C 566 774 636 776 668 760 C 740 724 736 644 690 604 C 640 566 540 572 496 612 Z" fill="#ffd9cc" stroke="url(#usWall)" strokeWidth={24} />
      <g clipPath="url(#usB)">
        <path d={`M 420 ${690 + 4 * Math.sin(frame / 17)} C 500 ${680 + 6 * Math.sin(frame / 13)} 620 ${700 - 6 * Math.sin(frame / 15)} 760 ${690 + 4 * Math.sin(frame / 19)} L 760 800 L 420 800 Z`} fill={urine} opacity={0.72} />
      </g>
      {/* ureter */}
      <path d={wall} fill="url(#usWall)" stroke="#d46a52" strokeWidth={3} strokeLinejoin="round" />
      <path d={lumen} fill="url(#usLum)" />
      {/* urine: runs to the bladder, or only as far as the stone */}
      {Array.from({ length: 9 }, (_, i) => {
        const free = s.flow, speed = 0.0032, u = (i / 9 + frame * speed) % 1, stop = LODGED - 0.08;
        const uu = free > 0.5 ? u : u * stop, z = pointAt(URETER, uu * LEN, LEN), edge = free > 0.5 ? 1 : stop;
        return <circle key={i} cx={z.x + rnd(`f${i}`) * (4 + wide(uu) * 0.35)} cy={z.y} r={6} fill="#c98a12" opacity={0.85 * clamp(uu / 0.05) * clamp((edge - uu) / 0.06) * Math.abs(free * 2 - 1)} />;
      })}
      {/* stent: a soft tube with a curl at each end */}
      {jj > 0 ? (
        <g fill="none" strokeLinecap="round" strokeDasharray={`${JJ_LEN * jj} ${JJ_LEN}`}>
          <path d={JJ} stroke="#0f6d7a" strokeWidth={17} /><path d={JJ} stroke="#35c3cf" strokeWidth={11} /><path d={JJ} stroke="#c9fbff" strokeWidth={3} opacity={0.8} transform="translate(-2 -2)" />
        </g>
      ) : null}
      {/* catheter: its balloon holds it in the bladder */}
      {cath > 0 ? (
        <g opacity={clamp(cath * 3)}>
          <g transform={`translate(${(60 * (1 - cath)).toFixed(1)} ${(170 * (1 - cath)).toFixed(1)})`}>
            <path d="M 604 690 L 626 758 L 700 966 L 720 1040" fill="none" stroke="#b4571a" strokeWidth={27} strokeLinecap="round" strokeLinejoin="round" />
            <path d="M 604 690 L 626 758 L 700 966 L 720 1040" fill="none" stroke="#f29a4a" strokeWidth={19} strokeLinecap="round" strokeLinejoin="round" />
            <path d="M 604 690 L 626 758 L 700 966 L 720 1040" fill="none" stroke="#ffe0bd" strokeWidth={5} strokeLinecap="round" strokeDasharray="16 34" strokeDashoffset={-frame * 1.5} />
            <ellipse cx={616} cy={722} rx={18 + 26 * clamp((cath - 0.7) / 0.3)} ry={15 + 13 * clamp((cath - 0.7) / 0.3)} fill="#ffd3a6" stroke="#d9772c" strokeWidth={5} opacity={0.94} transform="rotate(-18 616 722)" />
          </g>
        </g>
      ) : null}
      {/* ureteroscope */}
      {s.scope > 0.01 ? (
        <g>
          <path d={WAY} fill="none" stroke="#5f6874" strokeWidth={22} strokeDasharray={`${s.scope * WAY_LEN} ${WAY_LEN}`} />
          <path d={WAY} fill="none" stroke="url(#usSteel)" strokeWidth={16} strokeDasharray={`${s.scope * WAY_LEN} ${WAY_LEN}`} />
          <circle cx={tipAt.x} cy={tipAt.y} r={62 + 4 * Math.sin(frame / 8)} fill="url(#usLight)" opacity={0.75} />
          <g transform={`translate(${tipAt.x.toFixed(1)} ${tipAt.y.toFixed(1)}) rotate(${aim.toFixed(1)})`}><rect x={-10} y={-10} width={13} height={20} rx={5} fill="#2c3540" /><circle cx={1} cy={0} r={5} fill="#d9f2ff" /></g>
        </g>
      ) : null}
      {p.stage === "opening" ? (() => { const r = go(0.45, 0.6); return <circle cx={496} cy={622} r={46 + 4 * Math.sin(frame / 9) + 40 * (1 - r)} fill="none" stroke={P.accent} strokeWidth={8} opacity={r} />; })() : null}
      {/* the stone, or what the laser leaves of it */}
      {s.stone > 0.02 ? (
        s.bits < 0.5
          ? <Stone x={S.x + (p.stage === "laser" ? rnd(`j${Math.floor(frame / 2)}`) * 1.6 : 0)} y={S.y} r={24} seed="uSt" o={clamp(s.stone * 5)} turn={falls ? g * 200 : 0} />
          : Array.from({ length: 11 }, (_, i) => {
            const gone = clamp(s.grains * 1.75 - (i / 11) * 0.75), u = mixN(LODGED + rnd(`gu${i}`) * 0.045, 1, INOUT(clamp(gone / 0.6)));
            const z = pointAt(URETER, u * LEN, LEN), d = clamp((gone - 0.6) / 0.4), side = rnd(`gs${i}`) * 13 * (1 - clamp(gone * 3));
            const end = [560 + random(`gx${i}`) * 120, 738 + random(`gy${i}`) * 18];
            return <Stone key={i} x={mixN(z.x + side, end[0], INOUT(d))} y={mixN(z.y + rnd(`gt${i}`) * 9 * (1 - clamp(gone * 3)), end[1], d * d)} r={6.5 + random(`gr${i}`) * 4.5} seed={`ub${i}`} turn={gone * 260} />;
          })
      ) : null}
      {p.stage === "laser" ? (
        <g opacity={clamp((k - 0.12) / 0.08) * (1 - clamp((k - 0.8) / 0.08))}>
          <path d={`M ${tipAt.x} ${tipAt.y} L ${S.x + 9} ${S.y + 14}`} stroke="#8fe3ff" strokeWidth={5} strokeLinecap="round" />
          <circle cx={S.x + 8} cy={S.y + 12} r={17 + 9 * (0.5 + 0.5 * Math.sin(frame / 2.6))} fill="url(#usLight)" />
        </g>
      ) : null}
      {/* names */}
      {label.kidney ? <Tag t={tx(label.kidney)} x={404} y={128} o={go(0.1, 0.5)} c={P.ink} /> : null}
      {label.ureter ? <Tag t={tx(label.ureter)} x={436} y={372} o={go(p.keep ? -1 : 0.28, 0.5)} c={P.ink} /> : null}
      {label.width ? <Tag t={tx(label.width)} x={436} y={428} o={go(0.5, 0.5)} c={P.accent} size={56} /> : null}
      {label.bladder ? <Tag t={tx(label.bladder)} x={418} y={742} end o={go(0.44, 0.5)} c={P.ink} /> : null}
      {label.stone ? (() => { const o = go(falls ? 0.55 : 0.3, 0.5); return <g opacity={o}><path d={`M ${S.x - 44} ${S.y + 4} L 310 ${S.y + 4}`} stroke={P.accent} strokeWidth={5} strokeLinecap="round" /><Tag t={tx(label.stone)} x={294} y={S.y + 22} end o={1} c={P.accent} size={60} /></g>; })() : null}
      {label.stent ? <Tag t={tx(label.stent)} x={436} y={372} o={go(0.3, 0.5)} c={dark ? "#5fe0ea" : "#0f7f8d"} /> : null}
      {label.catheter ? <Tag t={tx(label.catheter)} x={606} y={872} end o={go(0.42, 0.5)} c={dark ? "#ffb06a" : "#b4571a"} /> : null}
      </g>
    </>
  );
};

// ------------------------------------------------------------------ what the surgeon sees through the scope
const ScopeView: React.FC<ArtProps> = ({ p, tx }) => {
  const { frame, k, P, go } = useBeat();
  const stage: string = p.stage ?? "stone";
  const way = stage === "way", laser = stage === "laser", basket = stage === "basket";
  const near = INOUT(clamp((k - 0.05) / 0.5));
  const R = 344, cx = 400, cy = 400;
  const broken = laser ? INOUT(clamp((k - 0.35) / 0.4)) : basket ? 1 : 0;
  const fibre = laser || stage === "fibre" ? INOUT(clamp((k - 0.06) / 0.2)) : 0;
  const grab = basket ? INOUT(clamp((k - 0.1) / 0.3)) : 0, close = basket ? INOUT(clamp((k - 0.42) / 0.16)) : 0, pull = basket ? INOUT(clamp((k - 0.64) / 0.34)) : 0;
  const sx = cx - 26 + 3 * Math.sin(frame / 19), sy = cy - 18 + 3 * Math.sin(frame / 23);
  const zap = laser && k > 0.22 && k < 0.82 ? 0.5 + 0.5 * Math.sin(frame / 1.9) : 0;
  const L = p.labels ?? {};
  const wire = (dx: number) => { const w = 78 * (1 - 0.5 * close), l = 190; return `M 0 0 C ${dx * w * 0.9} ${-l * 0.28} ${dx * w} ${-l * 0.72} 0 ${-l}`; };
  return (
    <>
      <defs>
        <radialGradient id="svT" cx="0.47" cy="0.46"><stop offset="0" stopColor={way ? "#4a1512" : "#8c3a30"} /><stop offset="0.3" stopColor="#c9695a" /><stop offset="0.7" stopColor="#f3a291" /><stop offset="1" stopColor="#ffc8ba" /></radialGradient>
        <radialGradient id="svV"><stop offset="0.72" stopColor="#000000" stopOpacity={0} /><stop offset="1" stopColor="#000000" stopOpacity={0.62} /></radialGradient>
        <radialGradient id="svG"><stop offset="0" stopColor="#ffffff" stopOpacity={0.95} /><stop offset="0.35" stopColor="#9fe4ff" stopOpacity={0.55} /><stop offset="1" stopColor="#4ab8ff" stopOpacity={0} /></radialGradient>
        <linearGradient id="usStone" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#f0c069" /><stop offset="1" stopColor="#a86a1e" /></linearGradient>
        <linearGradient id="svF" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stopColor="#7fb7ff" /><stop offset="0.5" stopColor="#2f79e0" /><stop offset="1" stopColor="#1a4c9c" /></linearGradient>
        <clipPath id="svC"><circle cx={cx} cy={cy} r={R} /></clipPath>
      </defs>
      <circle cx={cx} cy={cy} r={R + 20} fill="#0d0f13" /><circle cx={cx} cy={cy} r={R + 20} fill="none" stroke={P.metal} strokeWidth={5} opacity={0.8} />
      <g clipPath="url(#svC)">
        <rect x={0} y={0} width={800} height={800} fill="url(#svT)" />
        {/* folds of the wall: they come nearer while the scope goes in */}
        {Array.from({ length: 6 }, (_, i) => {
          const t = ((i / 6 + (way ? frame * 0.0042 : 0.02 * Math.sin(frame / 60))) % 1 + 1) % 1, r = 60 + t * t * 420;
          return <ellipse key={i} cx={cx - 20 * (1 - t)} cy={cy - 14 * (1 - t)} rx={r * 1.04} ry={r * 0.95} fill="none" stroke="#a84a3c" strokeWidth={5 + t * 16} opacity={0.5 * clamp(t / 0.15) * clamp((1 - t) / 0.2)} transform={`rotate(${i * 31} ${cx} ${cy})`} />;
        })}
        {/* small vessels of the wall */}
        {[[120, 250, 30], [650, 230, 150], [200, 640, -40], [640, 590, 210]].map(([x, y, a], i) => <path key={i} d="M 0 0 C 30 -16 50 14 84 -4 M 40 0 C 50 22 70 26 82 40" transform={`translate(${x} ${y}) rotate(${a})`} fill="none" stroke="#d2564a" strokeWidth={5} strokeLinecap="round" opacity={0.55} />)}
        {way ? null : broken < 0.5 && !basket ? (
          <Stone x={sx + zap * rnd(`z${frame}`) * 3} y={sy} r={(stage === "stone" ? mixN(70, 142, near) : 142) * (1 - broken * 0.2)} seed="svS" turn={8} />
        ) : (
          <g>
            {Array.from({ length: basket ? 9 : 16 }, (_, i) => {
              const a = random(`va${i}`) * Math.PI * 2, d = (40 + random(`vd${i}`) * 150) * (basket ? 1 : clamp((broken - 0.5) * 2)), r = basket ? 13 + random(`vr${i}`) * 14 : 20 + random(`vr${i}`) * 26;
              return <Stone key={i} x={sx + Math.cos(a) * d + 4 * Math.sin(frame / 17 + i)} y={sy + Math.sin(a) * d * 0.9 + 40 * (basket ? 1.4 : broken)} r={r} seed={`vb${i}`} turn={i * 40 + frame * 0.25} />;
            })}
          </g>
        )}
        {/* water runs past all the time */}
        {Array.from({ length: 14 }, (_, i) => { const t = (random(`w${i}`) + frame * 0.012) % 1, a = random(`wa${i}`) * Math.PI * 2, r = 40 + t * 330; return <circle key={i} cx={cx + Math.cos(a) * r} cy={cy + Math.sin(a) * r} r={2 + t * 5} fill="#ffffff" opacity={0.4 * clamp(t / 0.2) * (1 - t)} />; })}
        {fibre > 0 ? (() => {
          const tx0 = sx + 92, ty0 = sy + 88, fx = mixN(760, tx0, fibre), fy = mixN(760, ty0, fibre);
          return (
            <g>
              <line x1={fx + 420} y1={fy + 420} x2={fx} y2={fy} stroke="#123a78" strokeWidth={36} /><line x1={fx + 420} y1={fy + 420} x2={fx} y2={fy} stroke="url(#svF)" strokeWidth={28} /><line x1={fx + 420} y1={fy + 412} x2={fx + 8} y2={fy} stroke="#cfe4ff" strokeWidth={6} opacity={0.6} />
              <line x1={fx + 6} y1={fy + 6} x2={fx - 22} y2={fy - 22} stroke="#e8f7ff" strokeWidth={15} strokeLinecap="round" />
              <circle cx={fx - 26} cy={fy - 26} r={46 + 58 * zap} fill="url(#svG)" opacity={0.5 + 0.5 * zap} />
            </g>
          );
        })() : null}
        {basket ? (() => {
          // the open basket comes to the stone, closes round it, and only then the two leave together
          const at = `translate(${mixN(640, 470, grab) + 250 * pull} ${mixN(700, 520, grab) + 260 * pull}) rotate(-38)`;
          return (
            <>
              <g transform={at}>
                <line x1={0} y1={0} x2={0} y2={520} stroke="#3d4652" strokeWidth={26} /><line x1={-3} y1={0} x2={-3} y2={520} stroke="#aab4c0" strokeWidth={12} />
                {[-1, 1].map((d) => <path key={d} d={wire(d * 0.45)} fill="none" stroke="#7d8896" strokeWidth={7} strokeLinecap="round" />)}
              </g>
              <Stone x={406 + 250 * pull} y={438 + 260 * pull} r={47} seed="svB" turn={20} />
              <g transform={at}>
                {[-1, 1].map((d) => <path key={d} d={wire(d)} fill="none" stroke="#eef2f7" strokeWidth={9} strokeLinecap="round" />)}
                <circle cx={0} cy={-190} r={8} fill="#eef2f7" />
              </g>
            </>
          );
        })() : null}
        <circle cx={cx} cy={cy} r={R} fill="url(#svV)" />
      </g>
      <path d={`M ${cx - 232} ${cy - 214} A 316 316 0 0 1 ${cx - 40} ${cy - 314}`} fill="none" stroke="#ffffff" strokeWidth={10} strokeLinecap="round" opacity={0.25} />
      {L.stone ? <Chip t={tx(L.stone)} x={214} y={250} o={go(0.4, 0.5)} /> : null}
      {L.fibre ? <Chip t={tx(L.fibre)} x={560} y={664} o={go(0.32, 0.5)} /> : null}
      {L.basket ? <Chip t={tx(L.basket)} x={250} y={232} o={go(0.3, 0.5) * (1 - pull)} /> : null}
    </>
  );
};
/** A name on a picture: white on a dark pill, readable on any colour. */
export const Chip: React.FC<{ t: string; x: number; y: number; o: number }> = ({ t, x, y, o }) => {
  const w = t.length * 23 + 52;
  return <g opacity={o}><rect x={x - w / 2} y={y - 36} width={w} height={66} rx={Math.min(33, look().skin.surface(0).radius)} fill="#0b0d12" opacity={0.78} /><Tag t={t} x={x} y={y + 12} o={1} c="#ffffff" size={40} mid /></g>;
};

// ------------------------------------------------------------------ the instrument, and its tip through a magnifier
const Ureteroscope: React.FC<ArtProps> = ({ p, tx }) => {
  const { frame, go, P } = useBeat();
  const L = p.labels ?? {};
  const lens = go(p.keep ? -1 : 0.12, 0.8);
  const water = p.water ? 1 : 0;
  const shaft = "M 566 214 L 214 566";
  const names: [string | undefined, number, number, number, number, number][] = [[L.eye, 250, 542, 470, 470, 0.3], [L.light, 336, 640, 520, 606, 0.44], [L.channel, 232, 650, 470, 742, 0.58]];
  return (
    <>
      <defs>
        <linearGradient id="urS" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#ffffff" /><stop offset="0.45" stopColor="#c8cfd8" /><stop offset="1" stopColor="#79828f" /></linearGradient>
        <linearGradient id="urB" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#4a5260" /><stop offset="1" stopColor="#1c2129" /></linearGradient>
        <radialGradient id="urL"><stop offset="0" stopColor="#ffffff" /><stop offset="0.5" stopColor="#ffe9a8" /><stop offset="1" stopColor="#ffbf3a" /></radialGradient>
        <radialGradient id="urE" cx="0.38" cy="0.34"><stop offset="0" stopColor="#d9f3ff" /><stop offset="0.35" stopColor="#4a9be8" /><stop offset="1" stopColor="#0b2a55" /></radialGradient>
      </defs>
      <g transform={`rotate(${(Math.sin(frame / 60) * 0.7).toFixed(2)} 400 400)`}>
        {/* the thin tube */}
        <path d={shaft} stroke="#5d6672" strokeWidth={24} strokeLinecap="round" /><path d={shaft} stroke="url(#urS)" strokeWidth={17} strokeLinecap="round" />
        {/* the body: eyepiece with the camera, light and water connections */}
        <g transform="translate(566 214) rotate(-45)">
          <path d="M -8 -34 L 60 -44 L 60 44 L -8 34 Z" fill="url(#urS)" stroke="#5d6672" strokeWidth={4} />
          <rect x={56} y={-52} width={96} height={104} rx={18} fill="url(#urS)" stroke="#5d6672" strokeWidth={4} />
          <rect x={92} y={48} width={26} height={74} rx={9} fill="#aeb7c2" stroke="#5d6672" strokeWidth={4} />
          <rect x={92} y={-122} width={26} height={74} rx={9} fill="#ffcf5c" stroke="#a9781c" strokeWidth={4} />
          <rect x={152} y={-60} width={86} height={120} rx={22} fill="url(#urB)" stroke="#0d1015" strokeWidth={4} />
          <circle cx={196} cy={0} r={18} fill={P.accent} />
          <path d={`M 105 122 C 105 190 170 210 150 280`} fill="none" stroke="#7cc8ff" strokeWidth={15} strokeLinecap="round" opacity={0.85} />
          <path d={`M 105 122 C 105 190 170 210 150 280`} fill="none" stroke="#ffffff" strokeWidth={5} strokeLinecap="round" strokeDasharray="10 30" strokeDashoffset={frame * 1.6} opacity={0.9} />
        </g>
      </g>
      {/* the tip, enlarged */}
      <g transform={`translate(236 594) scale(${(0.3 + 0.7 * lens).toFixed(3)}) translate(-236 -594)`} opacity={clamp(lens * 2)}>
        <circle cx={236} cy={594} r={172} fill="#0c1016" opacity={0.3} transform="translate(6 12)" />
        <circle cx={236} cy={594} r={166} fill="url(#urS)" stroke="#5d6672" strokeWidth={8} />
        <circle cx={236} cy={594} r={138} fill="#39414c" />
        <circle cx={250} cy={542} r={56} fill="#0a0d12" /><circle cx={250} cy={542} r={46} fill="url(#urE)" /><circle cx={234} cy={526} r={11} fill="#ffffff" opacity={0.85} />
        <circle cx={336} cy={624} r={27} fill="url(#urL)" /><circle cx={336} cy={624} r={46 + 5 * Math.sin(frame / 9)} fill="#ffe08a" opacity={0.28} />
        <circle cx={150} cy={596} r={24} fill="url(#urL)" /><circle cx={150} cy={596} r={42 + 5 * Math.sin(frame / 9)} fill="#ffe08a" opacity={0.28} />
        <circle cx={232} cy={662} r={44} fill="#0a0d12" stroke="#8b95a2" strokeWidth={5} />
        {water ? Array.from({ length: 12 }, (_, i) => { const t = (i / 12 + frame * 0.017) % 1, a = -2.4 + random(`uw${i}`) * 1.7 + Math.PI; return <circle key={i} cx={232 + Math.cos(a) * t * 210} cy={662 + Math.sin(a) * t * 60 + t * t * 150} r={15 - t * 8} fill="#7cc8ff" opacity={0.95 * (1 - t) * clamp(t / 0.08)} />; }) : null}
      </g>
      {names.map(([t, x, y, x2, y2, at], i) => {
        if (!t) return null;
        const e = go(at, 0.5);
        return <g key={i} opacity={clamp(e * 1.5)}><path d={`M ${x} ${y} L ${mixN(x, x2 - 14, e)} ${mixN(y, y2 - 14, e)}`} stroke={P.accent} strokeWidth={5} strokeLinecap="round" /><circle cx={x} cy={y} r={9} fill={P.accent} /><Tag t={tx(t)} x={x2} y={y2} o={1} c={P.ink} size={44} /></g>;
      })}
    </>
  );
};

// ------------------------------------------------------------------ the patient on the table: covered, legs in holders
const TablePatient: React.FC<ArtProps> = ({ p, tx }) => {
  const { frame, go, P } = useBeat();
  const L = p.labels ?? {};
  const breath = Math.sin(frame / 26);
  const numb = p.numb ? go(0.18, 1.1) : 0;
  const band = p.band ? 0.55 + 0.45 * Math.sin(frame / 11) : 0;
  const drape = `M 236 470 C 262 ${420 - breath * 4} 330 ${404 - breath * 6} 398 ${418 - breath * 4} C 446 426 470 420 492 392 L 566 262 C 582 236 616 232 640 250 L 660 300 L 628 330 L 604 330 L 548 470 L 548 540 L 236 540 Z`;
  return (
    <>
      <defs>
        <linearGradient id="tpD" x1="0" y1="0" x2="0.5" y2="1"><stop offset="0" stopColor="#7fb0f2" /><stop offset="1" stopColor="#3566b8" /></linearGradient>
        <linearGradient id="tpN" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stopColor="#5ad1ff" stopOpacity={0} /><stop offset="0.25" stopColor="#5ad1ff" stopOpacity={0.62} /><stop offset="1" stopColor="#9fe6ff" stopOpacity={0.75} /></linearGradient>
        <linearGradient id="tpM" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#d5dae1" /><stop offset="1" stopColor="#8a94a1" /></linearGradient>
        <clipPath id="tpC"><path d={drape} /><path d="M 632 236 L 760 292 L 742 336 L 616 316 Z" /></clipPath>
      </defs>
      {/* table */}
      <rect x={84} y={540} width={500} height={34} rx={17} fill="url(#tpM)" /><rect x={96} y={520} width={476} height={30} rx={15} fill="#39434f" />
      <path d="M 300 574 L 300 690 M 380 574 L 380 690" stroke="url(#tpM)" strokeWidth={30} /><rect x={220} y={684} width={240} height={30} rx={15} fill="#6f7a88" />
      {/* leg holder */}
      <path d="M 548 556 L 690 556 L 700 366" fill="none" stroke="#8a94a1" strokeWidth={18} strokeLinejoin="round" strokeLinecap="round" /><path d="M 636 350 C 668 372 726 380 764 366" fill="none" stroke="#39434f" strokeWidth={24} strokeLinecap="round" />
      {/* pillow, head */}
      <rect x={92} y={468} width={150} height={56} rx={26} fill="#e8edf4" />
      <path d="M 122 424 C 116 380 146 350 186 352 C 226 354 250 384 246 424 C 244 456 222 480 188 480 C 152 480 126 458 122 424 Z" fill="#eebd9c" />
      <path d="M 122 430 C 108 372 140 334 190 340 C 176 372 170 410 168 452 C 150 462 128 456 122 430 Z" fill="#6fb7a8" />
      <path d={`M 200 382 C 206 ${378 + (frame % 110 < 5 ? 5 : 0)} 214 ${378 + (frame % 110 < 5 ? 5 : 0)} 218 384`} fill="none" stroke="#4a2f22" strokeWidth={5} strokeLinecap="round" />
      <circle cx={210} cy={390} r={frame % 110 < 5 ? 1.5 : 5} fill="#4a2f22" />
      <path d="M 236 398 C 250 402 250 414 238 416" fill="none" stroke="#d99a78" strokeWidth={5} strokeLinecap="round" /><path d="M 214 438 C 222 444 232 442 236 436" fill="none" stroke="#b96a55" strokeWidth={5} strokeLinecap="round" />
      <path d="M 150 470 L 246 456 L 262 520 L 160 524 Z" fill="#eebd9c" />
      {/* shin on the holder, wrapped */}
      <path d="M 632 238 C 660 236 730 262 768 292 C 786 306 786 332 764 340 C 736 348 660 338 618 318 Z" fill="#f4f6f8" stroke="#c9d1da" strokeWidth={4} />
      {[0, 1, 2, 3, 4].map((i) => <path key={i} d={`M ${650 + i * 25} ${246 + i * 10} L ${634 + i * 27} ${322 + i * 4}`} stroke="#b7c1cc" strokeWidth={5} opacity={0.9} />)}
      {p.band ? <path d="M 632 238 C 660 236 730 262 768 292 C 786 306 786 332 764 340 C 736 348 660 338 618 318 Z" fill="none" stroke={P.accent} strokeWidth={8} opacity={band} /> : null}
      <path d="M 764 290 C 772 262 790 240 802 250 C 812 262 800 320 782 338 Z" fill="#eebd9c" />
      {/* drape over the whole body */}
      <path d={drape} fill="url(#tpD)" stroke="#2c559c" strokeWidth={4} strokeLinejoin="round" />
      <path d="M 300 430 C 320 470 316 510 306 536 M 392 428 C 410 470 404 510 396 536 M 500 400 C 520 440 520 500 512 536 M 580 262 C 590 290 580 320 566 350" fill="none" stroke="#2c559c" strokeWidth={5} strokeLinecap="round" opacity={0.5} />
      <path d={`M 262 ${448 - breath * 3} C 300 ${424 - breath * 5} 350 ${418 - breath * 5} 392 ${428 - breath * 3}`} fill="none" stroke="#c9defc" strokeWidth={7} strokeLinecap="round" opacity={0.6} />
      {numb > 0 ? (
        <g opacity={numb}>
          <g clipPath="url(#tpC)"><rect x={396} y={200} width={400} height={360} fill="url(#tpN)" opacity={0.8 + 0.2 * Math.sin(frame / 15)} /></g>
          <path d="M 412 366 L 412 560" stroke="#ffffff" strokeWidth={6} strokeDasharray="14 12" strokeLinecap="round" />
        </g>
      ) : null}
      {L.awake ? <Tag t={tx(L.awake)} x={186} y={312} mid o={go(0.12, 0.5)} c={P.ink} size={44} /> : null}
      {L.numb ? <Tag t={tx(L.numb)} x={600} y={196} mid o={go(0.34, 0.5)} c={P.accent} size={44} /> : null}
      {L.holder ? <Tag t={tx(L.holder)} x={640} y={640} mid o={go(0.4, 0.5)} c={P.ink} size={42} /> : null}
      {L.band ? <Tag t={tx(L.band)} x={650} y={196} mid o={go(0.2, 0.5)} c={P.accent} size={44} /> : null}
    </>
  );
};

export const ARTS_URETER: Record<string, React.FC<ArtProps>> = {
  ureterStone: UreterStone, scopeView: ScopeView, ureteroscope: Ureteroscope, tablePatient: TablePatient,
};
