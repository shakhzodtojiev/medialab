/**
 * Illustrations of a surgical holmium laser: the machine and the thin fibre its light leaves by; how far the light goes into
 * tissue under water; its flashes counted within one second; the places of the urinary tract it reaches; the freed tissue in the bladder,
 * wider than its way out, and the remover that takes it away in small pieces.
 */
import { getLength } from "@remotion/paths";
import React, { useId } from "react";
import { random } from "remotion";
import { ArtProps, Flow } from "./art_kit";
import { Tag } from "./art_ureter";
import { INOUT, bodyType, clamp, textW, useBeat, useLeave, useNamed } from "./ui";

const mixN = (a: number, b: number, t: number) => a + (b - a) * t;
const lines = (v: unknown): string[] => (Array.isArray(v) ? v : v ? [String(v)] : []);

// ------------------------------------------------------------------ the machine, its fibre, the fibre's end under a lens
const FIBRE = "M 388 336 C 392 470 402 640 470 690 C 536 736 556 610 566 540";
const FIBRE_LEN = getLength(FIBRE);
const LaserCart: React.FC<ArtProps> = ({ p, tx }) => {
  const { frame, k, P, go, pop } = useBeat();
  const id = useId().replace(/:/g, "");
  const L = p.labels ?? {}, at: number[] = p.at ?? [0.06, 0.52], alone = !!p.alone;
  const run = alone ? 0 : INOUT(clamp((k - at[1] + 0.2) / 0.2)), lens = alone ? 0 : pop(at[1], 16, 120), glow = 0.72 + 0.28 * Math.sin(frame / 9), pump = clamp(go(p.pump ?? 2, 0.5));
  const DROP = "M 118 214 C 96 150 -6 150 -16 262";
  return (
    <>
      <defs>
        <linearGradient id="lcSide" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#ffffff" /><stop offset="1" stopColor="#d5dde6" /></linearGradient>
        <linearGradient id="lcFront" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stopColor="#eef2f6" /><stop offset="1" stopColor="#b9c4cf" /></linearGradient>
        <linearGradient id="lcTop" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#ffffff" /><stop offset="1" stopColor="#e3e9ef" /></linearGradient>
        <linearGradient id="lcBlue" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#3f7de0" /><stop offset="1" stopColor="#1f4fae" /></linearGradient>
        <linearGradient id="lcJacket" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#8fc0ff" /><stop offset="0.5" stopColor="#3f82f0" /><stop offset="1" stopColor="#1d52b4" /></linearGradient>
        <linearGradient id="lcGlass" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#ffffff" /><stop offset="1" stopColor="#bfe3ff" /></linearGradient>
        <radialGradient id="lcSpot"><stop offset="0" stopColor="#ffffff" /><stop offset="0.3" stopColor="#c9ffb4" stopOpacity={0.9} /><stop offset="1" stopColor="#6dff5c" stopOpacity={0} /></radialGradient>
        <radialGradient id="lcRoom" cx="0.4" cy="0.34" r="0.9"><stop offset="0" stopColor="#2a5b8c" /><stop offset="1" stopColor="#0b1f38" /></radialGradient>
        <clipPath id={`${id}l`}><circle cx={626} cy={392} r={158} /></clipPath>
      </defs>
      <g transform={alone ? "translate(150 24) scale(1.08)" : undefined}>
        <ellipse cx={250} cy={668} rx={230} ry={24} fill="#000000" opacity={0.2} />
        {([[104, 606, 18, 24], [326, 666, 20, 26], [426, 616, 16, 22]] as const).map(([x, y, a, b]) => <g key={x}><ellipse cx={x} cy={y} rx={a} ry={b} fill="#27313c" /><ellipse cx={x} cy={y} rx={a * 0.45} ry={b * 0.45} fill="#9aa7b4" /></g>)}
        {/* the body: its side, its front, its top */}
        <g stroke="#7c8996" strokeWidth={5} strokeLinejoin="round">
          <path d="M 60 238 L 330 270 L 330 650 L 60 585 Z" fill="url(#lcSide)" />
          <path d="M 330 270 L 440 240 L 440 596 L 330 650 Z" fill="url(#lcFront)" />
          <path d="M 330 270 L 60 238 L 170 208 L 440 240 Z" fill="url(#lcTop)" />
        </g>
        <path d="M 92 316 L 304 346 L 304 612 L 92 560 Z" fill="url(#lcBlue)" />
        <path d="M 112 340 L 288 364 L 288 588 L 112 544 Z" fill="#f4f7fa" />
        <g stroke="#5a6775" strokeWidth={5} strokeLinecap="round">{Array.from({ length: 9 }, (_, i) => <line key={i} x1={126} y1={362 + i * 20.5} x2={274} y2={383 + i * 21.8} />)}</g>
        <path d="M 46 268 L 334 304 L 450 272" fill="none" stroke="#4d5865" strokeWidth={17} strokeLinecap="round" strokeLinejoin="round" /><path d="M 48 263 L 334 299" stroke="#8b98a6" strokeWidth={4} strokeLinecap="round" />
        {/* the screen on its post */}
        <path d="M 262 244 L 262 150" stroke="#8b98a6" strokeWidth={22} strokeLinecap="round" /><path d="M 257 240 L 257 156" stroke="#e8edf2" strokeWidth={6} strokeLinecap="round" />
        <path d="M 168 40 L 348 26 L 348 156 L 168 172 Z" fill="#141b24" stroke="#5a6775" strokeWidth={6} strokeLinejoin="round" />
        <path d="M 184 72 L 258 66 L 258 116 L 184 123 Z" fill="#ffd83d" /><path d="M 264 65 L 334 60 L 334 109 L 264 115 Z" fill="#3f82f0" />
        <path d="M 184 138 L 334 124" stroke="#8b98a6" strokeWidth={6} strokeLinecap="round" /><circle cx={300} cy={136} r={8} fill="#57e07a" opacity={glow} />
        {/* the ring the fibre leaves by */}
        <ellipse cx={388} cy={336} rx={40} ry={46} fill="#57e07a" opacity={0.24 * glow} /><ellipse cx={388} cy={336} rx={27} ry={33} fill="#22302a" stroke="#c9ffd6" strokeWidth={9} />
        <ellipse cx={388} cy={420} rx={9} ry={11} fill="#e5484d" /><ellipse cx={388} cy={456} rx={9} ry={11} fill="#2b343e" /><ellipse cx={388} cy={490} rx={9} ry={11} fill="#8b98a6" />
        {/* the tissue remover's pump and strainer */}
        {pump > 0 ? (
          <g opacity={pump}>
            <path d="M 96 214 L 152 222 L 186 212 L 130 205 Z" fill="#1e2731" stroke="#5a6775" strokeWidth={4} strokeLinejoin="round" />
            <path d={DROP} fill="none" stroke="#7fa3bd" strokeWidth={17} strokeLinecap="round" /><path d={DROP} fill="none" stroke="#eef7fd" strokeWidth={10} strokeLinecap="round" /><Flow d={DROP} n={7} r={5} c="#f0a68d" speed={1.5} />
            <path d="M -62 268 L 30 268 L 20 346 C 18 360 -50 360 -52 346 Z" fill="#f6fbff" fillOpacity={0.92} stroke="#7fa3bd" strokeWidth={5} strokeLinejoin="round" />
            <path d={`M -54 ${326 - 22 * clamp(k * 1.2)} L 23 ${326 - 22 * clamp(k * 1.2)} L 18 346 C 16 356 -48 356 -50 346 Z`} fill="#f2ab93" />
            <path d="M -70 262 L 38 262" stroke="#7fa3bd" strokeWidth={12} strokeLinecap="round" /><path d="M -16 358 C -16 440 -30 500 -10 580" fill="none" stroke="#7fa3bd" strokeWidth={13} strokeLinecap="round" /><path d="M -16 358 C -16 440 -30 500 -10 580" fill="none" stroke="#eef7fd" strokeWidth={7} strokeLinecap="round" />
          </g>
        ) : null}
      </g>
      {/* the fibre and its end, enlarged */}
      {run > 0 ? <><path d={FIBRE} fill="none" stroke="#0f2c5a" strokeWidth={11} strokeLinecap="round" strokeDasharray={FIBRE_LEN} strokeDashoffset={FIBRE_LEN * (1 - run)} /><path d={FIBRE} fill="none" stroke="#5a9bff" strokeWidth={7} strokeLinecap="round" strokeDasharray={FIBRE_LEN} strokeDashoffset={FIBRE_LEN * (1 - run)} /></> : null}
      {lens > 0.01 ? (
        <g transform={`translate(${626 * (1 - lens)} ${392 * (1 - lens)}) scale(${lens})`}>
          <circle cx={626} cy={392} r={158} fill="url(#lcRoom)" />
          <g clipPath={`url(#${id}l)`}>
            <path d="M 520 580 L 624 404" stroke="url(#lcJacket)" strokeWidth={104} /><path d="M 498 566 L 594 404" stroke="#ffffff" strokeWidth={9} strokeOpacity={0.45} strokeLinecap="round" />
            <path d="M 622 408 L 664 336" stroke="url(#lcGlass)" strokeWidth={54} /><circle cx={672} cy={322} r={96 * (0.86 + 0.14 * glow)} fill="url(#lcSpot)" opacity={glow} />
          </g>
          <circle cx={626} cy={392} r={158} fill="none" stroke={P.ink} strokeWidth={9} /><path d="M 512 340 C 526 290 562 258 604 250" fill="none" stroke="#ffffff" strokeWidth={9} strokeLinecap="round" opacity={0.55} />
        </g>
      ) : null}
      {alone ? null : ([["weight", 246, at[0]], ["fibre", 632, at[1] + 0.06]] as const).map(([n, x, a]) => lines(L[n]).map((t, j) => <Tag key={`${n}${j}`} t={tx(t)} x={x} y={j ? 836 : 776} mid o={go(a + j * 0.05, 0.5)} c={j ? P.ink : P.accent} size={j ? 44 : 78} />))}
    </>
  );
};

