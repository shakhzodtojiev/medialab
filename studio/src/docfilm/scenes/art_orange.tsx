/**
 * An orange cut across, for the two ways an adenoma is removed through the urethra: its peel is the shell of the prostate, its
 * inside the adenoma. A wire loop scrapes the inside away bit by bit and leaves a part of it (resection, TURP); a laser fibre
 * goes round along the peel and the inside comes out whole (enucleation, HoLEP); the two results side by side.
 */
import React, { useId } from "react";
import { random } from "remotion";
import { ArtProps } from "./art_kit";
import { Tag } from "./art_ureter";
import { INOUT, clamp, useBeat } from "./ui";

const mixN = (a: number, b: number, t: number) => a + (b - a) * t;
const words = (v: unknown): string[] => (Array.isArray(v) ? v : v ? [String(v)] : []);
const R = 270, IN = 226, SEGMENTS = 10;

/** where the loop bites, in its order: the middle first, then round and round, never as far as the peel all the way */
const BITES: [number, number, number][] = [[0, 0, 62], ...Array.from({ length: 17 }, (_, i): [number, number, number] => {
  const a = i * 0.74 - 1.2, d = i < 7 ? 58 : 84 + 34 * random(`od${i}`);
  return [Math.cos(a) * d, Math.sin(a) * d, 40 + 15 * random(`or${i}`)];
})];

const Peel: React.FC = () => (
  <>
    <circle r={R} fill="url(#ogPeel)" stroke="#b4530c" strokeWidth={6} />
    <path d={`M ${-R * 0.86} ${-R * 0.34} A ${R * 0.925} ${R * 0.925} 0 0 1 ${-R * 0.3} ${-R * 0.875}`} fill="none" stroke="#ffe0b0" strokeWidth={9} strokeLinecap="round" opacity={0.75} />
    <circle r={IN + 17} fill="#fff3da" />
  </>
);
/** the inside; `bites` 0..n of it are gone */
const Flesh: React.FC<{ bites?: number; id: string }> = ({ bites = 0, id }) => (
  <>
    {bites > 0 ? <mask id={`${id}m`} maskUnits="userSpaceOnUse" x={-R} y={-R} width={2 * R} height={2 * R}><circle r={R} fill="#ffffff" />{BITES.map(([x, y, r], i) => <circle key={i} cx={x} cy={y} r={r * clamp(bites - i)} fill="#000000" />)}</mask> : null}
    <g mask={bites > 0 ? `url(#${id}m)` : undefined}>
      <circle r={IN} fill="#fff0cf" />
      {Array.from({ length: SEGMENTS }, (_, i) => (
        <g key={i} transform={`rotate(${(360 / SEGMENTS) * i})`}>
          <path d="M 0 -26 C 14 -60 44 -132 56 -176 C 60 -196 48 -208 28 -212 C 10 -215 -10 -215 -28 -212 C -48 -208 -60 -196 -56 -176 C -44 -132 -14 -60 0 -26 Z" fill="url(#ogFlesh)" stroke="#f08a1a" strokeWidth={3} />
          {[-22, 4, 26].map((x, j) => <path key={j} d={`M ${x * 0.4} ${-92 - j * 9} C ${x * 0.7} -118 ${x} -140 ${x * 1.1} ${-168 - j * 5}`} fill="none" stroke="#ffd98c" strokeWidth={7} strokeLinecap="round" opacity={0.75} />)}
        </g>
      ))}
    </g>
  </>
);
/** what stands behind the opening: the way that was made */
const Way: React.FC<{ r: number; o?: number }> = ({ r, o = 1 }) => <circle r={r} fill="url(#ogWay)" opacity={o} />;

