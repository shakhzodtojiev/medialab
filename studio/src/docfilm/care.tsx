/**
 * Patient-journey objects (HoLEP film, 2026-12-10), reusable for any treatment film:
 * icons      – 1-4 icon cards (tests, advice, normal after-effects, red-flag signs); tone gold / green / red
 * journey    – recovery road: markers with time ("1–3 КУН") + icon + label, lit up to `upto`
 * surgeryBed – patient asleep on the operating table under the lamp, monitor heartbeat, "no pain"
 * Icons live in ICON (24 line icons on a ±40 box) and are shared with clinic.tsx.
 */
import { useLogo } from "./script";
import React from "react";
import { staticFile } from "remotion";
import { clamp, useShot, useSpan } from "./kit";
import { BEARD, SKIN } from "./life";
import { H, Obj, Svg, T, W } from "./objects";
import { headFont, onInk } from "./theme";

const S = { fill: "none", strokeWidth: 7, strokeLinecap: "round", strokeLinejoin: "round" } as const;

/** Line icons drawn around (0,0) within ±40, in colour c. */
export const ICON: Record<string, (c: string) => React.ReactNode> = {
  scan: (c) => <g {...S} stroke={c}><rect x={-34} y={-30} width={68} height={50} rx={8} /><path d="M -18 0 q 18 -26 36 0" /><path d="M -10 34 h 20" /></g>,
  laser: (c) => <g {...S} stroke={c}><path d="M -36 24 L 20 -32" /><circle cx={26} cy={-36} r={8} fill={c} /><path d="M 30 -16 l 10 6 M 14 -46 l 6 -10" /></g>,
  bed: (c) => <g {...S} stroke={c}><path d="M -40 26 V -24 M -40 6 H 40 V 26" /><rect x={-30} y={-14} width={22} height={16} rx={6} /><path d="M -4 -6 H 34 V 6" /></g>,
  care: (c) => <path fill={c} d="M 0 30 C -50 -4 -30 -44 0 -20 C 30 -44 50 -4 0 30 Z" />,
  heart: (c) => <path fill={c} d="M 0 30 C -50 -4 -30 -44 0 -20 C 30 -44 50 -4 0 30 Z" />,
  lab: (c) => <g {...S} stroke={c}><path d="M -12 -36 v 26 l -24 40 h 72 l -24 -40 v -26" /><path d="M -18 -36 h 36" /><path d="M -22 14 h 44" /></g>,
  urine: (c) => <g {...S} stroke={c}><path d="M -24 -30 h 48 l -6 64 h -36 Z" /><path d="M -20 0 h 40" /><path d="M 0 -48 q 8 10 0 14 q -8 -4 0 -14 Z" fill={c} /></g>,
  blood: (c) => <g {...S} stroke={c}><path d="M 0 -38 C 18 -14 26 0 26 12 a 26 26 0 0 1 -52 0 C -26 0 -18 -14 0 -38 Z" fill={c} fillOpacity={0.25} /><path d="M -10 12 a 10 10 0 0 0 10 10" /></g>,
  drop: (c) => <path fill={c} d="M 0 -38 C 18 -14 26 0 26 12 a 26 26 0 0 1 -52 0 C -26 0 -18 -14 0 -38 Z" />,
  flow: (c) => <g {...S} stroke={c}><path d="M -36 -10 q 12 -14 24 0 t 24 0 t 24 0" /><path d="M -36 14 q 12 -14 24 0 t 24 0 t 24 0" /><path d="M 26 -24 l 12 14 l -12 14" /></g>,
  pill: (c) => <g {...S} stroke={c}><rect x={-36} y={-16} width={72} height={32} rx={16} transform="rotate(-35)" /><path d="M 0 -26 L 0 26" transform="rotate(-35)" /></g>,
  calendar: (c) => <g {...S} stroke={c}><rect x={-34} y={-28} width={68} height={60} rx={8} /><path d="M -34 -10 h 68 M -18 -38 v 16 M 18 -38 v 16" /><path d="M -16 10 h 8 M 4 10 h 8 M -16 22 h 8" /></g>,
  clock: (c) => <g {...S} stroke={c}><circle r={34} /><path d="M 0 -18 V 0 L 14 10" /></g>,
  water: (c) => <g {...S} stroke={c}><path d="M -24 -34 h 48 l -6 68 h -36 Z" /><path d="M -21 -4 q 10 -8 21 0 t 21 0" /></g>,
  weight: (c) => <g {...S} stroke={c}><path d="M -14 -22 a 14 12 0 0 1 28 0" /><path d="M -26 -16 h 52 l 8 46 h -68 Z" /></g>,
  noLift: (c) => <g {...S} stroke={c}><path d="M -10 -16 a 10 9 0 0 1 20 0" /><path d="M -18 -12 h 36 l 6 32 h -48 Z" /><circle r={40} /><path d="M -28 -28 L 28 28" /></g>,
  work: (c) => <g {...S} stroke={c}><rect x={-36} y={-18} width={72} height={48} rx={8} /><path d="M -12 -18 v -10 h 24 v 10 M -36 2 h 72" /></g>,
  walk: (c) => <g {...S} stroke={c}><circle cx={4} cy={-34} r={8} fill={c} /><path d="M 2 -22 L -4 6 L 14 34 M -4 6 L -18 34 M 0 -14 L -18 -2 M 2 -14 L 20 -4" /></g>,
  fire: (c) => <path fill={c} d="M 0 36 C -28 36 -32 10 -20 -6 C -16 4 -10 6 -8 2 C -12 -16 0 -30 6 -40 C 10 -24 30 -14 28 10 C 26 28 14 36 0 36 Z" />,
  wc: (c) => <g><rect x={-38} y={-26} width={76} height={52} rx={12} fill={c} /><text x={0} y={13} fontSize={34} fontWeight={900} textAnchor="middle" fill="#15110a" fontFamily="sans-serif">WC</text></g>,
  shield: (c) => <g {...S} stroke={c}><path d="M 0 -38 L 30 -26 V 2 C 30 20 16 32 0 38 C -16 32 -30 20 -30 2 V -26 Z" /><path d="M -12 0 l 9 9 l 16 -18" /></g>,
  family: (c) => <g {...S} stroke={c}><circle cx={-16} cy={-22} r={10} /><path d="M -32 30 v -18 a 16 16 0 0 1 32 0 v 18" /><circle cx={20} cy={-8} r={8} /><path d="M 8 30 v -10 a 12 12 0 0 1 24 0 v 10" /></g>,
  ok: (c) => <g {...S} stroke={c}><circle r={34} /><path d="M -14 0 l 10 10 l 18 -20" /></g>,
  thermo: (c) => <g {...S} stroke={c}><path d="M -8 14 V -30 a 8 8 0 0 1 16 0 V 14" /><circle cy={24} r={14} fill={c} /><path d="M 18 -26 h 12 M 18 -12 h 8 M 18 2 h 12" /></g>,
  ban: (c) => <g {...S} stroke={c}><circle r={34} /><path d="M -24 -24 L 24 24" /></g>,
  bolt: (c) => <path fill={c} d="M 6 -40 L -22 6 H -2 L -8 40 L 22 -8 H 2 Z" />,
  exercise: (c) => <g {...S} stroke={c}><circle cx={-22} cy={-20} r={9} fill={c} /><path d="M -14 -10 L 10 6 L 36 6 M 10 6 L 0 30 M -36 30 H 40" /></g>,
  catheter: (c) => <g {...S} stroke={c}><path d="M -30 -30 C 10 -30 -20 20 20 24" /><rect x={14} y={14} width={22} height={26} rx={6} /></g>,
  home: (c) => <g {...S} stroke={c}><path d="M -36 -2 L 0 -32 L 36 -2" /><path d="M -26 -10 V 30 H 26 V -10" /><path d="M -8 30 V 10 H 8 V 30" /></g>,
  stone: (c) => <path fill={c} d="M -30 -6 L -16 -30 L 12 -32 L 32 -10 L 26 20 L 0 32 L -26 22 Z" />,
  germ: (c) => <g stroke={c} strokeWidth={6} strokeLinecap="round">{Array.from({ length: 8 }, (_, i) => { const a = (i * Math.PI) / 4; return <line key={i} x1={Math.cos(a) * 22} y1={Math.sin(a) * 22} x2={Math.cos(a) * 38} y2={Math.sin(a) * 38} />; })}<circle r={22} fill={c} /></g>,
  mosque: (c) => <g {...S} stroke={c}><path d="M -26 30 V 0 a 26 24 0 0 1 52 0 V 30 Z" /><path d="M 0 -24 V -40 M -40 30 V -14 M 40 30 V -14 M -46 30 H 46" /><path d="M -8 30 v -14 a 8 8 0 0 1 16 0 v 14" /></g>,
  bus: (c) => <g {...S} stroke={c}><rect x={-34} y={-30} width={68} height={52} rx={10} /><path d="M -34 -4 h 68 M -20 22 v 10 M 20 22 v 10" /><circle cx={-18} cy={10} r={4} fill={c} /><circle cx={18} cy={10} r={4} fill={c} /></g>,
  money: (c) => <g {...S} stroke={c}><rect x={-38} y={-22} width={76} height={44} rx={8} /><circle r={12} /><path d="M -28 -12 v 0 M 28 12 v 0" /></g>,
  doctor: (c) => <g {...S} stroke={c}><circle cy={-22} r={12} /><path d="M -28 32 v -12 a 28 22 0 0 1 56 0 v 12" /><path d="M -10 4 q -6 14 6 18 q 10 0 8 -12" /></g>,
};