// ------------------------------------------------------------------ how deep it works: a fibre under water above tissue (95 px to 1 mm)
const TOP = 372, MM1 = 95;
/** small vessels: where each one comes up from the depth, and how far to the side it leans */
const VESSELS: [number, number][] = [[84, 26], [206, 46], [318, 24], [482, -24], [596, -44], [716, -28]];
const LaserDepth: React.FC<ArtProps> = ({ p, tx }) => {
  const { frame, k, P, go } = useBeat();
  const id = useId().replace(/:/g, "");
  const L = p.labels ?? {}, at: number[] = p.at ?? [0.3, 0.62], cut = INOUT(clamp((k - 0.04) / 0.8)), n = 26, beat = (frame % n) / n, grow = Math.sin(Math.PI * clamp(beat / 0.6));
  const pit = 46 * cut, w = 58 + 34 * cut, floor = TOP + pit, light = MM1 * 0.5, warm = MM1 * 2.5, heat = INOUT(go(at[1] - 0.06, 1.4));
  const skin = `M -40 ${TOP} C 120 ${TOP - 10} 220 ${TOP + 6} ${400 - w - 40} ${TOP} C ${400 - w} ${TOP} ${400 - w * 0.8} ${floor} 400 ${floor} C ${400 + w * 0.8} ${floor} ${400 + w} ${TOP} ${400 + w + 40} ${TOP} C 580 ${TOP + 6} 690 ${TOP - 10} 840 ${TOP}`;
  const tip = floor - 62, rx = w + warm * 0.94;
  const plate = (t: string, x: number, y: number, size: number) => <rect x={x - 14} y={y - size * 0.92} width={textW(t, size, bodyType(700)) + 28} height={size * 1.26} rx={14} fill="#fff4e6" fillOpacity={0.94} />;
  const bar = (x: number, h: number, t: string | undefined, o: number, c: string, u = 0.5) => <g opacity={o}><g stroke={c} strokeWidth={7} strokeLinecap="round"><line x1={x} y1={floor} x2={x} y2={floor + h} /><line x1={x - 17} y1={floor} x2={x + 17} y2={floor} /><line x1={x - 17} y1={floor + h} x2={x + 17} y2={floor + h} /></g>{t ? <>{plate(tx(t), x + 38, floor + h * u + 16, 44)}<Tag t={tx(t)} x={x + 38} y={floor + h * u + 16} o={1} c={c} size={44} /></> : null}</g>;
  return (
    <>
      <defs>
        <clipPath id={`${id}f`}><rect x={-40} y={30} width={880} height={730} rx={46} /></clipPath>
        <linearGradient id="ldWater" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#a9dcf5" /><stop offset="1" stopColor="#dff4fd" /></linearGradient>
        <linearGradient id="ldFlesh" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#fbd3c1" /><stop offset="1" stopColor="#ee9d83" /></linearGradient>
        <linearGradient id="ldJacket" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stopColor="#1d52b4" /><stop offset="0.35" stopColor="#8fc0ff" /><stop offset="1" stopColor="#1d52b4" /></linearGradient>
        <radialGradient id="ldWarm"><stop offset="0" stopColor="#ffe2a0" stopOpacity={0.95} /><stop offset="0.7" stopColor="#ffcf7a" stopOpacity={0.75} /><stop offset="1" stopColor="#ffc468" stopOpacity={0.5} /></radialGradient>
        <radialGradient id="ldBubble"><stop offset="0" stopColor="#ffffff" stopOpacity={0.95} /><stop offset="0.7" stopColor="#ffffff" stopOpacity={0.5} /><stop offset="1" stopColor="#ffffff" stopOpacity={0.9} /></radialGradient>
        <clipPath id={`${id}t`}><path d={`${skin} L 840 800 L -40 800 Z`} /></clipPath>
      </defs>
      <g clipPath={`url(#${id}f)`}>
        <rect x={-40} y={30} width={880} height={730} fill="url(#ldWater)" />
        {Array.from({ length: 13 }, (_, i) => { const y = ((random(`y${i}`) * 340 - frame * (0.5 + random(`v${i}`) * 0.6)) % 330 + 330) % 330 + 40; return <circle key={i} cx={-10 + random(`x${i}`) * 820} cy={y} r={5 + 7 * random(`r${i}`)} fill="#ffffff" opacity={0.55} />; })}
        <path d={`${skin} L 840 800 L -40 800 Z`} fill="url(#ldFlesh)" />
        <g clipPath={`url(#${id}t)`}>
          {Array.from({ length: 34 }, (_, i) => <ellipse key={i} cx={-20 + random(`a${i}`) * 840} cy={430 + random(`b${i}`) * 310} rx={12 + 10 * random(`c${i}`)} ry={7 + 5 * random(`d${i}`)} fill="#ffffff" opacity={0.2} />)}
          <ellipse cx={400} cy={floor} rx={rx * heat} ry={warm * heat} fill="url(#ldWarm)" /><ellipse cx={400} cy={floor} rx={rx * heat} ry={warm * heat} fill="none" stroke="#c9781f" strokeWidth={5} strokeDasharray="20 14" opacity={0.8 * heat} />
          {VESSELS.map(([x, lean], i) => { const near = Math.abs(x - 400) < rx * 0.8, shut = near ? heat : 0, y = mixN(TOP + 34, floor + 130 + 26 * (i % 2), shut); return <g key={i} strokeLinecap="round" fill="none"><path d={`M ${x} 790 C ${x} 700 ${x + lean} 640 ${x + lean} ${y}`} stroke="#8f1f1f" strokeWidth={22} /><path d={`M ${x} 790 C ${x} 700 ${x + lean} 640 ${x + lean} ${y}`} stroke="#e5484d" strokeWidth={13} />{shut > 0.4 ? <path d={`M ${x + lean - 17} ${y - 6} L ${x + lean + 17} ${y - 6}`} stroke="#6b1414" strokeWidth={10} opacity={clamp((shut - 0.4) / 0.4)} /> : null}</g>; })}
          <ellipse cx={400} cy={floor - 4} rx={w * 0.86} ry={light} fill="#ff8a1f" opacity={0.5 + 0.35 * grow} />
        </g>
        <path d={skin} fill="none" stroke="#b8593f" strokeWidth={6} />
        <rect x={400 - 52} y={-20} width={104} height={tip - 40} fill="url(#ldJacket)" /><rect x={400 - 26} y={tip - 62} width={52} height={62} rx={5} fill="#eefaff" stroke="#8fc0ff" strokeWidth={4} />
        <ellipse cx={400} cy={tip + 28} rx={16 + 42 * grow} ry={12 + 26 * grow} fill="url(#ldBubble)" opacity={0.3 + 0.6 * grow} />
      </g>
      <rect x={-40} y={30} width={880} height={730} rx={46} fill="none" stroke={P.ink} strokeOpacity={0.55} strokeWidth={6} />
      {bar(504, light, L.light, go(at[0], 0.5), "#3a1a10")}
      {/* the second label stands between the short bar and the closed vessels */}
      {bar(206, warm, L.warm, go(at[1], 0.5), "#3a1a10", 0.345)}
      {L.fibre ? <Tag t={tx(L.fibre)} x={478} y={130} o={go(0.04, 0.5)} c="#0f2c5a" size={46} /> : null}
      {L.water ? <Tag t={tx(L.water)} x={0} y={130} o={go(0.08, 0.5)} c="#0f2c5a" size={46} /> : null}
    </>
  );
};

