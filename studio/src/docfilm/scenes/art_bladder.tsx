/**
 * Illustrations of a stone in the bladder and of what made it: the bladder cut open above an enlarged prostate, with the urine that
 * stays behind, the salts that settle in it, the stone, its removal, and the same again as long as the way out stays narrow; then the
 * laser that frees the adenoma from its shell, its way through the bladder, and the open way. A kettle whose water boils again and
 * again until its bottom is white. A balance with healthy glands against one that has an adenoma.
 */
import React, { useContext, useId } from "react";
import { getLength, getPointAtLength } from "@remotion/paths";
import { random } from "remotion";
import { StandCtx } from "../kit";
import { ArtProps, Flow } from "./art_kit";
import { Pointer } from "./art_staghorn";
import { Tag } from "./art_ureter";
import { INOUT, clamp, numType, useBeat, useNamed } from "./ui";

const mixN = (a: number, b: number, t: number) => a + (b - a) * t;

// ------------------------------------------------------------------ the bladder above an enlarged prostate, a stone in it
const CX = 400, ROOF = 78, NECK = 590;
/** the bladder's hollow; `n` half the width of its way out */
const hollow = (n: number) => `M ${CX} ${ROOF} C 588 ${ROOF} 694 172 686 300 C 680 410 592 480 506 516 C 466 534 ${CX + n + 12} 548 ${CX + n} ${NECK + 18} L ${CX - n} ${NECK + 18} C ${CX - n - 12} 548 334 534 294 516 C 208 480 120 410 114 300 C 106 172 212 ${ROOF} ${CX} ${ROOF} Z`;
/** the right lobe of the adenoma, `u` from the middle; the left one is its mirror */
const lobe = (u: number) => `M ${CX + u} 600 C ${CX + u + 6} 566 ${CX + 74} 552 ${CX + 128} 556 C ${CX + 214} 562 ${CX + 268} 610 ${CX + 270} 690 C ${CX + 272} 760 ${CX + 250} 820 ${CX + 226} 860 L ${CX + u} 860 Z`;
const SHELL = `M ${CX} 540 C 570 520 712 566 716 690 C 718 760 700 820 680 870 L 120 870 C 100 820 82 760 84 690 C 88 566 230 520 ${CX} 540 Z`;
const KNOTS: [number, number, number, number, number][] = [[92, 604, 62, 34, -8], [196, 640, 56, 40, 24], [86, 690, 54, 40, 6], [186, 742, 62, 42, -14], [84, 776, 50, 36, 10]];
/** a stone of about 70 px, grown in layers */
const STONE = "M -66 6 C -74 -26 -48 -58 -16 -64 C 14 -72 50 -60 62 -32 C 76 -4 66 34 40 50 C 12 68 -34 64 -52 42 C -62 32 -64 20 -66 6 Z";
/** salts: where each grain hangs in the urine and where it lies on the floor */
const GRAINS = Array.from({ length: 30 }, (_, i) => { const x = 178 + random(`bx${i}`) * 444, d = (random(`bd${i}`) - 0.5) * 210; return { x, y: 300 + random(`by${i}`) * 130, X: CX + d, Y: 548 - Math.abs(d) * 0.34 - 13 * random(`bh${i}`), r: 5 + 5 * random(`br${i}`), at: random(`ba${i}`) * 0.55 }; });
const CHIPS = Array.from({ length: 16 }, (_, i) => ({ a: random(`ca${i}`) * Math.PI * 2, d: 46 + 74 * random(`cd${i}`), r: 6 + 9 * random(`cr${i}`), at: 0.08 + 0.7 * random(`ct${i}`) }));

/** the seam between the right lobe and the shell, from the way out below up to the bladder's neck */
const SEAM = `M ${CX + 246} 806 C ${CX + 262} 772 ${CX + 271} 734 ${CX + 270} 690 C ${CX + 268} 610 ${CX + 214} 562 ${CX + 128} 556 C ${CX + 86} 553 ${CX + 40} 558 ${CX + 16} 580`;
const SEAM_LONG = getLength(SEAM);
/** a freed piece of the adenoma, about 190 x 140 px */
const LUMP = "M -92 10 C -98 -34 -62 -66 -20 -62 C 6 -84 62 -74 80 -40 C 104 -16 98 34 64 50 C 40 74 -12 70 -34 58 C -66 62 -90 42 -92 10 Z";
/** where they come to rest in the bladder: one big and low, one smaller above it (two alike side by side look like eyes) */
const AFLOAT = [{ x: 62, y: 340, size: 0.8, turn: 24 }, { x: -44, y: 452, size: 1.06, turn: -10 }];

/** a tube through the skin above the pubic bone, down into the bladder; outside it runs over to a bag (beside the smaller drawing) */
const TUBE_IN = "M 356 96 C 346 170 330 260 322 384", TUBE_OUT = "M 356 96 C 366 30 430 6 520 10 C 650 16 690 110 690 230 L 690 390";
const TUBE_WAY = "M 322 384 C 330 260 346 170 356 96 C 366 30 430 6 520 10 C 650 16 690 110 690 230 L 690 390", IN_LONG = getLength(TUBE_IN), OUT_LONG = getLength(TUBE_OUT);
const SKIN = "M 26 124 C 150 72 420 66 548 116";
const BAG = "M 622 386 L 758 386 C 776 386 786 398 786 416 L 786 640 C 786 676 764 692 734 692 L 646 692 C 616 692 594 676 594 640 L 594 416 C 594 398 604 386 622 386 Z";

