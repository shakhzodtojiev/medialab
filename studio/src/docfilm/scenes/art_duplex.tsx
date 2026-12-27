/**
 * Illustrations of stones in a kidney whose inside is doubled, and of their removal through a small hole in the side: the
 * same kidney at every stage of the operation, and the two instruments, the straight one and the one that bends.
 */
import { getLength } from "@remotion/paths";
import React from "react";
import { ArtProps, Flow, pointAt } from "./art_kit";
import { Stone, Tag } from "./art_ureter";
import { INOUT, clamp, useBeat } from "./ui";

const mixN = (a: number, b: number, t: number) => a + (b - a) * t;
type Pt = [number, number];
const mixP = (a: Pt, b: Pt, t: number): Pt => [mixN(a[0], b[0], t), mixN(a[1], b[1], t)];

// ------------------------------------------------------------------ the kidney, cut open, seen from the back; the skin is on the right
const BODY = "M 318 66 C 470 8 640 110 652 318 C 664 540 520 704 360 664 C 276 642 262 566 292 500 C 312 456 312 420 288 372 C 252 296 214 110 318 66 Z";
/** where the first pelvis lies, the second one (only in a doubled kidney), and where their ways meet */
const P1: Pt = [318, 372], P2: Pt = [322, 492], MEET: Pt = [250, 404];
/** the cups: two of the upper part, two of the lower part */
const CUPS: Pt[] = [[430, 164], [545, 268], [556, 440], [450, 588]];
const URETER = "M 250 404 C 200 428 176 470 174 540 C 172 640 186 720 180 850";
/** the straight way in: from the side through the skin and the second cup to the ureter's upper end */
const LINE = "M 806 148 L 226 414";
/** the bent way in: the same hole, then round the corner into the second part */
const BENT = "M 806 148 L 330 367 C 262 398 240 424 280 458 C 330 500 430 494 512 460";
const LINE_LEN = getLength(LINE), BENT_LEN = getLength(BENT);
const STONE_1 = pointAt(URETER, 58), STONE_2 = { x: 548, y: 440 };
const at = (p: Pt) => `${p[0].toFixed(1)} ${p[1].toFixed(1)}`;
const branch = (from: Pt, to: Pt) => `M ${at(from)} C ${at([mixN(from[0], to[0], 0.35), mixN(from[1], to[1], 0.12)])} ${at([mixN(from[0], to[0], 0.62), mixN(from[1], to[1], 0.72)])} ${at(to)}`;

type State = { closed: number; two: number; s1: number; s2: number; us: number; needle: number; tube: number; rigid: number; flex: number; basket: number; look: number; drain: number; flow: number };
const BASE: State = { closed: 0, two: 0, s1: 0, s2: 0, us: 0, needle: 0, tube: 0, rigid: 0, flex: 0, basket: 0, look: 0, drain: 0, flow: 0 };
const STONES = { s1: 1, s2: 1 }, IN = { two: 1, tube: 1 };
/** Each stage: what the picture shows when it is done; it moves there from the stage before it. */
const STAGES: Record<string, { was: Partial<State>; now: Partial<State>; from?: number; to?: number }> = {
  where: { was: { closed: 1 }, now: { closed: 1, ...STONES }, from: 0.1, to: 0.4 },
  parts: { was: { flow: 1 }, now: { flow: 1 } },
  double: { was: { s2: 1 }, now: { s2: 1, two: 1 }, from: 0.3, to: 0.72 },
  twin: { was: { two: 1, flow: 1 }, now: { two: 1, flow: 1 } },
  scan: { was: { ...STONES }, now: { ...STONES, us: 1 }, to: 0.4 },
  puncture: { was: { ...STONES, us: 1 }, now: { ...STONES, us: 1, needle: 1 }, from: 0.14, to: 0.8 },
  tube: { was: { ...STONES, needle: 1 }, now: { ...STONES, tube: 1 }, to: 0.6 },
  rigid: { was: { ...STONES, tube: 1 }, now: { ...STONES, tube: 1, rigid: 1 }, to: 0.7 },
  pullone: { was: { ...STONES, tube: 1, rigid: 1 }, now: { ...STONES, tube: 1 }, to: 0.8 },
  blocked: { was: { s2: 1, ...IN }, now: { s2: 1, ...IN, rigid: 0.84 }, to: 0.36 },
  flex: { was: { s2: 1, ...IN }, now: { s2: 1, ...IN, flex: 1 }, to: 0.78 },
  basket: { was: { s2: 1, ...IN, flex: 1 }, now: { s2: 1, ...IN, flex: 1, basket: 1 }, to: 0.75 },
  pulltwo: { was: { s2: 1, ...IN, flex: 1, basket: 1 }, now: { s2: 1, ...IN, basket: 1 }, to: 0.85 },
  look: { was: { ...IN }, now: { ...IN, look: 1 }, from: 0.05, to: 0.82 },
  drain: { was: { two: 1, flow: 1 }, now: { two: 1, flow: 1, drain: 1 }, to: 0.6 },
  clear: { was: { two: 1, flow: 1 }, now: { two: 1, flow: 1 } },
};
export const DUPLEX_STAGES = Object.keys(STAGES);

