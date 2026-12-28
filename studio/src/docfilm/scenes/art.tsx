/**
 * Illustrations for the full-frame scenes: `"art": "xrayHand"` or `{ "kind": "glasses", "p": { "fill": 8 } }`. Own drawings,
 * 800 x 800, coloured by the style's palette, always slightly alive. Any object of the catalogue (CATALOG.md) works as
 * art too: `{ "kind": "urinaryTract", "s": 1.6, "x": -120 }` (scale and offset crop its 1600 x 700 stage).
 */
import { getLength } from "@remotion/paths";
import React, { useContext } from "react";
import { random } from "remotion";
import { OBJECTS } from "../catalogue";
import { IdleCtx, StandCtx, glowFilter } from "../kit";
import { useTx } from "../script";
import { look } from "../theme";
import { ARTS_DATA } from "./art_data";
import { ARTS_MORE } from "./art_more";
import { ARTS_DUPLEX } from "./art_duplex";
import { ARTS_BLADDER } from "./art_bladder";
import { ARTS_LASER } from "./art_laser";
import { ARTS_GUIDE } from "./art_guide";
import { ARTS_ORANGE } from "./art_orange";
import { ARTS_MILEP } from "./art_milep";
import { ARTS_STAGHORN } from "./art_staghorn";
import { ARTS_URETER } from "./art_ureter";
import { ArtProps, Flow, bonePath, pointAt } from "./art_kit";
import { clamp, INOUT, OUT, useBeat } from "./ui";

export type ArtSpec = string | { kind: string; p?: Record<string, any>; s?: number; x?: number; y?: number };

/** The five fingers of a hand: base, angle, and the lengths of its bones from the wrist up. */
const DIGITS = [
  { x: 306, y: 604, a: -47, L: [104, 72, 52], w: 25 },
  { x: 340, y: 560, a: -13, L: [140, 90, 58, 38], w: 24 },
  { x: 392, y: 548, a: -3, L: [138, 102, 68, 42], w: 25 },
  { x: 442, y: 556, a: 7, L: [128, 95, 64, 42], w: 24 },
  { x: 486, y: 576, a: 18, L: [114, 74, 46, 36], w: 21 },
];
const GAP = 7;
const tip = (d: (typeof DIGITS)[number], extra = 0) => {
  const l = d.L.reduce((s, q) => s + q + GAP, 0) + extra, r = (d.a * Math.PI) / 180;
  return [d.x + Math.sin(r) * l, d.y - Math.cos(r) * l];
};

const XrayHand: React.FC<ArtProps> = ({ p }) => {
  const { frame, k, P } = useBeat();
  const scan = p.scan ? clamp((k - 0.06) / 0.34) : 1;
  const sweep = p.scan && scan < 1 ? 40 + scan * 720 : 60 + ((frame * 2.2) % 900) - 60;
  const gold = "#ffc94a";
  return (
    <>
      <defs>
        <linearGradient id="xrF" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#16303d" /><stop offset="1" stopColor="#040a0f" /></linearGradient>
        <linearGradient id="xrB" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#ffffff" /><stop offset="1" stopColor="#a9ced9" /></linearGradient>
        <linearGradient id="xrS" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#c9f2ff" stopOpacity={0} /><stop offset="0.8" stopColor="#c9f2ff" stopOpacity={0.3} /><stop offset="1" stopColor="#ffffff" stopOpacity={0.7} /></linearGradient>
        <clipPath id="xrC"><rect x={120} y={30} width={560} height={740} rx={26} /></clipPath>
        <clipPath id="xrR"><rect x={120} y={30} width={560} height={Math.max(0, scan * 740)} /></clipPath>
        <filter id="xrG" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="7" /></filter>
      </defs>
      <rect x={104} y={14} width={592} height={772} rx={36} fill="#f3e7cb" />
      <rect x={104} y={14} width={592} height={772} rx={36} fill="none" stroke={P.gold} strokeWidth={5} />
      <g clipPath="url(#xrC)">
        <rect x={120} y={30} width={560} height={740} fill="url(#xrF)" />
        {/* flesh: a soft shadow around the bones */}
        <g opacity={0.3} filter="url(#xrG)">
          <path d="M 316 560 C 330 500 480 500 502 566 C 520 640 500 700 476 790 L 330 790 C 312 720 296 640 316 560 Z" fill="#9cc7d6" />
          {DIGITS.map((d, i) => { const [x, y] = tip(d, 4); return <line key={i} x1={d.x} y1={d.y} x2={x} y2={y} stroke="#9cc7d6" strokeWidth={d.w * 2.7} strokeLinecap="round" />; })}
        </g>
        <g clipPath={p.scan ? "url(#xrR)" : undefined}>
          <g fill="url(#xrB)" opacity={0.96}>
            {DIGITS.map((d, i) => {
              let y = 0;
              return <g key={i} transform={`translate(${d.x} ${d.y}) rotate(${d.a})`}>{d.L.map((l, n) => { const w = d.w * (1 - n * 0.13); const el = <path key={n} d={bonePath(l, w, n === d.L.length - 1 ? 0.7 : 1)} transform={`translate(0 ${y})`} />; y -= l + GAP; return el; })}</g>;
            })}
            {[[338, 606, 25, 19], [378, 600, 22, 18], [416, 602, 21, 19], [454, 614, 20, 18], [350, 645, 23, 18], [390, 642, 21, 18], [428, 646, 19, 17]].map(([x, y, a, b], i) => <ellipse key={i} cx={x} cy={y} rx={a} ry={b} transform={`rotate(${i * 23} ${x} ${y})`} />)}
            <path d={bonePath(170, 46)} transform="translate(362 850)" />
            <path d={bonePath(160, 32)} transform="translate(436 850)" />
          </g>
          {/* the ring on the fourth finger */}
          <g transform={`translate(${DIGITS[3].x} ${DIGITS[3].y}) rotate(${DIGITS[3].a}) translate(0 ${-(DIGITS[3].L[0] + GAP + 44)})`}>
            <ellipse rx={36} ry={24} fill={gold} opacity={0.22 + 0.12 * Math.sin(frame / 11)} />
            <rect x={-23} y={-11} width={46} height={22} rx={9} fill={gold} stroke="#fff6d8" strokeWidth={3.5} />
          </g>
        </g>
        <rect x={120} y={sweep - 130} width={560} height={130} fill="url(#xrS)" opacity={p.scan && scan < 1 ? 1 : 0.26} />
      </g>
    </>
  );
};

