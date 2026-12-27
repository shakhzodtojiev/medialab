/**
 * The illness chapter of a DocFilm: how an enlarged prostate changes a man's day, night, prayer and social life,
 * and what happens when it is left untreated (owner: "everyone should recognise themselves").
 * Same rules as objects.tsx: one object per shot, 1600 x 700 stage, motion only from shot progress.
 * The recurring character is an older Uzbek man in a doppi (own flat art, no real person).
 */
import React from "react";
import { random } from "remotion";
import { blob, toPath } from "../medkit/util";
import { clamp, usePopAt, useShot, useSpan } from "./kit";
import { Draw, Drop, Glow, Obj, Svg, T, Text3D, dec, lerp } from "./objects";
import { F, headFont } from "./theme";

export const SKIN = "#e9b48c";
export const BEARD = "#e4ded3";
export const SKULLCAP = "#121212";

/* ------------------------------------------------------------------ the character */

type Pose = "stand" | "walk" | "sit";

/** Older man in a chust doppi, feet at (x, y), ~220 px tall at s = 1. `c` is the robe (chapan) colour. */
export const Man: React.FC<{ x: number; y: number; s?: number; pose?: Pose; ph?: number; c?: string; o?: number; glow?: boolean }> = ({ x, y, s = 1, pose = "stand", ph = 0, c, o = 1, glow }) => {
  const { P } = useShot();
  const robe = c ?? P.muted;
  const swing = pose === "walk" ? Math.sin(ph) * 22 : 0;
  const bob = pose === "walk" ? Math.abs(Math.cos(ph)) * -4 : 0;
  const up = pose === "sit" ? 62 : 0; // seated: the upper body sits lower, legs fold into a lap
  return (
    <g transform={`translate(${x} ${y + bob}) scale(${s})`} opacity={o}>
      {glow ? <circle cx={0} cy={-80 + up} r={26} fill={P.glow} opacity={0.55} /> : null}
      {pose === "sit" ? (
        <ellipse cx={0} cy={-16} rx={58} ry={20} fill={robe} stroke={P.line} strokeWidth={2} />
      ) : (
        <g stroke={P.ink} strokeWidth={13} strokeLinecap="round">
          <line x1={-10} y1={-70} x2={-10 + Math.sin((swing * Math.PI) / 180) * 70} y2={-2} />
          <line x1={10} y1={-70} x2={10 - Math.sin((swing * Math.PI) / 180) * 70} y2={-2} />
        </g>
      )}
      <g transform={`translate(0 ${up})`}>
        <path d="M -36 -150 Q -44 -150 -46 -138 L -52 -62 Q -52 -56 -46 -56 L 46 -56 Q 52 -56 52 -62 L 46 -138 Q 44 -150 36 -150 Z" fill={robe} stroke={P.line} strokeWidth={2} />
        <path d="M 0 -150 L 0 -60" stroke={P.line} strokeWidth={2} opacity={0.6} />
        <g stroke={robe} strokeWidth={14} strokeLinecap="round">
          <line x1={-40} y1={-140} x2={-46 - swing * 0.6} y2={pose === "sit" ? -86 : -76} />
          <line x1={40} y1={-140} x2={46 + swing * 0.6} y2={pose === "sit" ? -86 : -76} />
        </g>
        <circle cx={0} cy={-176} r={24} fill={SKIN} />
        <path d="M -20 -172 Q -22 -146 0 -140 Q 22 -146 20 -172 Q 10 -162 0 -164 Q -10 -162 -20 -172 Z" fill={BEARD} />
        <path d="M -23 -186 L -20 -206 Q 0 -212 20 -206 L 23 -186 Q 0 -190 -23 -186 Z" fill={SKULLCAP} stroke={P.line} strokeWidth={1.5} />
        {[-12, 0, 12].map((dx) => (
          <path key={dx} d={`M ${dx} -203 q 4 6 0 12 q -4 -6 0 -12 Z`} fill="#ffffff" opacity={0.85} />
        ))}
      </g>
    </g>
  );
};