/** level: how full · narrow: the adenoma closes the way · clear: rinsing water in place of urine · press: it squeezes the way
 *  shut · scope, cut: the laser at the seam · lift: the freed pieces go up into the bladder · took: the remover has them ·
 *  room: the drawing steps aside for the skin and the bag · tube, bag: the tube is in, how full its bag is · patch: a plaster
 *  `p.tubed`: this patient has the tube already, whatever the stage shows. */
type State = { level: number; narrow: number; flow: number; grains: number; stone: number; tool: number; gone: number; press: number; clear: number; scope: number; cut: number; lift: number; took: number; room: number; tube: number; bag: number; patch: number };
const BASE: State = { level: 0.56, narrow: 1, flow: 0, grains: 0, stone: 0, tool: 0, gone: 0, press: 0, clear: 0, scope: 0, cut: 0, lift: 0, took: 0, room: 0, tube: 0, bag: 0, patch: 0 };
type Move = { now: Partial<State>; soon?: Partial<State>; late?: Partial<State> };
/** Each stage moves from the picture the stage before it left. `soon`: done at this share of it, `late`: begins at it. `first`: a move
 *  of its own until this share (`until`), the stage goes on from what it left. */
const STAGES: Record<string, Move & { was: Partial<State>; from?: number; to?: number; first?: Move & { until: number } }> = {
  still: { was: {}, now: { level: 0.6 } },
  rest: { was: { level: 0.94, flow: 1 }, now: { level: 0.56, flow: 0 }, from: 0.04, to: 0.8 },
  grains: { was: {}, now: { grains: 1 }, from: 0.04, to: 0.96 },
  grow: { was: { grains: 1 }, now: { grains: 1, stone: 1 }, from: 0.06, to: 0.9 },
  form: { was: {}, now: { grains: 1, stone: 1 }, from: 0.04, to: 0.94, soon: { grains: 0.5 }, late: { stone: 0.4 } },
  stone: { was: { grains: 1, stone: 1 }, now: { grains: 1, stone: 1 } },
  out: { was: { grains: 1, stone: 1 }, now: { grains: 0, stone: 1, tool: 1, gone: 1 }, from: 0.04, to: 0.94, soon: { tool: 0.26 }, late: { gone: 0.24, grains: 0.4 } },
  empty: { was: {}, now: { level: 0.62 }, from: 0.02, to: 0.6 },
  again: { was: { grains: 1, stone: 1 }, now: { level: 0.62, grains: 1, stone: 0.4 }, from: 0.02, to: 0.94, soon: { tool: 0.16 }, late: { grains: 0.1, stone: 0.5 },
    first: { until: 0.4, now: { stone: 1, tool: 1, gone: 1 }, soon: { tool: 0.36 }, late: { gone: 0.36, grains: 0.4 } } },
  shut: { was: { level: 0.56 }, now: { level: 0.97, press: 1 }, from: 0.04, to: 0.9, soon: { press: 0.3, tool: 0.08 } },
  tube: { was: { level: 0.97, press: 1 }, now: { level: 0.34, press: 1, room: 1, tube: 1, bag: 0.56 }, from: 0.02, to: 0.94, soon: { room: 0.22, tube: 0.42 }, late: { tube: 0.12, level: 0.36, bag: 0.4 } },
  bag: { was: { level: 0.34, press: 1, room: 1, tube: 1, bag: 0.56 }, now: { level: 0.3, press: 1, room: 1, tube: 1, bag: 0.78 } },
  untube: { was: { level: 0.3, narrow: 0, room: 1, tube: 1, bag: 0.3 }, now: { level: 0.42, narrow: 0, room: 1, tube: 0, patch: 1 }, from: 0.1, to: 0.8, soon: { tube: 0.6 }, late: { patch: 0.6 } },
  laser: { was: { level: 0.7, clear: 1 }, now: { level: 0.7, clear: 1, scope: 1, cut: 1 }, from: 0.02, to: 0.94, soon: { scope: 0.16 }, late: { cut: 0.14 } },
  lift: { was: { level: 0.7, clear: 1, scope: 1, cut: 1 }, now: { level: 0.7, clear: 1, narrow: 0, cut: 1, lift: 1 }, from: 0.04, to: 0.9, soon: { scope: 0.3 }, late: { narrow: 0.1, lift: 0.1 } },
  take: { was: { level: 0.7, clear: 1, narrow: 0, lift: 1 }, now: { level: 0.7, clear: 1, narrow: 0, lift: 1, tool: 1, took: 1 }, from: 0.02, to: 0.92, soon: { tool: 0.2 }, late: { took: 0.2 } },
  open: { was: { level: 0.9, narrow: 0 }, now: { level: 0.06, narrow: 0, flow: 1 }, from: 0.04, to: 0.96, soon: { flow: 0.16 }, late: { level: 0.08 } },
  free: { was: { level: 0.62, grains: 0 }, now: { level: 0.06, narrow: 0, flow: 1 }, from: 0.04, to: 0.94, soon: { narrow: 0.32, flow: 0.4 }, late: { level: 0.3 } },
};
export const BLADDER_STAGES = Object.keys(STAGES);
/** What a stage leaves for the next one when the drawing stands (`keep`): a stone and pieces that are gone do not come back. */
const leaves = (q: Move): State => {
  const s = { ...BASE, ...q.now };
  return { ...s, ...(s.gone >= 1 ? { stone: 0, gone: 0 } : {}), ...(s.took >= 1 ? { lift: 0, took: 0 } : {}) };
};