const Crookes: React.FC<ArtProps> = ({ p }) => {
  const { frame, go } = useBeat();
  const on = p.on === false ? 0 : go(0.1, 1);
  const glow = on * (0.86 + 0.14 * Math.sin(frame / 7) * Math.sin(frame / 17));
  const T = "M 92 420 C 92 366 128 340 176 336 L 330 322 C 392 316 426 350 426 398 C 426 446 392 482 330 474 L 176 462 C 128 458 92 460 92 420 Z";
  return (
    <>
      <defs>
        <radialGradient id="ckG"><stop offset="0" stopColor="#dcffb0" stopOpacity={0.95} /><stop offset="0.45" stopColor="#a8f06a" stopOpacity={0.4} /><stop offset="1" stopColor="#7be04a" stopOpacity={0} /></radialGradient>
        <linearGradient id="ckT" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#ffffff" stopOpacity={0.55} /><stop offset="0.4" stopColor="#cfe6ee" stopOpacity={0.18} /><stop offset="1" stopColor="#ffffff" stopOpacity={0.32} /></linearGradient>
        <linearGradient id="ckW" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#9a6a3a" /><stop offset="1" stopColor="#5e3b1c" /></linearGradient>
        <linearGradient id="ckS" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#f6ffd9" /><stop offset="1" stopColor="#a5ea62" /></linearGradient>
      </defs>
      <circle cx={634} cy={330} r={250} fill="url(#ckG)" opacity={glow * 0.8} />
      {/* rays: they cross the black paper unseen */}
      {Array.from({ length: 5 }, (_, i) => {
        const y = 268 + i * 22, s = (frame * 5 + i * 37) % 60; // every ray ends on the screen
        return <line key={i} x1={404} y1={398} x2={572} y2={y} stroke="#eaffc8" strokeWidth={4} strokeDasharray="22 38" strokeDashoffset={-s} opacity={0.75 * on} />;
      })}
      <path d={T} fill="#0f1c22" opacity={0.6} />
      <path d={T} fill="#b9f27a" opacity={0.3 * glow} />
      <path d={T} fill="url(#ckT)" stroke="#e7f5fa" strokeWidth={5} />
      <rect x={150} y={384} width={92} height={28} rx={6} fill="#c9a45c" /><circle cx={352} cy={398} r={22} fill="none" stroke="#c9a45c" strokeWidth={9} />
      <path d="M 92 418 L 40 418 M 40 418 C 20 470 70 540 40 610" fill="none" stroke="#c9a45c" strokeWidth={7} strokeLinecap="round" />
      {/* black paper around the tube */}
      <g opacity={go(0.02, 0.6) * (p.bare ? 0 : 1)}>
        <path d="M 196 300 L 402 286 L 408 512 L 202 502 Z" fill="#17120d" />
        <path d="M 196 300 L 402 286 L 408 306 L 200 320 Z" fill="#3a2f24" />
        <path d="M 236 324 L 240 498 M 300 316 L 304 506 M 366 312 L 370 508" stroke="#2a2119" strokeWidth={5} />
      </g>
      {/* the screen that lights up by itself */}
      <g transform="rotate(-5 640 330)">
        <rect x={552} y={186} width={176} height={250} rx={12} fill="#5e3b1c" />
        <rect x={566} y={200} width={148} height={222} rx={6} fill="#24301c" />
        <rect x={566} y={200} width={148} height={222} rx={6} fill="url(#ckS)" opacity={glow} />
        <path d="M 640 436 L 640 596 M 584 604 L 696 604" stroke="#5e3b1c" strokeWidth={16} strokeLinecap="round" />
      </g>
      <path d="M 250 508 L 250 606 M 356 510 L 356 606 M 210 606 L 396 606" stroke="#7a5228" strokeWidth={14} strokeLinecap="round" />
      <rect x={20} y={612} width={760} height={34} rx={8} fill="url(#ckW)" />
      <path d="M 90 646 L 70 780 M 710 646 L 730 780" stroke="#5e3b1c" strokeWidth={26} strokeLinecap="round" />
      <path d="M 40 620 L 760 620" stroke="#d6a469" strokeWidth={3} opacity={0.6} />
    </>
  );
};