// ------------------------------------------------------------------ the flashes of one second, lit one after another round a dial
const LaserBeat: React.FC<ArtProps> = ({ p, tx }) => {
  const { frame, k, P, go } = useBeat();
  const n: number = p.n ?? 40, L = p.labels ?? {}, from = p.from ?? 0.12, to = p.to ?? 0.8, u = clamp((k - from) / (to - from)), lit = u * n, now = Math.floor(lit + 0.001);
  const warm = 0.7 + 0.3 * Math.sin(frame / 8);
  return (
    <>
      <defs><radialGradient id="lbCore"><stop offset="0" stopColor="#ffffff" /><stop offset="0.35" stopColor="#d6ffc4" stopOpacity={0.75} /><stop offset="1" stopColor="#6dff5c" stopOpacity={0} /></radialGradient></defs>
      <circle cx={400} cy={390} r={330} fill={P.accent} opacity={0.07} />
      <circle cx={400} cy={390} r={250} fill="none" stroke={P.muted} strokeOpacity={0.35} strokeWidth={4} />
      {Array.from({ length: n }, (_, i) => {
        const a = (i / n) * Math.PI * 2 - Math.PI / 2, e = clamp(lit - i), fresh = e > 0 ? clamp(1 - (lit - i - 1) / 5) : 0, r1 = 276, r2 = 330 + 14 * fresh;
        return <line key={i} x1={400 + r1 * Math.cos(a)} y1={390 + r1 * Math.sin(a)} x2={400 + r2 * Math.cos(a)} y2={390 + r2 * Math.sin(a)} stroke={e > 0 ? P.accent : P.muted} strokeOpacity={e > 0 ? 0.65 + 0.35 * fresh : 0.3} strokeWidth={13 + 6 * fresh} strokeLinecap="round" />;
      })}
      <circle cx={400} cy={390} r={236} fill="url(#lbCore)" opacity={0.3 * warm} />
      <Tag t={String(now)} x={400} y={450} mid o={1} c={P.ink} size={210} />
      {L.unit ? <Tag t={tx(L.unit)} x={400} y={528} mid o={go(0.05, 0.5)} c={P.ink} size={50} /> : null}
      {L.time ? <Tag t={tx(L.time)} x={400} y={236} mid o={go(0.05, 0.5)} c={P.accent} size={50} /> : null}
    </>
  );
};