const toneOf = (P: Record<string, string>, tone?: string) =>
  tone === "red" ? { ring: P.red, icon: P.red, badge: "!" } : tone === "green" ? { ring: P.green, icon: P.green, badge: "✓" } : { ring: P.shine, icon: P.accent, badge: "" };

/** 1-4 icon cards. p.items [{icon, label ("|" = line break), at? (big gold text above the label)}], p.tone, p.banner */
const Icons: Obj = ({ p }) => {
  const { P, m, ts } = useShot();
  const span = useSpan();
  const items: { icon: string; label: string; at?: string }[] = p.items ?? [];
  const n = Math.max(1, items.length);
  const gap = n >= 4 ? 360 : n === 3 ? 440 : 520;
  const x0 = 800 - ((n - 1) * gap) / 2;
  const tone = toneOf(P, p.tone);
  const r = n >= 4 ? 92 : 112;
  const cy = p.banner ? 230 : 260;
  return (
    <Svg>
      {items.map((it, i) => {
        const t = span(0.04 + i * 0.12, 0.18 + i * 0.12);
        const x = x0 + i * gap;
        const pulse = p.tone === "red" ? 0.5 + 0.5 * Math.sin(ts * 5 + i) : 0;
        const lines = it.label.split("|");
        return (
          <g key={i} opacity={t} transform={`translate(${x} ${cy + (1 - t) * 30 + Math.sin(ts * 1.5 + i) * 3})`}>
            {p.tone === "red" ? <circle r={r + 16 + pulse * 10} fill="none" stroke={P.red} strokeWidth={4} opacity={0.25 + 0.35 * pulse} /> : null}
            <circle r={r + 10} fill={P.faint} />
            <circle r={r} fill={P.card} stroke={tone.ring} strokeWidth={7} />
            <g transform={`scale(${(r / 40) * 0.62})`}>{(ICON[it.icon] ?? ICON.ok)(tone.icon)}</g>
            {tone.badge ? (
              <g transform={`translate(${r * 0.72} ${-r * 0.72}) scale(${clamp(span(0.2 + i * 0.12, 0.3 + i * 0.12))})`}>
                <circle r={26} fill={tone.ring} />
                <text y={11} fontSize={32} fontWeight={900} textAnchor="middle" fill="#fff" fontFamily="sans-serif">{tone.badge}</text>
              </g>
            ) : null}
            {it.at ? <T x={0} y={r + 66} s={44} c={P.accent} f={headFont(m)} w={900}>{it.at}</T> : null}
            {lines.map((l, j) => (
              <T key={j} x={0} y={r + (it.at ? 112 : 70) + j * 40} s={n >= 4 ? 30 : 34} c={P.ink} f={headFont(m)} w={900}>{l}</T>
            ))}
          </g>
        );
      })}
      {p.banner ? (
        <g opacity={span(0.6, 0.72)}>
          <rect x={800 - 360} y={596} width={720} height={74} rx={37} fill={p.tone === "red" ? P.red : p.tone === "green" ? P.green : P.card} stroke={P.shine} strokeWidth={p.tone ? 0 : 5} />
          <T x={800} y={645} s={38} c={p.tone ? onInk(p.tone === "red" ? P.red : P.green) : P.ink} f={headFont(m)} w={900} ls={2}>{p.banner}</T>
        </g>
      ) : null}
    </Svg>
  );
};