const Kidney: React.FC<ArtProps> = () => {
  const { frame } = useBeat();
  const beat = 1 + 0.012 * Math.sin(frame / 9);
  const K = "M 392 92 C 250 60 116 180 110 372 C 104 566 226 726 372 712 C 470 702 498 622 470 548 C 452 502 452 446 470 402 C 506 316 520 122 392 92 Z";
  const art = "M 800 350 C 700 340 600 350 520 372 C 440 392 370 378 316 330";
  const vein = "M 316 470 C 372 436 440 436 520 446 C 600 456 700 452 800 440";
  const ureter = "M 470 508 C 560 540 584 610 580 700 C 578 744 590 780 588 820";
  return (
    <>
      <defs>
        <linearGradient id="kdA" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#e8745a" /><stop offset="0.55" stopColor="#c44a34" /><stop offset="1" stopColor="#8e2a1c" /></linearGradient>
        <linearGradient id="kdB" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#ffb39c" /><stop offset="1" stopColor="#e8806a" /></linearGradient>
        <linearGradient id="kdP" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stopColor="#a63624" /><stop offset="1" stopColor="#d9604a" /></linearGradient>
        <clipPath id="kdC"><path d={K} /></clipPath>
      </defs>
      <ellipse cx={330} cy={762} rx={230} ry={22} fill="#000000" opacity={0.12} />
      <path d={ureter} fill="none" stroke="#f2c25a" strokeWidth={40} strokeLinecap="round" />
      <path d={ureter} fill="none" stroke="#ffe39a" strokeWidth={20} strokeLinecap="round" />
      <g transform={`translate(300 400) scale(${beat}) translate(-300 -400)`}>
        <path d={K} fill="url(#kdA)" />
        <path d="M 386 128 C 266 104 150 206 146 374 C 142 540 244 684 364 674 C 440 666 462 610 440 552 C 420 500 420 444 440 396 C 470 314 484 148 386 128 Z" fill="url(#kdB)" />
        <g clipPath="url(#kdC)">
          {/* pyramids pointing at the pelvis */}
          {[-74, -46, -16, 16, 46, 74].map((a, i) => (
            <g key={i} transform={`translate(396 410) rotate(${180 + a * 1.05}) translate(${118 - Math.abs(a) * 0.12} 0)`}>
              <path d="M 0 0 C 40 -18 84 -44 124 -48 C 146 -20 146 20 124 48 C 84 44 40 18 0 0 Z" fill="url(#kdP)" />
              {[-26, 0, 26].map((y) => <path key={y} d={`M 18 ${y * 0.16} L 116 ${y}`} stroke="#ffd0c0" strokeWidth={3} opacity={0.5} />)}
            </g>
          ))}
        </g>
        <path d="M 470 508 C 420 540 344 540 300 480 C 270 440 280 372 318 344 C 372 310 430 330 452 372 C 440 410 440 470 470 508 Z" fill="#ffdc8a" />
        <path d="M 446 500 C 404 520 346 516 316 470 C 296 436 302 388 330 366" fill="none" stroke="#fff3cc" strokeWidth={8} strokeLinecap="round" opacity={0.8} />
        <path d="M 372 104 C 262 92 140 190 126 340" fill="none" stroke="#ffffff" strokeWidth={14} strokeLinecap="round" opacity={0.28} />
      </g>
      <path d={art} fill="none" stroke="#b3202c" strokeWidth={46} strokeLinecap="round" /><path d={art} fill="none" stroke="#ef4c55" strokeWidth={30} strokeLinecap="round" />
      <path d={vein} fill="none" stroke="#1f4fa8" strokeWidth={46} strokeLinecap="round" /><path d={vein} fill="none" stroke="#4c86e0" strokeWidth={30} strokeLinecap="round" />
      <Flow d={art} n={9} r={8} c="#ffd9d6" speed={3.4} />
      <Flow d={vein} n={9} r={8} c="#dbe8ff" speed={3.4} />
      <Flow d={ureter} n={5} r={9} c="#e0a020" speed={1.8} />
    </>
  );
};