/** A basket of thin wires round (0,0), opening along +x; `open` 0..1, `close` 0..1 round the stone. */
const Basket: React.FC<{ open: number; close: number; front?: boolean }> = ({ open, close, front }) => {
  const l = 78 * open, w = 40 * open * (1 - 0.38 * close);
  return (
    <g fill="none" stroke={front ? "#f4f7fb" : "#8a95a3"} strokeWidth={front ? 5 : 4} strokeLinecap="round">
      {(front ? [-1, 1, 0.3] : [-0.45]).map((d) => <path key={d} d={`M 0 0 C ${l * 0.25} ${d * w} ${l * 0.75} ${d * w} ${l} 0`} />)}
      {front ? <circle cx={l} cy={0} r={4.5} fill="#f4f7fb" stroke="none" /> : null}
    </g>
  );
};

const DuplexKidney: React.FC<ArtProps> = ({ p, tx }) => {
  const { frame, k, P, go, m } = useBeat();
  const q = STAGES[p.stage ?? "parts"];
  if (!q) throw new Error(`duplexKidney: no stage '${p.stage}'. Stages: ${DUPLEX_STAGES.join(", ")}`);
  const stage: string = p.stage ?? "parts", dark = m < 0.5, L = p.labels ?? {};
  const g = INOUT(clamp((k - (q.from ?? 0.1)) / ((q.to ?? 0.62) - (q.from ?? 0.1))));
  const was = { ...BASE, ...q.was }, now = { ...BASE, ...q.now };
  const s = Object.fromEntries(Object.keys(BASE).map((n) => [n, mixN(was[n as keyof State], now[n as keyof State], g)])) as State;
  const low = mixP(P1, P2, s.two);
  const ways = [0, 1, 2, 3].map((i) => branch(i < 2 ? P1 : low, CUPS[i]));
  const stems = [`M ${at(P1)} C ${at([298, 382])} ${at([274, 392])} ${at(MEET)}`, `M ${at(low)} C ${at([mixN(298, 292, s.two), mixN(382, 474, s.two)])} ${at([mixN(274, 262, s.two), mixN(392, 442, s.two)])} ${at(MEET)}`];
  const second = `color-mix(in srgb, #5cc8bd ${Math.round(100 * s.two)}%, #f8cf6c)`, secondEdge = `color-mix(in srgb, #23877d ${Math.round(100 * s.two)}%, #e0a53a)`;
  // the straight scope tries the corner and does not get round it
  const tries = stage === "blocked" ? clamp((k - 0.36) / 0.1) * (1 - clamp((k - 0.9) / 0.08)) : 0;
  const rigid = s.rigid + tries * 0.03 * Math.sin(frame / 7);
  const rTip = pointAt(LINE, rigid * LINE_LEN, LINE_LEN);
  const fTip = pointAt(BENT, s.flex * BENT_LEN, BENT_LEN), fBack = pointAt(BENT, s.flex * BENT_LEN - 12, BENT_LEN);
  const fAim = Math.atan2(fTip.y - fBack.y, fTip.x - fBack.x) * (180 / Math.PI);
  const pullOne = stage === "pullone", pullTwo = stage === "pulltwo";
  const s1 = pullOne ? { x: rTip.x - 20, y: rTip.y + 9 } : STONE_1;
  const caught = pullTwo ? { x: fTip.x + Math.cos((fAim * Math.PI) / 180) * 40, y: fTip.y + Math.sin((fAim * Math.PI) / 180) * 40 } : STONE_2;
  const gone = (t: number) => clamp(t / 0.12); // it leaves the body and is out of the picture
  const glow = 0.5 + 0.5 * Math.sin(frame / 10);
  const needle = pointAt(LINE, s.needle * 0.47 * LINE_LEN, LINE_LEN);
  const light = (x: number, y: number, r = 64) => <circle cx={x} cy={y} r={r + 4 * Math.sin(frame / 8)} fill="url(#dkLight)" opacity={0.85} />;
  const open = 1 - s.closed;
  return (
    <>
      <defs>
        <linearGradient id="dkK" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#f08a72" /><stop offset="0.6" stopColor="#d2583f" /><stop offset="1" stopColor="#9c3323" /></linearGradient>
        <linearGradient id="dkIn" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#ffc3ae" /><stop offset="1" stopColor="#ee927a" /></linearGradient>
        <linearGradient id="dkWall" x1="0" y1="0" x2="1" y2="0.3"><stop offset="0" stopColor="#ffb09a" /><stop offset="1" stopColor="#e07a62" /></linearGradient>
        <linearGradient id="usStone" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#f0c069" /><stop offset="1" stopColor="#a86a1e" /></linearGradient>
        <linearGradient id="dkSteel" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#f6f8fb" /><stop offset="0.5" stopColor="#c3cad3" /><stop offset="1" stopColor="#8d96a3" /></linearGradient>
        <linearGradient id="dkSkin" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stopColor="#d98f6c" /><stop offset="0.35" stopColor="#f3c6a5" /><stop offset="1" stopColor="#eab089" /></linearGradient>
        <radialGradient id="dkLight"><stop offset="0" stopColor="#ffffff" stopOpacity={0.95} /><stop offset="0.4" stopColor="#bfe6ff" stopOpacity={0.5} /><stop offset="1" stopColor="#7cc8ff" stopOpacity={0} /></radialGradient>
        <radialGradient id="dkHot"><stop offset="0" stopColor="#ffd36b" stopOpacity={0.9} /><stop offset="1" stopColor="#ffb52e" stopOpacity={0} /></radialGradient>
        <linearGradient id="dkFan" x1="1" y1="0" x2="0" y2="0"><stop offset="0" stopColor="#7cc8ff" stopOpacity={0.55} /><stop offset="1" stopColor="#7cc8ff" stopOpacity={0.08} /></linearGradient>
      </defs>
      {/* the skin of the side */}
      {p.skin === false ? null : <path d="M 676 20 C 712 200 716 480 684 770 L 730 770 C 764 480 760 200 722 20 Z" fill="url(#dkSkin)" stroke="#c77f5c" strokeWidth={3} strokeLinejoin="round" />}
      {/* ureter */}
      <path d={URETER} fill="none" stroke="#d46a52" strokeWidth={46} strokeLinecap="round" /><path d={URETER} fill="none" stroke="url(#dkWall)" strokeWidth={40} strokeLinecap="round" /><path d={URETER} fill="none" stroke="#f8cf6c" strokeWidth={22} strokeLinecap="round" />
      {/* kidney */}
      <path d={BODY} fill="url(#dkK)" stroke="#8d2c1e" strokeWidth={4} />
      <g opacity={open}>
        <path d={BODY} fill="url(#dkIn)" transform="translate(45.5 35.5) scale(0.9)" />
        {CUPS.map((c, i) => { const a = Math.atan2(c[1] - 380, c[0] - 330) * (180 / Math.PI); return <path key={i} d="M 6 -34 C 40 -52 74 -34 84 0 C 74 34 40 52 6 34 Z" transform={`translate(${c[0]} ${c[1]}) rotate(${a.toFixed(1)})`} fill="#c9523b" opacity={0.8} />; })}
        {/* the hollow inside: one, or two that are apart */}
        {[0, 1].map((pass) => (
          <g key={pass} fill="none" strokeLinecap="round" strokeLinejoin="round">
            {[1, 0].map((half) => {
              const c = pass ? (half ? second : "#f8cf6c") : (half ? secondEdge : "#e0a53a");
              const w = pass ? 0 : 10;
              return (
                <g key={half} stroke={c} fill={c}>
                  <path d={stems[half]} strokeWidth={30 + w} fill="none" />
                  {[0, 1].map((j) => <path key={j} d={ways[half * 2 + j]} strokeWidth={34 + w} fill="none" />)}
                  {[0, 1].map((j) => { const z = CUPS[half * 2 + j]; return <circle key={j} cx={z[0]} cy={z[1]} r={30 + w / 2} stroke="none" />; })}
                  <circle cx={half ? low[0] : P1[0]} cy={half ? low[1] : P1[1]} r={30 + w / 2} stroke="none" />
                </g>
              );
            })}
          </g>
        ))}
        {s.flow > 0.01 ? <g opacity={s.flow}>{ways.map((d, i) => <Flow key={i} d={`M ${at(CUPS[i])} L ${at(i < 2 ? P1 : low)} L ${at(MEET)}`} n={4} r={6} c="#b87a10" speed={1.3} o={0.75} />)}<Flow d={URETER} n={6} r={6} c="#b87a10" speed={1.3} o={0.75} /></g> : null}
        {p.numbers ? [P1, low].map((c, i) => { const o = go(0.5 + i * 0.14, 0.5); return <g key={i} opacity={o}><circle cx={c[0] + 42} cy={c[1] + (i ? 4 : -8)} r={30} fill={i ? "#0f6f66" : "#8a5a06"} /><Tag t={String(i + 1)} x={c[0] + 42} y={c[1] + (i ? 19 : 7)} mid o={1} c="#ffffff" /></g>; }) : null}
      </g>
      {/* seen from outside: only the stones shine through */}
      {s.closed > 0 ? <path d="M 372 120 C 470 96 570 170 588 300" fill="none" stroke="#ffd9cc" strokeWidth={14} strokeLinecap="round" opacity={0.5 * s.closed} /> : null}
      {/* ultrasound: the probe on the skin shows the way to the needle */}
      {s.us > 0.01 ? (
        <g opacity={clamp(s.us * 6)}>
          <path d="M 742 420 L 356 236 C 316 372 326 520 392 640 Z" fill="url(#dkFan)" />
          {[0, 1, 2, 3].map((i) => { const t = (i / 4 + frame * 0.008) % 1, r = 60 + t * 350; return <path key={i} d={`M ${742 - r * 0.9} ${420 - r * 0.44} Q ${742 - r * 1.1} ${420 + r * 0.06} ${742 - r * 0.86} ${420 + r * 0.52}`} fill="none" stroke="#dff2ff" strokeWidth={5} strokeLinecap="round" opacity={0.75 * (1 - t) * clamp(t / 0.1)} />; })}
          <g transform="translate(752 422) rotate(2)"><path d="M -8 -52 C 20 -50 34 -30 60 -22 L 132 -20 L 132 22 L 60 24 C 34 32 20 52 -8 54 C -20 30 -20 -28 -8 -52 Z" fill="#eef2f6" stroke="#8a95a3" strokeWidth={4} /><path d="M -8 -52 C -20 -28 -20 30 -8 54" fill="none" stroke="#39434f" strokeWidth={10} strokeLinecap="round" /></g>
        </g>
      ) : null}
      {/* stones */}
      {(["s1", "s2"] as const).map((n) => {
        const o = clamp((n === "s1" ? s.s1 : s.s2) * 2 - (n === "s2" && stage === "where" ? 0.6 : 0)), z = n === "s1" ? s1 : caught;
        const leaves = (n === "s1" && pullOne ? gone(s.rigid) : n === "s2" && pullTwo ? gone(s.flex) : 1) * o;
        if (leaves <= 0) return null;
        const hot = s.closed > 0.5 || (n === "s2" && (stage === "double" || stage === "blocked"));
        return <g key={n}>{hot ? <circle cx={z.x} cy={z.y} r={62 + 12 * glow} fill="url(#dkHot)" opacity={leaves * (0.65 + 0.35 * glow)} /> : null}{n === "s2" && s.basket > 0.02 ? null : <Stone x={z.x} y={z.y} r={n === "s1" ? 19 : 20} seed={n === "s1" ? "dkA" : "dkB"} o={leaves} turn={n === "s1" ? 20 : -14} />}</g>;
      })}
      {/* needle */}
      {s.needle > 0.01 ? <g opacity={clamp((now.tube ? s.needle : 1) * 3)}><line x1={860} y1={123} x2={needle.x} y2={needle.y} stroke="#59636f" strokeWidth={11} strokeLinecap="round" /><line x1={860} y1={122} x2={needle.x} y2={needle.y} stroke="#eef2f6" strokeWidth={5} strokeLinecap="round" /></g> : null}
      {/* the straight scope */}
      {rigid > 0.01 ? (
        <g>
          <line x1={860} y1={123} x2={rTip.x} y2={rTip.y} stroke="#5f6874" strokeWidth={24} strokeLinecap="round" /><line x1={860} y1={122} x2={rTip.x} y2={rTip.y} stroke="#dfe4ea" strokeWidth={16} strokeLinecap="round" /><line x1={860} y1={118} x2={rTip.x + 6} y2={rTip.y - 6} stroke="#ffffff" strokeWidth={4} strokeLinecap="round" opacity={0.8} />
          {light(rTip.x, rTip.y)}
          {pullOne || stage === "rigid" ? <g stroke="#eef2f6" strokeWidth={6} strokeLinecap="round" fill="none" opacity={stage === "rigid" ? clamp((g - 0.85) / 0.15) : clamp(gone(s.rigid))}><path d={`M ${rTip.x} ${rTip.y - 5} q -18 -12 -34 0`} /><path d={`M ${rTip.x} ${rTip.y + 5} q -6 22 -24 22`} /></g> : null}
        </g>
      ) : null}
      {/* what it cannot do: turn round the corner */}
      {stage === "blocked" ? (() => { const o = go(0.44, 0.6); return (
        <g opacity={o}>
          <path d="M 300 400 C 262 424 262 446 290 464 C 340 496 420 492 500 462" fill="none" stroke={dark ? "#ffffff" : "#1c2530"} strokeWidth={6} strokeDasharray="4 17" strokeLinecap="round" strokeDashoffset={-frame * 0.5} />
          <g transform="translate(262 436)"><circle r={29} fill="#d23b3b" stroke="#ffffff" strokeWidth={5} /><path d="M -11 -11 L 11 11 M 11 -11 L -11 11" stroke="#ffffff" strokeWidth={8} strokeLinecap="round" /></g>
        </g>
      ); })() : null}
      {/* the scope that bends, and its basket */}
      {s.flex > 0.01 ? (
        <g opacity={clamp(s.flex * 20)}>
          <line x1={870} y1={118} x2={800} y2={151} stroke="#0d1116" strokeWidth={20} /><path d={BENT} fill="none" stroke="#0d1116" strokeWidth={20} strokeDasharray={`${s.flex * BENT_LEN} ${BENT_LEN}`} /><path d={BENT} fill="none" stroke="#4d5866" strokeWidth={9} strokeDasharray={`${s.flex * BENT_LEN} ${BENT_LEN}`} />
          {light(fTip.x, fTip.y, 58)}
          <g transform={`translate(${fTip.x.toFixed(1)} ${fTip.y.toFixed(1)}) rotate(${fAim.toFixed(1)})`}>
            <rect x={-12} y={-10} width={14} height={20} rx={5} fill="#c3cad3" />
            {s.basket > 0.02 ? (() => { const o = clamp(s.basket / 0.5), c = clamp((s.basket - 0.55) / 0.45), out = pullTwo ? gone(s.flex) : 1; return <g opacity={out}><Basket open={o} close={c} /><Stone x={pullTwo ? 40 : 40} y={0} r={20} seed="dkB" o={1} turn={-14} /><Basket open={o} close={c} front /></g>; })() : null}
          </g>
        </g>
      ) : null}
      {/* the tube that keeps the way open */}
      {s.tube > 0.01 ? (() => { const a = pointAt(LINE, 0.085 * LINE_LEN, LINE_LEN), b = pointAt(LINE, mixN(0.085, 0.395, s.tube) * LINE_LEN, LINE_LEN); return (
        <g opacity={clamp(s.tube * 4)}>
          <line x1={a.x} y1={a.y} x2={b.x} y2={b.y} stroke="#10151b" strokeWidth={42} strokeLinecap="butt" opacity={0.92} /><line x1={a.x} y1={a.y - 13} x2={b.x} y2={b.y - 13} stroke="#8fa1b5" strokeWidth={5} opacity={0.8} />
          <g transform={`translate(${a.x} ${a.y}) rotate(-24.6)`}><rect x={-9} y={-31} width={20} height={62} rx={8} fill="#2b3541" stroke="#8fa1b5" strokeWidth={3} /></g>
        </g>
      ); })() : null}
      {/* the last look into every cup: a lens goes from one to the next */}
      {s.look > 0 ? (() => {
        const t = s.look * (CUPS.length - 1), i = Math.min(CUPS.length - 2, Math.floor(t));
        const [x, y] = mixP(CUPS[i], CUPS[i + 1], INOUT(clamp((t - i - 0.4) / 0.6)));
        return (
          <g opacity={clamp(s.look / 0.06)}>
            {CUPS.map((c, n) => <circle key={n} cx={c[0]} cy={c[1]} r={40} fill="none" stroke="#ffffff" strokeWidth={5} opacity={0.75 * clamp(t - n + 0.2) * (n === CUPS.length - 1 ? 0 : 1)} />)}
            <circle cx={x} cy={y} r={92} fill="url(#dkLight)" opacity={0.55} />
            <g transform={`translate(${x.toFixed(1)} ${(y + 3 * Math.sin(frame / 14)).toFixed(1)})`}>
              <path d="M 48 48 L 104 104" stroke="#26303b" strokeWidth={26} strokeLinecap="round" /><path d="M 52 48 L 104 100" stroke="#5b6b7d" strokeWidth={7} strokeLinecap="round" />
              <circle r={62} fill="#dff2ff" opacity={0.22} /><circle r={62} fill="none" stroke="#26303b" strokeWidth={17} /><circle r={62} fill="none" stroke="#eef4fa" strokeWidth={8} />
              <path d="M -40 -18 A 44 44 0 0 1 -14 -42" fill="none" stroke="#ffffff" strokeWidth={8} strokeLinecap="round" opacity={0.9} />
            </g>
          </g>
        );
      })() : null}
      {/* a soft drain left for some days */}
      {s.drain > 0.01 ? (() => { const d = "M 868 214 C 806 196 770 178 726 186 L 545 268 C 470 300 420 320 372 344 C 336 362 322 392 344 402 C 366 410 384 388 372 372", n = getLength(d); return (
        <g fill="none" strokeLinecap="round" strokeDasharray={`${n * s.drain} ${n}`}><path d={d} stroke="#0f6d7a" strokeWidth={20} /><path d={d} stroke="#35c3cf" strokeWidth={13} /><path d={d} stroke="#c9fbff" strokeWidth={4} opacity={0.85} transform="translate(-1 -3)" /></g>
      ); })() : null}
      {/* names */}
      {L.kidney ? <Tag t={tx(L.kidney)} x={430} y={24} mid o={go(0.1, 0.5)} c={P.ink} /> : null}
      {L.first ? <Pointer x={STONE_1.x - 26} y={STONE_1.y} x2={118} y2={STONE_1.y - 78} o={go(0.3, 0.5)} c={P.accent}><Tag t={tx(L.first)} x={112} y={STONE_1.y - 94} mid o={1} c={P.ink} /></Pointer> : null}
      {L.second ? <Pointer x={STONE_2.x} y={STONE_2.y + 26} x2={536} y2={692} o={go(p.stage === "where" ? 0.52 : 0.3, 0.5)} c={P.accent}><Tag t={tx(L.second)} x={490} y={740} mid o={1} c={P.ink} /></Pointer> : null}
      {L.tube ? <Pointer x={700} y={214} x2={614} y2={74} o={go(0.42, 0.5)} c={P.accent}><Tag t={tx(L.tube)} x={572} y={56} mid o={1} c={P.ink} /></Pointer> : null}
      {L.probe ? <Tag t={tx(L.probe)} x={800} y={520} mid o={go(0.2, 0.5)} c={P.ink} size={38} /> : null}
      {L.drain ? <Pointer x={700} y={204} x2={614} y2={74} o={go(0.42, 0.5)} c={P.accent}><Tag t={tx(L.drain)} x={572} y={56} mid o={1} c={P.ink} /></Pointer> : null}
    </>
  );
};
const Pointer: React.FC<{ x: number; y: number; x2: number; y2: number; o: number; c: string; children: React.ReactNode }> = ({ x, y, x2, y2, o, c, children }) => (
  <g opacity={o}><path d={`M ${x} ${y} L ${mixN(x, x2, o)} ${mixN(y, y2, o)}`} stroke={c} strokeWidth={5} strokeLinecap="round" />{children}</g>
);