/** Toilet sign chip (WC) centred at (x, y). */
const WcSign: React.FC<{ x: number; y: number; s?: number; o?: number; c?: string }> = ({ x, y, s = 1, o = 1, c }) => {
  const { P } = useShot();
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`} opacity={o}>
      <rect x={-34} y={-24} width={68} height={48} rx={12} fill={c ?? P.shine} />
      <text x={0} y={11} fontSize={28} fontWeight={900} textAnchor="middle" fontFamily={F.head} fill={P.card === "#ffffff" ? "#ffffff" : "#15110a"}>
        WC
      </text>
    </g>
  );
};

/** Ablution jug (oftoba): body, long spout, handle; tilt in degrees about its base. */
const AblutionJug: React.FC<{ x: number; y: number; s?: number; tilt?: number }> = ({ x, y, s = 1, tilt = 0 }) => {
  const { P } = useShot();
  return (
    <g transform={`translate(${x} ${y}) rotate(${tilt}) scale(${s})`}>
      <path d="M -50 0 Q -70 -60 -40 -110 Q -30 -130 -22 -150 L 22 -150 Q 30 -130 40 -110 Q 70 -60 50 0 Z" fill={P.shine} stroke={P.line} strokeWidth={2} />
      <path d="M -26 -150 L 26 -150 L 20 -168 L -20 -168 Z" fill={P.shine} stroke={P.line} strokeWidth={2} />
      <path d="M 44 -70 Q 90 -90 112 -150 L 122 -146 Q 102 -78 50 -52 Z" fill={P.shine} stroke={P.line} strokeWidth={2} />
      <path d="M -46 -110 Q -96 -100 -84 -50 Q -78 -30 -56 -36" fill="none" stroke={P.line} strokeWidth={9} strokeLinecap="round" />
      <path d="M -40 -60 Q 0 -48 40 -60" fill="none" stroke="#fff6d6" strokeWidth={4} opacity={0.6} />
    </g>
  );
};

/** Thought bubble above (x, y) with children inside. */
const Thought: React.FC<{ x: number; y: number; o: number; children: React.ReactNode }> = ({ x, y, o, children }) => {
  const { P } = useShot();
  return (
    <g opacity={o}>
      <circle cx={x - 18} cy={y + 46} r={7} fill={P.card} stroke={P.line} strokeWidth={2} />
      <circle cx={x - 6} cy={y + 26} r={11} fill={P.card} stroke={P.line} strokeWidth={2} />
      <ellipse cx={x + 30} cy={y - 30} rx={78} ry={54} fill={P.card} stroke={P.line} strokeWidth={3} />
      <g transform={`translate(${x + 30} ${y - 30})`}>{children}</g>
    </g>
  );
};

/* ------------------------------------------------------------------ who: half of men 51-60 */

const HalfMen: Obj = ({ p }) => {
  const { P, m } = useShot();
  const span = useSpan();
  const n = Number(p.n ?? 10);
  const lit = span(0.4, 0.7);
  return (
    <Svg>
      {Array.from({ length: n }, (_, i) => {
        const x = 200 + (i * 1200) / (n - 1);
        const o = span(0.03 + i * 0.025, 0.12 + i * 0.025);
        const on = i % 2 === 1 && lit >= (Math.floor(i / 2) + 1) / (n / 2);
        return <Man key={i} x={x} y={540} s={1.15} c={on ? P.shine : P.muted} o={o} glow={on} />;
      })}
      <Text3D x={800} y={660} s={96} f={headFont(m)} depth={8}>
        {Math.round(50 * lit)}%
      </Text3D>
    </Svg>
  );
};

/* ------------------------------------------------------------------ the gland squeezes the urethra */

const Squeeze: Obj = () => {
  const { P, ts } = useShot();
  const span = useSpan();
  const g = span(0.08, 0.6);
  const h = lerp(42, 11, g);
  const cy = 360;
  const top = `M 140 ${cy - 42} L 560 ${cy - 42} C 680 ${cy - 42} 700 ${cy - h} 800 ${cy - h} C 900 ${cy - h} 920 ${cy - 42} 1040 ${cy - 42} L 1460 ${cy - 42}`;
  const bot = `L 1460 ${cy + 42} L 1040 ${cy + 42} C 920 ${cy + 42} 900 ${cy + h} 800 ${cy + h} C 700 ${cy + h} 680 ${cy + 42} 560 ${cy + 42} L 140 ${cy + 42} Z`;
  const rx = lerp(150, 250, g);
  const ry = lerp(110, 190, g);
  return (
    <Svg>
      <path d={toPath(blob(800, cy, rx, ry, 0.05, 3))} fill={P.tissue} stroke={P.capsule} strokeWidth={5} />
      <path d={top + " " + bot} fill={P.water} opacity={0.28} stroke={P.tissueDark} strokeWidth={4} />
      {Array.from({ length: 22 }, (_, i) => {
        // flow dots: fast in the open tube, crawling through the narrow part
        const speed = 260;
        let x = 140 + ((i * 61 + ts * speed) % 1320);
        const inNeck = Math.abs(x - 800) < 160;
        if (inNeck) x = 800 + (x - 800) * (0.4 + 0.6 * (1 - g));
        const yy = cy + (random(`sq${i}`) - 0.5) * (inNeck ? h * 1.3 : 56);
        return <circle key={i} cx={x} cy={yy} r={7} fill={P.water} opacity={0.9} />;
      })}
      {[-1, 1].map((d) => (
        <g key={d} opacity={span(0.3, 0.45)}>
          <path d={`M 800 ${cy + d * (ry + 70)} L 800 ${cy + d * (ry + 18)}`} stroke={P.red} strokeWidth={8} strokeLinecap="round" />
          <path d={`M 782 ${cy + d * (ry + 38)} L 800 ${cy + d * (ry + 16)} L 818 ${cy + d * (ry + 38)}`} fill="none" stroke={P.red} strokeWidth={8} strokeLinecap="round" strokeLinejoin="round" />
        </g>
      ))}
      <T x={800 + rx + 40} y={cy - ry + 30} s={32} c={P.ink} f={F.head} w={800} a="start" o={span(0.1, 0.2)}>
        ПРОСТАТА
      </T>
      <T x={260} y={cy + 100} s={32} c={P.ink} f={F.head} w={800} o={span(0.15, 0.25)}>
        СИЙДИК ЙЎЛИ
      </T>
    </Svg>
  );
};

/* ------------------------------------------------------------------ day and night */

const DayNight: Obj = ({ p }) => {
  const { P, m } = useShot();
  const span = useSpan();
  const cx = 800;
  const cy = 350;
  const R = 260;
  const hours: number[] = p.hours ?? [8, 9.5, 11, 12.5, 14, 15.5, 17, 18.5, 20, 23.5, 2, 4.5];
  const sweep = span(0.1, 0.85);
  const ang = (h: number) => ((h - 6) / 24) * 2 * Math.PI - Math.PI; // 06:00 on the left, noon on top
  const pt = (h: number, r: number) => [cx + r * Math.cos(ang(h)), cy + r * Math.sin(ang(h))];
  const now = 6 + sweep * 24;
  const [hx, hy] = pt(now, R - 40);
  return (
    <Svg>
      <path d={`M ${cx - R} ${cy} A ${R} ${R} 0 0 1 ${cx + R} ${cy} Z`} fill={P.shine} opacity={0.3} />
      <path d={`M ${cx - R} ${cy} A ${R} ${R} 0 0 0 ${cx + R} ${cy} Z`} fill="#1c2240" opacity={0.9} />
      <circle cx={cx} cy={cy} r={R} fill="none" stroke={P.line} strokeWidth={5} />
      <circle cx={cx} cy={cy - 120} r={40} fill={P.shine} />
      {Array.from({ length: 8 }, (_, i) => (
        <line key={i} x1={cx + 52 * Math.cos((i * Math.PI) / 4)} y1={cy - 120 + 52 * Math.sin((i * Math.PI) / 4)} x2={cx + 68 * Math.cos((i * Math.PI) / 4)} y2={cy - 120 + 68 * Math.sin((i * Math.PI) / 4)} stroke={P.shine} strokeWidth={6} strokeLinecap="round" />
      ))}
      <path d={`M ${cx + 20} ${cy + 80} A 46 46 0 1 1 ${cx + 20} ${cy + 170} A 36 36 0 1 0 ${cx + 20} ${cy + 80} Z`} fill="#ffe7a3" />
      {hours.map((h, i) => {
        const hh = h < 6 ? h + 24 : h;
        const on = now >= hh;
        const [x, y] = pt(h, R + 46);
        return on ? <Drop key={i} x={x} y={y} r={16} fill={P.water} /> : null;
      })}
      <line x1={cx} y1={cy} x2={hx} y2={hy} stroke={P.ink} strokeWidth={8} strokeLinecap="round" />
      <circle cx={cx} cy={cy} r={12} fill={P.ink} />
      <T x={cx - R - 200} y={cy - 170} s={36} c={P.ink} f={headFont(m)} w={900} o={span(0.2, 0.3)}>
        КУНДУЗИ
      </T>
      <T x={cx + R + 200} y={cy + 200} s={36} c={P.ink} f={headFont(m)} w={900} o={span(0.55, 0.65)}>
        ТУНДА
      </T>
    </Svg>
  );
};

/** Day timeline 07:00-21:00 with a toilet trip every ~1.5 h. */
const DayFreq: Obj = ({ p }) => {
  const { P, m } = useShot();
  const span = useSpan();
  const x0 = 180;
  const x1 = 1420;
  const y = 400;
  const X = (h: number) => lerp(x0, x1, (h - 7) / 14);
  const trips: number[] = p.trips ?? [7.5, 9, 10.5, 12, 13.5, 15, 16.5, 18, 19.5];
  const run = span(0.08, 0.8);
  const now = 7 + run * 14;
  const done = trips.filter((h) => now >= h).length;
  return (
    <Svg>
      <line x1={x0} y1={y} x2={x1} y2={y} stroke={P.line} strokeWidth={6} strokeLinecap="round" />
      <line x1={x0} y1={y} x2={X(now)} y2={y} stroke={P.shine} strokeWidth={10} strokeLinecap="round" />
      {[7, 9, 11, 13, 15, 17, 19, 21].map((h) => (
        <g key={h}>
          <line x1={X(h)} y1={y + 14} x2={X(h)} y2={y + 30} stroke={P.line} strokeWidth={3} />
          <T x={X(h)} y={y + 66} s={28} c={P.muted} f={F.mono} w={700}>
            {String(h).padStart(2, "0")}:00
          </T>
        </g>
      ))}
      {trips.map((h, i) => {
        const t = clamp((now - h) / 0.5);
        if (t <= 0) return null;
        return (
          <g key={i} opacity={t}>
            <line x1={X(h)} y1={y - 12} x2={X(h)} y2={y - 70} stroke={P.line} strokeWidth={3} strokeDasharray="5 6" />
            <WcSign x={X(h)} y={y - 100 - (i % 2) * 70} s={0.85 + 0.15 * t} />
          </g>
        );
      })}
      {run > 0 && run < 1 ? <Glow x={X(now)} y={y} r={10} c={P.glow} /> : null}
      <T x={800} y={620} s={64} c={P.ink} f={headFont(m)} w={900} o={span(0.15, 0.25)}>
        {done} МАРТА
      </T>
    </Svg>
  );
};

/* ------------------------------------------------------------------ urgency */

const Urgency: Obj = () => {
  const { P, m, ts } = useShot();
  const span = useSpan();
  const fill = span(0.05, 0.45);
  const walk = span(0.25, 0.9);
  const mx = lerp(560, 1180, walk);
  const alarm = fill > 0.85 ? 0.5 + 0.5 * Math.sin(ts * 14) : 0;
  const bx = 250;
  const by = 380;
  return (
    <Svg>
      <path d={toPath(blob(bx, by, 150, 130, 0.04, 5))} fill={P.card} stroke={alarm > 0 ? P.red : P.line} strokeWidth={6} />
      <clipPath id="urgClip">
        <path d={toPath(blob(bx, by, 144, 124, 0.04, 5))} />
      </clipPath>
      <rect x={bx - 160} y={by + 130 - 260 * fill} width={320} height={260} fill={P.water} opacity={0.75} clipPath="url(#urgClip)" />
      {alarm > 0 ? <circle cx={bx} cy={by} r={170 + 14 * alarm} fill="none" stroke={P.red} strokeWidth={6} opacity={alarm} /> : null}
      <T x={bx} y={by + 200} s={32} c={P.ink} f={F.head} w={800} o={span(0.05, 0.15)}>
        ҚИСТАШ
      </T>
      <rect x={1240} y={170} width={170} height={300} rx={10} fill={P.card} stroke={P.line} strokeWidth={5} />
      <circle cx={1270} cy={330} r={9} fill={P.line} />
      <WcSign x={1325} y={235} />
      <line x1={520} y1={522} x2={1440} y2={522} stroke={P.line} strokeWidth={4} />
      <Man x={mx} y={520} s={1} pose="walk" ph={walk * 40} c={P.shine} />
      <T x={830} y={620} s={44} c={alarm > 0 ? P.red : P.ink} f={headFont(m)} w={900} o={span(0.5, 0.6)}>
        УЛГУРИШ ҚИЙИН
      </T>
    </Svg>
  );
};

/* ------------------------------------------------------------------ night */

const NightWake: Obj = ({ p }) => {
  const { P, m, ts } = useShot();
  const span = useSpan();
  const wakes: number[] = p.wakes ?? [0.5, 2.6, 4.4];
  const x0 = 760;
  const x1 = 1460;
  const y = 330;
  const X = (h: number) => lerp(x0, x1, (h + 2) / 8); // 22:00 .. 06:00
  const run = span(0.1, 0.8);
  const now = -2 + run * 8;
  const lamp = wakes.some((w) => now >= w && now < w + 0.45) ? 1 : 0;
  const n = wakes.filter((w) => now >= w).length;
  return (
    <Svg>
      <circle cx={330} cy={220} r={170} fill={P.glow} opacity={0.35 * lamp} />
      <g>
        <rect x={110} y={430} width={470} height={26} rx={8} fill={P.line} />
        <rect x={110} y={360} width={20} height={150} rx={6} fill={P.line} />
        <rect x={560} y={400} width={20} height={110} rx={6} fill={P.line} />
        <ellipse cx={200} cy={410} rx={60} ry={24} fill={P.card} stroke={P.line} strokeWidth={3} />
        <circle cx={236} cy={384} r={26} fill={SKIN} />
        <path d="M 214 378 L 218 358 Q 236 352 254 358 L 258 378 Z" fill={SKULLCAP} />
        <path d="M 250 410 Q 380 360 560 400 L 560 432 L 250 432 Z" fill={P.shine} opacity={0.85} />
      </g>
      {!lamp
        ? ["Z", "z", "z"].map((z, i) => {
            const ph = (ts * 0.5 + i / 3) % 1;
            return (
              <T key={i} x={280 + ph * 70 + i * 10} y={330 - ph * 120} s={34 - i * 6} c={P.muted} f={F.head} w={900} o={1 - ph}>
                {z}
              </T>
            );
          })
        : null}
      <rect x={x0} y={y - 22} width={X(now) - x0} height={44} rx={10} fill="#2a3566" opacity={0.85} />
      <rect x={x0} y={y - 22} width={x1 - x0} height={44} rx={10} fill="none" stroke={P.line} strokeWidth={3} />
      {wakes.map((w, i) =>
        now >= w ? (
          <g key={i}>
            <rect x={X(w) - 9} y={y - 34} width={18} height={68} rx={6} fill={P.shine} />
            <Glow x={X(w)} y={y - 54} r={8} c={P.glow} />
          </g>
        ) : null,
      )}
      {["22:00", "00:00", "02:00", "04:00", "06:00"].map((l, i) => (
        <T key={l} x={X(-2 + i * 2)} y={y + 74} s={26} c={P.muted} f={F.mono} w={700}>
          {l}
        </T>
      ))}
      <T x={(x0 + x1) / 2} y={y - 80} s={34} c={P.ink} f={F.head} w={800} o={span(0.08, 0.18)}>
        УЙҚУ БЎЛИНАДИ
      </T>
      <T x={(x0 + x1) / 2} y={590} s={64} c={P.ink} f={headFont(m)} w={900} o={span(0.15, 0.25)}>
        {n} МАРТА ТУРАДИ
      </T>
    </Svg>
  );
};

/* ------------------------------------------------------------------ weak stream, dribbling (tap metaphor) */

const Dribble: Obj = () => {
  const { P, m, ts } = useShot();
  const span = useSpan();
  const weak = span(0.1, 0.6);
  const reach = lerp(520, 90, weak);
  const width = lerp(18, 5, weak);
  const sx = 420;
  const sy = 260;
  const dripping = weak > 0.85;
  const strength = Math.round(lerp(100, 15, weak));
  return (
    <Svg>
      <rect x={150} y={sy - 30} width={270} height={60} rx={14} fill={P.metal} stroke={P.line} strokeWidth={3} />
      <rect x={sx - 10} y={sy - 40} width={30} height={80} rx={8} fill={P.metal} stroke={P.line} strokeWidth={3} />
      {!dripping ? (
        <path d={`M ${sx + 20} ${sy} Q ${sx + 20 + reach * 0.6} ${sy - 40 * (1 - weak)} ${sx + 20 + reach} 600`} fill="none" stroke={P.water} strokeWidth={width} strokeLinecap="round" opacity={0.9} />
      ) : null}
      {dripping
        ? [0, 1, 2].map((i) => {
            const ph = (ts * 0.9 + i / 3) % 1;
            return <Drop key={i} x={sx + 32} y={sy + 30 + ph * 300} r={12} fill={P.water} o={1 - ph * 0.6} />;
          })
        : null}
      <rect x={300} y={600} width={760} height={18} rx={9} fill={P.line} opacity={0.6} />
      <T x={1260} y={250} s={32} c={P.muted} f={F.head} w={800}>
        ОҚИМ КУЧИ
      </T>
      <rect x={1180} y={280} width={160} height={260} rx={14} fill="none" stroke={P.line} strokeWidth={4} />
      <rect x={1190} y={530 - 240 * (strength / 100)} width={140} height={240 * (strength / 100)} rx={10} fill={strength > 50 ? P.green : P.red} />
      <T x={1260} y={600} s={56} c={strength > 50 ? P.ink : P.red} f={headFont(m)} w={900}>
        {strength}%
      </T>
    </Svg>
  );
};

/* ------------------------------------------------------------------ ablution */

const Ablution: Obj = () => {
  const { P, m, ts } = useShot();
  const span = useSpan();
  const pour = span(0.05, 0.4);
  const ok = usePopAt(0.42);
  const drop = span(0.6, 0.72);
  const broken = drop >= 1;
  return (
    <Svg>
      <AblutionJug x={330} y={430} s={1.3} tilt={38 * pour} />
      {(() => {
        const th = (38 * pour * Math.PI) / 180;
        const tx = 330 + 1.3 * (117 * Math.cos(th) + 148 * Math.sin(th));
        const ty = 430 + 1.3 * (117 * Math.sin(th) - 148 * Math.cos(th));
        return pour > 0.35 ? <path d={`M ${tx} ${ty} Q ${tx + 40} ${ty + 40} 620 545`} fill="none" stroke={P.water} strokeWidth={9} strokeLinecap="round" opacity={0.85 * clamp((pour - 0.35) / 0.2)} /> : null;
      })()}
      <ellipse cx={620} cy={560} rx={170} ry={40} fill={P.shine} opacity={0.9} />
      <ellipse cx={620} cy={550} rx={130} ry={24} fill={P.water} opacity={0.4 + 0.1 * Math.sin(ts * 3)} />
      <g transform={`translate(1150 330) scale(${0.6 + 0.4 * clamp(ok)})`} opacity={clamp(ok)}>
        <circle r={140} fill={broken ? P.red : P.green} opacity={0.95} />
        {!broken ? (
          <path d="M -60 0 L -15 45 L 65 -45" fill="none" stroke="#ffffff" strokeWidth={22} strokeLinecap="round" strokeLinejoin="round" />
        ) : (
          <g stroke="#ffffff" strokeWidth={22} strokeLinecap="round">
            <line x1={-55} y1={-55} x2={55} y2={55} />
            <line x1={55} y1={-55} x2={-55} y2={55} />
          </g>
        )}
      </g>
      {drop > 0 && drop < 1 ? <Drop x={1150} y={lerp(60, 190, drop)} r={24} fill={P.water} /> : null}
      <T x={1150} y={560} s={44} c={broken ? P.red : P.ink} f={headFont(m)} w={900} o={clamp(ok)}>
        {broken ? "ТАҲОРАТ БУЗИЛДИ" : "ТАҲОРАТ"}
      </T>
    </Svg>
  );
};

/** Prayer rug with repeated ablutions counted above it. */
const ReWudu: Obj = () => {
  const { P, m } = useShot();
  const span = useSpan();
  const rug = span(0.02, 0.15);
  const doubt = span(0.7, 0.8);
  return (
    <Svg>
      <g opacity={rug} transform={`translate(800 440) scale(${0.85 + 0.15 * rug})`}>
        <rect x={-200} y={-200} width={400} height={330} rx={14} fill={P.red} opacity={0.88} />
        <rect x={-180} y={-180} width={360} height={290} rx={10} fill="none" stroke={P.shine} strokeWidth={6} />
        <path d="M -110 100 L -110 -60 Q -110 -150 0 -165 Q 110 -150 110 -60 L 110 100" fill="none" stroke={P.shine} strokeWidth={8} />
        <path d="M -60 100 L -60 -40 Q -60 -95 0 -105 Q 60 -95 60 -40 L 60 100" fill="none" stroke={P.shine} strokeWidth={4} opacity={0.8} />
        {Array.from({ length: 9 }, (_, i) => (
          <line key={i} x1={-200 + i * 50} y1={130} x2={-200 + i * 50} y2={150} stroke={P.shine} strokeWidth={4} />
        ))}
      </g>
      {[0, 1, 2].map((i) => {
        const t = span(0.2 + i * 0.15, 0.3 + i * 0.15);
        const x = 1180 + i * 0;
        return (
          <g key={i} opacity={t}>
            <AblutionJug x={1080 + i * 150} y={200} s={0.55} />
            <T x={1080 + i * 150} y={250} s={36} c={P.ink} f={headFont(m)} w={900}>
              {i + 1}
            </T>
            {x ? null : null}
          </g>
        );
      })}
      <Thought x={430} y={160} o={doubt}>
        <text x={0} y={22} fontSize={64} fontWeight={900} textAnchor="middle" fontFamily={F.head} fill={P.red}>
          ?
        </text>
      </Thought>
    </Svg>
  );
};

/* ------------------------------------------------------------------ Friday prayer */

const Mosque: Obj = () => {
  const { P } = useShot();
  const span = useSpan();
  const draw = span(0.02, 0.3);
  const leave = span(0.45, 0.85);
  const men = 7;
  return (
    <Svg>
      <g opacity={0.95}>
        <Draw d="M 560 300 L 560 170 Q 560 60 800 40 Q 1040 60 1040 170 L 1040 300" a={0.02} b={0.25} c={P.shine} w={7} />
        <Draw d="M 520 300 L 1080 300" a={0.05} b={0.25} c={P.shine} w={7} />
        <Draw d="M 440 300 L 440 80 L 470 40 L 500 80 L 500 300" a={0.08} b={0.3} c={P.shine} w={6} />
        <Draw d="M 1100 300 L 1100 80 L 1130 40 L 1160 80 L 1160 300" a={0.08} b={0.3} c={P.shine} w={6} />
        <path d="M 800 8 a 16 16 0 1 0 12 26 a 12 12 0 1 1 -12 -26 Z" fill={P.shine} opacity={draw} />
        {[650, 800, 950].map((x) => (
          <path key={x} d={`M ${x - 40} 300 L ${x - 40} 220 Q ${x} 170 ${x + 40} 220 L ${x + 40} 300`} fill="none" stroke={P.shine} strokeWidth={4} opacity={draw} />
        ))}
      </g>
      <line x1={200} y1={612} x2={1400} y2={612} stroke={P.line} strokeWidth={4} opacity={0.6} />
      {Array.from({ length: men }, (_, i) => {
        const x = 320 + i * 160;
        const me = i === 3;
        const o = span(0.1 + i * 0.03, 0.2 + i * 0.03);
        if (me) {
          return <Man key={i} x={x + leave * 520} y={612 + leave * 40} s={0.95} pose={leave > 0 && leave < 1 ? "walk" : "stand"} ph={leave * 30} c={P.shine} o={o * (1 - clamp((leave - 0.8) / 0.2))} />;
        }
        return <Man key={i} x={x} y={612} s={0.95} o={o} />;
      })}
      {leave > 0.3 ? <rect x={320 + 3 * 160 - 50} y={608} width={100} height={8} rx={4} fill={P.red} opacity={clamp((leave - 0.3) / 0.2)} /> : null}
    </Svg>
  );
};

/* ------------------------------------------------------------------ a wedding / gathering */

const Gathering: Obj = () => {
  const { P, m } = useShot();
  const span = useSpan();
  const leave = span(0.35, 0.75);
  const chip = usePopAt(0.72);
  const seats = [360, 560, 760, 960, 1160];
  return (
    <Svg>
      {seats.map((x, i) => {
        const me = i === 3;
        if (me) {
          const up = clamp(leave * 3);
          const walk = clamp((leave - 0.33) / 0.67);
          return (
            <g key={i}>
              {up < 1 ? <Man x={x} y={470} s={0.9} pose="sit" c={P.shine} o={1 - up} /> : null}
              {up > 0 ? <Man x={x + walk * 360} y={470 - (1 - up) * 20} s={0.9} pose="walk" ph={walk * 30} c={P.shine} o={up * (1 - clamp((walk - 0.85) / 0.15))} /> : null}
            </g>
          );
        }
        return <Man key={i} x={x} y={470} s={0.9} pose="sit" />;
      })}
      <rect x={260} y={470} width={1000} height={70} rx={18} fill={P.card} stroke={P.shine} strokeWidth={6} />
      <ellipse cx={760} cy={470} rx={110} ry={30} fill={P.shine} />
      <ellipse cx={760} cy={455} rx={80} ry={22} fill="#f4e2b0" />
      {[480, 1040].map((x) => (
        <g key={x}>
          <circle cx={x} cy={462} r={36} fill="#d9a35a" />
          <circle cx={x} cy={462} r={22} fill="none" stroke="#a86a2a" strokeWidth={4} strokeDasharray="4 6" />
        </g>
      ))}
      <path d="M 1180 470 L 1180 430 Q 1200 410 1220 430 L 1220 470 Z M 1220 440 Q 1250 430 1255 410" fill={P.shine} stroke={P.shine} strokeWidth={4} />
      <WcSign x={1470} y={300} s={1.2} o={span(0.5, 0.6)} />
      <g opacity={clamp(chip)} transform={`translate(1470 430) scale(${0.6 + 0.4 * clamp(chip)})`}>
        <rect x={-70} y={-44} width={140} height={80} rx={18} fill={P.red} />
        <text x={0} y={14} fontSize={44} fontWeight={900} textAnchor="middle" fontFamily={headFont(m)} fill="#ffffff">
          ×3
        </text>
      </g>
    </Svg>
  );
};

/* ------------------------------------------------------------------ "where is the toilet?" */

const WhereWc: Obj = () => {
  const { P, ts } = useShot();
  const span = useSpan();
  const grid = span(0.02, 0.2);
  const pins = [
    { x: 340, y: 200, at: 0.3 },
    { x: 1260, y: 170, at: 0.4 },
    { x: 560, y: 560, at: 0.5 },
    { x: 1180, y: 520, at: 0.6 },
  ];
  return (
    <Svg>
      <g opacity={grid * 0.9}>
        {[140, 300, 460, 620].map((y) => (
          <line key={y} x1={120} y1={y} x2={1480} y2={y + 20} stroke={P.line} strokeWidth={14} strokeLinecap="round" opacity={0.35} />
        ))}
        {[260, 560, 860, 1160, 1400].map((x) => (
          <line key={x} x1={x} y1={80} x2={x - 30} y2={660} stroke={P.line} strokeWidth={14} strokeLinecap="round" opacity={0.35} />
        ))}
      </g>
      {pins.map((p, i) => {
        const t = span(p.at, p.at + 0.08);
        if (t <= 0) return null;
        const pulse = (ts * 0.8 + i * 0.25) % 1;
        return (
          <g key={i} opacity={t}>
            <circle cx={p.x} cy={p.y} r={30 + 50 * pulse} fill="none" stroke={P.shine} strokeWidth={3} opacity={1 - pulse} />
            <WcSign x={p.x} y={p.y} s={0.9} />
          </g>
        );
      })}
      <Man x={800} y={470} s={1.05} c={P.shine} />
      <Thought x={830} y={120} o={span(0.12, 0.22)}>
        <WcSign x={-22} y={0} s={0.9} />
        <text x={40} y={20} fontSize={56} fontWeight={900} textAnchor="middle" fontFamily={F.head} fill={P.red}>
          ?
        </text>
      </Thought>
    </Svg>
  );
};

/* ------------------------------------------------------------------ long road */

const Road: Obj = () => {
  const { P, m, ts } = useShot();
  const span = useSpan();
  const drive = span(0.05, 0.95);
  const bx = lerp(140, 980, drive);
  const km = Math.round(lerp(0, 120, drive));
  const worry = span(0.4, 0.5);
  return (
    <Svg>
      <rect x={0} y={520} width={W_} height={90} fill={P.line} opacity={0.45} />
      {Array.from({ length: 12 }, (_, i) => (
        <rect key={i} x={((i * 160 - ts * 220) % 1920 + 1920) % 1920 - 160} y={560} width={90} height={10} rx={5} fill={P.card} opacity={0.9} />
      ))}
      <g transform={`translate(${bx} 0)`}>
        <rect x={0} y={330} width={460} height={190} rx={30} fill={P.shine} stroke={P.line} strokeWidth={3} />
        {[30, 130, 230, 330].map((x) => (
          <rect key={x} x={x} y={360} width={80} height={70} rx={10} fill={P.card} opacity={0.95} />
        ))}
        <g transform="translate(270 432) scale(0.42)">
          <circle cx={0} cy={-176} r={24} fill={SKIN} />
          <path d="M -23 -186 L -20 -206 Q 0 -212 20 -206 L 23 -186 Q 0 -190 -23 -186 Z" fill={SKULLCAP} />
        </g>
        {[90, 370].map((x) => (
          <g key={x} transform={`rotate(${ts * 400} ${x} 520)`}>
            <circle cx={x} cy={520} r={38} fill="#1b1b1b" />
            <line x1={x - 22} y1={520} x2={x + 22} y2={520} stroke={P.metal} strokeWidth={6} />
          </g>
        ))}
        <Thought x={290} y={200} o={worry}>
          <WcSign x={-22} y={0} s={0.9} />
          <text x={40} y={20} fontSize={56} fontWeight={900} textAnchor="middle" fontFamily={F.head} fill={P.red}>
            ?
          </text>
        </Thought>
      </g>
      <T x={160} y={140} s={72} c={P.ink} f={headFont(m)} w={900} a="start">
        {km} КМ
      </T>
    </Svg>
  );
};
const W_ = 1600;

/* ------------------------------------------------------------------ do you recognise yourself? */

const Checklist: Obj = ({ p }) => {
  const { P, m } = useShot();
  const span = useSpan();
  const items: string[] = p.items;
  return (
    <Svg>
      <ellipse cx={360} cy={350} rx={210} ry={290} fill={P.card} stroke={P.shine} strokeWidth={14} />
      <ellipse cx={360} cy={350} rx={190} ry={270} fill="none" stroke={P.line} strokeWidth={2} opacity={0.6} />
      <Man x={360} y={560} s={1.45} c={P.shine} o={span(0.02, 0.15)} />
      <path d="M 250 150 L 300 110" stroke="#ffffff" strokeWidth={10} strokeLinecap="round" opacity={0.6} />
      {items.map((it, i) => {
        const at = 0.12 + i * 0.12;
        const t = span(at, at + 0.06);
        const y = 90 + i * 98;
        return (
          <g key={it} opacity={span(0.04 + i * 0.03, 0.12 + i * 0.03)}>
            <rect x={680} y={y - 34} width={60} height={60} rx={12} fill={t > 0 ? P.shine : "none"} stroke={P.shine} strokeWidth={5} />
            {t > 0 ? <path d={`M ${692} ${y - 4} L ${706} ${y + 12} L ${730} ${y - 18}`} fill="none" stroke="#ffffff" strokeWidth={8} strokeLinecap="round" strokeLinejoin="round" opacity={t} /> : null}
            <T x={770} y={y + 12} s={40} c={P.ink} f={headFont(m)} w={900} a="start">
              {it}
            </T>
          </g>
        );
      })}
    </Svg>
  );
};

/* ------------------------------------------------------------------ untreated: growth, retention, complications, delay */

const Growth: Obj = ({ p }) => {
  const { P, m } = useShot();
  const span = useSpan();
  const years = Number(p.years ?? 10);
  const rate = Number(p.rate ?? 1.6);
  const t = span(0.1, 0.8);
  const y = years * t;
  const vol = Math.pow(1 + rate / 100, y);
  const r0 = 170;
  const r = r0 * Math.sqrt(vol);
  return (
    <Svg>
      <circle cx={560} cy={350} r={r0} fill="none" stroke={P.line} strokeWidth={4} strokeDasharray="12 10" />
      <path d={toPath(blob(560, 350, r, r * 0.92, 0.04, 7))} fill={P.tissue} stroke={P.capsule} strokeWidth={5} opacity={0.92} />
      <T x={560} y={370} s={44} c={P.ink} f={headFont(m)} w={900} halo={false}>
        {Math.round(y)} ЙИЛ
      </T>
      <Text3D x={1160} y={300} s={120} f={headFont(m)} depth={8}>
        +{dec((vol - 1) * 100, 0)}%
      </Text3D>
      <T x={1160} y={380} s={34} c={P.muted} f={F.head} w={800}>
        ҲАР ЙИЛИ ≈ {dec(rate)}%
      </T>
    </Svg>
  );
};

const Retention: Obj = () => {
  const { P, m, ts } = useShot();
  const span = useSpan();
  const fill = span(0.05, 0.45);
  const cath = span(0.55, 0.75);
  const drain = span(0.75, 0.95);
  const level = fill * (1 - 0.8 * drain);
  const swell = 1 + 0.12 * fill * (1 - drain);
  const alarm = fill > 0.9 && drain < 0.2 ? 0.5 + 0.5 * Math.sin(ts * 12) : 0;
  const cx = 700;
  const cy = 300;
  return (
    <Svg>
      <g transform={`translate(${cx} ${cy}) scale(${swell}) translate(${-cx} ${-cy})`}>
        <path d={toPath(blob(cx, cy, 220, 190, 0.03, 9))} fill={P.card} stroke={alarm ? P.red : P.line} strokeWidth={7} />
        <clipPath id="retClip">
          <path d={toPath(blob(cx, cy, 212, 182, 0.03, 9))} />
        </clipPath>
        <rect x={cx - 240} y={cy + 190 - 380 * level} width={480} height={400} fill={P.water} opacity={0.75} clipPath="url(#retClip)" />
      </g>
      <path d={toPath(blob(cx, cy + 250, 90, 70, 0.05, 2))} fill={P.tissue} stroke={P.capsule} strokeWidth={4} />
      <g opacity={span(0.15, 0.25) * (1 - cath)}>
        <line x1={cx - 40} y1={cy + 210} x2={cx + 40} y2={cy + 290} stroke={P.red} strokeWidth={12} strokeLinecap="round" />
        <line x1={cx + 40} y1={cy + 210} x2={cx - 40} y2={cy + 290} stroke={P.red} strokeWidth={12} strokeLinecap="round" />
      </g>
      {alarm ? <circle cx={cx} cy={cy} r={280} fill="none" stroke={P.red} strokeWidth={8} opacity={alarm} /> : null}
      {cath > 0 ? <Draw d={`M ${cx} ${cy + 120} L ${cx} ${cy + 330} Q ${cx} 690 ${cx + 300} 690 L 1250 690`} a={0.55} b={0.75} c={P.shine} w={14} /> : null}
      {drain > 0 ? (
        <g opacity={drain}>
          <rect x={1210} y={480} width={150} height={190} rx={20} fill={P.card} stroke={P.line} strokeWidth={4} />
          <rect x={1220} y={660 - 170 * drain} width={130} height={170 * drain} rx={12} fill={P.water} opacity={0.75} />
        </g>
      ) : null}
      <T x={1285} y={440} s={38} c={P.ink} f={headFont(m)} w={900} o={span(0.6, 0.7)}>
        КАТЕТЕР
      </T>
    </Svg>
  );
};

/** Descending steps: what years of obstruction do. */
const Stairs: Obj = ({ p }) => {
  const { P, ts } = useShot();
  const span = useSpan();
  const steps: string[] = p.steps;
  const n = steps.length;
  const icon = (i: number, x: number, y: number) => {
    if (i === 0) return <path d={toPath(blob(x, y, 56, 40, 0.1, 3))} fill={P.card} stroke={P.line} strokeWidth={5} />;
    if (i === 1) return <path d={`M ${x - 40} ${y + 10} L ${x - 20} ${y - 30} L ${x + 25} ${y - 35} L ${x + 45} ${y + 5} L ${x + 15} ${y + 35} L ${x - 25} ${y + 30} Z`} fill={P.metal} stroke={P.line} strokeWidth={4} />;
    if (i === 2)
      return (
        <g>
          {Array.from({ length: 10 }, (_, k) => (
            <line key={k} x1={x} y1={y} x2={x + 52 * Math.cos((k * Math.PI) / 5 + ts)} y2={y + 52 * Math.sin((k * Math.PI) / 5 + ts)} stroke={P.red} strokeWidth={5} strokeLinecap="round" />
          ))}
          <circle cx={x} cy={y} r={34} fill={P.red} />
        </g>
      );
    return <path d={`M ${x - 10} ${y - 50} C ${x - 70} ${y - 50} ${x - 70} ${y + 50} ${x - 10} ${y + 50} C ${x + 20} ${y + 50} ${x + 30} ${y + 25} ${x + 10} ${y + 10} C ${x - 5} ${y} ${x - 5} ${y - 10} ${x + 10} ${y - 20} C ${x + 30} ${y - 35} ${x + 20} ${y - 50} ${x - 10} ${y - 50} Z`} fill={P.tissueDark} stroke={P.line} strokeWidth={4} />;
  };
  const walk = span(0.15, 0.85);
  const pos = walk * (n - 1);
  const k = Math.floor(pos);
  const f = pos - k;
  const sx = (i: number) => 220 + i * 360;
  const sy = (i: number) => 150 + i * 100;
  const mx = lerp(sx(k), sx(Math.min(n - 1, k + 1)), f);
  const my = lerp(sy(k), sy(Math.min(n - 1, k + 1)), f < 0.5 ? 0 : (f - 0.5) * 2);
  return (
    <Svg>
      {steps.map((s, i) => {
        const o = span(0.05 + i * 0.18, 0.15 + i * 0.18);
        return (
          <g key={s} opacity={o}>
            <rect x={sx(i) - 150} y={sy(i)} width={330} height={700 - sy(i)} fill={P.card} stroke={P.shine} strokeWidth={4} opacity={0.9} />
            {icon(i, sx(i) + 10, sy(i) + 80)}
            <T x={sx(i) + 15} y={sy(i) + 170} s={24} c={P.ink} f={F.head} w={900}>
              {s}
            </T>
          </g>
        );
      })}
      <Man x={mx - 60} y={my} s={0.62} pose={f > 0.05 && f < 0.95 ? "walk" : "stand"} ph={pos * 12} c={P.shine} />
    </Svg>
  );
};

/** The later, the harder: a rising difficulty curve; early end green, late end red. */
const Delay: Obj = () => {
  const { P, m } = useShot();
  const span = useSpan();
  const x0 = 260;
  const x1 = 1340;
  const base = 560;
  const top = 120;
  const curve = `M ${x0} ${base - 40} C ${x0 + 500} ${base - 60} ${x1 - 300} ${base - 160} ${x1} ${top}`;
  const run = span(0.12, 0.75);
  return (
    <Svg>
      <defs>
        <linearGradient id="delayGrad" x1={x0} x2={x1} y1={0} y2={0} gradientUnits="userSpaceOnUse">
          <stop offset="0" stopColor={P.green} />
          <stop offset="0.5" stopColor={P.gold} />
          <stop offset="1" stopColor={P.red} />
        </linearGradient>
      </defs>
      <line x1={x0} y1={base} x2={x1 + 20} y2={base} stroke={P.line} strokeWidth={4} />
      <line x1={x0} y1={base} x2={x0} y2={top - 30} stroke={P.line} strokeWidth={4} />
      <T x={x0 - 20} y={top - 44} s={28} c={P.muted} f={F.head} w={800} a="start">
        ДАВОЛАШ ҚИЙИНЛИГИ
      </T>
      <T x={x1 + 20} y={base + 60} s={28} c={P.muted} f={F.head} w={800} a="end">
        ЙИЛЛАР
      </T>
      <Draw d={curve} a={0.12} b={0.75} c="url(#delayGrad)" w={12} />
      <g opacity={span(0.2, 0.3)}>
        <circle cx={x0 + 40} cy={base - 42} r={16} fill={P.green} />
        <T x={x0 + 70} y={base - 130} s={36} c={P.green} f={headFont(m)} w={900} a="start">
          ЭРТА — ОСОНРОҚ
        </T>
      </g>
      <g opacity={span(0.72, 0.82)}>
        <circle cx={x1} cy={top} r={18} fill={P.red} />
        <T x={x1 - 40} y={top - 30} s={36} c={P.red} f={headFont(m)} w={900} a="end">
          КЕЧ — ҚИЙИНРОҚ
        </T>
      </g>
      {run > 0 && run < 1 ? <Glow x={lerp(x0, x1, run)} y={lerp(base - 40, top, Math.pow(run, 2.2))} r={10} c={P.glow} /> : null}
    </Svg>
  );
};

/* ------------------------------------------------------------------ the patient, big and expressive (covers, hook shots) */

/** Older man in a white yaktak and black doppi sitting on the bed edge at night, hand on his lower belly, worried face;
 *  red pain glow, digital clock, glowing WC sign. Composed for the cover disc (art scale 1.2, y -80): x 470-1050, y 110-625.
 *  p.time = clock text ("03:00"), p.day = true for a daylight room. */
/** Patient `scene: "road"` backdrop: warm evening sky, low sun, hills, a road to the horizon and a sign with the
 *  far cities (default by road: Тошкент ≈ 445 км, Фарғона ≈ 625 км). Same 440..1160 window as the room. */
const RoadScene: React.FC<{ ts: number; to?: { label: string; km: string }[] }> = ({ ts, to }) => {
  const signs = to ?? [{ label: "ТОШКЕНТ", km: "445 КМ" }, { label: "ФАРҒОНА", km: "625 КМ" }];
  return (
    <g>
      <defs>
        <linearGradient id="rdSky" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#f2a33a" />
          <stop offset="0.55" stopColor="#ffd88a" />
          <stop offset="1" stopColor="#fff1cf" />
        </linearGradient>
        <radialGradient id="rdSun" cx="50%" cy="50%" r="50%">
          <stop offset="0" stopColor="#fff6d8" />
          <stop offset="0.5" stopColor="#ffe08a" stopOpacity="0.9" />
          <stop offset="1" stopColor="#ffd06a" stopOpacity="0" />
        </radialGradient>
      </defs>
      <rect x={440} y={-20} width={720} height={740} rx={40} fill="url(#rdSky)" />
      <circle cx={580} cy={330} r={130 + 6 * Math.sin(ts * 2)} fill="url(#rdSun)" />
      <circle cx={580} cy={330} r={52} fill="#fff4d0" />
      <path d="M 440 370 Q 520 300 610 350 Q 700 290 800 345 Q 900 300 1000 340 Q 1080 310 1160 350 L 1160 720 L 440 720 Z" fill="#c8924a" />
      <path d="M 440 400 Q 560 360 700 395 Q 860 360 1000 390 Q 1090 375 1160 395 L 1160 720 L 440 720 Z" fill="#e2bb78" />
      {/* the road runs from the foreground to the horizon */}
      <path d="M 500 720 L 1160 720 L 1160 640 L 1012 392 L 990 392 Z" fill="#4b4b55" />
      {[0, 1, 2, 3].map((i) => {
        const t0 = (i + ((ts * 0.6) % 1)) / 4;
        const ya = 392 + 328 * t0 * t0, yb = 392 + 328 * Math.min(1, (t0 + 0.09) ** 2);
        const xa = 1001 + 55 * t0 * t0, xb = 1001 + 55 * Math.min(1, (t0 + 0.09) ** 2);
        return <line key={i} x1={xa} y1={ya} x2={xb} y2={yb} stroke="#ffe7a3" strokeWidth={3 + 9 * t0} strokeLinecap="round" />;
      })}
      {/* road sign: arrows to the far cities */}
      <rect x={1052} y={110} width={14} height={420} rx={4} fill="#6d6a64" />
      {signs.slice(0, 2).map((s, i) => {
        const y = 120 + i * 118;
        return (
          <g key={i}>
            <path d={`M 920 ${y} L 1104 ${y} L 1138 ${y + 50} L 1104 ${y + 100} L 920 ${y + 100} Q 910 ${y + 100} 910 ${y + 90} L 910 ${y + 10} Q 910 ${y} 920 ${y} Z`} fill="#1f6b3a" stroke="#ffffff" strokeWidth={5} />
            <text x={1012} y={y + 44} fontSize={30} fontWeight={900} textAnchor="middle" fontFamily={F.head} fill="#ffffff">{s.label}</text>
            <text x={1012} y={y + 86} fontSize={34} fontWeight={900} textAnchor="middle" fontFamily={F.head} fill="#ffd23f">{s.km}</text>
          </g>
        );
      })}
    </g>
  );
};

const Patient: Obj = ({ p }) => {
  const { ts } = useShot();
  const calm = p.mood === "calm"; // relieved morning after treatment: smile, open eyes, no pain
  const day = !!p.day || calm;
  const showRoom = p.layer !== "fg"; // "bg" = room only, "fg" = man only (cover pop-out), default both
  const showMan = p.layer !== "bg";
  const road = p.scene === "road"; // cover of film 2: roadside, sign to the far cities, travel bag in his hand
  const pulse = (ts * 0.9) % 1;
  const skin = SKIN;
  const shirt = "#fbf8f1";
  const pants = "#3b3f4a";
  return (
    <Svg>
      <defs>
        <radialGradient id="ptRoom" cx="50%" cy="35%" r="65%">
          <stop offset="0" stopColor={day ? "#fff6dc" : "#2c3a6b"} />
          <stop offset="1" stopColor={day ? "#f1d9a0" : "#0d1330"} />
        </radialGradient>
        <radialGradient id="ptPain" cx="50%" cy="50%" r="50%">
          <stop offset="0" stopColor="#ff2e4a" stopOpacity="0.75" />
          <stop offset="1" stopColor="#ff2e4a" stopOpacity="0" />
        </radialGradient>
        <radialGradient id="ptLamp" cx="50%" cy="50%" r="50%">
          <stop offset="0" stopColor="#ffd56b" stopOpacity="0.7" />
          <stop offset="1" stopColor="#ffd56b" stopOpacity="0" />
        </radialGradient>
      </defs>
      {showRoom && road ? <RoadScene ts={ts} to={p.to} /> : null}
      {showRoom && !road ? (
      <g>
      <rect x={440} y={-20} width={720} height={740} rx={40} fill="url(#ptRoom)" />
      {/* window with the moon (or sun) */}
      <rect x={590} y={120} width={120} height={140} rx={10} fill={day ? "#bfe6ff" : "#18224d"} stroke="#c9a96e" strokeWidth={6} />
      <line x1={650} y1={120} x2={650} y2={260} stroke="#c9a96e" strokeWidth={4} />
      <line x1={590} y1={190} x2={710} y2={190} stroke="#c9a96e" strokeWidth={4} />
      {day ? (
        <circle cx={680} cy={155} r={20} fill="#ffc94a" />
      ) : (
        <g>
          <path d="M 684 136 a 22 22 0 1 0 12 40 a 17 17 0 1 1 -12 -40 Z" fill="#ffe7a3" />
          {[[608, 140], [620, 232], [668, 240], [700, 222]].map(([x, y], i) => (
            <circle key={i} cx={x} cy={y} r={2.5} fill="#fff" opacity={0.6 + 0.4 * Math.sin(ts * 3 + i)} />
          ))}
        </g>
      )}
      {/* glowing WC sign on the wall */}
      <circle cx={960} cy={215} r={70} fill="url(#ptLamp)" opacity={0.8 + 0.2 * Math.sin(ts * 4)} />
      <rect x={920} y={189} width={80} height={54} rx={12} fill="#ffc94a" />
      <text x={960} y={228} fontSize={32} fontWeight={900} textAnchor="middle" fontFamily={F.head} fill="#15110a">WC</text>
      {/* bed */}
      <rect x={470} y={420} width={450} height={70} rx={18} fill={day ? "#ffffff" : "#d9def0"} />
      <path d="M 470 430 Q 600 400 700 440 L 700 490 L 470 490 Z" fill="#c9a96e" opacity={0.85} />
      <rect x={470} y={488} width={450} height={26} rx={8} fill="#7a5a2e" />
      {/* nightstand + clock */}
      <rect x={930} y={480} width={110} height={180} rx={10} fill="#6b4c24" />
      <rect x={920} y={420} width={130} height={62} rx={12} fill="#0b0b0b" stroke="#c9a96e" strokeWidth={3} />
      <text x={985} y={465} fontSize={38} fontWeight={800} textAnchor="middle" fontFamily={F.mono} fill="#ff3b4f" style={{ filter: "drop-shadow(0 0 8px #ff2e4a)" }}>
        {p.time ?? "03:00"}
      </text>
      </g>
      ) : null}
      {showMan ? (
      <g>
      {/* legs and slippers */}
      <path d="M 745 470 L 760 600 L 790 600 L 800 480 Z" fill={pants} />
      <path d="M 815 480 L 825 600 L 855 600 L 865 470 Z" fill={pants} />
      <ellipse cx={772} cy={612} rx={34} ry={13} fill="#7a5a2e" />
      <ellipse cx={842} cy={612} rx={34} ry={13} fill="#7a5a2e" />
      {/* torso: white yaktak with gold trim */}
      <path d="M 735 270 Q 800 250 865 270 L 885 480 Q 800 500 715 480 Z" fill={shirt} stroke="#d8ccb4" strokeWidth={3} />
      <path d="M 800 262 L 800 330" stroke="#c9a96e" strokeWidth={5} />
      {/* pain glow at the lower belly */}
      {calm ? null : (
        <g>
          <circle cx={812} cy={458} r={90} fill="url(#ptPain)" />
          <circle cx={812} cy={458} r={45 + 55 * pulse} fill="none" stroke="#ff2e4a" strokeWidth={5} opacity={1 - pulse} />
        </g>
      )}
      {/* arms: right hand on the belly, left hand pressing the bed */}
      <path d="M 860 285 Q 905 360 880 420 Q 860 445 830 440" fill="none" stroke={shirt} strokeWidth={34} strokeLinecap="round" />
      <path d="M 860 285 Q 905 360 880 420 Q 860 445 830 440" fill="none" stroke="#d8ccb4" strokeWidth={2} />
      <ellipse cx={822} cy={438} rx={26} ry={20} fill={skin} />
      {road ? (
        <g>
          {/* left arm down, carrying a travel bag */}
          <path d="M 740 285 Q 712 380 708 470" fill="none" stroke={shirt} strokeWidth={34} strokeLinecap="round" />
          <path d="M 676 505 Q 676 470 708 470 Q 740 470 740 505" fill="none" stroke="#4a3216" strokeWidth={9} />
          <rect x={628} y={500} width={160} height={108} rx={20} fill="#8a5a26" stroke="#4a3216" strokeWidth={4} />
          <rect x={628} y={538} width={160} height={14} fill="#6b4419" />
          <rect x={696} y={530} width={24} height={30} rx={5} fill="#ffc94a" />
          <ellipse cx={708} cy={478} rx={22} ry={18} fill={skin} />
        </g>
      ) : (
        <g>
          <path d="M 740 285 Q 700 360 705 440" fill="none" stroke={shirt} strokeWidth={34} strokeLinecap="round" />
          <ellipse cx={705} cy={452} rx={22} ry={18} fill={skin} />
        </g>
      )}
      {/* head */}
      <rect x={784} y={235} width={32} height={30} fill={skin} />
      <circle cx={800} cy={190} r={66} fill={skin} />
      <ellipse cx={734} cy={196} rx={11} ry={18} fill={skin} />
      <ellipse cx={866} cy={196} rx={11} ry={18} fill={skin} />
      {/* doppi */}
      <path d="M 738 160 L 744 118 Q 800 100 856 118 L 862 160 Q 800 150 738 160 Z" fill={SKULLCAP} />
      {[-34, -12, 12, 34].map((dx) => (
        <path key={dx} d={`M ${800 + dx} 120 q 7 12 0 24 q -7 -12 0 -24 Z`} fill="#ffffff" opacity={0.9} />
      ))}
      {calm ? (
        <g>
          {/* relaxed brows, open smiling eyes */}
          <path d="M 762 166 q 14 -8 28 -2" fill="none" stroke="#6d6a64" strokeWidth={6} strokeLinecap="round" />
          <path d="M 810 164 q 14 -6 28 2" fill="none" stroke="#6d6a64" strokeWidth={6} strokeLinecap="round" />
          <circle cx={778} cy={186} r={6} fill="#2b2118" />
          <circle cx={822} cy={186} r={6} fill="#2b2118" />
          <path d="M 768 196 q 10 6 20 0 M 812 196 q 10 6 20 0" fill="none" stroke="#c98e66" strokeWidth={2.5} />
        </g>
      ) : (
        <g>
          {/* worried brows (inner ends raised), squeezed eyes, forehead lines */}
          <path d="M 760 172 L 790 162" stroke="#6d6a64" strokeWidth={6} strokeLinecap="round" />
          <path d="M 810 162 L 840 172" stroke="#6d6a64" strokeWidth={6} strokeLinecap="round" />
          <path d="M 766 186 q 12 -7 24 0" fill="none" stroke="#3a2a1e" strokeWidth={4} strokeLinecap="round" />
          <path d="M 810 186 q 12 -7 24 0" fill="none" stroke="#3a2a1e" strokeWidth={4} strokeLinecap="round" />
          <path d="M 776 150 q 24 -6 48 0" fill="none" stroke="#c98e66" strokeWidth={2.5} />
        </g>
      )}
      <path d="M 798 196 q -6 16 4 20" fill="none" stroke="#c98e66" strokeWidth={3} />
      {/* grey beard and moustache, frowning mouth */}
      <path d="M 742 200 Q 746 262 800 276 Q 854 262 858 200 Q 846 236 800 240 Q 754 236 742 200 Z" fill={BEARD} />
      <path d="M 776 222 Q 800 210 824 222 Q 800 226 776 222 Z" fill={BEARD} />
      <path d={calm ? "M 784 230 q 16 12 32 0" : "M 788 236 q 12 -8 24 0"} fill="none" stroke="#7a3b2e" strokeWidth={4} strokeLinecap="round" />
      {calm ? null : <path d="M 856 140 q 8 14 0 22 q -8 -8 0 -22 Z" fill="#7fd3ff" />}
      {p.thought ? (
        <g transform={`${p.thoughtSide === "right" ? "translate(1600 0) scale(-1 1) translate(720 130) scale(0.75) translate(-720 -130) " : ""}translate(0 ${Math.sin(ts * 1.6) * 4})`}>
          {/* thought bubble: what he is afraid of (p.thought = "scalpel"); p.thoughtSide "right" mirrors it */}
          <circle cx={706} cy={118} r={9} fill="#ffffff" opacity={0.95} />
          <circle cx={680} cy={92} r={14} fill="#ffffff" opacity={0.95} />
          <ellipse cx={600} cy={40} rx={86} ry={62} fill="#ffffff" stroke="#c9a96e" strokeWidth={4} />
          <g transform="translate(588 40) rotate(-35)">
            <rect x={-46} y={-7} width={44} height={14} rx={5} fill="#3b3f4a" />
            <path d="M -2 -7 L 40 -7 Q 52 0 40 7 L -2 7 Z" fill="#c9cdd4" stroke="#7a7f88" strokeWidth={2} />
          </g>
          <text x={648} y={62} fontSize={56} fontWeight={900} fill="#ff2e4a" fontFamily="sans-serif" transform={p.thoughtSide === "right" ? "translate(1312 0) scale(-1 1)" : undefined}>?</text>
        </g>
      ) : null}
      </g>
      ) : null}
    </Svg>
  );
};

export const LIFE_OBJECTS: Record<string, Obj> = {
  patient: Patient,
  halfMen: HalfMen,
  squeeze: Squeeze,
  dayNight: DayNight,
  dayFreq: DayFreq,
  urgency: Urgency,
  nightWake: NightWake,
  dribble: Dribble,
  ablution: Ablution,
  reWudu: ReWudu,
  mosque: Mosque,
  gathering: Gathering,
  whereWc: WhereWc,
  road: Road,
  checklist: Checklist,
  growth: Growth,
  retention: Retention,
  stairs: Stairs,
  delay: Delay,
};