const Nephron: React.FC<ArtProps> = () => {
  const { frame, k } = useBeat();
  const tube = "M 330 250 C 400 262 430 200 480 220 C 540 246 470 318 526 336 C 590 352 604 280 560 262 C 640 250 640 380 556 392 C 500 400 486 440 486 500 L 486 668 C 486 730 566 730 566 668 L 566 520 C 566 470 600 440 650 440";
  const duct = "M 690 330 L 690 800";
  const inflow = "M 40 120 C 100 122 140 150 176 190", outflow = "M 190 310 C 130 352 126 446 236 462 C 340 476 388 520 392 610 C 398 772 646 776 652 632 L 652 540";
  const g = INOUT(clamp((k - 0.02) / 0.5));
  const L = getLength(tube);
  return (
    <>
      <defs>
        <radialGradient id="npB" cx="0.4" cy="0.35"><stop offset="0" stopColor="#fff3d6" /><stop offset="1" stopColor="#f6cf84" /></radialGradient>
        <linearGradient id="npD" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#ffe6a6" /><stop offset="1" stopColor="#eab13c" /></linearGradient>
      </defs>
      {/* the vessel that leaves the ball runs around the tube and takes the water back */}
      <path d={outflow} fill="none" stroke="#c3303a" strokeWidth={40} strokeLinecap="round" /><path d={outflow} fill="none" stroke="#f0606a" strokeWidth={24} strokeLinecap="round" />
      <path d={duct} stroke="#c98a1c" strokeWidth={74} /><path d={duct} stroke="url(#npD)" strokeWidth={56} />
      <rect x={662} y={330} width={56} height={470} fill="url(#npD)" />
      <path d="M 640 440 L 690 440" stroke="#c98a1c" strokeWidth={50} /><path d="M 634 440 L 700 440" stroke="#ffd98a" strokeWidth={34} />
      <path d={tube} fill="none" stroke="#c98a1c" strokeWidth={50} strokeLinejoin="round" />
      <path d={tube} fill="none" stroke="#ffd98a" strokeWidth={34} strokeLinejoin="round" />
      <path d={tube} fill="none" stroke="#fff6dc" strokeWidth={8} strokeLinejoin="round" opacity={0.6} transform="translate(-6 -6)" />
      <circle cx={236} cy={250} r={132} fill="url(#npB)" stroke="#c98a1c" strokeWidth={12} />
      <path d={inflow} fill="none" stroke="#c3303a" strokeWidth={44} strokeLinecap="round" /><path d={inflow} fill="none" stroke="#f0606a" strokeWidth={26} strokeLinecap="round" />
      
      {/* the ball of tiny vessels */}
      <g fill="none" stroke="#e24a56" strokeWidth={21} strokeLinecap="round">
        {["M 176 194 C 220 150 300 160 300 206 C 300 244 214 224 214 262 C 214 296 296 280 292 316 C 286 350 200 340 184 306", "M 186 216 C 160 250 166 292 206 316 C 250 336 312 300 316 252 C 318 214 270 176 236 200"].map((d, i) => <path key={i} d={d} />)}
      </g>
      <g fill="none" stroke="#ff9aa2" strokeWidth={6} strokeLinecap="round" opacity={0.75}>
        <path d="M 180 190 C 222 148 296 158 296 200 C 296 238 210 218 210 256 C 210 290 290 276 288 310" />
      </g>
      <Flow d={inflow} n={4} r={7} c="#ffe3e4" speed={2.2} />
      <Flow d={outflow} n={12} r={5.5} c="#ffe3e4" speed={2} />
      {/* filtrate: plenty at the start, little at the end */}
      <g>
        {Array.from({ length: 26 }, (_, i) => {
          const at = ((i / 26) * L + frame * 2.1) % L;
          const u = at / L;
          if (u > g + 0.02) return null;
          const q = pointAt(tube, at, L);
          const stays = random(`np${i}`) > u * 1.05 || i % 9 === 0;
          return stays ? <circle key={i} cx={q.x} cy={q.y} r={7.5} fill={u < 0.55 ? "#3aa3e8" : "#d98c0a"} opacity={Math.min(1, at / 30, (L - at) / 30)} /> : null;
        })}
      </g>
      {/* water goes back into the blood along the way */}
      {[[470, 550, -76, 8], [470, 620, -74, 4], [474, 684, -58, 24], [526, 722, 0, 34], [580, 668, 62, 10], [582, 600, 66, 0]].map(([x, y, dx, dy], i) => {
        const t = ((frame + i * 17) % 60) / 60;
        return <circle key={i} cx={x + dx * t} cy={y + dy * t} r={9.5} fill="#3aa3e8" stroke="#ffffff" strokeWidth={3} opacity={Math.sin(t * Math.PI) * g} />;
      })}
      <Flow d={duct} n={5} r={11} c="#b9770a" speed={2.4} />
    </>
  );
};