/** Recovery road. p.items [{at, label ("|" breaks), icon}], p.upto (items lit), p.from (lit before this shot starts) */
const Journey: Obj = ({ p }) => {
  const { P, m, ts } = useShot();
  const span = useSpan();
  const items: { at: string; label: string; icon: string }[] = p.items ?? [];
  const n = items.length;
  const upto = Math.min(n, p.upto ?? n);
  const from = Math.min(upto, p.from ?? 0);
  const xA = 200, xB = 1400, y = 330;
  const xs = items.map((_, i) => (n === 1 ? 800 : xA + ((xB - xA) * i) / (n - 1)));
  const lit = (i: number) => (i < from ? 1 : i < upto ? span(0.1 + ((i - from) / Math.max(1, upto - from)) * 0.6, 0.22 + ((i - from) / Math.max(1, upto - from)) * 0.6) : 0);
  const prog = upto <= 1 ? 0 : (upto - 1) / (n - 1);
  const pFrom = from <= 1 ? 0 : (from - 1) / (n - 1);
  const lineT = pFrom + (prog - pFrom) * span(0.05, 0.8);
  return (
    <Svg>
      <line x1={xA} y1={y} x2={xB} y2={y} stroke={P.line} strokeWidth={8} strokeLinecap="round" opacity={0.35} />
      <line x1={xA} y1={y} x2={xA + (xB - xA) * lineT} y2={y} stroke={P.shine} strokeWidth={10} strokeLinecap="round" />
      {items.map((it, i) => {
        const t = lit(i);
        const on = t > 0.01;
        const cur = i === upto - 1;
        const lines = it.label.split("|");
        return (
          <g key={i} transform={`translate(${xs[i]} ${y})`}>
            {cur && on ? <circle r={92 + 6 * Math.sin(ts * 4)} fill="none" stroke={P.shine} strokeWidth={4} opacity={0.5 * t} /> : null}
            <circle r={76} fill={P.card} stroke={on ? P.shine : P.line} strokeWidth={on ? 7 : 4} opacity={0.45 + 0.55 * t} />
            <g transform="scale(1.2)" opacity={0.3 + 0.7 * t}>{(ICON[it.icon] ?? ICON.ok)(on ? P.accent : P.muted)}</g>
            <T x={0} y={-118} s={44} c={on ? P.accent : P.muted} f={headFont(m)} w={900} o={0.35 + 0.65 * t}>{it.at}</T>
            {lines.map((l, j) => (
              <T key={j} x={0} y={140 + j * 38} s={32} c={P.ink} f={headFont(m)} w={900} o={0.25 + 0.75 * t}>{l}</T>
            ))}
          </g>
        );
      })}
    </Svg>
  );
};