// ------------------------------------------------------------------ the two instruments
/** The straight one, and the one whose tip bends to every side. `only`: "flex" shows the second alone. */
const TwoScopes: React.FC<ArtProps> = ({ p, tx }) => {
  const { frame, k, go, P } = useBeat();
  const L = p.labels ?? {}, flexOnly = p.only === "flex", y0 = flexOnly ? 400 : 560;
  const bend = (150 * Math.PI) / 180 * INOUT(clamp((k - 0.16) / 0.3)) * Math.cos(Math.max(0, frame - 40) / 34);
  // the tip: a chain of short pieces, each turned a little more than the last
  const pts: Pt[] = [[286, y0]]; let a = Math.PI;
  for (let i = 0; i < 24; i++) { a += bend / 24; const l = pts[pts.length - 1]; pts.push([l[0] + Math.cos(a) * 9.4, l[1] + Math.sin(a) * 9.4]); }
  const tail = `M 600 ${y0} L 286 ${y0} L ${pts.map(at).join(" L ")}`, end = pts[pts.length - 1];
  return (
    <>
      <defs>
        <linearGradient id="tsS" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#ffffff" /><stop offset="0.45" stopColor="#c8cfd8" /><stop offset="1" stopColor="#79828f" /></linearGradient>
        <linearGradient id="tsW" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#ffffff" /><stop offset="1" stopColor="#cfd8e2" /></linearGradient>
        <radialGradient id="tsL"><stop offset="0" stopColor="#ffffff" stopOpacity={0.95} /><stop offset="0.4" stopColor="#ffe9a8" stopOpacity={0.6} /><stop offset="1" stopColor="#ffcf5c" stopOpacity={0} /></radialGradient>
      </defs>
      {flexOnly ? null : (
        <g opacity={go(0.02, 0.5)}>
          <rect x={92} y={186} width={450} height={28} rx={8} fill="url(#tsS)" stroke="#5d6672" strokeWidth={4} />
          <circle cx={90} cy={200} r={44 + 4 * Math.sin(frame / 9)} fill="url(#tsL)" /><rect x={86} y={188} width={16} height={24} rx={5} fill="#2c3540" />
          <path d="M 536 166 L 612 152 L 612 248 L 536 234 Z" fill="url(#tsS)" stroke="#5d6672" strokeWidth={4} /><rect x={606} y={138} width={92} height={124} rx={20} fill="url(#tsS)" stroke="#5d6672" strokeWidth={4} /><rect x={636} y={80} width={28} height={62} rx={9} fill="#ffcf5c" stroke="#a9781c" strokeWidth={4} /><rect x={694} y={150} width={70} height={100} rx={20} fill="#2b333e" />
          {L.rigid ? <Tag t={tx(L.rigid)} x={316} y={140} mid o={go(0.1, 0.5)} c={P.ink} size={48} /> : null}
        </g>
      )}
      <g>
        <path d={tail} fill="none" stroke="#0d1116" strokeWidth={30} strokeLinecap="round" strokeLinejoin="round" /><path d={tail} fill="none" stroke="#5b6775" strokeWidth={9} strokeLinecap="round" strokeLinejoin="round" transform="translate(0 -6)" opacity={0.75} />
        <circle cx={end[0]} cy={end[1]} r={52 + 4 * Math.sin(frame / 9)} fill="url(#tsL)" /><circle cx={end[0]} cy={end[1]} r={12} fill="#fff6d6" />
        {/* the grip: the thumb's lever bends the tip */}
        <path d={`M 590 ${y0 - 34} C 640 ${y0 - 52} 700 ${y0 - 58} 748 ${y0 - 40} C 782 ${y0 - 26} 782 ${y0 + 40} 748 ${y0 + 54} C 700 ${y0 + 70} 640 ${y0 + 52} 590 ${y0 + 34} Z`} fill="url(#tsW)" stroke="#8a95a3" strokeWidth={4} />
        <g transform={`translate(716 ${y0 + 2}) rotate(${((-bend * 180) / Math.PI / 4).toFixed(1)})`}><circle r={30} fill="#2f6fd6" /><rect x={-9} y={-78} width={18} height={62} rx={9} fill="#2f6fd6" stroke="#1c4a99" strokeWidth={3} /></g>
        {L.flex ? <Tag t={tx(L.flex)} x={470} y={y0 + 104} mid o={go(0.3, 0.5)} c={P.accent} size={48} /> : null}
      </g>
    </>
  );
};

export const ARTS_DUPLEX: Record<string, React.FC<ArtProps>> = {
  duplexKidney: DuplexKidney, twoScopes: TwoScopes,
};