const Glasses: React.FC<ArtProps> = ({ p }) => {
  const { frame, k, P, m } = useBeat();
  const n = p.n ?? 8, cols = p.cols ?? 4, rows = Math.ceil(n / cols);
  const cw = 800 / cols, ch = Math.min(400, 800 / rows);
  const full = p.fill ?? n;
  const g = p.grow === false ? 1 : clamp((k + 0.12) / 0.6);
  const ink = m < 0.5 && look().name !== "notebook" ? "#f5f7fb" : P.ink;
  return (
    <>
      <defs><linearGradient id="gwW" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#8fd3ff" /><stop offset="1" stopColor="#2b86e0" /></linearGradient></defs>
      {Array.from({ length: n }, (_, i) => {
        const x = (i % cols) * cw + cw / 2, y = Math.floor(i / cols) * ch + ch / 2 + (800 - rows * ch) / 2;
        const f = clamp(Math.min(g * n - i, full - i)) * 0.8;
        const h = ch * 0.72, t = cw * 0.37, b = cw * 0.27;
        const top = h / 2 - h * 0.94 * f;
        const wx = (q: number) => b + ((t - b) * (h / 2 - q)) / h;
        const wave = Math.sin(frame / 9 + i) * 5;
        return (
          <g key={i} transform={`translate(${x} ${y})`}>
            {f > 0.01 ? <path d={`M ${-wx(top) + 6} ${top + wave} C ${-wx(top) * 0.4} ${top - wave * 1.6} ${wx(top) * 0.4} ${top + wave * 1.6} ${wx(top) - 6} ${top - wave} L ${b - 5} ${h / 2 - 12} Q ${b - 8} ${h / 2 - 5} ${b - 22} ${h / 2 - 5} L ${-b + 22} ${h / 2 - 5} Q ${-b + 8} ${h / 2 - 5} ${-b + 5} ${h / 2 - 12} Z`} fill="url(#gwW)" /> : null}
            <path d={`M ${-t} ${-h / 2} L ${-b} ${h / 2 - 14} Q ${-b + 3} ${h / 2} ${-b + 18} ${h / 2} L ${b - 18} ${h / 2} Q ${b - 3} ${h / 2} ${b} ${h / 2 - 14} L ${t} ${-h / 2}`} fill={ink} fillOpacity={0.05} stroke={ink} strokeWidth={6} strokeLinecap="round" strokeLinejoin="round" />
            <ellipse cx={0} cy={-h / 2} rx={t} ry={9} fill="none" stroke={ink} strokeWidth={5} />
            <path d={`M ${-t * 0.62} ${-h * 0.32} L ${-b * 0.66} ${h * 0.28}`} stroke="#ffffff" strokeWidth={9} strokeLinecap="round" opacity={0.6} />
            {i >= full ? <text x={0} y={h * 0.16} textAnchor="middle" fontFamily={look().titleFont(m)} fontWeight={800} fontSize={h * 0.5} fill={P.accent}>?</text> : null}
          </g>
        );
      })}
    </>
  );
};