const Orange: React.FC<ArtProps> = ({ p, tx }) => {
  const { frame, k, P, go } = useBeat();
  const id = useId().replace(/:/g, ""), way: string = p.way ?? "whole", L = p.labels ?? {}, from = p.from ?? 0.08, to = p.to ?? 0.82;
  if (!["whole", "scrape", "peel", "pair"].includes(way)) throw new Error(`orangeCut: no way '${way}'. Ways: whole, scrape, peel, pair`);
  const u = clamp((k - from) / (to - from)), ink = P.ink;
  const tag = (n: string, x: number, y: number, at: number, c: string) => words(L[n]).map((t, j) => <Tag key={`${n}${j}`} t={tx(t)} x={x} y={y + j * 54} mid o={go(at + j * 0.04, 0.5)} c={j ? ink : c} size={j ? 42 : 54} />);
  const shade = (x: number, y: number, r: number, o = 0.18) => <ellipse cx={x} cy={y} rx={r} ry={r * 0.09} fill="#000000" opacity={o} />;
  const defs = (
    <defs>
      <radialGradient id="ogPeel" cx="0.38" cy="0.3" r="0.85"><stop offset="0" stopColor="#ffb648" /><stop offset="0.65" stopColor="#f58a1c" /><stop offset="1" stopColor="#d5650c" /></radialGradient>
      <radialGradient id="ogFlesh" gradientUnits="userSpaceOnUse" cx="0" cy="-60" r="170"><stop offset="0" stopColor="#ffcf66" /><stop offset="1" stopColor="#fb9f2b" /></radialGradient>
      <radialGradient id="ogWay"><stop offset="0" stopColor="#d2ae7c" /><stop offset="1" stopColor="#ecd6b2" /></radialGradient>
      <radialGradient id="ogLight"><stop offset="0" stopColor="#ffffff" /><stop offset="0.35" stopColor="#c9ffb4" stopOpacity={0.9} /><stop offset="1" stopColor="#6dff5c" stopOpacity={0} /></radialGradient>
      <linearGradient id="ogRod" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stopColor="#5a6775" /><stop offset="0.5" stopColor="#d9e1e9" /><stop offset="1" stopColor="#5a6775" /></linearGradient>
    </defs>
  );
  if (way === "pair") {
    const a = go(0.02, 0.6), b = go(p.at ?? 0.4, 0.6), z = 0.66;
    return (
      <>
        {defs}
        {([[196, a, "left"], [604, b, "right"]] as const).map(([x, o, n], i) => (
          <g key={n} opacity={o}>
            {shade(x, 560, 160)}
            <g transform={`translate(${x} 360) scale(${z})`}><Peel /><Way r={IN + 2} />{i ? null : <Flesh id={`${id}p`} bites={BITES.length} />}</g>
          </g>
        ))}
        {tag("left", 196, 650, 0.08, ink)}{tag("right", 604, 650, (p.at ?? 0.4) + 0.06, P.accent)}
      </>
    );
  }
  if (way === "peel") {
    const cut = INOUT(clamp(u / 0.55)), out = INOUT(clamp((u - 0.6) / 0.4)), a = -Math.PI / 2 + cut * Math.PI * 2, z = mixN(1, 0.72, out), fibre = 1 - clamp((u - 0.55) / 0.08);
    const x = mixN(400, 198, out), fx = mixN(400, 606, out), y = 360, rim = 2 * Math.PI * (IN + 4), tip: [number, number] = [400 + Math.cos(a) * (IN + 4), y + Math.sin(a) * (IN + 4)];
    return (
      <>
        {defs}
        {shade(x, 360 + 300 * z, 230 * z)}
        <g transform={`translate(${x} ${y}) scale(${z})`}><Peel /><Way r={IN + 2} o={out > 0 ? 1 : 0} /></g>
        {out > 0 ? shade(fx, 360 + 268 * z, 190 * z, 0.16 * out) : null}
        <g transform={`translate(${fx} ${y - Math.sin(Math.PI * out) * 60}) rotate(${out * 8}) scale(${z})`}><Flesh id={`${id}f`} /></g>
        {out < 0.02 ? <circle cx={400} cy={y} r={IN + 4} fill="none" stroke="#6b4a2c" strokeWidth={11} strokeDasharray={rim} strokeDashoffset={rim * (1 - cut)} transform={`rotate(-90 400 ${y})`} /> : null}
        {fibre > 0 && u > 0 ? (
          <g opacity={fibre}>
            <path d={`M 700 800 Q 600 640 ${tip[0]} ${tip[1]}`} fill="none" stroke="#123f8c" strokeWidth={19} strokeLinecap="round" /><path d={`M 700 800 Q 600 640 ${tip[0]} ${tip[1]}`} fill="none" stroke="#5a9bff" strokeWidth={11} strokeLinecap="round" />
            <circle cx={tip[0]} cy={tip[1]} r={44 + 7 * Math.sin(frame / 5)} fill="url(#ogLight)" />
          </g>
        ) : null}
        {tag("peel", 198, 660, mixN(from, to, 0.86), ink)}{tag("flesh", 606, 660, mixN(from, to, 0.9), P.accent)}
      </>
    );
  }
  const n = way === "scrape" ? u * BITES.length : 0, all = ((k - from) / (to - from)) * BITES.length, i = Math.min(BITES.length - 1, Math.floor(n)), e = n - i, prev = BITES[Math.max(0, i - 1)], here = BITES[i], move = INOUT(clamp(e / 0.5));
  const at: [number, number] = [400 + mixN(prev[0], here[0], move), 360 + mixN(prev[1], here[1], move)], tool = way === "scrape" ? go(0, 0.4) * (1 - clamp((u - 0.97) / 0.03)) : 0;
  return (
    <>
      {defs}
      {shade(400, 660, 230)}
      <g transform="translate(400 360)"><Peel />{n > 0 ? <Way r={IN + 2} /> : null}<Flesh id={`${id}s`} bites={n} /></g>
      {/* the bits that are carried off */}
      {n > 0 ? BITES.map(([x, y], j) => { const t = clamp((all - j - 0.6) / 2.4); return t > 0 && t < 1 ? <path key={j} d="M -17 -8 C -6 -20 14 -16 19 -3 C 20 10 2 17 -12 12 C -20 8 -22 0 -17 -8 Z" transform={`translate(${mixN(400 + x, 640 + 26 * random(`ox${j}`), t)} ${mixN(360 + y, 700, t * t)}) rotate(${t * 160 + j * 40})`} fill="#fb9f2b" stroke="#d5650c" strokeWidth={3} opacity={1 - clamp((t - 0.7) / 0.3)} /> : null; }) : null}
      {tool > 0 ? (
        <g opacity={tool} transform={`translate(${at[0]} ${at[1]}) rotate(-32)`}>
          <path d="M 0 40 L 0 620" stroke="#2b343e" strokeWidth={30} /><path d="M 0 40 L 0 620" stroke="url(#ogRod)" strokeWidth={22} />
          <path d="M -10 44 L -34 10 A 34 34 0 1 1 34 10 L 10 44" fill="none" stroke="#2b343e" strokeWidth={11} strokeLinecap="round" strokeLinejoin="round" /><path d="M -10 44 L -34 10 A 34 34 0 1 1 34 10 L 10 44" fill="none" stroke="#f2c14b" strokeWidth={5} strokeLinecap="round" strokeLinejoin="round" />
        </g>
      ) : null}
      {tag("peel", 190, 740, p.at?.[0] ?? 0.4, ink)}{tag("flesh", way === "scrape" ? 200 : 610, 740, p.at?.[1] ?? 0.7, P.accent)}
    </>
  );
};

export const ARTS_ORANGE: Record<string, React.FC<ArtProps>> = {
  orangeCut: Orange,
};