const BladderStone: React.FC<ArtProps> = ({ p, tx }) => {
  const { frame, k, P, go } = useBeat();
  const id = useId().replace(/:/g, "");
  const q = STAGES[p.stage ?? "stone"];
  if (!q) throw new Error(`bladderStone: no stage '${p.stage}'. Stages: ${BLADDER_STAGES.join(", ")}`);
  const from = p.from ?? q.from ?? 0, to = p.to ?? q.to ?? 1, run = clamp((k - from) / Math.max(0.01, to - from));
  const last = useContext(StandCtx).before?.p?.art, named = useNamed(); // the drawing stood here before: it goes on from there
  const begins = last?.kind === "bladderStone" ? leaves(STAGES[last.p?.stage ?? "stone"]) : { ...BASE, ...q.was }, one = q.first && run < q.first.until ? q.first : undefined;
  const was = q.first && !one ? leaves(q.first) : begins, move: Move = one ?? q, now = { ...BASE, ...move.now };
  const part = one ? run / one.until : q.first ? (run - q.first.until) / (1 - q.first.until) : run;
  const s = Object.fromEntries((Object.keys(BASE) as (keyof State)[]).map((n) => {
    const end = move.soon?.[n] ?? 1, start = move.late?.[n] ?? 0;
    return [n, mixN(was[n], now[n], INOUT(clamp((part - start) / Math.max(0.01, end - start))))];
  })) as State;
  if (p.tubed) Object.assign(s, { room: 1, tube: 1, bag: Math.max(0.3, s.bag) });
  const L = p.labels ?? {}, u = Math.max(mixN(64, 8, s.narrow), 21 * s.tool), n = mixN(64, 13, s.narrow), inner = hollow(n);
  const surface = mixN(NECK + 10, ROOF + 6, s.level) + 3 * Math.sin(frame / 17), wave = 7 * Math.sin(frame / 21);
  const top = `M 60 ${surface} Q 230 ${surface - wave} 400 ${surface} T 740 ${surface}`, tip = mixN(900, 536, s.tool);
  const left = s.stone * (1 - s.gone), y = 512 - 50 * s.stone, beat = 0.5 + 0.5 * Math.sin(frame / 4), fire = s.tool > 0.98 && s.gone > 0.01 && s.gone < 0.99 ? 1 : 0;
  // the laser: first the right seam from below upwards, then the left one; the light stands where it works
  const right = clamp(s.cut * 2), other = clamp(s.cut * 2 - 1), work = s.cut < 0.5 ? right : other, sideOf = s.cut < 0.5 ? 1 : -1, spot = getPointAtLength(SEAM, SEAM_LONG * work) ?? { x: CX, y: NECK };
  const sx = CX + sideOf * (spot.x - CX), lit = s.scope > 0.98 && s.cut > 0.005 && s.cut < 0.995, end = mixN(930, 806, s.scope), eat = s.tool > 0.98 && s.took > 0.01 && s.took < 0.99;
  const full = mixN(692, 436, s.bag) + 2 * Math.sin(frame / 15);
  return (
    <>
      <defs>
        <linearGradient id="bsWall" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#f7ad97" /><stop offset="0.55" stopColor="#e2745b" /><stop offset="1" stopColor="#b6472f" /></linearGradient>
        <linearGradient id="bsLining" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#ffe9df" /><stop offset="1" stopColor="#ffcbb7" /></linearGradient>
        <linearGradient id="bsUrine" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#ffe9a8" /><stop offset="1" stopColor="#f2c04c" /></linearGradient>
        <linearGradient id="bsWater" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#e2f6ff" /><stop offset="1" stopColor="#a9dbf2" /></linearGradient>
        <linearGradient id="bsShell" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#f39a76" /><stop offset="0.6" stopColor="#d4603f" /><stop offset="1" stopColor="#a63f24" /></linearGradient>
        <linearGradient id="bsLobe" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#fff0c9" /><stop offset="0.6" stopColor="#f6cf87" /><stop offset="1" stopColor="#d99f52" /></linearGradient>
        <radialGradient id="bsKnot" cx="0.38" cy="0.3" r="0.85"><stop offset="0" stopColor="#fff3d3" /><stop offset="0.6" stopColor="#f8d694" /><stop offset="1" stopColor="#dda75c" /></radialGradient>
        <radialGradient id="bsStone" cx="0.36" cy="0.3" r="0.95"><stop offset="0" stopColor="#fbeed2" /><stop offset="0.5" stopColor="#d8b67c" /><stop offset="1" stopColor="#8d6a3a" /></radialGradient>
        <linearGradient id="bsSteel" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stopColor="#77838f" /><stop offset="0.3" stopColor="#f7f9fb" /><stop offset="1" stopColor="#6b7783" /></linearGradient>
        <radialGradient id="bsLight"><stop offset="0" stopColor="#ffffff" /><stop offset="0.3" stopColor="#c8ffb0" stopOpacity={0.8} /><stop offset="1" stopColor="#6dff5c" stopOpacity={0} /></radialGradient>
        <linearGradient id="bsFade" gradientUnits="userSpaceOnUse" x1={0} y1={730} x2={0} y2={842}><stop offset="0" stopColor="#ffffff" /><stop offset="1" stopColor="#000000" /></linearGradient>
        <mask id={`${id}f`} maskUnits="userSpaceOnUse" x={0} y={0} width={800} height={900}><rect x={0} y={0} width={800} height={900} fill="url(#bsFade)" /></mask>
        <clipPath id={`${id}b`}><path d={inner} /></clipPath><clipPath id={`${id}g`}><path d={BAG} /></clipPath>
      </defs>
      <g transform={`translate(${-34 * s.room} ${84 * s.room}) scale(${1 - 0.2 * s.room})`}>
      <g mask={`url(#${id}f)`}>
        {/* the prostate: its shell, the way through it, the overgrown lobes */}
        <path d={SHELL} fill="url(#bsShell)" stroke="#8a2f1b" strokeWidth={6} />
        <rect x={CX - u - 10} y={560} width={2 * u + 20} height={320} fill="#ffc9b4" />
        {s.flow > 0.02 ? <rect x={CX - u * 0.72} y={560} width={u * 1.44} height={320} fill="#f4c653" opacity={s.flow} /> : null}
        {[1, -1].map((m) => (
          <g key={m} transform={m < 0 ? `translate(${2 * CX} 0) scale(-1 1)` : undefined} opacity={clamp(s.narrow * 1.3)}>
            <path d={lobe(u)} fill="url(#bsLobe)" stroke="#a8662c" strokeWidth={5} strokeLinejoin="round" />
            {KNOTS.map(([x, v, a, b, r], i) => <g key={i} transform={`translate(${CX + x} ${v}) rotate(${r})`}><ellipse rx={a} ry={b} fill="url(#bsKnot)" stroke="#cf9450" strokeWidth={2.5} strokeOpacity={0.55} /><path d={`M ${-a * 0.6} ${-b * 0.24} C ${-a * 0.36} ${-b * 0.74} ${a * 0.1} ${-b * 0.8} ${a * 0.4} ${-b * 0.6}`} fill="none" stroke="#fff6df" strokeWidth={5} strokeLinecap="round" opacity={0.6} /></g>)}
          </g>
        ))}
        {/* the seam opened by the laser, the instrument with its fibre */}
        {s.cut > 0.005 && s.narrow > 0.02 ? [right, other].map((e, i) => e > 0.005 ? <path key={i} d={SEAM} transform={i ? `translate(${2 * CX} 0) scale(-1 1)` : undefined} fill="none" stroke="#fffaf0" strokeWidth={13} strokeLinecap="round" strokeDasharray={`${SEAM_LONG * e} ${SEAM_LONG}`} opacity={clamp(s.narrow * 1.3)} /> : null) : null}
        {s.scope > 0.01 ? (
          <>
            {lit ? <g transform={sideOf < 0 ? `translate(${2 * CX} 0) scale(-1 1)` : undefined} fill="none" strokeLinecap="round" strokeLinejoin="round">{[["#1d4fae", 17], ["#7db4ff", 7]].map(([c, w]) => <g key={c} stroke={c as string} strokeWidth={w as number}><path d={`M ${CX} ${end + 6} C ${CX + 4} ${end - 34} ${CX + 214} 868 ${CX + 246} 806`} /><path d={SEAM} strokeDasharray={`${SEAM_LONG * work} ${SEAM_LONG}`} /></g>)}</g> : null}
            <rect x={CX - 15} y={end} width={30} height={200} rx={8} fill="url(#bsSteel)" stroke="#5a6775" strokeWidth={4} />
          </>
        ) : null}
        {/* the bladder: its wall, its lining, the urine in it */}
        <path d={inner} fill="none" stroke="#8f3220" strokeWidth={62} strokeLinejoin="round" /><path d={inner} fill="none" stroke="url(#bsWall)" strokeWidth={52} strokeLinejoin="round" /><path d={inner} fill="url(#bsLining)" />
        <rect x={CX - n} y={NECK - 20} width={2 * n} height={52} fill={s.clear > 0.5 ? "#a9dbf2" : s.flow > 0.4 || s.level > 0.02 ? "#f2c04c" : "#ffcbb7"} />
        <g clipPath={`url(#${id}b)`}><path d={`${top} L 740 660 L 60 660 Z`} fill="url(#bsUrine)" />{s.clear > 0.01 ? <path d={`${top} L 740 660 L 60 660 Z`} fill="url(#bsWater)" opacity={s.clear} /> : null}<path d={top} fill="none" stroke="#fffbe8" strokeWidth={6} opacity={0.9} /></g>
        <path d="M 172 282 C 172 200 236 146 320 126" fill="none" stroke="#ffffff" strokeWidth={11} strokeLinecap="round" opacity={0.6} />
        {s.flow > 0.05 ? <Flow d={`M ${CX} 560 L ${CX} 850`} n={6} r={Math.min(9, u * 0.5)} c="#fff1b8" speed={2.2 + 2 * (1 - s.narrow)} o={s.flow} /> : null}
        {/* the instrument, by the same way */}
        {s.tool > 0.01 ? <><rect x={CX - 17} y={tip} width={34} height={380} rx={9} fill="url(#bsSteel)" stroke="#5a6775" strokeWidth={4} />{fire || eat ? <Flow d={`M ${CX} ${tip + 24} L ${CX} 850`} n={7} r={6} c={eat ? "#e9b866" : "#a88350"} speed={1.5} /> : null}</> : null}
      </g>
      {lit ? <circle cx={sx} cy={spot.y} r={40 + 14 * beat} fill="url(#bsLight)" opacity={0.7 + 0.3 * beat} /> : null}
      {/* the way is squeezed shut: two quiet arrows from the sides */}
      {s.press > 0.02 ? [1, -1].map((m) => { const d = 6 * Math.sin(frame / 11); return <path key={m} d={`M ${CX + m * (122 + d)} 652 L ${CX + m * (58 + d)} 652 M ${CX + m * (84 + d)} 626 L ${CX + m * (56 + d)} 652 L ${CX + m * (84 + d)} 678`} fill="none" stroke="#8a2f1b" strokeWidth={13} strokeLinecap="round" strokeLinejoin="round" opacity={s.press} />; }) : null}
      {/* the freed pieces: up through the neck, afloat, then into the remover one after the other */}
      {s.lift > 0.01 && s.took < 0.995 ? [-1, 1].map((m, i) => {
        const e = INOUT(clamp((s.lift - 0.12 * i) / 0.88)), t = clamp(s.took * 2 - (m > 0 ? 0 : 1)), pull = INOUT(clamp(t * 3)), rest = AFLOAT[i], size = mixN(0.3, rest.size, e) * (1 - 0.94 * t);
        const x = mixN(CX + rest.x * e, CX, pull), v = mixN(mixN(610, rest.y + 8 * Math.sin(frame / 23 + i * 2), e), 498, pull);
        return <g key={m} transform={`translate(${x} ${v}) rotate(${rest.turn * e + 3 * Math.sin(frame / 31 + i)}) scale(${m * size} ${size})`} opacity={clamp(e * 6) * clamp((1 - t) * 12)}><path d={LUMP} fill="url(#bsLobe)" stroke="#a8662c" strokeWidth={5} strokeLinejoin="round" />{[[-40, -14, 38, 28], [30, -26, 38, 28], [10, 26, 42, 26]].map(([a, b, c, d]) => <ellipse key={a} cx={a} cy={b} rx={c} ry={d} fill="url(#bsKnot)" stroke="#cf9450" strokeWidth={2.5} strokeOpacity={0.55} />)}</g>;
      }) : null}
      {/* the salts and the stone they make */}
      {s.grains > 0.01 ? GRAINS.map((g, i) => {
        const e = INOUT(clamp((s.grains - g.at) / 0.45)), into = s.stone * (1 - s.gone), x = mixN(mixN(g.x, g.X, e), CX + (g.X - CX) * 0.4, into), v = mixN(mixN(g.y, g.Y, e), y + 20, into);
        return <circle key={i} cx={x + 3 * Math.sin(frame / 19 + i)} cy={Math.max(v, surface + 14)} r={g.r} fill="#fff3d2" stroke="#a87f42" strokeWidth={2.5} opacity={clamp((s.grains - g.at * 0.5) / 0.12) * (1 - 0.8 * into)} />;
      }) : null}
      {left > 0.01 ? (
        <g transform={`translate(${CX} ${y + 34 * s.gone}) rotate(${-6 + 3 * Math.sin(frame / 40)}) scale(${(0.14 + 0.86 * s.stone) * (1 - 0.92 * s.gone) * 1.12})`} opacity={clamp(left * 8)}>
          <path d={STONE} fill="url(#bsStone)" stroke="#6f5128" strokeWidth={5} /><path d={STONE} transform="scale(0.68)" fill="none" stroke="#a8824b" strokeWidth={4} opacity={0.55} /><path d={STONE} transform="scale(0.36)" fill="none" stroke="#a8824b" strokeWidth={5} opacity={0.45} />
          <path d="M -44 -22 C -34 -44 -14 -52 6 -52" fill="none" stroke="#ffffff" strokeWidth={7} strokeLinecap="round" opacity={0.7} />
        </g>
      ) : null}
      {s.gone > 0.01 && s.gone < 0.995 ? CHIPS.map((c, i) => { const e = clamp((s.gone - c.at) / 0.24), fly = Math.sin(Math.PI * Math.min(1, e * 0.9)); return e > 0 && e < 1 ? <circle key={i} cx={CX + Math.cos(c.a) * c.d * fly} cy={mixN(y, 540, e) - Math.abs(Math.sin(c.a)) * c.d * 0.7 * fly} r={c.r * (1 - 0.6 * e)} fill="#d8b67c" stroke="#7d5c2e" strokeWidth={2.5} opacity={clamp((1 - e) * 5)} /> : null; }) : null}
      {fire ? <circle cx={CX} cy={tip - 10} r={46 + 16 * beat} fill="url(#bsLight)" opacity={0.65 + 0.35 * beat} /> : null}
      {L.rest ? <Tag t={tx(L.rest)} x={CX} y={mixN(surface, 470, 0.5) + 12} mid o={named(L.rest, go(p.at ?? 0.5, 0.5))} c="#6b4300" size={50} /> : null}
      {L.bladder ? <Tag t={tx(L.bladder)} x={CX} y={196} mid o={named(L.bladder, go((p.at ?? 0.3) - 0.12, 0.5))} c="#7a2f1c" size={52} /> : null}
      {L.stone ? <Tag t={tx(L.stone)} x={CX} y={y + 14} mid o={named(L.stone, go(p.at ?? 0.7, 0.5)) * (1 - clamp(s.gone * 8))} c="#4a3213" size={48} /> : null}
      {L.gland ? <Tag t={tx(L.gland)} x={CX + 142} y={mixN(706, 738, s.press)} mid o={named(L.gland, go(p.at ?? 0.3, 0.5)) * clamp(s.narrow * 2 - 1)} c="#5a3210" size={50} /> : null}
      </g>
      {/* the skin of the belly, the tube through it, its bag */}
      {s.room > 0.01 ? (
        <g opacity={clamp(s.room * 1.6 - 0.6)}>
          <path d={SKIN} fill="none" stroke="#c98a63" strokeWidth={40} strokeLinecap="round" /><path d={SKIN} fill="none" stroke="#f3c7a3" strokeWidth={30} strokeLinecap="round" />
          {s.tube > 0.01 ? (
            <>
              {[["#4f7f9f", 25], ["#eef7fd", 15]].map(([c, w]) => <g key={c} fill="none" stroke={c as string} strokeWidth={w as number} strokeLinecap="round"><path d={TUBE_IN} strokeDasharray={IN_LONG} strokeDashoffset={IN_LONG * (1 - clamp(s.tube * 2))} /><path d={TUBE_OUT} strokeDasharray={OUT_LONG} strokeDashoffset={OUT_LONG * (1 - clamp(s.tube * 1.6))} /></g>)}
              {s.tube > 0.98 && s.bag > 0.01 ? <Flow d={TUBE_WAY} n={15} r={5} c="#f0b93a" speed={2.6} /> : null}
              <g opacity={clamp(s.tube * 5 - 3.2)}>
                <path d={BAG} fill="#f3fbff" fillOpacity={0.95} />
                <g clipPath={`url(#${id}g)`}><path d={`M 580 ${full} Q 640 ${full - 6 * Math.sin(frame / 13)} 690 ${full} T 800 ${full} L 800 700 L 580 700 Z`} fill="#f4c653" /><path d={`M 580 ${full} Q 640 ${full - 6 * Math.sin(frame / 13)} 690 ${full} T 800 ${full}`} fill="none" stroke="#ffe9a8" strokeWidth={6} /></g>
                <g stroke="#5f8aa6" strokeWidth={5} strokeLinecap="round">{[0, 1, 2, 3, 4].map((i) => <line key={i} x1={608} y1={460 + i * 46} x2={i % 2 ? 628 : 640} y2={460 + i * 46} />)}</g>
                <path d={BAG} fill="none" stroke="#5f8aa6" strokeWidth={9} strokeLinejoin="round" /><rect x={672} y={372} width={36} height={26} rx={7} fill="#5f8aa6" />
              </g>
            </>
          ) : null}
          {s.tube > 0.05 || s.patch > 0.01 ? <g transform="translate(356 94) rotate(3)" opacity={clamp(s.tube * 6 + s.patch * 3)}><rect x={-46} y={-25} width={92} height={50} rx={14} fill="#ffffff" stroke="#b9c8d4" strokeWidth={4} />{s.tube > 0.5 ? <circle r={15} fill="#eef7fd" stroke="#4f7f9f" strokeWidth={6} /> : <path d="M -13 1 L -4 11 L 15 -11" fill="none" stroke="#2f8f5b" strokeWidth={8} strokeLinecap="round" strokeLinejoin="round" opacity={clamp(s.patch * 2 - 1)} />}</g> : null}
          {L.tube ? <Pointer from={[364, 44]} to={[262, 28]} end o={named(L.tube, go(p.at ?? 0.4, 0.5)) * clamp(s.tube * 4 - 1)} c={P.accent} t={tx(L.tube)} ink={P.ink} /> : null}
          {L.bag ? <Pointer from={[690, 676]} to={[690, 730]} mid dy={44} o={named(L.bag, go((p.at ?? 0.4) + 0.12, 0.5)) * clamp(s.tube * 4 - 1)} c={P.accent} t={tx(L.bag)} ink={P.ink} /> : null}
        </g>
      ) : null}
    </>
  );
};