const Ship: React.FC<ArtProps> = () => {
  const { frame } = useBeat();
  const cracks = ["M 60 640 L 130 660 L 190 640 L 250 672 L 330 656", "M 420 700 L 500 684 L 560 712 L 640 690 L 730 716", "M 130 660 L 150 720 L 240 742", "M 560 712 L 548 768 L 470 780", "M 250 672 L 300 730 L 420 700", "M 640 690 L 668 640"];
  return (
    <>
      <defs>
        <linearGradient id="spS" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#7fb8dc" /><stop offset="0.7" stopColor="#f3d9a8" /><stop offset="1" stopColor="#f0b777" /></linearGradient>
        <linearGradient id="spG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#e9c98f" /><stop offset="1" stopColor="#b98a4c" /></linearGradient>
        <linearGradient id="spH" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#c9703a" /><stop offset="0.6" stopColor="#8e3f1c" /><stop offset="1" stopColor="#5a2610" /></linearGradient>
        <clipPath id="spC"><rect x={20} y={20} width={760} height={760} rx={30} /></clipPath>
      </defs>
      <g clipPath="url(#spC)">
        <rect x={20} y={20} width={760} height={760} fill="url(#spS)" />
        <circle cx={610} cy={210} r={64} fill="#fff3cf" /><circle cx={610} cy={210} r={104} fill="#fff3cf" opacity={0.28} />
        {[0, 1].map((i) => <ellipse key={i} cx={((i * 420 + frame * 0.35) % 980) - 90} cy={130 + i * 70} rx={120} ry={16} fill="#ffffff" opacity={0.45} />)}
        <path d="M 0 520 C 140 490 260 512 400 500 C 540 488 680 506 820 484 L 820 800 L 0 800 Z" fill="#d9b277" />
        <path d="M 0 570 C 200 540 380 566 560 550 C 660 542 740 552 820 540 L 820 800 L 0 800 Z" fill="url(#spG)" />
        {/* its long shadow */}
        <path d="M 150 640 L 640 632 L 760 672 L 250 690 Z" fill="#7a5326" opacity={0.4} />
        <g transform="rotate(-5 400 560)">
          <path d="M 116 470 L 668 446 C 690 520 660 604 612 632 L 196 646 C 152 610 124 540 116 470 Z" fill="url(#spH)" />
          <path d="M 116 470 L 668 446 L 664 474 L 120 500 Z" fill="#e8e0cf" />
          <path d="M 130 548 L 656 524 M 146 592 L 640 572" stroke="#5a2610" strokeWidth={4} opacity={0.5} />
          {[[210, 560, 36, 20], [420, 590, 60, 18], [560, 540, 34, 24], [320, 520, 26, 14]].map(([x, y, a, b], i) => <ellipse key={i} cx={x} cy={y} rx={a} ry={b} fill="#e08a4a" opacity={0.5} />)}
          <path d="M 232 464 L 232 380 L 420 372 L 424 456 Z" fill="#d8cfbb" /><path d="M 232 380 L 420 372 L 420 390 L 232 398 Z" fill="#a89a80" />
          {[258, 304, 350].map((x) => <rect key={x} x={x} y={404} width={30} height={26} rx={4} fill="#4a4436" />)}
          <path d="M 262 378 L 262 300 L 372 296 L 374 372 Z" fill="#c8bda5" /><rect x={280} y={318} width={74} height={24} fill="#4a4436" />
          <path d="M 316 298 L 316 196 M 316 216 L 372 296 M 316 216 L 264 300" stroke="#6b4a2c" strokeWidth={8} fill="none" />
          <path d="M 470 452 L 470 400 L 516 398 L 518 450 Z" fill="#a34a22" /><path d="M 586 448 L 600 300 M 600 300 L 520 440" stroke="#6b4a2c" strokeWidth={7} fill="none" />
        </g>
        <path d="M 90 660 C 200 634 420 650 640 636 C 700 632 740 640 780 648 L 780 700 L 90 706 Z" fill="#cda066" />
        <g fill="none" stroke="#7f5a2c" strokeWidth={5} strokeLinejoin="round" strokeLinecap="round" opacity={0.75}>{cracks.map((d, i) => <path key={i} d={d} />)}</g>
        {/* dust carried by the wind */}
        {Array.from({ length: 16 }, (_, i) => <circle key={i} cx={((random(`sd${i}`) * 860 + frame * (1.4 + random(`sv${i}`) * 2)) % 860) - 30} cy={560 + random(`se${i}`) * 200} r={2.4 + random(`sr${i}`) * 2.6} fill="#fff0cd" opacity={0.6} />)}
      </g>
    </>
  );
};

