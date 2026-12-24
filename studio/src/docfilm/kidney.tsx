/**
 * Kidney-stone film objects (2026-12-19), made for this disease only (see CATALOG.md "Kidney stones"):
 * stoneBelt contents crystals kidneyZoom risks recur stoneLab sizeRuler diagnosis milestones evidence bodyRoutes
 * noIncision laserUnit durations years stentDays homeTime waterDay waterJars checkup sizeGuide clinicPlace
 */
import { useLogo } from "./script";
import React from "react";
import { Img, random, staticFile } from "remotion";
import { clamp, useShot, useSpan, usePopAt } from "./kit";
import { Obj, Svg, T, Text3D, fmt } from "./objects";
import { Stone } from "./stone";
import { Human, who } from "./kidney_people";
import { headFont, pal, onInk } from "./theme";


/* ------------------------------------------------------------------ shared bits */

export const useCard = () => {
  const { m, P } = useShot();
  return { fill: pal(m).card, stroke: P.shine, ink: P.ink };
};

export const Lines: React.FC<{ x: number; y: number; text: string; s: number; c: string; lh?: number; a?: "start" | "middle" | "end"; w?: number; o?: number }> = ({ x, y, text, s, c, lh = 1.18, a = "middle", w = 800, o = 1 }) => {
  const { m } = useShot();
  return (
    <g opacity={o}>
      {text.split("|").map((ln, i) => (
        <T key={i} x={x} y={y + i * s * lh} s={s} c={c} a={a} w={w} f={headFont(m)}>{ln}</T>
      ))}
    </g>
  );
};

export const Chip: React.FC<{ x: number; y: number; text: string; tone?: string; o?: number; s?: number; w?: number }> = ({ x, y, text, tone, o = 1, s = 28, w }) => {
  const { P, m } = useShot();
  const width = w ?? Math.max(200, text.length * s * 0.68 + 70);
  const fill = tone === "red" ? P.red : tone === "green" ? P.green : "#111";
  return (
    <g opacity={o} transform={`translate(${x} ${y})`}>
      <rect x={-width / 2} y={-s * 1.1} width={width} height={s * 2.1} rx={s * 1.05} fill={fill} stroke={P.shine} strokeWidth={tone ? 0 : 4} />
      <T x={0} y={s * 0.32} s={s} c={onInk(fill)} f={headFont(m)} w={900} ls={2}>{text}</T>
    </g>
  );
};

/** Kidney bean outline (left kidney shape, hilum on the right) centred at (x, y), half-size (rx, ry). */
export const beanPath = (x: number, y: number, rx: number, ry: number) =>
  `M ${x + rx * 0.35} ${y - ry * 0.55} C ${x + rx * 0.1} ${y - ry * 1.15} ${x - rx * 1.05} ${y - ry * 1.05} ${x - rx} ${y} ` +
  `C ${x - rx * 1.05} ${y + ry * 1.05} ${x + rx * 0.1} ${y + ry * 1.15} ${x + rx * 0.35} ${y + ry * 0.55} ` +
  `C ${x + rx * 0.62} ${y + ry * 0.25} ${x + rx * 0.62} ${y - ry * 0.25} ${x + rx * 0.35} ${y - ry * 0.55} Z`;