/** Patient asleep on the operating table: lamp glow, monitor heartbeat, Zzz, "no pain" chip (p.chip). */
const SurgeryBed: Obj = ({ p }) => {
  const { P, m, ts } = useShot();
  const span = useSpan();
  const beat = (x: number) => {
    const ph = (x / 60 + ts * 1.2) % 1;
    return ph > 0.42 && ph < 0.5 ? -60 * Math.sin(((ph - 0.42) / 0.08) * Math.PI) : ph > 0.5 && ph < 0.55 ? 22 * Math.sin(((ph - 0.5) / 0.05) * Math.PI) : 0;
  };
  const ecg = Array.from({ length: 61 }, (_, i) => `${i ? "L" : "M"} ${1060 + i * 4} ${190 + beat(i * 4)}`).join(" ");
  return (
    <Svg>
      <defs>
        <radialGradient id="sbLamp" cx="50%" cy="0%" r="80%">
          <stop offset="0" stopColor="#fff6d6" stopOpacity="0.95" />
          <stop offset="1" stopColor="#fff6d6" stopOpacity="0" />
        </radialGradient>
      </defs>
      {/* lamp + light cone */}
      <g opacity={span(0, 0.12)}>
        <path d="M 640 40 L 960 40 L 1120 480 L 480 480 Z" fill="url(#sbLamp)" opacity={0.55} />
        <rect x={700} y={10} width={200} height={42} rx={21} fill={P.metal} />
        <circle cx={760} cy={40} r={14} fill="#fffbe8" /><circle cx={800} cy={40} r={14} fill="#fffbe8" /><circle cx={840} cy={40} r={14} fill="#fffbe8" />
      </g>
      {/* table */}
      <rect x={430} y={470} width={740} height={34} rx={14} fill={P.metal} />
      <path d="M 780 504 L 760 640 M 820 504 L 840 640" stroke={P.metal} strokeWidth={18} />
      <rect x={700} y={632} width={200} height={20} rx={10} fill={P.line} />
      {/* patient under a green sheet */}
      <ellipse cx={560} cy={438} rx={60} ry={52} fill={SKIN} />
      <path d="M 512 450 Q 520 500 560 500 Q 600 500 606 452 Q 590 474 560 476 Q 530 474 512 450 Z" fill={BEARD} />
      <path d="M 540 398 q 10 -6 20 0 M 574 398 q 10 -6 20 0" stroke="#3a2a1e" strokeWidth={4} fill="none" strokeLinecap="round" />
      <rect x={528} y={420} width={70} height={40} rx={18} fill="#bfe6ff" opacity={0.85} stroke="#7fbfe6" strokeWidth={3} />
      <path d="M 598 440 C 640 440 660 400 700 380" stroke="#7fbfe6" strokeWidth={6} fill="none" />
      <path d="M 610 420 Q 640 392 760 400 Q 980 404 1150 420 L 1160 476 L 610 476 Z" fill="#2f9e8f" />
      <path d="M 640 430 Q 900 420 1140 432" stroke="#ffffff" strokeOpacity={0.25} strokeWidth={4} fill="none" />
      {/* Zzz */}
      {[0, 1, 2].map((i) => {
        const ph = (ts * 0.5 + i / 3) % 1;
        return (
          <text key={i} x={600 + ph * 70 + i * 6} y={370 - ph * 130} fontSize={30 + i * 8} fontWeight={900} fill={P.accent} opacity={(1 - ph) * span(0.1, 0.2)} fontFamily="sans-serif">z</text>
        );
      })}
      {/* monitor */}
      <g opacity={span(0.12, 0.24)}>
        <rect x={1040} y={110} width={280} height={170} rx={18} fill="#0b0f14" stroke={P.metal} strokeWidth={6} />
        <path d={ecg} stroke="#2ef29a" strokeWidth={5} fill="none" />
        <text x={1300} y={150} fontSize={34} fontWeight={800} textAnchor="end" fill="#2ef29a" fontFamily="monospace">72</text>
        <path d="M 1180 280 V 470" stroke={P.metal} strokeWidth={12} />
      </g>
      {/* chip */}
      <g opacity={span(0.45, 0.58)}>
        <rect x={340} y={560} width={400} height={70} rx={35} fill={P.card} stroke={P.shine} strokeWidth={5} />
        <circle cx={380} cy={595} r={22} fill={P.green} />
        <path d="M 369 595 l 8 8 l 15 -16" stroke="#fff" strokeWidth={6} fill="none" strokeLinecap="round" />
        <T x={555} y={607} s={32} c={P.ink} f={headFont(m)} w={900}>{p.chip ?? "ОҒРИҚ СЕЗИЛМАЙДИ"}</T>
      </g>
    </Svg>
  );
};