const Joint: React.FC<ArtProps> = ({ p }) => {
  const { frame, k, m } = useBeat();
  const pull = INOUT(clamp((k - 0.28) / 0.2)) * (p.pull === false ? 0 : 1);
  const bub = OUT(clamp((k - 0.44) / 0.14)) * (p.pull === false ? 0 : 1);
  const gap = 22 + pull * 34;
  const bone = "#fff3dc", edge = "#d8b98a";
  return (
    <>
      <defs>
        <linearGradient id="jtB" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stopColor="#f0d9ae" /><stop offset="0.4" stopColor={bone} /><stop offset="1" stopColor="#dcbf8e" /></linearGradient>
        <radialGradient id="jtU" cx="0.36" cy="0.3"><stop offset="0" stopColor="#ffffff" /><stop offset="1" stopColor="#bfe8ff" stopOpacity={0.75} /></radialGradient>
        <clipPath id="jtW"><rect x={56} y={14} width={688} height={772} rx={60} /></clipPath>
      </defs>
      <rect x={56} y={14} width={688} height={772} rx={60} fill={m < 0.5 ? "#f7ecd6" : "#ffffff"} style={{ filter: "drop-shadow(0 14px 16px rgba(10,24,30,0.26))" }} />
      <g clipPath="url(#jtW)">
      {/* finger skin */}
      <path d="M 250 -20 C 236 140 212 260 196 340 C 176 420 196 480 214 560 C 230 640 240 720 246 820 L 556 820 C 560 720 572 640 588 560 C 606 480 626 420 604 340 C 588 260 566 140 552 -20 Z" fill={m < 0.5 ? "#e8a883" : "#f2b792"} />
      <path d="M 250 -20 C 236 140 212 260 196 340 C 176 420 196 480 214 560 C 230 640 240 720 246 820 L 288 820 C 280 700 262 600 246 520 C 234 450 240 400 252 330 C 270 220 284 120 292 -20 Z" fill="#ffffff" opacity={0.22} />
      <g transform={`translate(0 ${-gap / 2})`}>
        <path d="M 324 -20 L 330 220 C 326 276 282 296 278 340 C 276 380 330 396 400 396 C 470 396 526 380 522 340 C 518 296 476 276 472 220 L 478 -20 Z" fill="url(#jtB)" stroke={edge} strokeWidth={6} />
        <path d="M 280 352 C 284 384 334 396 400 396 C 466 396 518 384 521 352" fill="none" stroke="#8fd3ff" strokeWidth={20} strokeLinecap="round" />
      </g>
      <g transform={`translate(0 ${gap / 2})`}>
        <path d="M 324 820 L 330 580 C 326 524 280 500 276 456 C 280 424 334 432 400 432 C 466 432 520 424 524 456 C 520 500 476 524 472 580 L 478 820 Z" fill="url(#jtB)" stroke={edge} strokeWidth={6} />
        <path d="M 279 452 C 290 426 338 432 400 432 C 462 432 512 426 521 452" fill="none" stroke="#8fd3ff" strokeWidth={20} strokeLinecap="round" />
      </g>
      {/* the fluid between the bones, held by the capsule */}
      <path d={`M 262 330 C 214 380 214 448 262 498 M 538 330 C 586 380 586 448 538 498`} fill="none" stroke="#d2694a" strokeWidth={16} strokeLinecap="round" />
      <path d={`M 268 ${402 - gap / 2} C 320 ${418 - gap / 2} 480 ${418 - gap / 2} 532 ${402 - gap / 2} C 556 ${414} 556 ${414} 532 ${428 + gap / 2} C 480 ${412 + gap / 2} 320 ${412 + gap / 2} 268 ${428 + gap / 2} C 244 ${414} 244 ${414} 268 ${402 - gap / 2} Z`} fill="#4db4ee" opacity={0.85} />
      {bub > 0 ? (
        <g transform={`translate(${400 + Math.sin(frame / 13) * 3} 414) scale(${bub} ${bub * 0.62})`}>
          <ellipse rx={92} ry={44} fill="url(#jtU)" stroke="#ffffff" strokeWidth={5} />
          <ellipse cx={-34} cy={-16} rx={22} ry={9} fill="#ffffff" />
        </g>
      ) : null}
      {bub > 0 ? (
        <g opacity={(1 - clamp((k - 0.62) / 0.12)) * bub} stroke="#ffb703" strokeWidth={13} strokeLinecap="round">
          {[[-1, -0.5], [-1, 0], [-1, 0.5], [1, -0.5], [1, 0], [1, 0.5]].map(([sx, sy], i) => <line key={i} x1={400 + sx * 236} y1={414 + sy * 110} x2={400 + sx * (236 + 62 * bub)} y2={414 + sy * (110 + 60 * bub)} />)}
        </g>
      ) : null}
      {/* pulling hands: two arrows */}
      <g opacity={pull > 0 && k < 0.7 ? 1 - clamp((k - 0.6) / 0.1) : 0} fill="none" stroke="#ffffff" strokeWidth={16} strokeLinecap="round" strokeLinejoin="round">
        <path d={`M 400 ${190 - pull * 40} L 400 ${92 - pull * 40} M 362 ${130 - pull * 40} L 400 ${92 - pull * 40} L 438 ${130 - pull * 40}`} stroke="#e4572e" />
        <path d={`M 400 ${630 + pull * 40} L 400 ${728 + pull * 40} M 362 ${690 + pull * 40} L 400 ${728 + pull * 40} L 438 ${690 + pull * 40}`} stroke="#e4572e" />
      </g>
      </g>
    </>
  );
};