/** A branched (staghorn) stone. */
const Coral: React.FC<{ x: number; y: number; s: number; o?: number }> = ({ x, y, s, o = 1 }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`} opacity={o}>
    <path d="M -10 40 L -14 0 L -44 -24 L -36 -34 L -8 -14 L -6 -50 L 8 -50 L 8 -12 L 36 -36 L 44 -26 L 14 4 L 12 40 Z" fill="#e3b450" stroke="#7a4d12" strokeWidth={3} strokeLinejoin="round" />
    <circle cx={-2} cy={10} r={4} fill="#8a5a1a" opacity={0.7} />
    <circle cx={6} cy={-30} r={3} fill="#8a5a1a" opacity={0.7} />
  </g>
);

/* ------------------------------------------------------------------ stoneBelt */

/** p.pins [{label, x}] on the warm belt across the globe's curve; p.band (label of the belt) */
const StoneBelt: Obj = ({ p }) => {
  const { P, m, ts } = useShot();
  const span = useSpan();
  const cx = 800, cy = 1650, R = 1300;
  const a = span(0, 0.2);
  const band = span(0.15, 0.55);
  const arc = (r: number, a0: number, a1: number) => {
    const p0 = { x: cx + r * Math.sin(a0), y: cy - r * Math.cos(a0) };
    const p1 = { x: cx + r * Math.sin(a1), y: cy - r * Math.cos(a1) };
    return `M ${p0.x} ${p0.y} A ${r} ${r} 0 0 1 ${p1.x} ${p1.y}`;
  };
  const span0 = -0.62, span1 = -0.62 + 1.24 * band;
  const pins: { label: string; x: number; dy?: number }[] = p.pins ?? [{ label: "ЖАНУБИЙ ҚОЗОҒИСТОН", x: 0.28 }, { label: "НАВОИЙ", x: 0.55 }];
  return (
    <Svg>
      <g opacity={a}>
        <circle cx={cx} cy={cy} r={R} fill={m < 0.5 ? "#1f2b24" : "#e7dcc0"} />
        <circle cx={cx} cy={cy} r={R} fill="none" stroke={P.shine} strokeWidth={5} />
        {Array.from({ length: 7 }, (_, i) => (
          <path key={i} d={arc(R - 60 - i * 90, -0.7, 0.7)} fill="none" stroke={P.faint} strokeWidth={2} />
        ))}
      </g>
      <path d={arc(R - 150, span0, span1)} fill="none" stroke="#ff8a1e" strokeWidth={120} opacity={0.28 + 0.06 * Math.sin(ts * 2)} strokeLinecap="round" />
      <path d={arc(R - 150, span0, span1)} fill="none" stroke="#ffb02e" strokeWidth={44} opacity={0.55} strokeLinecap="round" />
      {Array.from({ length: 12 }, (_, i) => {
        const f = i / 11;
        if (f > band) return null;
        const ang = -0.6 + 1.2 * f;
        const r = R - 150 + (random(`belt${i}`) - 0.5) * 70;
        return <Stone key={i} x={cx + r * Math.sin(ang)} y={cy - r * Math.cos(ang)} r={9 + 5 * random(`bs${i}`)} seed={`b${i}`} />;
      })}
      {pins.map((pn, i) => {
        const o = span(0.5 + i * 0.12, 0.65 + i * 0.12);
        const ang = -0.62 + 1.24 * pn.x;
        const r = R - 150;
        const x = cx + r * Math.sin(ang), y = cy - r * Math.cos(ang);
        return (
          <g key={i} opacity={o}>
            <path d={`M ${x} ${y} l -18 -34 a 20 20 0 1 1 36 0 Z`} fill={P.red} transform={`translate(0 ${-6})`} />
            <circle cx={x} cy={y - 50} r={8} fill="#fff" />
            <T x={x} y={y - 92 + (pn.dy ?? 0)} s={34} c={P.ink} w={900} f={headFont(m)}>{pn.label}</T>
          </g>
        );
      })}
      <T x={800} y={660} s={32} c={P.muted} w={800} ls={3} f={headFont(m)} o={span(0.6, 0.75)}>{p.band ?? "ИССИҚ ИҚЛИМ — ТОШ КЎПРОҚ"}</T>
    </Svg>
  );
};

/* ------------------------------------------------------------------ contents */

/** p.items [{num, label}] stepping stones lit one after another */
const Contents: Obj = ({ p }) => {
  const { P, m } = useShot();
  const span = useSpan();
  const items: { num: string; label: string }[] = p.items ?? [];
  const n = items.length || 1;
  return (
    <Svg>
      <path d="M 150 470 Q 480 390 800 450 T 1450 430" fill="none" stroke={P.line} strokeWidth={6} strokeDasharray="4 18" strokeLinecap="round" opacity={span(0, 0.15)} />
      {items.map((it, i) => {
        const x = 230 + (1140 / Math.max(1, n - 1)) * i;
        const y = 440 + (i % 2 ? -20 : 10);
        const lit = span(0.1 + i * (0.7 / n), 0.22 + i * (0.7 / n));
        return (
          <g key={i} opacity={0.25 + 0.75 * lit}>
            <ellipse cx={x} cy={y + 50} rx={120} ry={22} fill={P.faint} />
            <g transform={`translate(${x} ${y}) scale(${0.85 + 0.15 * lit})`}>
              <Stone x={0} y={0} r={78} seed={`ct${i}`} />
              <T x={0} y={18} s={56} c="#3a2306" w={900} f={headFont(m)} halo={false}>{it.num}</T>
            </g>
            <Lines x={x} y={y + 130} text={it.label} s={32} c={P.ink} w={900} />
          </g>
        );
      })}
    </Svg>
  );
};

/* ------------------------------------------------------------------ crystals */

/** Urine in a beaker: water level falls, colour deepens, salt grains crowd and clump into crystals. p.chips[3] */
const Crystals: Obj = ({ p }) => {
  const { P, m, ts } = useShot();
  const span = useSpan();
  const t = span(0.05, 0.85);
  const bx = 560, top = 110, bottom = 600, half = 190;
  const level = top + 60 + (bottom - top - 60) * 0.42 * t;
  const col = t < 0.5 ? "#fff1a6" : "#f0b429";
  const chips: string[] = p.chips ?? ["СУВ КАМ", "СИЙДИК ҚУЮҚ", "КРИСТАЛЛ ЧЎКАДИ"];
  const n = 60;
  return (
    <Svg>
      <defs>
        <clipPath id="cr-clip"><path d={`M ${bx - half} ${level} L ${bx + half} ${level} L ${bx + half - 20} ${bottom} L ${bx - half + 20} ${bottom} Z`} /></clipPath>
      </defs>
      <g opacity={span(0, 0.12)}>
        <path d={`M ${bx - half} ${level} L ${bx + half} ${level} L ${bx + half - 20} ${bottom} L ${bx - half + 20} ${bottom} Z`} fill={col} opacity={0.55 + 0.3 * t} />
        <g clipPath="url(#cr-clip)">
          {Array.from({ length: n }, (_, i) => {
            const shown = i / n < 0.35 + 0.65 * t;
            if (!shown) return null;
            const fx = random(`cx${i}`), fy = random(`cy${i}`);
            const free = { x: bx - half + 40 + fx * (2 * half - 80), y: level + 20 + fy * (bottom - level - 40) + Math.sin(ts * 2 + i) * 6 };
            const ring = Math.sqrt(i / n);
            const clump = { x: bx + (random(`px${i}`) - 0.5) * 170 * (1.1 - ring * 0.5), y: bottom - 16 - ring * 70 * random(`py${i}`) };
            const c = clamp((t - 0.45) / 0.45);
            const x = free.x + (clump.x - free.x) * c, y = free.y + (clump.y - free.y) * c;
            return c > 0.6
              ? <path key={i} d={`M ${x} ${y - 13} L ${x + 9} ${y} L ${x} ${y + 13} L ${x - 9} ${y} Z`} fill="#fff8dc" stroke="#b07a10" strokeWidth={2} transform={`rotate(${random(`rt${i}`) * 60 - 30} ${x} ${y})`} />
              : <circle key={i} cx={x} cy={y} r={4} fill="#fffef5" stroke="#c99a2e" strokeWidth={1} />;
          })}
        </g>
        <path d={`M ${bx - half - 14} ${top} L ${bx - half} ${level} M ${bx - half} ${top + 30} L ${bx - half + 20} ${bottom} L ${bx + half - 20} ${bottom} L ${bx + half} ${top + 30}`} fill="none" stroke={m < 0.5 ? "#e9f4ff" : "#7d8fa3"} strokeWidth={8} strokeLinejoin="round" />
        <path d={`M ${bx + half} ${top + 30} L ${bx + half + 14} ${top}`} fill="none" stroke={m < 0.5 ? "#e9f4ff" : "#7d8fa3"} strokeWidth={8} strokeLinecap="round" />
        {[0, 1, 2, 3].map((k) => (
          <path key={k} d={`M ${bx + half - 30} ${top + 80 + k * 110} L ${bx + half - 8} ${top + 80 + k * 110}`} stroke={P.line} strokeWidth={4} />
        ))}
      </g>
      {chips.map((c, i) => {
        const on = span(0.1 + i * 0.27, 0.22 + i * 0.27);
        return (
          <g key={i} opacity={0.2 + 0.8 * on}>
            <circle cx={1010} cy={200 + i * 150} r={30} fill={on > 0.5 ? (i === 2 ? P.red : P.gold) : P.faint} />
            <T x={1010} y={212 + i * 150} s={32} c={onInk(i === 2 ? P.red : P.gold)} w={900} f={headFont(m)} halo={false}>{String(i + 1)}</T>
            <T x={1070} y={212 + i * 150} s={40} c={P.ink} a="start" w={900} f={headFont(m)}>{c}</T>
          </g>
        );
      })}
    </Svg>
  );
};

/* ------------------------------------------------------------------ kidneyZoom */

/** Cut kidney: crystals drift in and stick in the lower calyx, the stone grows; a months bar fills. p.label */
const KidneyZoom: Obj = ({ p }) => {
  const { P, m, ts } = useShot();
  const span = useSpan();
  const grow = span(0.15, 0.85);
  const kx = 700, ky = 340;
  const sx = 600, sy = 470;
  return (
    <Svg>
      <defs>
        <radialGradient id="kz-k" cx="40%" cy="35%" r="75%">
          <stop offset="0%" stopColor="#ff9f86" />
          <stop offset="100%" stopColor="#c8463a" />
        </radialGradient>
      </defs>
      <g opacity={span(0, 0.12)}>
        <path d={beanPath(kx, ky, 260, 270)} fill="url(#kz-k)" stroke={P.capsule} strokeWidth={8} />
        {/* calyces + pelvis */}
        <path d={`M ${kx + 120} ${ky} L ${kx + 40} ${ky} M ${kx + 40} ${ky} L ${kx - 80} ${ky - 150} M ${kx + 40} ${ky} L ${kx - 130} ${ky - 20} M ${kx + 40} ${ky} L ${kx - 100} ${ky + 130}`} stroke="#ffd9cf" strokeWidth={34} strokeLinecap="round" />
        <path d={`M ${kx + 140} ${ky} Q ${kx + 220} ${ky + 20} ${kx + 260} ${ky + 330}`} fill="none" stroke="#ffd9cf" strokeWidth={30} strokeLinecap="round" />
        {[[kx - 80, ky - 150], [kx - 130, ky - 20], [kx - 100, ky + 130]].map(([x, y], i) => (
          <circle key={i} cx={x} cy={y} r={34} fill="#ffe7df" />
        ))}
      </g>
      {Array.from({ length: 18 }, (_, i) => {
        const st = i / 18;
        const ph = clamp((grow - st * 0.8) / 0.2);
        if (ph <= 0) return null;
        const from = { x: kx + 40 + (random(`kz${i}`) - 0.5) * 200, y: ky + (random(`kzy${i}`) - 0.5) * 120 };
        const x = from.x + (sx - from.x) * ph, y = from.y + (sy - from.y) * ph;
        return ph < 1 ? <path key={i} d={`M ${x} ${y - 7} L ${x + 6} ${y} L ${x} ${y + 7} L ${x - 6} ${y} Z`} fill="#fff8dc" stroke="#b07a10" strokeWidth={1.5} /> : null;
      })}
      <Stone x={sx} y={sy} r={8 + 32 * grow} seed="kz" rot={0.2} />
      <circle cx={sx} cy={sy} r={(8 + 32 * grow) * 1.9} fill="#ffd56b" opacity={0.18 + 0.06 * Math.sin(ts * 4)} />
      {/* months */}
      <g opacity={span(0.1, 0.25)}>
        <T x={1260} y={250} s={36} c={P.ink} w={900} f={headFont(m)}>{p.label ?? "ОЙЛАР ДАВОМИДА"}</T>
        <rect x={1080} y={290} width={360} height={26} rx={13} fill={P.faint} />
        <rect x={1080} y={290} width={360 * grow} height={26} rx={13} fill={P.gold} />
        {[0, 1, 2, 3, 4, 5, 6].map((i) => (
          <circle key={i} cx={1080 + i * 60} cy={350} r={7} fill={grow * 6 >= i ? P.gold : P.faint} />
        ))}
      </g>
    </Svg>
  );
};

/* ------------------------------------------------------------------ risks */

const RiskArt: React.FC<{ k: string; t: number }> = ({ k, t }) => {
  const { P, ts } = useShot();
  if (k === "water")
    return (
      <g>
        <path d="M -40 -90 L 40 -90 L 46 80 Q 0 96 -46 80 Z" fill="rgba(140,210,255,0.25)" stroke="#7fb8e0" strokeWidth={6} />
        <rect x={-18} y={-118} width={36} height={28} rx={6} fill="#4a8fc4" />
        <path d={`M -42 ${70 - 30 * (1 - t)} L 42 ${70 - 30 * (1 - t)} L 44 80 Q 0 94 -44 80 Z`} fill="#4cc3ff" opacity={0.8} />
      </g>
    );
  if (k === "heat")
    return (
      <g transform={`rotate(${ts * 15})`}>
        {Array.from({ length: 10 }, (_, i) => <path key={i} d="M 0 -96 L 12 -74 L -12 -74 Z" fill="#ffb02e" transform={`rotate(${i * 36})`} />)}
        <circle r={62} fill="#ffc94a" />
      </g>
    );
  if (k === "weight")
    return (
      <g>
        <rect x={-90} y={20} width={180} height={50} rx={14} fill={P.metal} />
        <rect x={-70} y={-70} width={140} height={90} rx={18} fill="#ffffff" stroke={P.line} strokeWidth={4} />
        <path d="M -44 -20 A 44 44 0 0 1 44 -20" fill="none" stroke={P.line} strokeWidth={4} />
        <path d={`M 0 -20 L ${Math.cos(Math.PI * (1.2 - 0.6 * t)) * 40} ${-20 - Math.sin(Math.PI * (1.2 - 0.6 * t)) * -40 * -1}`} stroke={P.red} strokeWidth={5} strokeLinecap="round" />
      </g>
    );
  // sugar: glucose meter with a drop
  return (
    <g>
      <rect x={-56} y={-90} width={112} height={170} rx={22} fill="#2d3340" />
      <rect x={-40} y={-70} width={80} height={60} rx={8} fill="#c9f2d8" />
      <text x={0} y={-28} textAnchor="middle" fontSize={34} fontWeight={800} fill="#14532d" fontFamily="monospace">{Math.round(6 + 6 * t)}</text>
      <path d="M 0 20 Q 18 44 0 58 Q -18 44 0 20 Z" fill="#ff4d5e" />
    </g>
  );
};

/** p.items [{k: water | heat | weight | sugar, label}] */
const Risks: Obj = ({ p }) => {
  const { P, m } = useShot();
  const span = useSpan();
  const card = useCard();
  const items: { k: string; label: string }[] = p.items ?? [];
  const n = items.length || 1;
  const gap = 1300 / n;
  return (
    <Svg>
      {items.map((it, i) => {
        const a = span(0.05 + i * 0.16, 0.2 + i * 0.16);
        const x = 150 + gap * (i + 0.5);
        return (
          <g key={i} opacity={a} transform={`translate(0 ${(1 - a) * 24})`}>
            <rect x={x - 140} y={140} width={280} height={300} rx={36} fill={card.fill} stroke={P.red} strokeWidth={5} />
            <g transform={`translate(${x} 290)`}><RiskArt k={it.k} t={span(0.1 + i * 0.16, 0.5 + i * 0.16)} /></g>
            <Lines x={x} y={510} text={it.label} s={34} c={P.ink} w={900} />
          </g>
        );
      })}
    </Svg>
  );
};

/* ------------------------------------------------------------------ recur */

/** p.points [{at, v}] along a years axis (first = 0); p.hiColor */
const Recur: Obj = ({ p }) => {
  const { P, m } = useShot();
  const span = useSpan();
  const pts: { at: string; v: number }[] = p.points ?? [{ at: "0", v: 0 }, { at: "5 ЙИЛ", v: 20 }, { at: "10 ЙИЛ", v: 31 }];
  const x0 = 220, x1 = 1380, y = 520;
  const draw = span(0.05, 0.6);
  return (
    <Svg>
      <path d={`M ${x0} ${y} L ${x0 + (x1 - x0) * draw} ${y}`} stroke={P.line} strokeWidth={8} strokeLinecap="round" />
      {pts.map((pt, i) => {
        const f = i / (pts.length - 1);
        const x = x0 + (x1 - x0) * f;
        const a = span(0.05 + f * 0.55, 0.15 + f * 0.55);
        const big = pt.v > 0;
        return (
          <g key={i} opacity={a}>
            <circle cx={x} cy={y} r={14} fill={big ? P.red : P.gold} />
            <T x={x} y={y + 62} s={34} c={P.ink} w={900} f={headFont(m)}>{pt.at}</T>
            {big ? (
              <g>
                <Stone x={x} y={y - 70} r={16 + pt.v * 0.8} seed={`rc${i}`} />
                <Text3D x={x} y={y - 150 - pt.v * 0.8} s={110} f={headFont(m)}>{`${Math.round(pt.v * a)}%`}</Text3D>
              </g>
            ) : (
              <T x={x} y={y - 40} s={30} c={P.muted} w={800} f={headFont(m)}>ТОШ ОЛИНДИ</T>
            )}
          </g>
        );
      })}
      <T x={800} y={660} s={30} c={P.muted} w={800} ls={2} f={headFont(m)} o={span(0.7, 0.85)}>{p.note ?? "ТОШ ҚАЙТА ПАЙДО БЎЛАДИ"}</T>
    </Svg>
  );
};

/* ------------------------------------------------------------------ stoneLab */

/** stone -> lab analyser -> composition report. p.labels[3] */
const StoneLab: Obj = ({ p }) => {
  const { P, m, ts } = useShot();
  const span = useSpan();
  const card = useCard();
  const labels: string[] = p.labels ?? ["ОЛИНГАН ТОШ", "РЕСПУБЛИКА|ЛАБОРАТОРИЯСИ", "ТАРКИБИ|АНИҚЛАНАДИ"];
  const s1 = span(0.05, 0.2), s2 = span(0.3, 0.45), s3 = span(0.55, 0.7);
  return (
    <Svg>
      <g opacity={s1}>
        <ellipse cx={300} cy={380} rx={130} ry={40} fill={P.faint} />
        <ellipse cx={300} cy={360} rx={140} ry={44} fill={card.fill} stroke={card.stroke} strokeWidth={4} />
        <Stone x={300} y={330} r={46} seed="lab" />
        <Lines x={300} y={510} text={labels[0]} s={32} c={P.ink} w={900} />
      </g>
      <path d="M 470 330 L 600 330" stroke={P.line} strokeWidth={6} strokeDasharray="6 12" strokeLinecap="round" opacity={s2} />
      <g opacity={s2}>
        <rect x={650} y={170} width={300} height={260} rx={26} fill={card.fill} stroke={card.stroke} strokeWidth={4} />
        <rect x={680} y={200} width={240} height={110} rx={12} fill="#0b0d10" />
        {Array.from({ length: 24 }, (_, i) => {
          const h = 10 + 70 * Math.abs(Math.sin(i * 1.7 + ts * 2)) * (0.4 + 0.6 * random(`sp${i}`));
          return <rect key={i} x={690 + i * 9.5} y={300 - h} width={6} height={h} fill={i % 5 === 0 ? "#ffd56b" : "#3fd0ff"} />;
        })}
        <circle cx={720} cy={380} r={16} fill={P.green} opacity={0.6 + 0.4 * Math.sin(ts * 5)} />
        <rect x={760} y={370} width={160} height={20} rx={10} fill={P.faint} />
        <Lines x={800} y={510} text={labels[1]} s={32} c={P.ink} w={900} />
      </g>
      <path d="M 1000 330 L 1130 330" stroke={P.line} strokeWidth={6} strokeDasharray="6 12" strokeLinecap="round" opacity={s3} />
      <g opacity={s3}>
        <rect x={1170} y={150} width={260} height={300} rx={18} fill={card.fill} stroke={card.stroke} strokeWidth={4} />
        {[0, 1, 2, 3].map((i) => (
          <g key={i}>
            <rect x={1200} y={200 + i * 50} width={120} height={14} rx={7} fill={P.faint} />
            <rect x={1340} y={196 + i * 50} width={60 * span(0.6 + i * 0.05, 0.8 + i * 0.05)} height={22} rx={11} fill={i === 0 ? P.gold : P.line} />
          </g>
        ))}
        <circle cx={1400} cy={420} r={26} fill={P.green} />
        <path d="M 1388 420 l 8 9 l 16 -18" stroke="#fff" strokeWidth={6} fill="none" strokeLinecap="round" strokeLinejoin="round" />
        <Lines x={1300} y={510} text={labels[2]} s={32} c={P.ink} w={900} />
      </g>
    </Svg>
  );
};

/* ------------------------------------------------------------------ sizeRuler */

/** p.items [{mm, label, v}], p.hi [indices], p.hiColor "red", p.note */
const SizeRuler: Obj = ({ p }) => {
  const { P, m } = useShot();
  const span = useSpan();
  const items: { mm: number; label: string; v: number }[] = p.items ?? [];
  const hi: number[] = p.hi ?? [];
  const n = items.length || 1;
  const gap = 1300 / n;
  return (
    <Svg>
      {/* ruler */}
      <g opacity={span(0, 0.12)}>
        <rect x={140} y={560} width={1320} height={56} rx={10} fill={m < 0.5 ? "#2a2116" : "#f6e7c3"} stroke={P.line} strokeWidth={3} />
        {Array.from({ length: 67 }, (_, i) => (
          <path key={i} d={`M ${160 + i * 19.4} 560 L ${160 + i * 19.4} ${560 + (i % 5 === 0 ? 30 : 16)}`} stroke={P.line} strokeWidth={3} />
        ))}
      </g>
      {items.map((it, i) => {
        const x = 150 + gap * (i + 0.5);
        const a = span(0.05 + i * 0.08, 0.18 + i * 0.08);
        const on = hi.includes(i);
        const col = on ? (p.hiColor === "red" ? P.red : P.green) : P.line;
        const fill = span(0.25 + i * 0.08, 0.6 + i * 0.08);
        const R = 74;
        const ang = (it.v / 100) * fill * Math.PI * 2;
        const ex = x + R * Math.sin(ang), ey = 250 - R * Math.cos(ang);
        return (
          <g key={i} opacity={a * (hi.length && !on ? 0.55 : 1)}>
            <circle cx={x} cy={250} r={R} fill="none" stroke={P.faint} strokeWidth={18} />
            {fill > 0 ? <path d={`M ${x} ${250 - R} A ${R} ${R} 0 ${ang > Math.PI ? 1 : 0} 1 ${ex} ${ey}`} fill="none" stroke={col} strokeWidth={18} strokeLinecap="round" /> : null}
            <T x={x} y={266} s={42} c={on ? col : P.ink} w={900} f={headFont(m)}>{`${Math.round(it.v * fill)}%`}</T>
            <Stone x={x} y={460} r={it.mm * 8} seed={`sz${i}`} />
            <T x={x} y={545} s={30} c={P.ink} w={900} f={headFont(m)}>{it.label}</T>
          </g>
        );
      })}
      {p.note ? <T x={800} y={672} s={30} c={P.muted} w={800} ls={2} f={headFont(m)} o={span(0.5, 0.65)}>{p.note}</T> : null}
    </Svg>
  );
};

/* ------------------------------------------------------------------ diagnosis */

const DiagArt: React.FC<{ k: string; t: number }> = ({ k, t }) => {
  const { P, ts } = useShot();
  if (k === "talk") return <Human x={0} y={120} s={0.75} w={who("malika")} pose="flank" mood="worry" ph={ts} />;
  if (k === "us")
    return (
      <g>
        <path d="M 0 -80 L -90 60 Q 0 96 90 60 Z" fill="#1d2228" />
        <ellipse cx={0} cy={10} rx={50 * t} ry={28 * t} fill="none" stroke="#c9cdd2" strokeWidth={4} />
        <circle cx={8} cy={14} r={8} fill="#fff" opacity={t} />
        <rect x={-22} y={-118} width={44} height={46} rx={14} fill={P.metal} />
      </g>
    );
  if (k === "lab")
    return (
      <g>
        {[-40, 0, 40].map((x, i) => (
          <g key={i}>
            <rect x={x - 13} y={-80} width={26} height={130} rx={13} fill="rgba(255,255,255,0.6)" stroke={P.line} strokeWidth={3} />
            <rect x={x - 11} y={50 - 80 * t * (0.6 + 0.2 * i)} width={22} height={80 * t * (0.6 + 0.2 * i)} rx={10} fill={i === 1 ? "#ff4d5e" : "#f0c94a"} />
          </g>
        ))}
      </g>
    );
  // ct ring
  return (
    <g>
      <circle r={80} fill="none" stroke={P.metal} strokeWidth={28} />
      <circle r={80} fill="none" stroke="#3fd0ff" strokeWidth={6} strokeDasharray="40 460" transform={`rotate(${ts * 120})`} />
      <rect x={-110} y={50} width={220} height={22} rx={10} fill={P.line} />
    </g>
  );
};

/** p.items [{k: talk | us | lab | ct, label}] */
const Diagnosis: Obj = ({ p }) => {
  const { P } = useShot();
  const span = useSpan();
  const card = useCard();
  const items: { k: string; label: string }[] = p.items ?? [];
  const n = items.length || 1;
  const gap = 1360 / n;
  return (
    <Svg>
      {items.map((it, i) => {
        const a = span(0.05 + i * 0.17, 0.2 + i * 0.17);
        const x = 120 + gap * (i + 0.5);
        return (
          <g key={i} opacity={a} transform={`translate(0 ${(1 - a) * 24})`}>
            <rect x={x - 145} y={110} width={290} height={330} rx={34} fill={card.fill} stroke={card.stroke} strokeWidth={4} />
            <circle cx={x - 110} cy={145} r={22} fill={P.gold} />
            <T x={x - 110} y={155} s={26} c={onInk(P.gold)} w={900} halo={false}>{String(i + 1)}</T>
            <g transform={`translate(${x} 280)`}><DiagArt k={it.k} t={span(0.1 + i * 0.17, 0.45 + i * 0.17)} /></g>
            <Lines x={x} y={510} text={it.label} s={34} c={P.ink} w={900} />
          </g>
        );
      })}
    </Svg>
  );
};

/* ------------------------------------------------------------------ milestones */

const MileArt: React.FC<{ k: string; t: number }> = ({ k, t }) => {
  const { P, ts } = useShot();
  const kidney = <path d={beanPath(10, 10, 62, 70)} fill="#e07a63" stroke="#ffb89e" strokeWidth={4} />;
  if (k === "skin")
    return (
      <g>
        {kidney}
        <Stone x={0} y={30} r={18} seed="m1" />
        <path d="M -110 -80 Q -60 -60 -20 -40" stroke={P.line} strokeWidth={4} strokeDasharray="6 6" fill="none" />
        <path d={`M -120 -100 L ${-120 + 100 * t} ${-100 + 120 * t}`} stroke={P.metal} strokeWidth={10} strokeLinecap="round" />
      </g>
    );
  if (k === "wave")
    return (
      <g>
        {kidney}
        <Stone x={0} y={30} r={18 * (1 - 0.5 * t)} seed="m2" />
        {[0, 1, 2].map((i) => {
          const ph = (ts * 0.8 + i / 3) % 1;
          const r = 120 - ph * 100;
          return <path key={i} d={`M ${-r * 0.8} ${30 + r * 0.6} A ${r} ${r} 0 0 1 ${r * 0.8} ${30 + r * 0.6}`} fill="none" stroke="#3fd0ff" strokeWidth={5} opacity={1 - ph} transform="rotate(180 0 30)" />;
        })}
      </g>
    );
  return (
    <g>
      {kidney}
      <Stone x={0} y={30} r={18 * (1 - 0.6 * t)} seed="m3" />
      <path d="M 100 110 Q 60 70 14 38" stroke="#e9eef3" strokeWidth={8} fill="none" strokeLinecap="round" />
      <circle cx={14} cy={38} r={10 + 6 * Math.abs(Math.sin(ts * 14))} fill="#fff3c4" opacity={0.9} />
    </g>
  );
};

/** p.items [{year, place, k: skin | wave | laser}], p.active (index lit now); p.sweep: each item lights in turn
 *  across the shot (one shot for the whole history) */
const Milestones: Obj = ({ p }) => {
  const { P, m, k } = useShot();
  const span = useSpan();
  const card = useCard();
  const items: { year: string; place: string; k: string }[] = p.items ?? [];
  const n = items.length;
  const seg = (kk: number) => Math.min(n - 1, Math.max(0, Math.floor(((kk - 0.06) / 0.84) * n)));
  const act: number = p.sweep ? seg(k) : p.active ?? n - 1;
  const t0 = p.sweep ? 0.06 + (0.84 * act) / n : 0.08;
  const popSweep = usePopAt(t0);
  const popFixed = usePopAt(0.08);
  const pop = p.sweep ? popSweep : popFixed;
  return (
    <Svg>
      <path d="M 200 330 L 1400 330" stroke={P.line} strokeWidth={6} strokeDasharray="2 16" strokeLinecap="round" />
      {items.map((it, i) => {
        const x = 330 + i * 470;
        const on = i === act, past = i < act;
        const sc = on ? 0.85 + 0.2 * Math.min(1.05, pop) : 0.8;
        const o = on ? 1 : past ? 0.55 : 0.22;
        return (
          <g key={i} opacity={o}>
            <g transform={`translate(${x} 300) scale(${sc})`}>
              <circle r={160} fill={card.fill} stroke={on ? P.shine : P.line} strokeWidth={on ? 8 : 4} />
              <g opacity={on || past ? 1 : 0.4}><MileArt k={it.k} t={on ? (p.sweep ? span(t0 + 0.02, t0 + 0.84 / n - 0.02) : span(0.2, 0.8)) : past ? 1 : 0} /></g>
            </g>
            <T x={x} y={545} s={on ? 64 : 48} c={on ? P.gold : P.ink} w={900} f={headFont(m)}>{it.year}</T>
            <T x={x} y={600} s={30} c={P.muted} w={800} ls={2} f={headFont(m)}>{it.place}</T>
          </g>
        );
      })}
    </Svg>
  );
};

/* ------------------------------------------------------------------ evidence */

/** p.trials (31), p.patients (3361), p.bars [{label, v, hi}], p.note */
const Evidence: Obj = ({ p }) => {
  const { P, m } = useShot();
  const span = useSpan();
  const card = useCard();
  const trials: number = p.trials ?? 31;
  const pats: number = p.patients ?? 3361;
  const bars: { label: string; v: number; hi?: boolean }[] = p.bars ?? [];
  const c = span(0.15, 0.5);
  return (
    <Svg>
      {Array.from({ length: trials }, (_, i) => {
        const a = span(0.02 + i * 0.008, 0.06 + i * 0.008);
        const x = 130 + (i % 8) * 50, y = 150 + Math.floor(i / 8) * 70;
        return (
          <g key={i} opacity={a}>
            <rect x={x} y={y} width={40} height={54} rx={5} fill={card.fill} stroke={P.line} strokeWidth={2.5} />
            <path d={`M ${x + 8} ${y + 14} h 24 M ${x + 8} ${y + 26} h 24 M ${x + 8} ${y + 38} h 16`} stroke={P.line} strokeWidth={2.5} />
          </g>
        );
      })}
      <T x={320} y={490} s={40} c={P.ink} w={900} f={headFont(m)} o={span(0.2, 0.3)}>{`${trials} СИНОВ`}</T>
      <g opacity={span(0.15, 0.3)}>
        <Text3D x={800} y={380} s={130} f={headFont(m)}>{fmt(pats * c)}</Text3D>
        <T x={800} y={450} s={40} c={P.ink} w={900} f={headFont(m)}>БЕМОР</T>
      </g>
      <g opacity={span(0.45, 0.6)}>
        <T x={1290} y={170} s={30} c={P.muted} w={800} ls={2} f={headFont(m)}>{p.note ?? "3 ОЙДА ТОШСИЗ"}</T>
        {bars.map((b, i) => {
          const g = span(0.5 + i * 0.1, 0.8 + i * 0.1);
          const h = 260 * b.v * g;
          const x = 1200 + i * 180;
          return (
            <g key={i}>
              <rect x={x - 55} y={470 - h} width={110} height={h} rx={14} fill={b.hi ? P.green : P.line} />
              <Lines x={x} y={515} text={b.label} s={28} c={P.ink} w={900} />
            </g>
          );
        })}
      </g>
    </Svg>
  );
};

/* ------------------------------------------------------------------ bodyRoutes */

/** Body outline with the urinary tract; route A up the urinary tract (no cut), route B through a small opening.
 *  p.items [labelA, labelB] */
const BodyRoutes: Obj = ({ p }) => {
  const { P, m } = useShot();
  const span = useSpan();
  const labels: string[] = p.items ?? ["СИЙДИК ЙЎЛИ|ОРҚАЛИ", "ТЕРИДАГИ|КИЧИК ТЕШИК"];
  const a = span(0, 0.15), r1 = span(0.15, 0.5), r2 = span(0.5, 0.85);
  const body = "M 600 60 Q 640 30 680 60 Q 700 100 690 130 L 760 160 Q 800 180 800 240 L 790 470 Q 780 560 760 640 L 520 640 Q 500 560 490 470 L 480 240 Q 480 180 520 160 L 590 130 Q 580 100 600 60 Z";
  const upRoute = `M 640 640 L 640 560 Q 640 520 600 500 L 575 380 Q 565 330 585 300`;
  return (
    <Svg>
      <g opacity={a}>
        <path d={body} fill={m < 0.5 ? "rgba(255,226,170,0.08)" : "rgba(90,60,10,0.06)"} stroke={P.line} strokeWidth={4} />
        <path d={beanPath(585, 300, 42, 56)} fill="#e07a63" stroke="#ffb89e" strokeWidth={3} />
        <path d={beanPath(695, 300, 42, 56)} fill="#e07a63" stroke="#ffb89e" strokeWidth={3} transform="translate(1390 0) scale(-1 1)" />
        <path d="M 600 330 L 625 500 M 680 330 L 655 500" stroke="#ffb89e" strokeWidth={8} />
        <ellipse cx={640} cy={530} rx={56} ry={36} fill="#f0a08e" />
        <Stone x={585} y={305} r={14} seed="br" />
      </g>
      <path d={upRoute} fill="none" stroke={P.green} strokeWidth={10} strokeLinecap="round" strokeDasharray={`${r1 * 600} 1000`} />
      <path d={`M 470 320 L ${470 + 100 * r2} ${320 - 10 * r2}`} stroke={P.gold} strokeWidth={10} strokeLinecap="round" opacity={r2 > 0 ? 1 : 0} />
      {r2 > 0 ? <circle cx={482} cy={318} r={8} fill={P.gold} /> : null}
      <g opacity={span(0.3, 0.45)}>
        <circle cx={980} cy={250} r={26} fill={P.green} />
        <Lines x={1030} y={240} text={labels[0]} s={40} c={P.ink} a="start" w={900} />
      </g>
      <g opacity={span(0.65, 0.8)}>
        <circle cx={980} cy={460} r={26} fill={P.gold} />
        <Lines x={1030} y={450} text={labels[1]} s={40} c={P.ink} a="start" w={900} />
      </g>
    </Svg>
  );
};

/* ------------------------------------------------------------------ noIncision */

/** Back of the body, flank glowing green, check marks; p.chips[] */
const NoIncision: Obj = ({ p }) => {
  const { P, ts } = useShot();
  const span = useSpan();
  const chips: string[] = p.chips ?? [];
  const g = span(0.15, 0.4);
  return (
    <Svg>
      <g opacity={span(0, 0.15)}>
        <Human x={480} y={690} s={1.6} w={who(p.who, "dilnoza")} mood="smile" ph={ts} />
        <ellipse cx={480} cy={420} rx={120} ry={150} fill={P.green} opacity={0.16 * g + 0.05 * Math.sin(ts * 3) * g} />
        <path d="M 420 420 l 30 32 l 60 -66" stroke={P.green} strokeWidth={14} fill="none" strokeLinecap="round" strokeLinejoin="round" strokeDasharray={`${g * 160} 200`} />
      </g>
      {chips.map((c, i) => <Chip key={i} x={1120} y={210 + i * 130} text={c} tone="green" s={34} o={span(0.3 + i * 0.15, 0.45 + i * 0.15)} />)}
    </Svg>
  );
};

/* ------------------------------------------------------------------ laserUnit */

/** Laser console + fibre; the tip flashes and breaks a stone. p.power [readouts], p.name */
const LaserUnit: Obj = ({ p }) => {
  const { P, m, ts } = useShot();
  const span = useSpan();
  const power: string[] = p.power ?? ["80 Вт", "100 Вт"];
  const f = span(0.2, 0.5);
  const br = span(0.55, 0.9);
  const flash = Math.abs(Math.sin(ts * 16));
  return (
    <Svg>
      <g opacity={span(0, 0.15)}>
        <rect x={240} y={140} width={480} height={430} rx={30} fill={m < 0.5 ? "#e9e6df" : "#ffffff"} stroke={P.shine} strokeWidth={5} />
        <rect x={280} y={180} width={400} height={170} rx={16} fill="#0b0d10" />
        <text x={480} y={250} textAnchor="middle" fontSize={44} fontWeight={800} fill="#ffd56b" fontFamily="monospace">{p.name ?? "Ho:YAG"}</text>
        {power.map((pw, i) => (
          <text key={i} x={360 + i * 220} y={320} textAnchor="middle" fontSize={34} fontWeight={800} fill="#3fd0ff" fontFamily="monospace">{pw}</text>
        ))}
        <circle cx={340} cy={450} r={44} fill="#2d3340" />
        <path d={`M 340 450 L ${340 + 34 * Math.cos(-2.4 + 1.6 * f)} ${450 + 34 * Math.sin(-2.4 + 1.6 * f)}`} stroke="#ffd56b" strokeWidth={6} strokeLinecap="round" />
        <rect x={430} y={420} width={240} height={26} rx={13} fill={P.faint} />
        <rect x={430} y={470} width={240} height={26} rx={13} fill={P.faint} />
        <circle cx={680} cy={530} r={14} fill={P.green} opacity={0.6 + 0.4 * Math.sin(ts * 4)} />
      </g>
      <path d="M 720 470 C 900 560 950 300 1180 380" fill="none" stroke="#e9eef3" strokeWidth={9} strokeDasharray={`${f * 700} 1000`} strokeLinecap="round" />
      <path d="M 720 470 C 900 560 950 300 1180 380" fill="none" stroke="#3fd0ff" strokeWidth={3} strokeDasharray={`${f * 700} 1000`} opacity={0.7} />
      {f > 0.95 ? (
        <g>
          <circle cx={1185} cy={382} r={18 + 18 * flash} fill="#fff3c4" opacity={0.9 * (br > 0 && br < 1 ? 1 : 0.4)} />
          <Stone x={1290} y={380} r={60 * (1 - 0.7 * br)} seed="lu" />
          {Array.from({ length: 10 }, (_, i) => {
            const a = (i / 10) * Math.PI * 2;
            const d = 30 + br * 90;
            return br > 0 ? <Stone key={i} x={1290 + Math.cos(a) * d} y={380 + Math.sin(a) * d} r={8 + 4 * random(`lf${i}`)} seed={`lf${i}`} o={1 - br * 0.4} /> : null;
          })}
        </g>
      ) : null}
    </Svg>
  );
};

/* ------------------------------------------------------------------ durations */

/** p.items [{t, label, size: small | coral}] stopwatches with the stone beside */
const Durations: Obj = ({ p }) => {
  const { P, m, ts } = useShot();
  const span = useSpan();
  const card = useCard();
  const items: { t: string; label: string; size: string }[] = p.items ?? [];
  const n = items.length || 1;
  return (
    <Svg>
      {items.map((it, i) => {
        const x = n === 1 ? 800 : 440 + i * 720;
        const a = span(0.05 + i * 0.3, 0.2 + i * 0.3);
        const sw = span(0.1 + i * 0.3, 0.7 + i * 0.3);
        const ang = sw * (it.size === "coral" ? 4 : 1.2) * Math.PI * 2;
        return (
          <g key={i} opacity={a}>
            <circle cx={x - 110} cy={300} r={130} fill={card.fill} stroke={P.shine} strokeWidth={6} />
            <rect x={x - 130} y={150} width={40} height={24} rx={6} fill={P.line} />
            {Array.from({ length: 12 }, (_, k) => (
              <path key={k} d={`M ${x - 110 + 108 * Math.sin((k / 12) * Math.PI * 2)} ${300 - 108 * Math.cos((k / 12) * Math.PI * 2)} L ${x - 110 + 118 * Math.sin((k / 12) * Math.PI * 2)} ${300 - 118 * Math.cos((k / 12) * Math.PI * 2)}`} stroke={P.line} strokeWidth={4} />
            ))}
            <path d={`M ${x - 110} 300 L ${x - 110 + 90 * Math.sin(ang)} ${300 - 90 * Math.cos(ang)}`} stroke={P.red} strokeWidth={7} strokeLinecap="round" />
            <circle cx={x - 110} cy={300} r={10} fill={P.red} />
            {it.size === "coral" ? <Coral x={x + 120} y={300} s={1.6} /> : <Stone x={x + 120} y={300} r={30} seed={`du${i}`} rot={ts * 0.2} />}
            <T x={x} y={510} s={56} c={P.gold} w={900} f={headFont(m)}>{it.t}</T>
            <Lines x={x} y={565} text={it.label} s={30} c={P.ink} w={900} />
          </g>
        );
      })}
    </Svg>
  );
};

/* ------------------------------------------------------------------ years */

/** Year chips from..to light up; tiny people gather; optional big counter. p.from, p.to, p.total, p.counter, p.unit */
const Years: Obj = ({ p }) => {
  const { P, m } = useShot();
  const span = useSpan();
  const from: number = p.from ?? 2020, to: number = p.to ?? 2026;
  const ys = Array.from({ length: to - from + 1 }, (_, i) => from + i);
  const t = span(0.05, 0.7);
  const c = span(0.3, 0.85);
  return (
    <Svg>
      {ys.map((y, i) => {
        const on = t * ys.length > i;
        const x = 200 + (1200 / (ys.length - 1)) * i;
        return (
          <g key={y}>
            <rect x={x - 76} y={560} width={152} height={64} rx={32} fill={on ? (pal(m).card) : P.faint} stroke={on ? P.shine : "none"} strokeWidth={4} />
            <T x={x} y={604} s={34} c={on ? P.ink : P.muted} w={900} f={headFont(m)}>{String(y)}</T>
          </g>
        );
      })}
      {Array.from({ length: 120 }, (_, i) => {
        const show = i / 120 < (p.counter ? c : t);
        if (!show) return null;
        const x = 160 + (i % 40) * 32, y = 470 - Math.floor(i / 40) * 46;
        return (
          <g key={i} transform={`translate(${x} ${y})`} opacity={0.75}>
            <circle cy={-14} r={8} fill={i % 3 === 0 ? P.gold : P.line} />
            <path d="M -11 12 Q -11 -4 0 -4 Q 11 -4 11 12 Z" fill={i % 3 === 0 ? P.gold : P.line} />
          </g>
        );
      })}
      {p.counter ? (
        <g opacity={span(0.2, 0.35)}>
          <Text3D x={800} y={250} s={170} f={headFont(m)}>{`${fmt((p.total ?? 5000) * c)}+`}</Text3D>
          <T x={800} y={320} s={36} c={P.ink} w={900} ls={3} f={headFont(m)}>{p.unit ?? "БЕМОР"}</T>
        </g>
      ) : (
        <T x={800} y={230} s={40} c={P.ink} w={900} ls={3} f={headFont(m)} o={span(0.2, 0.35)}>{p.label ?? "ЛАЗЕР ОПЕРАЦИЯЛАРИ"}</T>
      )}
    </Svg>
  );
};

/* ------------------------------------------------------------------ stentDays */

/** 30 day cells, a band from..to; p.stage "in" (band fills) | "out" (end: removal, home); p.band, p.end */
const StentDays: Obj = ({ p }) => {
  const { P, m } = useShot();
  const span = useSpan();
  const card = useCard();
  const a = p.from ?? 7, b = p.to ?? 30;
  const fill = p.stage === "out" ? 1 : span(0.15, 0.75);
  const end = p.stage === "out" ? span(0.2, 0.5) : 0;
  return (
    <Svg>
      {Array.from({ length: 30 }, (_, i) => {
        const d = i + 1;
        const r = Math.floor(i / 15), c = i % 15;
        const x = 190 + c * 82, y = 200 + r * 110;
        const inBand = (d - 1) / (b - 1) <= fill && fill > 0;
        const early = false;
        const edge = d === a || d === b;
        return (
          <g key={i} opacity={span(0.0 + i * 0.004, 0.08 + i * 0.004)}>
            <rect x={x - 34} y={y - 40} width={68} height={80} rx={12} fill={inBand ? "rgba(63,208,255,0.3)" : early ? "rgba(46,242,154,0.25)" : card.fill} stroke={edge ? P.shine : inBand ? P.water : P.line} strokeWidth={edge ? 6 : 3} />
            <T x={x} y={y + 12} s={30} c={P.ink} w={800} f={headFont(m)}>{String(d)}</T>
          </g>
        );
      })}
      <g opacity={span(0.1, 0.25)}>
        <path d="M 150 450 C 190 430 200 400 200 380" fill="none" stroke={P.water} strokeWidth={8} strokeLinecap="round" />
        <T x={330} y={480} s={34} c={P.ink} w={900} f={headFont(m)}>{p.startLabel ?? "СТЕНТ ҚЎЙИЛАДИ"}</T>
      </g>
      <T x={900} y={480} s={40} c={P.water} w={900} f={headFont(m)} o={span(0.3, 0.45)}>{p.band ?? "7–30 КУН"}</T>
      {p.stage === "out" ? (
        <g opacity={end}>
          <rect x={1100} y={520} width={420} height={140} rx={30} fill={P.green} />
          <path d="M 1150 610 L 1150 570 L 1185 540 L 1220 570 L 1220 610 Z" fill="#ffffff" />
          <Lines x={1360} y={580} text={p.end ?? "ОЛИНАДИ —|ЎША КУНИ УЙГА"} s={30} c="#ffffff" w={900} />
        </g>
      ) : null}
    </Svg>
  );
};

/* ------------------------------------------------------------------ homeTime */

/** Hospital -> home with a small person walking; p.label ("1–1,5 КУН"), p.who */
const HomeTime: Obj = ({ p }) => {
  const { P, m, ts } = useShot();
  const span = useSpan();
  const card = useCard();
  const walk = span(0.25, 0.85);
  return (
    <Svg>
      <g opacity={span(0, 0.15)}>
        <rect x={150} y={230} width={300} height={330} rx={16} fill={card.fill} stroke={P.line} strokeWidth={4} />
        <rect x={270} y={260} width={60} height={60} rx={8} fill={P.red} />
        <path d="M 300 270 v 40 M 280 290 h 40" stroke="#fff" strokeWidth={10} />
        {[0, 1, 2].map((i) => <rect key={i} x={180 + i * 90} y={360} width={60} height={60} rx={6} fill={P.faint} />)}
        <rect x={265} y={470} width={70} height={90} rx={6} fill={P.line} />
      </g>
      <g opacity={span(0.1, 0.25)}>
        <path d="M 1150 330 L 1300 210 L 1450 330 Z" fill={P.red} />
        <rect x={1170} y={330} width={260} height={230} fill={card.fill} stroke={P.line} strokeWidth={4} />
        <rect x={1270} y={450} width={60} height={110} rx={6} fill={P.gold} />
        <rect x={1195} y={370} width={60} height={50} rx={6} fill="#bfe6ff" />
        <rect x={1345} y={370} width={60} height={50} rx={6} fill="#bfe6ff" />
      </g>
      <path d="M 460 560 Q 800 470 1160 560" fill="none" stroke={P.line} strokeWidth={6} strokeDasharray="4 16" strokeLinecap="round" />
      <Human x={480 + 650 * walk} y={555 - Math.sin(walk * Math.PI) * 70} s={0.75} w={who(p.who, "bahrom")} mood="smile" ph={ts} />
      <g opacity={span(0.15, 0.3)}>
        <circle cx={800} cy={230} r={80} fill={card.fill} stroke={P.shine} strokeWidth={6} />
        <path d={`M 800 230 L 800 180 M 800 230 L ${800 + 40 * Math.cos(ts)} ${230 + 40 * Math.sin(ts)}`} stroke={P.ink} strokeWidth={6} strokeLinecap="round" />
        <T x={800} y={370} s={56} c={P.gold} w={900} f={headFont(m)}>{p.label ?? "1–1,5 КУН"}</T>
      </g>
    </Svg>
  );
};

/* ------------------------------------------------------------------ waterDay */

/** 8 glasses fill through the day; p.hot (extra glasses in the heat, red-gold), p.label */
const WaterDay: Obj = ({ p }) => {
  const { P, m, ts } = useShot();
  const span = useSpan();
  const hours = ["07", "09", "11", "13", "15", "17", "19", "21"];
  const extra = p.hot ? 2 : 0;
  const n = hours.length + extra;
  const gap = 1300 / n;
  return (
    <Svg>
      {Array.from({ length: n }, (_, i) => {
        const x = 150 + gap * (i + 0.5);
        const f = span(0.05 + i * (0.6 / n), 0.15 + i * (0.6 / n));
        const hot = i >= hours.length;
        return (
          <g key={i} opacity={0.35 + 0.65 * Math.min(1, f * 2)}>
            <path d={`M ${x - 44} 250 L ${x + 44} 250 L ${x + 34} 450 L ${x - 34} 450 Z`} fill="rgba(140,210,255,0.15)" stroke={hot ? "#ff8a1e" : "#7fb8e0"} strokeWidth={5} />
            <path d={`M ${x - 34 - 10 * f} ${450 - 180 * f} L ${x + 34 + 10 * f} ${450 - 180 * f} L ${x + 34} 450 L ${x - 34} 450 Z`} fill="#4cc3ff" opacity={0.85} />
            <path d={`M ${x - 30} ${450 - 180 * f + 6 * Math.sin(ts * 3 + i)} q 15 -6 30 0 t 30 0`} fill="none" stroke="#e8f6ff" strokeWidth={3} opacity={f > 0.1 ? 0.8 : 0} />
            <T x={x} y={500} s={30} c={hot ? "#ff8a1e" : P.muted} w={800} f={headFont(m)}>{hot ? "+" : hours[i]}</T>
          </g>
        );
      })}
      <T x={800} y={600} s={44} c={P.ink} w={900} f={headFont(m)} o={span(0.6, 0.75)}>{p.label ?? "8 СТАКАН ≈ 2 ЛИТР"}</T>
      {p.hot ? <T x={800} y={170} s={34} c="#ff8a1e" w={900} ls={2} f={headFont(m)} o={span(0.7, 0.85)}>{p.hotLabel ?? "ИССИҚ КУНИ — ЯНА КЎПРОҚ"}</T> : null}
    </Svg>
  );
};

/* ------------------------------------------------------------------ waterJars */

/** Two jars, stones fall in: p.items [{label, v, tone}] (v = stones per 100), p.note */
const WaterJars: Obj = ({ p }) => {
  const { P, m } = useShot();
  const span = useSpan();
  const items: { label: string; v: number; tone?: string }[] = p.items ?? [];
  return (
    <Svg>
      {items.map((it, i) => {
        const x = i === 0 ? 470 : 1130;
        const f = span(0.15 + i * 0.15, 0.7 + i * 0.15);
        const shown = Math.round(it.v * f);
        return (
          <g key={i} opacity={span(0.03 + i * 0.1, 0.15 + i * 0.1)}>
            <path d={`M ${x - 150} 170 L ${x - 150} 520 Q ${x - 150} 560 ${x - 110} 560 L ${x + 110} 560 Q ${x + 150} 560 ${x + 150} 520 L ${x + 150} 170`} fill="rgba(140,210,255,0.12)" stroke={it.tone === "green" ? P.green : P.red} strokeWidth={6} />
            {Array.from({ length: shown }, (_, k) => (
              <Stone key={k} x={x - 120 + (k % 9) * 30} y={540 - Math.floor(k / 9) * 28} r={12} seed={`wj${i}${k}`} />
            ))}
            <Text3D x={x} y={130} s={96} f={headFont(m)}>{`${shown}%`}</Text3D>
            <Lines x={x} y={610} text={it.label} s={32} c={P.ink} w={900} />
          </g>
        );
      })}
      {p.note ? <T x={800} y={690} s={28} c={P.muted} w={800} ls={2} f={headFont(m)} o={span(0.7, 0.85)}>{p.note}</T> : null}
    </Svg>
  );
};

/* ------------------------------------------------------------------ checkup */

/** A 12-month dial with marks every 6 months; right: what is checked. p.items [{k: urine | us | water, label}] */
const Checkup: Obj = ({ p }) => {
  const { P, m } = useShot();
  const span = useSpan();
  const card = useCard();
  const items: { k: string; label: string }[] = p.items ?? [];
  const sweep = span(0.05, 0.6);
  const cx = 470, cy = 340, R = 210;
  const ang = sweep * Math.PI * 2;
  return (
    <Svg>
      <circle cx={cx} cy={cy} r={R} fill={card.fill} stroke={P.line} strokeWidth={5} />
      {sweep > 0 ? <path d={`M ${cx} ${cy - R} A ${R} ${R} 0 ${ang > Math.PI ? 1 : 0} 1 ${cx + R * Math.sin(ang)} ${cy - R * Math.cos(ang)}`} fill="none" stroke={P.gold} strokeWidth={16} strokeLinecap="round" /> : null}
      {Array.from({ length: 12 }, (_, i) => {
        const a = (i / 12) * Math.PI * 2;
        const mark = i === 0 || i === 6;
        return (
          <g key={i}>
            <circle cx={cx + (R - 40) * Math.sin(a)} cy={cy - (R - 40) * Math.cos(a)} r={mark ? 18 : 6} fill={mark && sweep * 12 >= (i || 12) ? P.green : mark ? P.gold : P.line} />
          </g>
        );
      })}
      <T x={cx} y={cy - 10} s={60} c={P.ink} w={900} f={headFont(m)}>6 ОЙ</T>
      <T x={cx} y={cy + 40} s={30} c={P.muted} w={800} f={headFont(m)}>ҲАР</T>
      {items.map((it, i) => {
        const a = span(0.2 + i * 0.15, 0.35 + i * 0.15);
        const y = 200 + i * 140;
        return (
          <g key={i} opacity={a}>
            <circle cx={900} cy={y} r={46} fill={it.k === "water" ? "#4cc3ff" : it.k === "us" ? "#2d3340" : "#f0c94a"} />
            {it.k === "urine" ? <path d={`M 888 ${y - 24} L 912 ${y - 24} L 908 ${y + 22} L 892 ${y + 22} Z`} fill="#fff8dc" /> : null}
            {it.k === "us" ? <path d={`M 900 ${y - 22} L 876 ${y + 18} Q 900 ${y + 28} 924 ${y + 18} Z`} fill="#c9cdd2" /> : null}
            {it.k === "water" ? <path d={`M 900 ${y - 26} Q 920 ${y} 900 ${y + 22} Q 880 ${y} 900 ${y - 26} Z`} fill="#ffffff" /> : null}
            <Lines x={970} y={y + 12} text={it.label} s={40} c={P.ink} a="start" w={900} />
          </g>
        );
      })}
    </Svg>
  );
};

/* ------------------------------------------------------------------ sizeGuide */

/** Rows: stone size -> method -> skin. p.rows [{size, r, coral, method, skin, tone}] */
const SizeGuide: Obj = ({ p }) => {
  const { P, m } = useShot();
  const span = useSpan();
  const card = useCard();
  const rows: { size: string; r: number; coral?: boolean; method: string; skin: string; tone?: string }[] = p.rows ?? [];
  return (
    <Svg>
      {rows.map((r, i) => {
        const a = span(0.05 + i * 0.17, 0.2 + i * 0.17);
        const y = 110 + i * 145;
        const col = r.tone === "mid" ? P.gold : P.green;
        return (
          <g key={i} opacity={a} transform={`translate(${(1 - a) * -30} 0)`}>
            <rect x={140} y={y - 58} width={1320} height={116} rx={30} fill={card.fill} stroke={P.line} strokeWidth={3} />
            <g transform={`translate(230 ${y})`}>{r.coral ? <Coral x={0} y={0} s={0.9} /> : <Stone x={0} y={0} r={r.r} seed={`sg${i}`} />}</g>
            <T x={320} y={y + 12} s={34} c={P.ink} a="start" w={900} f={headFont(m)}>{r.size}</T>
            <T x={990} y={y + 11} s={30} c={P.ink} w={800} f={headFont(m)}>{r.method}</T>
            <rect x={1170} y={y - 30} width={260} height={60} rx={30} fill={col} />
            <T x={1300} y={y + 11} s={28} c={onInk(col)} w={900} f={headFont(m)} halo={false}>{r.skin}</T>
          </g>
        );
      })}
    </Svg>
  );
};

/* ------------------------------------------------------------------ clinicPlace */

/** The clinic building in Navoiy with its logo; p.city, p.items [{label}] around (services) */
const ClinicPlace: Obj = ({ p }) => {
  const logo = useLogo();
  const { P, m, ts } = useShot();
  const span = useSpan();
  const card = useCard();
  const items: string[] = p.items ?? [];
  const pop = usePopAt(0.15);
  return (
    <Svg>
      <g opacity={span(0, 0.15)}>
        <ellipse cx={800} cy={640} rx={460} ry={34} fill={P.faint} />
        <rect x={520} y={230} width={560} height={400} rx={10} fill={card.fill} stroke={P.line} strokeWidth={4} />
        <rect x={520} y={200} width={560} height={50} rx={10} fill={P.gold} />
        {[0, 1, 2, 3].map((r) =>
          [0, 1, 2, 3, 4].map((c) => (c === 2 && r === 3 ? null : <rect key={`${r}${c}`} x={560 + c * 100} y={290 + r * 80} width={70} height={50} rx={6} fill={m < 0.5 ? "#2b3f55" : "#bfe6ff"} opacity={0.9} />)),
        )}
        <rect x={760} y={530} width={80} height={100} rx={8} fill={P.line} />
      </g>
      <foreignObject x={710} y={70} width={180} height={180} style={{ opacity: span(0.1, 0.25) }}>
        <div style={{ width: 180, height: 180, transform: `scale(${0.6 + 0.4 * Math.min(1.05, pop)})` }}>
          <Img src={staticFile(logo)} style={{ width: "100%", height: "100%" }} />
        </div>
      </foreignObject>
      <g opacity={span(0.25, 0.4)}>
        <path d={`M 1240 ${250 + 6 * Math.sin(ts * 2)} l -22 -42 a 26 26 0 1 1 44 0 Z`} fill={P.red} />
        <T x={1240} y={320} s={44} c={P.ink} w={900} f={headFont(m)}>{p.city ?? "НАВОИЙ"}</T>
      </g>
      {items.map((it, i) => {
        const side = i % 2 === 0 ? -1 : 1;
        const x = 800 + side * 560, y = 400 + Math.floor(i / 2) * 120;
        return <Chip key={i} x={x} y={y} text={it} s={28} o={span(0.35 + i * 0.1, 0.5 + i * 0.1)} />;
      })}
    </Svg>
  );
};

export const KIDNEY_OBJECTS: Record<string, Obj> = {
  stoneBelt: StoneBelt,
  contents: Contents,
  crystals: Crystals,
  kidneyZoom: KidneyZoom,
  risks: Risks,
  recur: Recur,
  stoneLab: StoneLab,
  sizeRuler: SizeRuler,
  diagnosis: Diagnosis,
  milestones: Milestones,
  evidence: Evidence,
  bodyRoutes: BodyRoutes,
  noIncision: NoIncision,
  laserUnit: LaserUnit,
  durations: Durations,
  years: Years,
  stentDays: StentDays,
  homeTime: HomeTime,
  waterDay: WaterDay,
  waterJars: WaterJars,
  checkup: Checkup,
  sizeGuide: SizeGuide,
  clinicPlace: ClinicPlace,
};