// ------------------------------------------------------------------ a kettle: the water goes, what was in it stays
const BODY = "M 196 336 C 200 292 236 272 286 272 L 514 272 C 564 272 600 292 604 336 L 634 610 C 640 664 606 696 556 696 L 244 696 C 194 696 160 664 166 610 Z";
const INSIDE = "M 218 340 C 222 308 250 294 288 294 L 512 294 C 550 294 578 308 582 340 L 611 610 C 616 650 592 674 554 674 L 246 674 C 208 674 184 650 189 610 Z";
const Kettle: React.FC<ArtProps> = ({ p, tx }) => {
  const { frame, k, P, go } = useBeat();
  const id = useId().replace(/:/g, "");
  const L = p.labels ?? {}, times: number = p.times ?? 3, u = clamp((k - 0.04) / 0.9) * times, turn = Math.min(times - 1, Math.floor(u)), f = u - turn;
  // each time the water boils down slowly and is filled up again; the crust only grows
  const low = turn === times - 1 && f >= 0.8 ? 1 : f < 0.8 ? INOUT(f / 0.8) : 1 - INOUT((f - 0.8) / 0.2), y = mixN(372, 520, low) + 3 * Math.sin(frame / 12);
  const crust = mixN(p.from ?? 0.04, p.to ?? 1, clamp((k - 0.06) / 0.86)), h = 10 + 62 * crust, base = 676;
  // a bubble rises beside the word in the water, never through it
  const bubble = (r: number) => L.water ? (r < 0.5 ? 216 + r * 200 : 484 + (r - 0.5) * 200) : 220 + r * 360;
  const hump = (x: number) => h * (0.72 + 0.28 * Math.sin(x / 31) * Math.cos(x / 53));
  const layer = `M 180 ${base} L 180 ${base - h * 1.5} ${Array.from({ length: 23 }, (_, i) => { const x = 188 + i * 19.3; return `L ${x.toFixed(1)} ${(base - hump(x) - (Math.abs(x - 400) > 170 ? (Math.abs(x - 400) - 170) * 0.7 * crust : 0)).toFixed(1)}`; }).join(" ")} L 622 ${base - h * 1.5} L 622 ${base} Z`;
  return (
    <g transform="translate(0 -44)">
      <defs>
        <linearGradient id="ktBody" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stopColor="#5b93cf" /><stop offset="0.3" stopColor="#a9cdf0" /><stop offset="1" stopColor="#2f629c" /></linearGradient>
        <linearGradient id="ktWater" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#c9efff" /><stop offset="1" stopColor="#7cc7ee" /></linearGradient>
        <linearGradient id="ktCrust" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#ffffff" /><stop offset="1" stopColor="#d9cdb6" /></linearGradient>
        <radialGradient id="ktHeat"><stop offset="0" stopColor="#ffb55c" stopOpacity={0.95} /><stop offset="1" stopColor="#ff7a2f" stopOpacity={0} /></radialGradient>
        <clipPath id={`${id}i`}><path d={INSIDE} /></clipPath>
      </defs>
      <ellipse cx={400} cy={722} rx={290} ry={44} fill="url(#ktHeat)" opacity={0.6 + 0.2 * Math.sin(frame / 7)} /><rect x={196} y={706} width={408} height={20} rx={10} fill="#39434f" />
      {/* steam from the spout */}
      {[0, 1, 2].map((i) => { const e = ((frame / 70 + i / 3) % 1); return <path key={i} d={`M ${52 - i * 6} ${286 - e * 130} c -22 -26 20 -44 0 -72`} fill="none" stroke={P.ink} strokeOpacity={0.4 * Math.sin(Math.PI * e)} strokeWidth={13} strokeLinecap="round" />; })}
      <path d="M 192 512 C 112 480 118 392 62 322" fill="none" stroke="#24507f" strokeWidth={62} strokeLinecap="round" /><path d="M 192 512 C 112 480 118 392 62 322" fill="none" stroke="#7fb0e0" strokeWidth={48} strokeLinecap="round" />
      <path d="M 604 340 C 756 330 760 590 634 606" fill="none" stroke="#1e2731" strokeWidth={42} strokeLinecap="round" /><path d="M 616 350 C 728 346 730 576 640 592" fill="none" stroke="#5a6775" strokeWidth={8} strokeLinecap="round" />
      <path d="M 268 270 C 276 214 524 214 532 270 Z" fill="url(#ktBody)" stroke="#24507f" strokeWidth={6} /><circle cx={400} cy={206} r={25} fill="#1e2731" />
      <path d={BODY} fill="url(#ktBody)" stroke="#24507f" strokeWidth={7} />
      <path d={INSIDE} fill="#f4fbff" stroke="#24507f" strokeWidth={5} />
      <g clipPath={`url(#${id}i)`}>
        <path d={`M 160 ${y} Q 280 ${y - 9 * Math.sin(frame / 9)} 400 ${y} T 640 ${y} L 640 700 L 160 700 Z`} fill="url(#ktWater)" /><path d={`M 160 ${y} Q 280 ${y - 9 * Math.sin(frame / 9)} 400 ${y} T 640 ${y}`} fill="none" stroke="#ffffff" strokeWidth={6} />
        {Array.from({ length: 16 }, (_, i) => { const e = ((frame * (0.011 + 0.008 * random(`kv${i}`)) + random(`ko${i}`)) % 1), v = mixN(640 - h, y + 12, e); return <circle key={i} cx={bubble(random(`kx${i}`)) + 5 * Math.sin(frame / 8 + i)} cy={v} r={5 + 8 * random(`kr${i}`)} fill="none" stroke="#ffffff" strokeWidth={3.5} opacity={0.85 * Math.sin(Math.PI * e)} />; })}
        <path d={layer} fill="url(#ktCrust)" stroke="#b9a88a" strokeWidth={4} />
      </g>
      {L.water ? <Tag t={tx(L.water)} x={400} y={586 - h * 0.2} mid o={go(0.05, 0.5)} c="#134a75" size={54} /> : null}
      {L.crust ? <Pointer from={[250, base - h * 0.42]} to={[250, 756]} mid dy={50} o={go(p.at ?? 0.45, 0.5)} c={P.accent} t={tx(L.crust)} ink={P.ink} /> : null}
    </g>
  );
};