/** An open hand cut out of paper; the knuckles are where the sound comes from. */
const Palm: React.FC<ArtProps> = ({ p }) => {
  const { frame, m } = useBeat();
  const skin = p.skin ?? "#f2b792", shade = "#d98f68";
  const pulse = 0.5 + 0.5 * Math.sin(frame / 9);
  const flip = p.flip ? -1 : 1;
  const knuckles = DIGITS.slice(1).map((d) => { const r = (d.a * Math.PI) / 180, l = d.L[0] + 4; return [d.x + Math.sin(r) * l, d.y - Math.cos(r) * l]; });
  return (
    <g transform={flip < 0 ? "translate(800 0) scale(-1 1)" : undefined}>
      <g transform={`translate(400 520) scale(1.18) rotate(${Math.sin(frame / 34) * 1.6}) translate(-400 -470)`}>
        <g style={{ filter: "drop-shadow(0 14px 12px rgba(10,24,30,0.28))" }}>
          <path d="M 322 2000 L 338 730 L 470 730 L 490 2000 Z" fill={p.sleeve ?? "#1f7a8c"} />
          <path d="M 333 728 L 475 728 L 478 778 L 330 778 Z" fill="#ffffff" opacity={0.28} />
          <path d="M 300 560 C 306 500 330 470 400 466 C 470 466 508 496 514 562 C 520 640 500 716 480 760 L 340 760 C 318 716 296 640 300 560 Z" fill={skin} />
          {DIGITS.map((d, i) => { const [x, y] = tip(d, -14); return <line key={i} x1={d.x + (i ? 0 : 12)} y1={d.y + 20} x2={x} y2={y} stroke={skin} strokeWidth={d.w * 2.55} strokeLinecap="round" />; })}
        </g>
        {DIGITS.slice(1).map((d, i) => { const [x, y] = tip(d, -22); return <ellipse key={i} cx={x} cy={y - 6} rx={14} ry={19} fill="#ffe1cf" transform={`rotate(${d.a} ${x} ${y})`} />; })}
        {knuckles.map(([x, y], i) => <path key={i} d={`M ${x - 17} ${y + 4} C ${x - 6} ${y - 5} ${x + 6} ${y - 5} ${x + 17} ${y + 4}`} fill="none" stroke={shade} strokeWidth={6} strokeLinecap="round" />)}
        <path d="M 330 690 C 366 676 430 676 470 690" fill="none" stroke={shade} strokeWidth={5} opacity={0.6} />
        {p.quiet ? null : knuckles.slice(1, 2).map(([x, y], i) => (
          <g key={i}>
            <circle cx={x} cy={y} r={36 + pulse * 8} fill="none" stroke="#e4572e" strokeWidth={9} />
            {[-70, -30, 10, 50].map((a, n) => { const r = ((a - 60) * Math.PI) / 180; return <line key={n} x1={x + Math.cos(r) * 62} y1={y + Math.sin(r) * 62} x2={x + Math.cos(r) * (84 + pulse * 14)} y2={y + Math.sin(r) * (84 + pulse * 14)} stroke={m < 0.5 ? "#ffb703" : "#e4572e"} strokeWidth={11} strokeLinecap="round" />; })}
          </g>
        ))}
      </g>
    </g>
  );
};

const ARTS: Record<string, React.FC<ArtProps>> = {
  xrayHand: XrayHand, crookes: Crookes, kidney: Kidney, nephron: Nephron, glasses: Glasses, ship: Ship, joint: Joint, palm: Palm, ...ARTS_MORE, ...ARTS_DATA, ...ARTS_URETER, ...ARTS_DUPLEX, ...ARTS_STAGHORN, ...ARTS_MILEP, ...ARTS_LASER, ...ARTS_ORANGE, ...ARTS_GUIDE, ...ARTS_BLADDER,
};
export const ART_KINDS = Object.keys(ARTS);

/** An illustration fitted into its space. `at` < 0: complete from the first frame (it stood there in the shot before). */
export const Art: React.FC<{ a: ArtSpec; x: number; y: number; w: number; h: number; at?: number; on?: "page" | "card" }> = ({ a, x, y, w, h, at = 0.04 }) => {
  const b = useBeat();
  const tx = useTx();
  const q = typeof a === "string" ? { kind: a } : a;
  const { stood } = useContext(StandCtx);
  const e = at < 0 ? 1 : b.pop(at, 16, 110);
  const drift = Math.sin((b.frame + stood) / 52) * 5;
  const wrap: React.CSSProperties = { position: "absolute", left: x, top: y, width: w, height: h, opacity: clamp(e * 1.6), scale: String(Math.max(0.01, 0.88 + 0.12 * e)), translate: `0 ${drift.toFixed(2)}px` };
  const s = q.s ?? 1;
  const D = ARTS[q.kind];
  if (D) {
    const z = Math.min(w, h) * s;
    return (
      <div style={wrap}>
        <svg width={z} height={z} viewBox="0 0 800 800" style={{ position: "absolute", left: (w - z) / 2 + (q.x ?? 0), top: (h - z) / 2 + (q.y ?? 0), overflow: "visible" }}><IdleCtx.Provider value={stood}><D p={q.p ?? {}} tx={tx} /></IdleCtx.Provider></svg>
      </div>
    );
  }
  const O = OBJECTS[q.kind];
  if (!O) throw new Error(`DocFilm: no art '${q.kind}'. Arts: ${ART_KINDS.join(", ")}, or any kind of CATALOG.md`);
  const z = Math.min(w / 1600, h / 700) * s;
  return (
    <div style={{ ...wrap, overflow: s > 1 ? "hidden" : undefined }}>
      <div style={{ position: "absolute", left: w / 2 - 800 * z + (q.x ?? 0), top: h / 2 - 350 * z + (q.y ?? 0), width: 1600, height: 700, scale: String(z), transformOrigin: "0 0", filter: glowFilter(b.m) }}><O p={q.p ?? {}} /></div>
    </div>
  );
};