// ------------------------------------------------------------------ the places it reaches: kidneys, ureters, bladder, prostate, urethra
const UR = "M 560 236 C 560 330 556 400 520 470 C 502 506 486 524 468 540", UL = "M 240 236 C 240 330 244 400 280 470 C 298 506 314 524 332 540";
/** a kidney whose hollow looks to the middle; `s` -1 mirrors it */
const KID = "M 0 -124 C 78 -124 112 -60 108 6 C 104 84 58 132 6 126 C -44 120 -58 74 -36 34 C -22 8 -22 -14 -38 -40 C -62 -80 -48 -124 0 -124 Z";
/** where a place is, and where its name stands */
const PLACES: Record<string, { x: number; y: number; tx: number; ty: number; end?: boolean; stone?: number }> = {
  kidney: { x: 640, y: 170, tx: 746, ty: 170, stone: 30 }, ureter: { x: 548, y: 402, tx: 650, ty: 380, stone: 17 }, bladder: { x: 432, y: 566, tx: 600, ty: 566, stone: 30 },
  neck: { x: 400, y: 640, tx: 252, ty: 622, end: true }, prostate: { x: 366, y: 690, tx: 252, ty: 706, end: true }, urethra: { x: 400, y: 806, tx: 520, ty: 806 },
};
const LaserReach: React.FC<ArtProps> = ({ p, tx }) => {
  const { frame, P, go, k } = useBeat();
  const named = useNamed();
  const items: { at: string; t: string | string[]; from?: number }[] = p.items ?? [], was: string[] = p.was ?? [];
  const glow = 0.7 + 0.3 * Math.sin(frame / 10);
  const seen = [...was.map((n) => ({ at: n, t: "" as string | string[], from: -1 })), ...items.map((q, i) => ({ ...q, from: q.from ?? 0.08 + (0.7 * i) / Math.max(1, items.length) }))];
  for (const q of seen) if (!PLACES[q.at]) throw new Error(`laserReach: no place '${q.at}'. Places: ${Object.keys(PLACES).join(", ")}`);
  return (
    <>
      <defs>
        <radialGradient id="lrK" cx="0.62" cy="0.36" r="0.85"><stop offset="0" stopColor="#f59a80" /><stop offset="0.6" stopColor="#d2583f" /><stop offset="1" stopColor="#9c3323" /></radialGradient>
        <linearGradient id="lrB" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#ffe0d2" /><stop offset="1" stopColor="#f3a58c" /></linearGradient>
        <linearGradient id="lrP" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#fff0c9" /><stop offset="0.6" stopColor="#f6cf87" /><stop offset="1" stopColor="#d99f52" /></linearGradient>
        <radialGradient id="lrS" cx="0.36" cy="0.3" r="0.9"><stop offset="0" stopColor="#fff2cf" /><stop offset="0.6" stopColor="#d9b06a" /><stop offset="1" stopColor="#8f6a30" /></radialGradient>
        <radialGradient id="lrG"><stop offset="0" stopColor="#ffffff" stopOpacity={0.95} /><stop offset="0.35" stopColor="#c9ffb4" stopOpacity={0.7} /><stop offset="1" stopColor="#6dff5c" stopOpacity={0} /></radialGradient>
      </defs>
      {[UL, UR].map((d) => <g key={d} fill="none" strokeLinecap="round"><path d={d} stroke="#8f3220" strokeWidth={30} /><path d={d} stroke="#ffc9b4" strokeWidth={20} /></g>)}
      <g transform="translate(610 170)"><path d={KID} fill="url(#lrK)" stroke="#7d2718" strokeWidth={6} /><path d="M -44 0 C 0 -44 34 -40 48 -10 C 54 16 30 44 -8 38 Z" fill="#ffd9c8" /></g>
      <g transform="translate(190 170) scale(-1 1)"><path d={KID} fill="url(#lrK)" stroke="#7d2718" strokeWidth={6} /><path d="M -44 0 C 0 -44 34 -40 48 -10 C 54 16 30 44 -8 38 Z" fill="#ffd9c8" /></g>
      <path d="M 400 640 L 400 868" stroke="#8f3220" strokeWidth={48} strokeLinecap="round" /><path d="M 400 640 L 400 868" stroke="#ffc9b4" strokeWidth={34} strokeLinecap="round" />
      <path d="M 400 640 C 470 636 500 668 492 706 C 482 748 440 756 400 756 C 360 756 318 748 308 706 C 300 668 330 636 400 640 Z" fill="url(#lrP)" stroke="#a8662c" strokeWidth={6} /><path d="M 400 640 L 400 756" stroke="#ffc9b4" strokeWidth={20} />
      <path d="M 400 474 C 486 474 520 520 508 564 C 494 612 432 626 414 652 L 386 652 C 368 626 306 612 292 564 C 280 520 314 474 400 474 Z" fill="url(#lrB)" stroke="#8f3220" strokeWidth={8} /><path d="M 322 556 C 318 526 342 502 376 496" fill="none" stroke="#ffffff" strokeWidth={8} strokeLinecap="round" opacity={0.7} />
      {seen.map((q, i) => {
        const a = PLACES[q.at], e = q.from < 0 ? 1 : go(q.from, 0.5), split = q.from < 0 ? 1 : INOUT(clamp((k - q.from - 0.04) / 0.2));
        const light = q.from < 0 ? mixN(glow, 0.35, go(0, 0.8)) : e * glow; // the places of the shot before grow dim
        const words = lines(q.t), side = a.end ? -1 : 1, edge = a.tx - side * 16;
        return (
          <g key={`${q.at}${i}`}>
            <circle cx={a.x} cy={a.y} r={(a.stone ?? 26) * 2.3} fill="url(#lrG)" opacity={light} />
            {a.stone ? Array.from({ length: 9 }, (_, j) => { const t = (j / 9) * Math.PI * 2 + 0.4, d = a.stone! * (j ? 0.52 : 0) * (1 + 0.62 * split), r = a.stone! * mixN(0.56, 0.24, split); return <circle key={j} cx={a.x + d * Math.cos(t)} cy={a.y + d * Math.sin(t)} r={r} fill="url(#lrS)" stroke="#6f5122" strokeWidth={2.5} opacity={e} />; }) : <circle cx={a.x} cy={a.y} r={mixN(6, 15, split)} fill="none" stroke="#1d7a3c" strokeWidth={7} opacity={e} />}
            {words.length && words[0] ? <g opacity={named(words.join(" "), e)}><path d={`M ${a.x + side * (a.stone ?? 26) * 1.25} ${a.y} L ${edge} ${a.ty}`} stroke={P.accent} strokeWidth={5} strokeLinecap="round" />{words.map((t, j) => <Tag key={j} t={tx(t)} x={a.tx} y={a.ty + 16 + j * 50 - (words.length - 1) * 25} end={a.end} o={1} c={P.ink} size={46} />)}</g> : null}
          </g>
        );
      })}
    </>
  );
};