// ------------------------------------------------------------------ a balance: healthy glands against one with an adenoma
/** a gland cut across, 200 px wide; its half beside the urine's way, the right one of two: a healthy one's and one that grew */
const GLAND = "M 0 -72 C 58 -76 100 -46 101 -4 C 102 46 58 80 0 77 C -58 80 -102 46 -101 -4 C -100 -46 -58 -76 0 -72 Z", GROWN = "M 7 -57 C 50 -61 85 -38 86 -4 C 87 36 50 64 7 62 Z", HALF = "M 9 -45 C 38 -48 66 -31 67 -3 C 68 28 38 50 9 49 Z";
const DISH = "M -138 0 C -120 62 120 62 138 0 Z", PAN = 236, ARM = 246;
/** where the healthy ones lie: three below, two on them */
const HEAP: [number, number][] = [[-76, -40], [76, -40], [0, -40], [-39, -112], [39, -112]];
const GlandScale: React.FC<ArtProps> = ({ p, tx }) => {
  const { P, go } = useBeat();
  const L = p.labels ?? {}, n: number = Math.min(HEAP.length, p.n ?? 5), at: number[] = p.at ?? HEAP.map((_, i) => 0.1 + i * 0.075);
  const land = HEAP.slice(0, n).map((_, i) => go(at[i], 0.55, INOUT)), load = land.reduce((a, e) => a + clamp(e * 1.6 - 0.6), 0) / n;
  const turn = mixN(13, 0.8, load), rad = (turn * Math.PI) / 180, X = 400, Y = 190, dx = ARM * Math.cos(rad), dy = ARM * Math.sin(rad), ty = numType();
  const pan = (x: number, y: number, inside: React.ReactNode) => (
    <g transform={`translate(${x} ${y})`}>
      <path d={`M 0 0 L -128 ${PAN} M 0 0 L 128 ${PAN}`} stroke="#c9d6e0" strokeWidth={5} strokeLinecap="round" />
      <g transform={`translate(0 ${PAN})`}><path d={DISH} fill="url(#gsSteel)" stroke="#5a6775" strokeWidth={5} strokeLinejoin="round" />{inside}<path d="M -138 0 C -120 62 120 62 138 0 C 90 26 -90 26 -138 0 Z" fill="url(#gsSteel)" stroke="#5a6775" strokeWidth={5} strokeLinejoin="round" /></g>
      <circle r={13} fill="#f7f9fb" stroke="#5a6775" strokeWidth={5} />
    </g>
  );
  const landed = land.filter((e) => e > 0.7).length;
  return (
    <>
      <defs>
        <linearGradient id="gsSteel" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#f7f9fb" /><stop offset="0.5" stopColor="#b9c5cf" /><stop offset="1" stopColor="#75828e" /></linearGradient>
        <radialGradient id="gsHealthy" cx="0.36" cy="0.28" r="0.95"><stop offset="0" stopColor="#ffb59a" /><stop offset="0.55" stopColor="#e8795a" /><stop offset="1" stopColor="#b3452b" /></radialGradient>
        <linearGradient id="gsGrown" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#fff0c9" /><stop offset="0.6" stopColor="#f6cf87" /><stop offset="1" stopColor="#d99f52" /></linearGradient>
      </defs>
      <path d={`M ${X - 15} ${Y} L ${X + 15} ${Y} L ${X + 20} 756 L ${X - 20} 756 Z`} fill="url(#gsSteel)" stroke="#5a6775" strokeWidth={5} strokeLinejoin="round" />
      <path d={`M ${X - 92} 756 C ${X - 60} 730 ${X + 60} 730 ${X + 92} 756 L ${X + 104} 782 L ${X - 104} 782 Z`} fill="url(#gsSteel)" stroke="#5a6775" strokeWidth={5} strokeLinejoin="round" />
      {pan(X - dx, Y - dy, land.map((e, i) => e > 0.01 ? (
        <g key={i} transform={`translate(${HEAP[i][0]} ${HEAP[i][1] - 170 * (1 - e)}) scale(0.575)`} opacity={clamp(e * 5)}>
          <path d={GLAND} fill="url(#gsHealthy)" stroke="#8a2f1b" strokeWidth={9} strokeLinejoin="round" />{[1, -1].map((m) => <path key={m} d={HALF} transform={`scale(${m} 1)`} fill="#ffd0ba" />)}
        </g>
      ) : null))}
      {pan(X + dx, Y + dy, (
        <g transform="translate(0 -82) scale(1.2)">
          <path d={GLAND} fill="url(#gsHealthy)" stroke="#8a2f1b" strokeWidth={6} strokeLinejoin="round" />
          {[1, -1].map((m) => <g key={m} transform={`scale(${m} 1)`}><path d={GROWN} fill="url(#gsGrown)" stroke="#a8662c" strokeWidth={4} strokeLinejoin="round" />{[[36, -34, 23, 15], [62, -4, 17, 17], [28, 2, 17, 15], [42, 34, 24, 15]].map(([a, b, c, d]) => <ellipse key={b} cx={a} cy={b} rx={c} ry={d} fill="#f9dda4" stroke="#cf9450" strokeWidth={2.5} strokeOpacity={0.6} />)}</g>)}
        </g>
      ))}
      <g transform={`rotate(${turn} ${X} ${Y})`}><path d={`M ${X - ARM} ${Y} C ${X - 150} ${Y - 26} ${X - 60} ${Y - 26} ${X} ${Y - 20} C ${X + 60} ${Y - 26} ${X + 150} ${Y - 26} ${X + ARM} ${Y} C ${X + 150} ${Y + 6} ${X + 60} ${Y + 18} ${X} ${Y + 20} C ${X - 60} ${Y + 18} ${X - 150} ${Y + 6} ${X - ARM} ${Y} Z`} fill={P.accent} stroke="#7a4d00" strokeWidth={5} strokeLinejoin="round" /></g>
      <circle cx={X} cy={Y} r={25} fill="url(#gsSteel)" stroke="#5a6775" strokeWidth={5} /><circle cx={X} cy={Y} r={8} fill="#5a6775" />
      {([[X - ARM, landed ? `${landed} × ${tx(p.each ?? "")}` : "", L.left], [X + ARM, tx(p.big ?? ""), L.right]] as [number, string, string?][]).map(([x, big, small], i) => (
        <g key={i} textAnchor="middle" fill={P.ink}><text x={x} y={612} fontFamily={ty.font} fontWeight={ty.weight} fontSize={74} style={{ fontVariantNumeric: "tabular-nums" }}>{big}</text>{small ? <Tag t={tx(small)} x={x} y={672} mid o={big ? 1 : 0} c={P.ink} size={small.length > 12 ? 43 : 50} /> : null}</g>
      ))}
    </>
  );
};

export const ARTS_BLADDER: Record<string, React.FC<ArtProps>> = {
  bladderStone: BladderStone,
  kettle: Kettle,
  glandScale: GlandScale,
};