/** Map-like road scene: Navoiy pin and roads to far cities with km. p.mode "away" (roads draw, a car travels,
 *  worry), "home" (roads fade, Navoiy glows with the clinic logo). p.home {label, sub}, p.to [{label, km, x, y}] */
const Travel: Obj = ({ p }) => {
  const logo = useLogo();
  const { P, m, ts } = useShot();
  const span = useSpan();
  const home = p.mode === "home";
  const hx = p.home?.x ?? 380, hy = p.home?.y ?? 440;
  const to: { label: string; km: string; x: number; y: number }[] = p.to ?? [
    { label: "ТОШКЕНТ", km: "≈ 445 КМ", x: 1090, y: 230 },
    { label: "ФАРҒОНА", km: "≈ 625 КМ", x: 1400, y: 400 },
  ];
  const cyOf = (y: number) => Math.min(hy, y) - 150;
  const road = (x: number, y: number) => `M ${hx} ${hy} Q ${(hx + x) / 2} ${cyOf(y)} ${x} ${y}`;
  return (
    <Svg>
      <ellipse cx={880} cy={360} rx={700} ry={290} fill={P.faint} opacity={span(0, 0.12)} />
      {to.map((d, i) => {
        const draw = home ? 1 : span(0.08 + i * 0.12, 0.5 + i * 0.12);
        const fade = home ? 1 - 0.75 * span(0.15, 0.4) : 1;
        const mx = 0.25 * hx + 0.5 * ((hx + d.x) / 2) + 0.25 * d.x, my = 0.25 * hy + 0.5 * cyOf(d.y) + 0.25 * d.y - (i === 0 ? 46 : -46);
        const carT = home ? 0 : (ts * 0.18 + i * 0.4) % 1;
        return (
          <g key={d.label} opacity={fade}>
            <path d={road(d.x, d.y)} fill="none" stroke={P.line} strokeWidth={10} strokeLinecap="round" opacity={0.35} />
            <path d={road(d.x, d.y)} fill="none" stroke={home ? P.muted : P.red} strokeWidth={8} strokeLinecap="round"
              strokeDasharray="22 18" strokeDashoffset={-ts * 40} opacity={0.9 * draw} />
            {!home && draw > 0.98 ? (
              <g transform={`translate(${(1 - carT) ** 2 * hx + 2 * (1 - carT) * carT * mx + carT ** 2 * d.x} ${(1 - carT) ** 2 * hy + 2 * (1 - carT) * carT * cyOf(d.y) + carT ** 2 * d.y})`}>
                <circle r={30} fill={P.card} stroke={P.red} strokeWidth={4} /><g transform="scale(0.5)">{ICON.bus(P.red)}</g>
              </g>
            ) : null}
            <circle cx={d.x} cy={d.y} r={16} fill={home ? P.muted : P.red} opacity={draw} />
            <T x={d.x} y={d.y - 34} s={40} c={P.ink} f={headFont(m)} w={900} o={draw}>{d.label}</T>
            <g opacity={span(0.3 + i * 0.12, 0.42 + i * 0.12)}>
              <rect x={mx - 110} y={my - 40} width={220} height={60} rx={30} fill={home ? P.card : P.red} opacity={0.95} />
              <T x={mx} y={my + 2} s={34} c={home ? P.muted : onInk(P.red)} f={headFont(m)} w={900}>{d.km}</T>
            </g>
            {home ? (
              <path d={`M ${mx - 46} ${my - 44} L ${mx + 46} ${my + 34} M ${mx + 46} ${my - 44} L ${mx - 46} ${my + 34}`} stroke={P.red} strokeWidth={10} strokeLinecap="round" opacity={span(0.3, 0.45)} />
            ) : null}
          </g>
        );
      })}
      {/* home pin */}
      <g transform={`translate(${hx} ${hy})`}>
        {home ? <circle r={120 + 8 * Math.sin(ts * 3)} fill={P.glow} opacity={0.25 * span(0.35, 0.55)} /> : null}
        {home ? (
          <g opacity={span(0.35, 0.55)} transform={`scale(${0.6 + 0.4 * span(0.35, 0.55)})`}>
            <circle r={98} fill="#ffffff" stroke={P.shine} strokeWidth={10} />
            <image href={staticFile(logo)} x={-90} y={-90} width={180} height={180} />
          </g>
        ) : (
          <g>
            <circle r={26} fill={P.shine} />
            <circle r={10} fill={P.card} />
          </g>
        )}
        <T x={0} y={home ? 150 : 74} s={home ? 52 : 44} c={home ? P.accent : P.ink} f={headFont(m)} w={900}>{p.home?.label ?? "НАВОИЙ"}</T>
        {home && p.home?.sub !== null ? <T x={0} y={196} s={30} c={P.ink} f={headFont(m)} w={800} o={span(0.5, 0.6)}>{p.home?.sub ?? "ЯНГИ ЗАМОН УРОЛОГИЯ МАРКАЗИ"}</T> : null}
      </g>
    </Svg>
  );
};

void H; void W;

export const CARE_OBJECTS: Record<string, Obj> = {
  icons: Icons,
  journey: Journey,
  surgeryBed: SurgeryBed,
  travel: Travel,
};