// ------------------------------------------------------------------ the freed tissue in the bladder, wider than its way out; `take`: the remover at work
const BAG = "M 366 860 L 366 640 C 366 598 354 574 320 556 C 216 506 122 436 122 300 C 122 150 238 62 400 62 C 562 62 678 150 678 300 C 678 436 584 506 480 556 C 446 574 434 598 434 640 L 434 860";
const LUMP = "M -166 4 C -178 -58 -132 -110 -72 -112 C -40 -132 8 -126 28 -110 C 84 -128 150 -92 160 -38 C 186 6 164 66 116 86 C 92 122 26 128 -10 110 C -62 132 -126 112 -140 70 C -164 54 -172 28 -166 4 Z";
const LaserOut: React.FC<ArtProps> = ({ p, tx }) => {
  const { frame, k, P, go } = useBeat();
  const named = useNamed(), leave = useLeave();
  const L = p.labels ?? {}, at: number[] = p.at ?? [0.08, 0.5], take: number[] | undefined = p.take;
  const sink = take ? 1 : INOUT(go(at[1], 1.4)), size = take ? 0 : go(at[1] + 0.08, 0.6);
  // the remover comes up the same way and stops under the tissue; the tissue grows smaller on its tip
  const eat = take ? INOUT(clamp((k - take[0]) / (take[1] - take[0]))) : 0, left = mixN(1, 0.36, eat), tip = mixN(900, 536, take ? INOUT(go(0.02, 0.9)) : 0);
  const y = mixN(250, 416, sink) + Math.sin(frame / 24) * mixN(12, 3, sink) + 118 * (1 - left);
  const bar = (x: number, w: number, cy: number) => <g stroke={P.ink} strokeWidth={8} strokeLinecap="round"><line x1={x - w} y1={cy} x2={x + w} y2={cy} /><line x1={x - w} y1={cy - 17} x2={x - w} y2={cy + 17} /><line x1={x + w} y1={cy - 17} x2={x + w} y2={cy + 17} /></g>;
  return (
    <>
      <defs>
        <linearGradient id="loWater" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#e9f8ff" /><stop offset="1" stopColor="#a9dcf5" /></linearGradient>
        <radialGradient id="loLump" cx="0.38" cy="0.3" r="0.9"><stop offset="0" stopColor="#fff3d6" /><stop offset="0.6" stopColor="#f6cf87" /><stop offset="1" stopColor="#d99f52" /></radialGradient>
        <linearGradient id="loTube" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stopColor="#8b98a6" /><stop offset="0.35" stopColor="#f4f7fa" /><stop offset="1" stopColor="#7c8996" /></linearGradient>
        <clipPath id="loField"><rect x={-20} y={0} width={840} height={800} /></clipPath>
      </defs>
      <g clipPath="url(#loField)">
        <path d={BAG} fill="none" stroke="#8f3220" strokeWidth={44} strokeLinejoin="round" /><path d={BAG} fill="url(#loWater)" stroke="#ffc9b4" strokeWidth={30} strokeLinejoin="round" />
        {Array.from({ length: 9 }, (_, i) => { const t = ((random(`o${i}`) * 300 + frame * (0.5 + random(`q${i}`) * 0.5)) % 300); return <circle key={i} cx={200 + random(`p${i}`) * 400} cy={430 - t} r={5 + 6 * random(`s${i}`)} fill="#ffffff" opacity={0.7 * Math.sin((Math.PI * t) / 300)} />; })}
      </g>
      {take ? (
        <g clipPath="url(#loField)">
          <rect x={378} y={tip} width={44} height={420} rx={14} fill="url(#loTube)" stroke="#5a6775" strokeWidth={5} /><rect x={389} y={tip + 14} width={22} height={420} rx={9} fill="#eef9ff" />
          <g opacity={clamp((k - take[0]) / 0.05)}><Flow d={`M 400 ${tip + 26} L 400 830`} n={8} r={8} c="#eab765" speed={1.4} /></g>
        </g>
      ) : null}
      <g transform={`translate(400 ${y}) rotate(${mixN(-5, 3, sink) + 2 * Math.sin(frame / 31)}) scale(${left})`}>
        <path d={LUMP} fill="url(#loLump)" stroke="#a8662c" strokeWidth={6} strokeLinejoin="round" />
        <path d="M -108 -58 C -84 -84 -52 -88 -30 -82" fill="none" stroke="#ffffff" strokeWidth={9} strokeLinecap="round" opacity={0.75} /><path d="M 70 58 C 92 48 108 26 112 4" fill="none" stroke="#a8662c" strokeWidth={5} strokeLinecap="round" opacity={0.35} />
      </g>
      {lines(L.piece).map((t, i, all) => <Tag key={t} t={tx(t)} x={400} y={y - 8 + i * 52 - (all.length - 1) * 26 - 26 * size} mid o={named(t, go(at[0] + i * 0.03, 0.5))} c="#5a3210" size={46} />)}
      <g opacity={size * leave}>{bar(400, 150 * size, y + 62)}{bar(400, 22 * size, 730)}</g>
      {L.way ? <Tag t={tx(L.way)} x={480} y={746} o={named(L.way, size)} c={P.ink} size={50} /> : null}
      {L.tool ? <Tag t={tx(L.tool)} x={480} y={746} o={named(L.tool, go(0.12, 0.5))} c={P.ink} size={50} /> : null}
    </>
  );
};

export const ARTS_LASER: Record<string, React.FC<ArtProps>> = {
  laserCart: LaserCart, laserDepth: LaserDepth, laserBeat: LaserBeat, laserReach: LaserReach, laserOut: LaserOut,
};
