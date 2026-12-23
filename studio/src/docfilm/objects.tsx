/**
 * DocFilm object library: one animated object per shot `kind` (any job's shots.json; catalogue: CATALOG.md).
 * Every object draws in a 1600 x 700 stage (viewBox), takes its numbers from `p`, and moves only by shot
 * progress k (useShot/useSpan/usePopAt), so a re-timed shot (after voicing) keeps its choreography.
 */
import { evolvePath, getLength, getPointAtLength } from "@remotion/paths";
import React from "react";
import { random } from "remotion";
import { LottieAsset } from "../shared/FxKit";
import { Morcellation, ProstateSection } from "../medkit/art/heroes";
import { SceneClock } from "../medkit/ui/kit";
import { blob, dropShape, toPath } from "../medkit/util";
import { clamp, usePopAt, useShot, useSpan } from "./kit";

/** getPointAtLength that never returns null (paths here are static and non-empty). */
export const ptAt = (d: string, len: number) => getPointAtLength(d, len) ?? { x: 0, y: 0 };
import { F, Pal, headFont, look } from "./theme";
import { txChildren, useTx } from "./script";

export type P = Record<string, any>;
export type Obj = React.FC<{ p: P }>;

export const W = 1600;
export const H = 700;
export const Svg: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const { P } = useShot();
  return (
    <svg viewBox={`0 0 ${W} ${H}`} width={W} height={H} style={{ overflow: "visible" }}>
      <defs>
        <pattern id="hatch" width="9" height="9" patternUnits="userSpaceOnUse" patternTransform="rotate(35)">
          <line x1="0" y1="0" x2="0" y2="9" stroke={P.ink} strokeWidth="1.6" opacity="0.35" />
        </pattern>
        <pattern id="hatch2" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(-40)">
          <line x1="0" y1="0" x2="0" y2="7" stroke={P.ink} strokeWidth="1.2" opacity="0.3" />
        </pattern>
      </defs>
      {children}
    </svg>
  );
};

/** Engraving shading (archive era only): the same outline filled with a line pattern, densest at the edge. */
const Hatch: React.FC<{ d: string; o?: number; cross?: boolean }> = ({ d, o = 1, cross }) => {
  const { m } = useShot();
  const a = (1 - m) * o;
  if (a <= 0.01) return null;
  return (
    <g opacity={a} style={{ pointerEvents: "none" }}>
      <path d={d} fill="url(#hatch)" />
      {cross ? <path d={d} fill="url(#hatch2)" /> : null}
    </g>
  );
};

/** Hand-drawn annotation: a wobbly pencil ellipse or underline that draws itself (red pencil in the
 *  white chalk on the black era, black marker on the white era). */
export const Annot: React.FC<{ x: number; y: number; rx: number; ry?: number; at: number; kind?: "circle" | "underline"; seed?: string }> = ({ x, y, rx, ry = rx * 0.55, at, kind = "circle", seed = "a" }) => {
  const { P } = useShot();
  const col = P.ink;
  let d = "";
  if (kind === "circle") {
    const n = 40;
    for (let i = 0; i <= n + 4; i++) {
      const a = -2.2 + (i / n) * 2 * Math.PI;
      const w = 1 + 0.06 * Math.sin(3 * a + random(`an${seed}`) * 6) + (i > n ? 0.08 : 0);
      d += `${i ? "L" : "M"} ${(x + rx * w * Math.cos(a)).toFixed(1)} ${(y + ry * w * Math.sin(a)).toFixed(1)} `;
    }
  } else {
    d = `M ${x - rx} ${y + 4} Q ${x - rx * 0.2} ${y - 6} ${x + rx * 0.4} ${y + 2} T ${x + rx} ${y - 3} M ${x - rx * 0.7} ${y + 16} Q ${x} ${y + 8} ${x + rx * 0.8} ${y + 14}`;
  }
  return <Draw d={d} a={at} b={at + 0.12} c={col} w={kind === "circle" ? 6 : 7} o={0.9} />;
};
export const fmt = (n: number) => String(Math.round(n)).replace(/\B(?=(\d{3})+(?!\d))/g, " ");
export const dec = (n: number, d = 1) => n.toFixed(d).replace(".", ",");
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;

/** Text in SVG with the era's faces. Text on the open background gets a halo in the background colour
 *  (paint-order stroke), so chart lines, grids and rings passing behind never cut through a label.
 *  Text on a filled chip (white/card/bg1 ink) or with halo={false} is drawn plain. */
export const T: React.FC<{ x: number; y: number; s: number; c: string; w?: number; a?: "start" | "middle" | "end"; f?: string; o?: number; ls?: number; halo?: boolean; children: React.ReactNode }> = ({ x, y, s, c, w = 700, a = "middle", f, o = 1, ls = 0, halo, children }) => {
  const { P } = useShot();
  const tx = useTx();
  const onChip = c === "#fff" || c === "#ffffff" || c === P.card || c === P.bg1 || c === "none";
  const h = halo ?? !onChip;
  return (
    <text x={x} y={y} fontSize={s} fill={c} fontWeight={w} textAnchor={a} fontFamily={f} opacity={o} letterSpacing={ls} {...(h ? { stroke: P.bg0, strokeWidth: Math.min(12, Math.max(5, s * 0.16)), strokeLinejoin: "round" as const, strokeOpacity: 0.92, paintOrder: "stroke" } : {})}>
      {txChildren(children, tx)}
    </text>
  );
};

/** Extruded 3D number/word in SVG: darker gold layers stepped down-right, a polished-gold face on top. */
/** A 3D numeral/word; `a` anchors it like SVG text-anchor (default centred). */
export const Text3D: React.FC<{ x: number; y: number; s: number; f?: string; w?: number; depth?: number; a?: "start" | "middle" | "end"; children: React.ReactNode }> = ({ x, y, s, f, w = 900, depth = 12, a = "middle", children }) => {
  const { m, P } = useShot();
  const text = txChildren(children, useTx());
  const L = look();
  const side = m < 0.5 ? L.side3d.dark : L.side3d.light;
  return (
    <g>
      {Array.from({ length: depth }, (_, i) => (
        <text key={i} x={x + (depth - i) * 1.1} y={y + (depth - i) * 1.5} fontSize={s} fontWeight={w} textAnchor={a} fontFamily={f} fill={i < depth / 2 ? side[0] : side[1]}>
          {text}
        </text>
      ))}
      <text x={x} y={y} fontSize={s} fontWeight={w} textAnchor={a} fontFamily={f} fill={P.shine} stroke={m < 0.5 ? L.rim3d.dark : L.rim3d.light} strokeWidth={1.2} strokeOpacity={0.6}>
        {text}
      </text>
    </g>
  );
};

/** A person pictogram centred at (x, y) with height ~ 2.1 s. */
export const Person: React.FC<{ x: number; y: number; s: number; fill: string; o?: number; sc?: number }> = ({ x, y, s, fill, o = 1, sc = 1 }) => (
  <g transform={`translate(${x} ${y}) scale(${sc})`} opacity={o}>
    <circle cx={0} cy={-0.62 * s} r={0.3 * s} fill={fill} />
    <path d={`M ${-0.42 * s} ${0.62 * s} Q ${-0.42 * s} ${-0.2 * s} 0 ${-0.2 * s} Q ${0.42 * s} ${-0.2 * s} ${0.42 * s} ${0.62 * s} Z`} fill={fill} />
  </g>
);

/** Blood drop path centred at (x, y). */
export const Drop: React.FC<{ x: number; y: number; r: number; fill: string; o?: number }> = ({ x, y, r, fill, o = 1 }) => (
  <path d={toPath(dropShape(x, y, r))} fill={fill} opacity={o} />
);

/** Stroke that draws itself between shot progress a..b. */
export const Draw: React.FC<{ d: string; a: number; b: number; c: string; w: number; dash?: string; o?: number; cap?: "round" | "butt" }> = ({ d, a, b, c, w, dash, o = 1, cap = "round" }) => {
  const span = useSpan();
  const t = span(a, b);
  if (t <= 0) return null;
  const ev = evolvePath(Math.max(0.0001, t), d);
  return dash ? (
    <g>
      <mask id={`m${a}${b}${d.length}`}>
        <path d={d} fill="none" stroke="#fff" strokeWidth={w + 4} strokeDasharray={ev.strokeDasharray} strokeDashoffset={ev.strokeDashoffset} strokeLinecap={cap} />
      </mask>
      <path d={d} fill="none" stroke={c} strokeWidth={w} strokeDasharray={dash} mask={`url(#m${a}${b}${d.length})`} opacity={o} strokeLinecap={cap} />
    </g>
  ) : (
    <path d={d} fill="none" stroke={c} strokeWidth={w} strokeDasharray={ev.strokeDasharray} strokeDashoffset={ev.strokeDashoffset} strokeLinecap={cap} opacity={o} />
  );
};

export const Glow: React.FC<{ x: number; y: number; r: number; c: string; o?: number }> = ({ x, y, r, c, o = 1 }) => (
  <g opacity={o}>
    <circle cx={x} cy={y} r={r * 2.6} fill={c} opacity={0.15} />
    <circle cx={x} cy={y} r={r * 1.5} fill={c} opacity={0.35} />
    <circle cx={x} cy={y} r={r} fill="#ffffff" />
  </g>
);

/** Small timeline used by chapter cards and the prolog/epilog. */
const MiniTimeline: React.FC<{ y: number; x0: number; x1: number; active: number; big?: boolean; appear?: [number, number]; sweep?: boolean }> = ({ y, x0, x1, active, big, appear = [0, 0.3], sweep }) => {
  const { P, m, timeline } = useShot();
  const span = useSpan();
  const n = timeline.length;
  const xs = timeline.map((_, i) => lerp(x0, x1, n === 1 ? 0 : i / (n - 1)));
  const lineT = span(appear[0], appear[1]);
  const run = sweep ? span(0.15, 0.8) : 1;
  const runX = lerp(x0, x1, run);
  return (
    <g>
      <line x1={x0} y1={y} x2={lerp(x0, x1, lineT)} y2={y} stroke={P.line} strokeWidth={big ? 5 : 3} strokeLinecap="round" />
      {sweep ? <line x1={x0} y1={y} x2={runX} y2={y} stroke={P.shine} strokeWidth={big ? 7 : 4} strokeLinecap="round" /> : null}
      {sweep && run > 0 && run < 1 ? <Glow x={runX} y={y} r={8} c={P.glow} /> : null}
      {timeline.map((t, i) => {
        const on = sweep ? runX >= xs[i] - 2 : i === active || active < 0;
        const pop = span(appear[0] + (i / n) * (appear[1] - appear[0]), appear[0] + ((i + 1) / n) * (appear[1] - appear[0]));
        const col = on ? P.shine : P.muted;
        const r = (big ? 16 : 11) * (i === active ? 1.35 : 1);
        return (
          <g key={i} opacity={pop * (on ? 1 : 0.55)}>
            <circle cx={xs[i]} cy={y} r={r} fill={col} stroke={P.bg0} strokeWidth={4} />
            <T x={xs[i]} y={y - (big ? 40 : 28)} s={big ? 44 : 26} c={on ? P.ink : P.muted} f={big ? headFont(m) : F.mono} w={800}>
              {t.year}
            </T>
            <T x={xs[i]} y={y + (big ? 62 : 44)} s={big ? 30 : 20} c={on ? P.ink : P.muted} f={F.head} w={800} ls={1}>
              {t.label}
            </T>
          </g>
        );
      })}
    </g>
  );
};

/* ------------------------------------------------------------------ prolog / chapters */

/** Archive props behind an object: typed sheets, a photo corner, a stamp (fade out in the laser era). */
const PaperStack: React.FC = () => {
  const { P, m, frame } = useShot();
  const o = 1 - m;
  if (o <= 0.01) return null;
  const sheets = [
    { x: 170, y: 120, r: -7, w: 330, h: 420 },
    { x: 1110, y: 90, r: 6, w: 340, h: 440 },
    { x: 1180, y: 330, r: -3, w: 260, h: 300 },
  ];
  return (
    <g opacity={o * 0.9}>
      {sheets.map((s, i) => (
        <g key={i} transform={`rotate(${s.r + Math.sin(frame / 60 + i) * 0.4} ${s.x + s.w / 2} ${s.y + s.h / 2})`}>
          <rect x={s.x + 8} y={s.y + 10} width={s.w} height={s.h} fill="rgba(0,0,0,0.12)" />
          <rect x={s.x} y={s.y} width={s.w} height={s.h} fill={P.card} stroke={P.faint} strokeWidth={2} />
          {Array.from({ length: Math.floor(s.h / 34) - 2 }, (_, j) => (
            <line key={j} x1={s.x + 30} y1={s.y + 60 + j * 30} x2={s.x + s.w - 30 - (random(`ps${i}${j}`) * 90)} y2={s.y + 60 + j * 30} stroke={P.faint} strokeWidth={7} strokeLinecap="round" />
          ))}
          {i === 1 ? <rect x={s.x + s.w - 120} y={s.y + 30} width={90} height={110} fill={P.bg1} stroke={P.line} strokeWidth={2} opacity={0.6} /> : null}
        </g>
      ))}
    </g>
  );
};

const Calendar: Obj = ({ p }) => {
  const { P, m } = useShot();
  const span = useSpan();
  const pop = usePopAt(0.02);
  const from = Number(p.year);
  const to = p.to ? Number(p.to) : from;
  const run = p.to ? span(0.1, 0.5) : 0;
  const yf = lerp(from, to, run);
  const year = Math.floor(yf);
  const frac = p.to && run < 1 ? yf - year : 0;
  const cx = 800;
  const top = 70;
  const w = 440;
  const h = 520;
  const laser = p.laser ? span(0.55, 0.8) : 0;
  return (
    <Svg>
      <PaperStack />
      {/* the laser line runs behind the calendar card, never across the year */}
      {laser > 0 ? (
        <g>
          <line x1={0} y1={360} x2={W * laser} y2={360} stroke={P.glow} strokeWidth={14} opacity={0.25} />
          <line x1={0} y1={360} x2={W * laser} y2={360} stroke="#ffffff" strokeWidth={3} />
          {laser < 1 ? <Glow x={W * laser} y={360} r={10} c={P.glow} /> : null}
        </g>
      ) : null}
      <g transform={`translate(${cx} ${top + h / 2}) scale(${0.85 + 0.15 * clamp(pop)}) translate(${-cx} ${-(top + h / 2)})`} opacity={clamp(pop * 1.4)}>
        <rect x={cx - w / 2 + 14} y={top + 16} width={w} height={h} rx={18} fill="rgba(0,0,0,0.18)" />
        <rect x={cx - w / 2} y={top} width={w} height={h} rx={18} fill={P.card} stroke={P.line} strokeWidth={3} />
        <rect x={cx - w / 2} y={top} width={w} height={96} rx={18} fill={P.shine} />
        <rect x={cx - w / 2} y={top + 60} width={w} height={36} fill={P.shine} />
        {[-110, 110].map((dx) => (
          <g key={dx}>
            <circle cx={cx + dx} cy={top + 8} r={16} fill={P.bg1} stroke={P.line} strokeWidth={3} />
            <rect x={cx + dx - 5} y={top - 26} width={10} height={40} rx={5} fill={P.metal} />
          </g>
        ))}
        <T x={cx} y={top + 66} s={34} c={P.card} f={F.mono} w={400} ls={6}>
          ЙИЛ
        </T>
        {/* while a page flips, the next year waits underneath and the page on top is the current year, drawn exactly
            like the resting page: the first frame of a flip used to cover the gold year with a grey one (a blink) */}
        <Text3D x={cx} y={top + 330} s={168} f={headFont(m)} depth={10}>
          {frac > 0 ? Math.min(Math.max(from, to), year + 1) : year}
        </Text3D>
        {[1, 2, 3, 4, 5, 6, 7].map((i) => (
          <line key={i} x1={cx - 170 + (i - 1) * 56} y1={top + 420} x2={cx - 150 + (i - 1) * 56} y2={top + 420} stroke={P.faint} strokeWidth={10} strokeLinecap="round" />
        ))}
        {frac > 0 ? (
          <g opacity={1 - frac} transform={`translate(0 ${-frac * 160}) rotate(${-10 * frac} ${cx} ${top + 96})`}>
            <rect x={cx - w / 2} y={top + 96} width={w} height={(h - 96) * (1 - frac * 0.6)} fill={P.card} />
            <Text3D x={cx} y={top + 330} s={168} f={headFont(m)} depth={10}>
              {year}
            </Text3D>
            {[1, 2, 3, 4, 5, 6, 7].map((i) => (
              <line key={i} x1={cx - 170 + (i - 1) * 56} y1={top + 420} x2={cx - 150 + (i - 1) * 56} y2={top + 420} stroke={P.faint} strokeWidth={10} strokeLinecap="round" />
            ))}
          </g>
        ) : null}
      </g>
    </Svg>
  );
};

const TitleTimeline: Obj = ({ p }) => {
  const { P, m, frame, fps } = useShot();
  const words = String(p.title).split(" ");
  return (
    <div style={{ position: "relative", width: W, height: H }}>
      <div style={{ position: "absolute", top: 10, left: 0, right: 0, textAlign: "center", fontFamily: headFont(m), fontWeight: 900, fontSize: 84, lineHeight: 1.08, color: P.ink, textWrap: "balance" as any, padding: "0 140px" }}>
        {words.map((w, i) => {
          const s = Math.min(1, Math.max(0, (frame - 3 - i * 3) / (0.35 * fps)));
          return (
            <span key={i} style={{ display: "inline-block", marginRight: 26, opacity: s, translate: `0 ${(1 - s) * 30}px` }}>
              {w}
            </span>
          );
        })}
      </div>
      <div style={{ position: "absolute", inset: 0 }}>
        <Svg>
          <MiniTimeline y={460} x0={200} x1={1400} active={-1} big appear={[0.15, 0.55]} sweep={!!p.sweep} />
        </Svg>
      </div>
    </div>
  );
};

/** Chapter numeral as a real 3D object: 18 extruded gold layers in CSS 3D space, turning slowly. */
const Numeral3D: React.FC<{ text: string; pop: number }> = ({ text, pop }) => {
  const { ts, m } = useShot();
  const ry = -28 + 56 * (0.5 + 0.5 * Math.sin(ts * 0.9 - 1.2));
  const rx = 8 * Math.sin(ts * 0.6);
  const layers = 18;
  const face = m < 0.5 ? look().face3d.dark : look().face3d.light;
  const sweep = ((ts * 30) % 140) - 20;
  return (
    <div style={{ width: W, height: 300, perspective: 1100, display: "flex", justifyContent: "center", alignItems: "center", opacity: pop }}>
      <div style={{ position: "relative", transformStyle: "preserve-3d", transform: `rotateY(${ry}deg) rotateX(${rx}deg) scale(${0.7 + 0.3 * pop})`, fontFamily: look().titleFont(0), fontWeight: look().titleWeight(0), fontSize: 250, lineHeight: 1 }}>
        {Array.from({ length: layers }, (_, i) => (
          <div key={i} style={{ position: "absolute", inset: 0, transform: `translateZ(${-i * 2.2}px)`, color: i === layers - 1 ? "rgba(0,0,0,0.35)" : look().name === "golden" ? `hsl(40, 90%, ${(m < 0.5 ? 34 : 30) - i * 0.9}%)` : (m < 0.5 ? look().side3d.dark : look().side3d.light)[i < layers / 2 ? 1 : 0] }}>
            {text}
          </div>
        ))}
        <div
          style={{
            position: "relative", transform: "translateZ(1px)", color: "transparent",
            backgroundImage: `linear-gradient(110deg, ${face[0]} 0%, ${face[1]} ${sweep - 12}%, ${face[2]} ${sweep}%, ${face[1]} ${sweep + 12}%, ${face[0]} 100%)`,
            WebkitBackgroundClip: "text", backgroundClip: "text",
          }}
        >
          {text}
        </div>
      </div>
    </div>
  );
};

const Chapter: Obj = ({ p }) => {
  const { P, m } = useShot();
  const span = useSpan();
  const pop = usePopAt(0.02, 15);
  const nameT = span(0.12, 0.35);
  return (
    <Svg>
      {p.num ? (
        <foreignObject x={0} y={-20} width={W} height={300} style={{ overflow: "visible" }}>
          <Numeral3D text={String(p.num)} pop={clamp(pop)} />
        </foreignObject>
      ) : null}
      <g opacity={nameT} transform={`translate(0 ${(1 - nameT) * 30 - (p.num ? 0 : 90)})`}>
        <T x={800} y={390} s={128} c={P.ink} f={headFont(m)} w={900} ls={4}>
          {p.name}
        </T>
        {p.full ? (
          <T x={800} y={448} s={34} c={P.muted} f={F.head} w={800} ls={3}>
            {p.full}
          </T>
        ) : null}
      </g>
      {p.noTimeline ? null : <MiniTimeline y={600} x0={330} x1={1270} active={Number(p.active ?? -1)} appear={[0.25, 0.5]} />}
    </Svg>
  );
};

/* ------------------------------------------------------------------ I. open surgery */

const Clipping: Obj = ({ p }) => {
  const { P, ts } = useShot();
  const pop = usePopAt(0.02, 16);
  const stamp = usePopAt(0.45, 10);
  const pts: string[] = [];
  const w = 820;
  const h = 560;
  for (let i = 0; i <= 24; i++) pts.push(`${(i / 24) * 100}% ${random(`ct${i}`) * 1.6}%`);
  for (let i = 0; i <= 18; i++) pts.push(`${100 - random(`cr${i}`) * 1.2}% ${(i / 18) * 100}%`);
  for (let i = 24; i >= 0; i--) pts.push(`${(i / 24) * 100}% ${100 - random(`cb${i}`) * 1.6}%`);
  for (let i = 18; i >= 0; i--) pts.push(`${random(`cl${i}`) * 1.2}% ${(i / 18) * 100}%`);
  const lines: string[] = p.lines ?? [];
  return (
    <div style={{ position: "relative", width: W, height: H }}>
      <div style={{ position: "absolute", left: (W - w) / 2, top: 50, width: w, height: h, transform: `perspective(1600px) rotateY(${-10 + 7 * clamp(pop) + 3 * Math.sin(ts * 0.7)}deg) rotateX(${5 - 2 * Math.sin(ts * 0.5)}deg) rotate(${-2 + (1 - clamp(pop)) * -4}deg)`, opacity: clamp(pop * 1.5), translate: `0 ${(1 - clamp(pop)) * 40}px`, filter: "drop-shadow(14px 18px 10px rgba(0,0,0,0.35))" }}>
        <div style={{ position: "absolute", inset: 0, background: P.card, clipPath: `polygon(${pts.join(",")})`, padding: "48px 64px", boxSizing: "border-box", color: P.ink }}>
          <div style={{ fontFamily: F.mono, fontSize: 30, letterSpacing: 6, color: P.muted }}>{p.kicker}</div>
          <div style={{ height: 4, background: P.ink, margin: "16px 0 10px" }} />
          <div style={{ fontFamily: F.serif, fontWeight: 700, fontSize: 116, lineHeight: 1.05 }}>{p.headline}</div>
          <div style={{ height: 2, background: P.line, margin: "14px 0 18px" }} />
          {lines.map((l, i) => (
            <div key={i} style={{ fontFamily: F.serif, fontSize: 44, lineHeight: 1.25 }}>
              {l}
            </div>
          ))}
        </div>
        <div style={{ position: "absolute", left: w / 2 - 14, top: -14, width: 28, height: 28, borderRadius: "50%", background: P.accent, boxShadow: "2px 4px 0 rgba(0,0,0,0.25)" }} />
      </div>
      <div style={{ position: "absolute", left: W / 2 + 250, top: 390, width: 200, height: 200, borderRadius: "50%", border: `7px double ${P.red}`, color: P.red, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: F.mono, fontSize: 52, rotate: "-14deg", opacity: clamp(stamp) * 0.85, scale: String(1.8 - 0.8 * clamp(stamp)) }}>
        {p.stamp ?? "1900"}
      </div>
    </div>
  );
};

const Incision: Obj = () => {
  const { P } = useShot();
  const span = useSpan();
  const body = "M 640 40 Q 800 6 960 40 L 1012 130 Q 996 300 980 420 Q 1000 530 965 690 L 635 690 Q 600 530 620 420 Q 604 300 588 130 Z";
  const cut = "M 712 520 Q 800 540 888 520";
  const cutT = span(0.12, 0.42);
  const lift = span(0.5, 0.85);
  const L = getLength(cut);
  const tip = ptAt(cut, L * cutT);
  const px = lerp(800, 1200, lift);
  const py = lerp(585, 330, lift);
  return (
    <Svg>
      <path d={body} fill={P.card} stroke={P.line} strokeWidth={4} />
      <Hatch d="M 588 130 Q 604 300 620 420 Q 600 530 635 690 L 690 690 Q 660 520 676 420 Q 660 300 644 140 Z" />
      <Hatch d="M 1012 130 Q 996 300 980 420 Q 1000 530 965 690 L 910 690 Q 940 520 924 420 Q 940 300 956 140 Z" />
      <path d="M 700 250 Q 800 285 900 250" fill="none" stroke={P.faint} strokeWidth={4} />
      <circle cx={800} cy={400} r={9} fill="none" stroke={P.line} strokeWidth={3} />
      <Draw d={cut} a={0.12} b={0.42} c={P.red} w={7} />
      {cutT > 0 ? [0.1, 0.3, 0.5, 0.7, 0.9].filter((s) => s <= cutT).map((s) => {
        const q = ptAt(cut, L * s);
        return <line key={s} x1={q.x} y1={q.y - 16} x2={q.x} y2={q.y + 16} stroke={P.red} strokeWidth={3} opacity={0.7} />;
      }) : null}
      {cutT > 0 && cutT < 1 ? (
        <g transform={`translate(${tip.x} ${tip.y}) rotate(-35)`}>
          <path d="M 0 0 L 70 -14 L 76 -4 Z" fill={P.metal} />
          <rect x={74} y={-12} width={90} height={14} rx={5} fill={P.line} />
        </g>
      ) : null}
      {lift > 0 ? <Draw d={`M 800 560 Q 960 380 ${1160} ${340}`} a={0.5} b={0.85} c={P.muted} w={3} dash="10 10" /> : null}
      <path d={toPath(blob(px, py, 42, 34, 0.06, 1))} fill={P.tissue} stroke={P.capsule} strokeWidth={3} opacity={lift > 0 ? 1 : 0.55} />
      {lift > 0.6 ? (
        <T x={px} y={py - 62} s={34} c={P.ink} f={F.head} w={800} o={clamp((lift - 0.6) / 0.3)}>
          БЕЗ
        </T>
      ) : null}
    </Svg>
  );
};

const Gauge: Obj = ({ p }) => {
  const { P, m } = useShot();
  const span = useSpan();
  const max = Number(p.max);
  const thr = Number(p.threshold);
  const val = Number(p.value) * span(0.15, 0.6);
  const cx = 800;
  const cy = 560;
  const r = 330;
  const ang = (v: number) => Math.PI + (v / max) * Math.PI;
  const pt = (v: number, rr: number) => [cx + rr * Math.cos(ang(v)), cy + rr * Math.sin(ang(v))];
  const arc = (a: number, b: number, rr: number) => {
    const [x0, y0] = pt(a, rr);
    const [x1, y1] = pt(b, rr);
    return `M ${x0} ${y0} A ${rr} ${rr} 0 0 1 ${x1} ${y1}`;
  };
  // pointer rides the scale (radius 215..300) and never crosses the readout in the middle
  const [nx, ny] = pt(val, r - 30);
  const [bx, by] = pt(val, 215);
  const over = val >= thr;
  return (
    <Svg>
      <path d={arc(0, max, r)} stroke={P.faint} strokeWidth={46} fill="none" />
      <path d={arc(0, thr, r)} stroke={P.green} strokeWidth={46} fill="none" opacity={0.55} />
      <path d={arc(thr, max, r)} stroke={P.red} strokeWidth={46} fill="none" opacity={0.8} />
      {Array.from({ length: max / 20 + 1 }, (_, i) => i * 20).map((v) => {
        const [x0, y0] = pt(v, r + 34);
        const [x1, y1] = pt(v, r + 54);
        const [tx, ty] = pt(v, r + 92);
        return (
          <g key={v}>
            <line x1={x0} y1={y0} x2={x1} y2={y1} stroke={P.line} strokeWidth={4} />
            <T x={tx} y={ty + 12} s={30} c={P.muted} f={F.mono} w={400}>
              {v}
            </T>
          </g>
        );
      })}
      {(() => {
        const [x0, y0] = pt(thr, r - 40);
        const [x1, y1] = pt(thr, r + 40);
        return <line x1={x0} y1={y0} x2={x1} y2={y1} stroke={P.ink} strokeWidth={6} />;
      })()}
      <line x1={bx} y1={by} x2={nx} y2={ny} stroke={P.ink} strokeWidth={12} strokeLinecap="round" />
      <circle cx={bx} cy={by} r={10} fill={P.ink} />
      <T x={cx} y={cy - 120} s={96} c={over ? P.red : P.ink} f={headFont(m)} w={900}>
        {over ? `> ${thr}` : Math.round(val)}
      </T>
      <T x={cx} y={cy - 62} s={34} c={P.muted} f={F.mono} w={400}>
        {p.unit}
      </T>
    </Svg>
  );
};

const BloodDrop: Obj = () => {
  const { P, k } = useShot();
  const span = useSpan();
  const cx = 800;
  const top = 230;
  const bot = 650;
  const w = 220;
  const fill = span(0.12, 0.9);
  const level = bot - (bot - top - 30) * fill * 0.85;
  const drops = Array.from({ length: 8 }, (_, i) => 0.1 + i * 0.1);
  return (
    <Svg>
      {drops.map((d, i) => {
        const t = (k - d) / 0.12;
        if (t <= 0 || t >= 1) return null;
        const y = lerp(20, level - 20, t * t);
        return <Drop key={i} x={cx} y={y} r={26} fill={P.red} />;
      })}
      <Hatch d={`M ${cx - w / 2} ${top} L ${cx + w / 2} ${top} L ${cx + w / 2} ${bot} L ${cx - w / 2} ${bot} Z`} o={0.35} />
      <path d={`M ${cx - w / 2} ${level} L ${cx + w / 2} ${level} L ${cx + w / 2} ${bot - 14} Q ${cx + w / 2} ${bot} ${cx + w / 2 - 14} ${bot} L ${cx - w / 2 + 14} ${bot} Q ${cx - w / 2} ${bot} ${cx - w / 2} ${bot - 14} Z`} fill={P.red} opacity={0.85} />
      <path d={`M ${cx - w / 2} ${top} L ${cx - w / 2} ${bot - 14} Q ${cx - w / 2} ${bot} ${cx - w / 2 + 14} ${bot} L ${cx + w / 2 - 14} ${bot} Q ${cx + w / 2} ${bot} ${cx + w / 2} ${bot - 14} L ${cx + w / 2} ${top}`} fill="none" stroke={P.line} strokeWidth={6} />
      {Array.from({ length: 8 }, (_, i) => (
        <line key={i} x1={cx + w / 2 - 50 + (i % 2 ? 20 : 0)} y1={bot - 50 - i * 48} x2={cx + w / 2} y2={bot - 50 - i * 48} stroke={P.line} strokeWidth={3} />
      ))}
    </Svg>
  );
};

const PeopleGrid: Obj = ({ p }) => {
  const { P, m } = useShot();
  const span = useSpan();
  const total = Number(p.total);
  const mark = Number(p.mark);
  const cols = total >= 100 ? 20 : 10;
  const rows = Math.ceil(total / cols);
  const cell = 54;
  const x0 = 120;
  const y0 = 330 - (rows * cell * 1.15) / 2 + 30;
  const order = Array.from({ length: total }, (_, i) => i).sort((a, b) => random(`pg${total}-${a}`) - random(`pg${total}-${b}`));
  const marked = new Map(order.slice(0, mark).map((idx, j) => [idx, j]));
  const markT = span(0.3, 0.7);
  const shown = Math.round(markT * mark);
  const red = p.color === "green" ? P.green : p.color === "gold" ? P.accent : P.red;
  return (
    <Svg>
      {Array.from({ length: total }, (_, i) => {
        const cx = x0 + (i % cols) * cell + cell / 2;
        const cy = y0 + Math.floor(i / cols) * cell * 1.15 + cell / 2;
        const appear = span(0.02 + (i / total) * 0.2, 0.08 + (i / total) * 0.2);
        const j = marked.get(i);
        const on = j !== undefined && j < shown;
        return <Person key={i} x={cx} y={cy} s={22} fill={on ? red : P.muted} o={appear * (on ? 1 : 0.5)} sc={on ? 1.12 : 1} />;
      })}
      <T x={1390} y={330} s={190} c={red} f={headFont(m)} w={900}>
        {shown}
      </T>
      <Annot x={1390} y={265} rx={150} ry={110} at={0.72} seed="pg" />
      <T x={1390} y={410} s={44} c={P.muted} f={F.mono} w={400}>
        / {total} {p.unit ?? "БЕМОР"}
      </T>
    </Svg>
  );
};

const BedCounter: Obj = ({ p }) => {
  const { P, m } = useShot();
  const span = useSpan();
  const to = Number(p.to);
  const days = to * span(0.15, 0.75);
  const cat = p.catheter ? Number(p.catheter) * span(0.15, 0.75) : null;
  const row = (y: number, val: number, label: string) => (
    <g>
      <T x={720} y={y + 58} s={28} c={P.muted} f={F.head} w={800} a="end" ls={1}>
        {label}
      </T>
      {Array.from({ length: 7 }, (_, i) => {
        const f = clamp(val - i);
        const x = 760 + i * 100;
        return (
          <g key={i}>
            <rect x={x} y={y} width={84} height={84} rx={12} fill="none" stroke={P.line} strokeWidth={3} />
            <rect x={x} y={y} width={84 * f} height={84} rx={12} fill={m < 0.5 ? P.red : P.accent} opacity={0.85} />
            <T x={x + 42} y={y + 116} s={24} c={P.muted} f={F.mono} w={400}>
              {i + 1}
            </T>
          </g>
        );
      })}
      {p.plus && val >= 6.99 ? (
        <T x={1500} y={y + 66} s={80} c={P.red} f={headFont(m)} w={900} o={span(0.75, 0.85)}>
          +
        </T>
      ) : null}
    </g>
  );
  return (
    <Svg>
      <g transform="translate(110 230)" stroke={P.line} strokeWidth={6} fill="none" strokeLinecap="round" strokeLinejoin="round">
        <path d="M 0 0 L 0 230 M 0 160 L 470 160 L 470 230 M 470 160 L 470 70" />
        <rect x={40} y={92} width={110} height={56} rx={24} fill={P.card} />
        <path d="M 170 150 L 170 110 Q 300 84 460 110 L 460 150 Z" fill={P.card} />
      </g>
      {row(cat !== null ? 190 : 250, days, cat !== null ? "ЁТИШ" : "КУН")}
      {cat !== null ? row(380, cat, "НАЙЧА") : null}
      <Annot x={1110} y={(cat !== null ? 640 : 500) + 14} rx={170} at={0.8} kind="underline" seed="bd" />
      <T x={1110} y={cat !== null ? 640 : 500} s={70} c={P.ink} f={headFont(m)} w={900}>
        {cat !== null ? `${dec(days)} КУН` : `${Math.max(1, Math.ceil(days))}${p.plus && days >= 6.99 ? "+" : ""} КУН`}
      </T>
    </Svg>
  );
};

/* ------------------------------------------------------------------ II. TUR */

const Blueprint: Obj = () => {
  const { P } = useShot();
  const span = useSpan();
  const stamp = usePopAt(0.62, 10);
  const c = P.line;
  const parts = [
    { d: "M 330 330 L 1230 330 M 330 370 L 1230 370 M 1230 330 L 1230 370", a: 0.05, b: 0.35 },
    { d: "M 330 310 L 330 390 M 330 310 L 200 280 L 200 420 L 330 390", a: 0.18, b: 0.38 },
    { d: "M 470 370 L 470 470 Q 470 520 520 520 L 560 520 M 600 370 L 600 430", a: 0.3, b: 0.48 },
    { d: "M 1230 350 Q 1300 300 1300 350 Q 1300 400 1230 350", a: 0.4, b: 0.55 },
  ];
  const labels = [
    { x: 200, y: 230, t: "ОКУЛЯР", lx: 250, ly: 290, at: 0.36 },
    { x: 780, y: 270, t: "ТУБУС", lx: 780, ly: 330, at: 0.4 },
    { x: 1300, y: 250, t: "ЭЛЕКТР ҲАЛҚА", lx: 1290, ly: 320, at: 0.55 },
  ];
  return (
    <Svg>
      {Array.from({ length: 17 }, (_, i) => (
        <line key={`v${i}`} x1={i * 100} y1={0} x2={i * 100} y2={H} stroke={P.faint} strokeWidth={1} />
      ))}
      {Array.from({ length: 8 }, (_, i) => (
        <line key={`h${i}`} x1={0} y1={i * 100} x2={W} y2={i * 100} stroke={P.faint} strokeWidth={1} />
      ))}
      {parts.map((pt, i) => (
        <Draw key={i} d={pt.d} a={pt.a} b={pt.b} c={c} w={5} />
      ))}
      {labels.map((l) => {
        const o = span(l.at, l.at + 0.08);
        return (
          <g key={l.t} opacity={o}>
            <line x1={l.x} y1={l.y + 10} x2={l.lx} y2={l.ly} stroke={P.muted} strokeWidth={2} strokeDasharray="6 6" />
            <T x={l.x} y={l.y} s={30} c={P.ink} f={F.mono} w={400} ls={2}>
              {l.t}
            </T>
          </g>
        );
      })}
      <g opacity={clamp(stamp) * 0.85} transform={`translate(1310 560) rotate(-12) scale(${1.8 - 0.8 * clamp(stamp)})`}>
        <rect x={-120} y={-50} width={240} height={100} rx={10} fill="none" stroke={P.red} strokeWidth={6} />
        <T x={0} y={18} s={54} c={P.red} f={F.mono} w={400}>
          1926
        </T>
      </g>
    </Svg>
  );
};

const CITIES: [number, number][] = [[0, 51], [2, 49], [13, 52], [37, 55], [69, 41], [77, 28], [139, 35], [116, 40], [151, -34], [31, 30], [18, -34], [3, 6], [-43, -23], [-58, -34], [-99, 19], [-87, 41], [-118, 34], [-79, 43], [-3, 40], [12, 41], [29, 41], [51, 35], [72, 19], [103, 1], [126, 37], [16, 48], [174, -41], [-123, 49]];
const rad = (d: number) => (d * Math.PI) / 180;

/** Coarse continent outlines (lon, lat) for the documentary globe: shape cues, not a map. */
const LAND: [number, number][][] = [
  [[-168, 66], [-140, 70], [-110, 72], [-85, 70], [-75, 62], [-60, 55], [-55, 48], [-70, 43], [-76, 35], [-81, 26], [-90, 29], [-97, 26], [-105, 20], [-95, 16], [-85, 10], [-80, 8], [-90, 15], [-105, 22], [-117, 32], [-124, 40], [-125, 48], [-135, 57], [-150, 60], [-165, 62]],
  [[-80, 9], [-75, 11], [-62, 10], [-50, 0], [-35, -6], [-39, -15], [-48, -26], [-58, -35], [-65, -42], [-68, -52], [-74, -50], [-73, -40], [-71, -30], [-70, -18], [-76, -12], [-81, -5], [-79, 2]],
  [[-10, 36], [-9, 43], [-2, 44], [-5, 48], [2, 51], [8, 54], [10, 58], [5, 62], [15, 69], [28, 71], [40, 67], [45, 60], [40, 48], [30, 45], [28, 41], [22, 37], [15, 38], [12, 44], [5, 43], [0, 39]],
  [[-17, 15], [-16, 24], [-10, 30], [-6, 35], [10, 37], [20, 32], [32, 31], [35, 28], [43, 12], [51, 11], [42, -2], [40, -15], [35, -25], [27, -34], [19, -34], [12, -17], [13, -5], [9, 4], [-5, 5], [-13, 8]],
  [[28, 41], [36, 36], [35, 30], [44, 13], [58, 22], [67, 25], [73, 20], [78, 8], [83, 17], [92, 22], [98, 16], [103, 1], [106, 10], [109, 20], [118, 24], [122, 31], [121, 40], [130, 43], [140, 48], [143, 58], [160, 60], [180, 66], [180, 70], [140, 73], [110, 77], [80, 73], [60, 70], [50, 68], [45, 60], [40, 48]],
  [[114, -22], [122, -18], [130, -12], [137, -12], [142, -11], [146, -19], [153, -26], [151, -34], [146, -39], [138, -35], [131, -31], [115, -34]],
  [[173, -35], [178, -37], [176, -41], [174, -40]],
  [[172, -41], [174, -42], [171, -46], [167, -46], [170, -43]],
  [[-50, 60], [-40, 65], [-20, 70], [-20, 80], [-60, 82], [-70, 77], [-55, 70]],
  [[-5, 50], [1, 51], [0, 53], [-2, 57], [-5, 58], [-6, 55], [-3, 54], [-5, 52]],
  [[130, 31], [136, 34], [140, 36], [142, 40], [141, 45], [140, 41], [135, 35]],
];

/** Densify a polygon so it bends with the sphere. */
const densify = (poly: [number, number][]) => {
  const out: [number, number][] = [];
  for (let i = 0; i < poly.length; i++) {
    const [a0, b0] = poly[i];
    const [a1, b1] = poly[(i + 1) % poly.length];
    for (let s = 0; s < 4; s++) out.push([a0 + ((a1 - a0) * s) / 4, b0 + ((b1 - b0) * s) / 4]);
  }
  return out;
};
const LAND_D = LAND.map(densify);

const Globe: Obj = ({ p }) => {
  const { P, m, k } = useShot();
  const span = useSpan();
  const cx = 800;
  const cy = 350;
  const R = 300;
  const spread = p.mode === "spread";
  const lon0 = spread ? lerp(-110, 60, k) : lerp(Number(p.lon) - 80, Number(p.lon), span(0.05, 0.45));
  const lat0 = spread ? 20 : lerp(10, Number(p.lat) * 0.6, span(0.05, 0.45));
  const proj = (lon: number, lat: number) => {
    const l = rad(lon - lon0);
    const ph = rad(lat);
    const p0 = rad(lat0);
    const x = R * Math.cos(ph) * Math.sin(l);
    const y = -R * (Math.cos(p0) * Math.sin(ph) - Math.sin(p0) * Math.cos(ph) * Math.cos(l));
    const vis = Math.sin(p0) * Math.sin(ph) + Math.cos(p0) * Math.cos(ph) * Math.cos(l);
    return { x: cx + x, y: cy + y, vis };
  };
  const poly = (pts: { x: number; y: number; vis: number }[]) => {
    let d = "";
    let pen = false;
    for (const q of pts) {
      if (q.vis > 0) {
        d += `${pen ? "L" : "M"}${q.x.toFixed(1)} ${q.y.toFixed(1)} `;
        pen = true;
      } else pen = false;
    }
    return d;
  };
  const grat: string[] = [];
  for (let lon = -180; lon < 180; lon += 30) grat.push(poly(Array.from({ length: 61 }, (_, i) => proj(lon, -90 + i * 3))));
  for (let lat = -60; lat <= 60; lat += 30) grat.push(poly(Array.from({ length: 121 }, (_, i) => proj(-180 + i * 3, lat))));
  const origin = proj(-74, 41);
  // land: points behind the horizon are pulled onto the rim so each continent stays one closed shape
  const land = LAND_D.map((poly) => {
    const pts = poly.map(([lo, la]) => proj(lo, la));
    if (pts.every((q) => q.vis <= 0)) return "";
    return (
      pts
        .map((q, i) => {
          let x = q.x - cx;
          let y = q.y - cy;
          if (q.vis <= 0) {
            const l = Math.hypot(x, y) || 1;
            x = (x / l) * R;
            y = (y / l) * R;
          }
          return `${i ? "L" : "M"}${(cx + x).toFixed(1)} ${(cy + y).toFixed(1)}`;
        })
        .join(" ") + " Z"
    );
  });
  return (
    <Svg>
      <circle cx={cx} cy={cy} r={R + 18} fill={P.glow} opacity={0.08} />
      <circle cx={cx} cy={cy} r={R} fill={P.card} stroke={P.line} strokeWidth={4} />
      {land.map((d, i) => (d ? <path key={`l${i}`} d={d} fill={m < 0.5 ? "#3a3a3a" : "#d4d4d4"} stroke={P.line} strokeWidth={2} opacity={0.9} /> : null))}
      {land.map((d, i) => (d ? <Hatch key={`h${i}`} d={d} o={0.7} /> : null))}
      {grat.map((d, i) => (
        <path key={i} d={d} fill="none" stroke={P.faint} strokeWidth={2} />
      ))}
      {spread
        ? CITIES.map(([lo, la], i) => {
            const q = proj(lo, la);
            const at = 0.12 + (i / CITIES.length) * 0.65;
            const t = span(at, at + 0.06);
            if (q.vis <= 0.05 || t <= 0) return null;
            return (
              <g key={i}>
                <circle cx={q.x} cy={q.y} r={10 + 24 * (1 - t)} fill="none" stroke={P.shine} strokeWidth={2} opacity={1 - t} />
                <circle cx={q.x} cy={q.y} r={9} fill={P.shine} opacity={t * clamp(q.vis * 3)} />
              </g>
            );
          })
        : null}
      {spread && origin.vis > 0 ? <circle cx={origin.x} cy={origin.y} r={14} fill={P.red} /> : null}
      {!spread
        ? (() => {
            const q = proj(Number(p.lon), Number(p.lat));
            const t = span(0.45, 0.6);
            if (q.vis <= 0 || t <= 0) return null;
            return (
              <g>
                <circle cx={q.x} cy={q.y} r={14 + 50 * ((k * 3) % 1)} fill="none" stroke={P.shine} strokeWidth={3} opacity={1 - ((k * 3) % 1)} />
                <g transform={`translate(${q.x} ${q.y - (1 - t) * 80})`} opacity={t}>
                  <path d="M 0 0 C -26 -36 -30 -60 0 -74 C 30 -60 26 -36 0 0 Z" fill={P.red} />
                  <circle cx={0} cy={-50} r={10} fill={P.card} />
                </g>
                <g opacity={span(0.6, 0.7)}>
                  <line x1={q.x + 20} y1={q.y - 40} x2={q.x + 120} y2={q.y - 120} stroke={P.ink} strokeWidth={2} />
                  <T x={q.x + 130} y={q.y - 128} s={34} c={P.ink} f={F.head} w={800} a="start">
                    {p.label}
                  </T>
                </g>
              </g>
            );
          })()
        : null}
    </Svg>
  );
};

/** Sagittal schematic: bladder, prostate, urethra; the instrument travels the urethra (no skin cut). */
const Pathway: Obj = ({ p }) => {
  const { P, ts } = useShot();
  const span = useSpan();
  const route = "M 170 600 L 760 600 C 900 600 1010 560 1010 470 L 1010 352";
  const L = getLength(route);
  const t = span(0.12, 0.68);
  const tip = ptAt(route, Math.max(1, L * t));
  const ev = evolvePath(Math.max(0.0001, t), route);
  const laser = p.tool === "laser";
  const badge = usePopAt(0.72);
  return (
    <Svg>
      <path d={toPath(blob(1060, 205, 200, 150, 0.03, 0.5))} fill={P.tissue} opacity={0.5} stroke={P.tissueDark} strokeWidth={4} />
      <path d={toPath(blob(1010, 430, 105, 95, 0.05, 2))} fill={P.tissue} stroke={P.capsule} strokeWidth={4} />
      <Hatch d={toPath(blob(1010, 430, 105, 95, 0.05, 2))} cross />
      <Hatch d={toPath(blob(1060, 205, 200, 150, 0.03, 0.5))} o={0.6} />
      <path d={route} fill="none" stroke={P.tissue} strokeWidth={44} strokeLinecap="round" opacity={0.55} />
      <path d={route} fill="none" stroke={P.bg1} strokeWidth={14} strokeLinecap="round" opacity={0.5} />
      <path d={route} fill="none" stroke={P.metal} strokeWidth={16} strokeLinecap="round" strokeDasharray={ev.strokeDasharray} strokeDashoffset={ev.strokeDashoffset} />
      {t > 0 ? (
        laser ? (
          <Glow x={tip.x} y={tip.y} r={9 + 3 * Math.sin(ts * 14)} c={P.glow} />
        ) : (
          <g>
            <path d={`M ${tip.x - 18} ${tip.y} A 18 18 0 0 1 ${tip.x + 18} ${tip.y}`} fill="none" stroke={P.shine} strokeWidth={5} />
            <circle cx={tip.x} cy={tip.y - 18} r={6} fill="#ffd27a" opacity={0.5 + 0.5 * Math.sin(ts * 20)} />
          </g>
        )
      ) : null}
      <T x={1330} y={190} s={30} c={P.ink} f={F.head} w={800} a="start" o={span(0.05, 0.15)}>
        СИЙДИК ПУФАГИ
      </T>
      <T x={1150} y={470} s={30} c={P.ink} f={F.head} w={800} a="start" o={span(0.1, 0.2)}>
        ПРОСТАТА
      </T>
      <T x={420} y={670} s={30} c={P.ink} f={F.head} w={800} o={span(0.12, 0.22)}>
        СИЙДИК ЙЎЛИ
      </T>
      <g opacity={clamp(badge)} transform={`translate(330 300) scale(${0.6 + 0.4 * clamp(badge)})`}>
        <circle r={110} fill={P.card} stroke={P.green} strokeWidth={6} />
        <g transform="rotate(-35)">
          <path d="M -60 0 L 20 -16 L 26 -4 Z" fill={P.metal} />
          <rect x={24} y={-12} width={50} height={14} rx={5} fill={P.line} />
        </g>
        <line x1={-78} y1={-78} x2={78} y2={78} stroke={P.green} strokeWidth={10} strokeLinecap="round" />
      </g>
    </Svg>
  );
};

const LoopCut: Obj = () => {
  const { P, k, ts } = useShot();
  const span = useSpan();
  const cx = 800;
  const cy = 360;
  const cav = lerp(40, 230, span(0.1, 0.9));
  const sweep = Math.sin(ts * 3.2);
  const lx = cx - cav * 0.55 + sweep * cav * 0.45;
  const cycle = Math.floor(ts * 3.2 / Math.PI);
  const chips = Array.from({ length: 10 }, (_, i) => cycle - i).filter((c) => c >= 0);
  return (
    <Svg>
      <path d={toPath(blob(cx, cy, 420, 260, 0.04, 0.8))} fill={P.tissue} stroke={P.capsule} strokeWidth={8} />
      <Hatch d={toPath(blob(cx, cy, 420, 260, 0.04, 0.8))} o={0.8} cross />
      <path d={toPath(blob(cx, cy, cav, cav * 0.62, 0.12, k * 4))} fill={P.bg1} opacity={0.75} />
      <line x1={0} y1={cy} x2={lx} y2={cy} stroke={P.metal} strokeWidth={22} strokeLinecap="round" />
      <path d={`M ${lx} ${cy - 40} A 40 40 0 0 1 ${lx} ${cy + 40}`} fill="none" stroke={P.shine} strokeWidth={7} />
      {[0, 1, 2].map((i) => (
        <line key={i} x1={lx + 40} y1={cy - 10 + i * 10} x2={lx + 40 + 16 + 10 * random(`sp${Math.floor(ts * 12)}-${i}`)} y2={cy - 18 + i * 18} stroke="#ffd27a" strokeWidth={3} opacity={0.8} />
      ))}
      {chips.map((c) => {
        const age = ts * 3.2 / Math.PI - c;
        if (age > 2.2) return null;
        const ox = lx - 20 + random(`cx${c}`) * 60;
        const x = ox + age * 60 * (random(`cv${c}`) - 0.3);
        const y = cy + 30 + age * age * 90;
        return <path key={c} d={toPath(blob(x, y, 16, 11, 0.2, c))} fill={P.tissueDark} opacity={clamp(1 - age / 2.2)} />;
      })}
    </Svg>
  );
};

/** Wraps a MedKit hero art (frame-driven by its SceneClock) in a round card. */
const HeroWrap: React.FC<{ children: React.ReactNode; label?: string; labelAt?: number }> = ({ children, label, labelAt = 0.6 }) => {
  const { dur, P } = useShot();
  const span = useSpan();
  return (
    <div style={{ position: "relative", width: W, height: H }}>
      <div style={{ position: "absolute", left: W / 2 - 330, top: 10, width: 660, height: 660, borderRadius: "50%", background: "radial-gradient(circle at 40% 35%, #ffffff 0%, #fff6e2 100%)", border: `8px solid ${P.accent}`, overflow: "hidden", boxShadow: "0 0 40px rgba(255,190,60,0.55), 0 20px 50px rgba(0,0,0,0.3)" }}>
        <SceneClock.Provider value={{ durFrames: dur }}>
          <div style={{ position: "absolute", inset: 30 }}>{children}</div>
        </SceneClock.Provider>
      </div>
      {label ? (
        <div style={{ position: "absolute", left: W / 2 + 360, top: 300, fontFamily: F.head, fontWeight: 800, fontSize: 36, color: P.ink, opacity: span(labelAt, labelAt + 0.1) }}>
          ← {label}
        </div>
      ) : null}
    </div>
  );
};

const Section: Obj = ({ p }) => (
  <HeroWrap label={p.mode === "turp" ? "ҚОЛГАН ТЎҚИМА" : undefined}>
    <ProstateSection params={{ name: "prostate_section", mode: p.mode, start: 0.08, end: 0.55 }} uid={`sec${p.mode}`} />
  </HeroWrap>
);

const MorcellationObj: Obj = () => (
  <HeroWrap>
    <Morcellation params={{ name: "morcellation", mince_window: [0.08, 0.7], lab_at: 0.72 }} uid="morc" />
  </HeroWrap>
);

const Clinics: Obj = ({ p }) => {
  const { P, m } = useShot();
  const span = useSpan();
  const n = Number(p.n);
  const tagged = [0, 1, 3, 4, 6].slice(0, Number(p.tagged));
  return (
    <Svg>
      {Array.from({ length: n }, (_, i) => {
        const x = 130 + i * 205;
        const o = span(0.02 + i * 0.03, 0.1 + i * 0.03);
        const ti = tagged.indexOf(i);
        const tag = ti >= 0 ? span(0.28 + ti * 0.09, 0.38 + ti * 0.09) : 0;
        return (
          <g key={i} opacity={o}>
            <path d={`M ${x} 330 L ${x + 80} 270 L ${x + 160} 330 Z`} fill={P.line} />
            <rect x={x + 10} y={330} width={140} height={190} fill={P.card} stroke={P.line} strokeWidth={4} />
            <rect x={x + 62} y={460} width={36} height={60} fill={P.line} />
            {[0, 1].map((r) => [0, 1].map((c) => <rect key={`${r}${c}`} x={x + 30 + c * 72} y={360 + r * 48} width={28} height={28} fill={P.faint} />))}
            <rect x={x + 72} y={286} width={16} height={36} fill={P.card} />
            <rect x={x + 62} y={296} width={36} height={16} fill={P.card} />
            {tag > 0 ? (
              <g transform={`translate(${x + 80} ${lerp(80, 590, tag)})`} opacity={tag}>
                <rect x={-62} y={-34} width={124} height={60} rx={12} fill={P.shine} />
                <T x={0} y={8} s={34} c={P.card} f={headFont(m)} w={900}>
                  {p.tag ?? "ТУР"}
                </T>
              </g>
            ) : null}
          </g>
        );
      })}
    </Svg>
  );
};

const Counter: Obj = ({ p }) => {
  const { P, m } = useShot();
  const span = useSpan();
  const v = Number(p.to) * span(0.08, 0.5);
  const dots = Number(p.dots ?? 0);
  const years = Number(p.years ?? 0);
  return (
    <Svg>
      <Text3D x={800} y={210} s={190} f={headFont(m)}>
        {fmt(v)}
      </Text3D>
      <T x={800} y={300} s={44} c={P.muted} f={F.mono} w={400} ls={8}>
        {p.unit}
      </T>
      <Annot x={800} y={236} rx={300} at={0.5} kind="underline" seed="ct" />
      {dots > 0
        ? Array.from({ length: dots }, (_, i) => {
            const at = 0.3 + (i / dots) * 0.35;
            const s = span(at, at + 0.05);
            const col = i % 11;
            const row = Math.floor(i / 11);
            return <circle key={i} cx={530 + col * 54} cy={390 + row * 54} r={17 * s} fill={P.shine} />;
          })
        : null}
      {dots > 0 ? (
        <T x={800} y={650} s={36} c={P.ink} f={F.head} w={800} o={span(0.6, 0.7)}>
          {dots} {p.dotsLabel}
        </T>
      ) : null}
      {years > 0
        ? (() => {
            const t = span(0.35, 0.8);
            const x0 = 260;
            const x1 = 1340;
            return (
              <g>
                <line x1={x0} y1={470} x2={x1} y2={470} stroke={P.faint} strokeWidth={18} strokeLinecap="round" />
                <line x1={x0} y1={470} x2={lerp(x0, x1, t)} y2={470} stroke={P.shine} strokeWidth={18} strokeLinecap="round" />
                {Array.from({ length: years + 1 }, (_, i) => (
                  <g key={i}>
                    <line x1={lerp(x0, x1, i / years)} y1={500} x2={lerp(x0, x1, i / years)} y2={516} stroke={P.line} strokeWidth={3} />
                    {i % (years > 10 ? 2 : 1) === 0 ? (
                      <T x={lerp(x0, x1, i / years)} y={552} s={26} c={P.muted} f={F.mono} w={400}>
                        {i}
                      </T>
                    ) : null}
                  </g>
                ))}
                <T x={800} y={630} s={40} c={P.ink} f={F.head} w={800}>
                  {Math.round(t * years)} ЙИЛ
                </T>
              </g>
            );
          })()
        : null}
    </Svg>
  );
};

const Fluid: Obj = () => {
  const { P, m, ts } = useShot();
  const span = useSpan();
  const dil = span(0.2, 0.85);
  const y = 430;
  const blood = m < 0.5 ? "#e0283c" : "#ff2e4a";
  const thin = "#ffb3a6";
  const chip = usePopAt(0.62);
  return (
    <Svg>
      <rect x={120} y={y - 70} width={1360} height={140} rx={70} fill={P.tissueDark} />
      <rect x={132} y={y - 58} width={1336} height={116} rx={58} fill={blood} />
      <rect x={132} y={y - 58} width={1336} height={116} rx={58} fill={thin} opacity={0.65 * dil} />
      {Array.from({ length: 16 }, (_, i) => {
        const x = 150 + ((i * 97 + ts * 120) % 1300);
        return <ellipse key={i} cx={x} cy={y - 26 + (i % 3) * 26} rx={22} ry={12} fill="#7f1d1d" opacity={0.55 - 0.3 * dil} />;
      })}
      {Array.from({ length: 14 }, (_, i) => {
        const at = 0.12 + i * 0.05;
        const t = span(at, at + 0.12);
        if (t <= 0 || t >= 1) return null;
        const x = 220 + random(`fd${i}`) * 1160;
        return <Drop key={i} x={x} y={lerp(160, y - 40, t * t)} r={18} fill={P.water} />;
      })}
      <T x={800} y={110} s={34} c={P.ink} f={F.head} w={800} o={span(0.05, 0.15)}>
        ЮВИШ СУЮҚЛИГИ
      </T>
      <T x={800} y={600} s={34} c={P.ink} f={F.head} w={800} o={span(0.08, 0.18)}>
        ҚОН
      </T>
      <g opacity={clamp(chip)} transform={`translate(1360 160) scale(${0.6 + 0.4 * clamp(chip)})`}>
        <rect x={-130} y={-60} width={260} height={110} rx={20} fill={P.red} />
        <T x={0} y={18} s={60} c="#fff" f={headFont(m)} w={900}>
          1,4%
        </T>
      </g>
    </Svg>
  );
};

const Bars: Obj = ({ p }) => {
  const { P, m } = useShot();
  const span = useSpan();
  const bars: { label: string; v: number; hi?: boolean }[] = p.bars;
  const max = Number(p.max);
  const oneIn = Number(p.oneIn ?? 0);
  const left = oneIn ? 120 : 300;
  const right = oneIn ? 1080 : 1300;
  const base = 560;
  const hMax = 430;
  const bw = Math.min(170, ((right - left) / bars.length) * 0.6);
  const hiCol = p.hiColor === "red" ? P.red : m < 0.5 ? P.red : P.green;
  return (
    <Svg>
      <line x1={left - 30} y1={base} x2={right + 30} y2={base} stroke={P.line} strokeWidth={4} />
      {bars.map((b, i) => {
        const cx = lerp(left, right, (i + 0.5) / bars.length);
        const t = span(0.1 + i * 0.14, 0.3 + i * 0.14);
        const h = (b.v / max) * hMax * t;
        const col = b.hi ? hiCol : P.muted;
        return (
          <g key={i}>
            <rect x={cx - bw / 2} y={base - h} width={bw} height={h} rx={10} fill={col} opacity={b.hi ? 1 : 0.7} />
            <T x={cx} y={base - h - 20} s={48} c={b.hi ? hiCol : P.ink} f={headFont(m)} w={900} o={clamp((t - 0.85) / 0.15)}>
              {dec(b.v)}
              {p.unit}
            </T>
            <T x={cx} y={base + 50} s={30} c={P.ink} f={F.head} w={800}>
              {b.label}
            </T>
          </g>
        );
      })}
      {bars.map((b, i) =>
        b.hi ? <Annot key={`an${i}`} x={lerp(left, right, (i + 0.5) / bars.length)} y={base - (b.v / max) * hMax - 40} rx={118} ry={40} at={0.2 + i * 0.14 + 0.15} seed={`b${i}`} /> : null,
      )}
      {p.note ? (
        <T x={(left + right) / 2} y={base + 100} s={26} c={P.muted} f={F.mono} w={400}>
          {p.note}
        </T>
      ) : null}
      {oneIn
        ? Array.from({ length: oneIn }, (_, i) => {
            const on = i === 3 && span(0.68, 0.78) > 0;
            return <Person key={i} x={1200 + (i % 4) * 90} y={300 + Math.floor(i / 4) * 150} s={42} fill={on ? P.red : P.muted} o={span(0.55, 0.65) * (on ? 1 : 0.6)} sc={on ? 1.15 : 1} />;
          })
        : null}
      {oneIn ? (
        <T x={1335} y={600} s={40} c={P.red} f={headFont(m)} w={900} o={span(0.72, 0.82)}>
          {oneIn} ТАДАН 1
        </T>
      ) : null}
    </Svg>
  );
};

/* ------------------------------------------------------------------ III. HoLEP */

const Orange: Obj = () => {
  const { P } = useShot();
  const span = useSpan();
  const cx = 720;
  const cy = 360;
  const trace = span(0.1, 0.45);
  const out = span(0.5, 0.85);
  const a = -Math.PI / 2 + trace * 2 * Math.PI;
  const tracePath = `M ${cx} ${cy - 205} A 205 205 0 1 1 ${cx - 0.01} ${cy - 205}`;
  const ev = evolvePath(Math.max(0.0001, trace), tracePath);
  const fx = cx + out * 520;
  return (
    <Svg>
      <circle cx={cx} cy={cy} r={240} fill="#f59e0b" />
      {Array.from({ length: 40 }, (_, i) => (
        <circle key={i} cx={cx + 222 * Math.cos(i * 0.7) * (0.6 + 0.4 * random(`od${i}`))} cy={cy + 222 * Math.sin(i * 0.7) * (0.6 + 0.4 * random(`od${i}`))} r={3} fill="#d97706" opacity={0.6} />
      ))}
      <circle cx={cx} cy={cy} r={205} fill={P.bg1} opacity={0.85} />
      <g transform={`translate(${fx - cx} 0)`}>
        <circle cx={cx} cy={cy} r={203} fill="#fdba74" />
        {Array.from({ length: 10 }, (_, i) => (
          <line key={i} x1={cx} y1={cy} x2={cx + 200 * Math.cos((i * Math.PI) / 5)} y2={cy + 200 * Math.sin((i * Math.PI) / 5)} stroke="#fb923c" strokeWidth={4} />
        ))}
        <circle cx={cx} cy={cy} r={24} fill="#fed7aa" />
      </g>
      {trace > 0 ? <path d={tracePath} fill="none" stroke={P.glow} strokeWidth={8} strokeDasharray={ev.strokeDasharray} strokeDashoffset={ev.strokeDashoffset} opacity={1 - out} /> : null}
      {trace > 0 && trace < 1 ? <Glow x={cx + 205 * Math.cos(a)} y={cy + 205 * Math.sin(a)} r={10} c={P.glow} /> : null}
      <g opacity={span(0.55, 0.7)}>
        <line x1={cx - 250} y1={cy - 120} x2={cx - 380} y2={cy - 210} stroke={P.ink} strokeWidth={2} />
        <T x={cx - 390} y={cy - 220} s={34} c={P.ink} f={F.head} w={800} a="end">
          ҚОБИҚ
        </T>
      </g>
      <g opacity={span(0.75, 0.88)}>
        <T x={fx} y={cy + 280} s={34} c={P.ink} f={F.head} w={800}>
          АДЕНОМА — БУТУНЛИГИЧА
        </T>
      </g>
    </Svg>
  );
};

const Ring: Obj = ({ p }) => {
  const { P, m } = useShot();
  const span = useSpan();
  const v = Number(p.value);
  const t = span(0.12, 0.6);
  const cx = 800;
  const cy = 350;
  const r = 230;
  const C = 2 * Math.PI * r;
  const rest = span(0.62, 0.75);
  return (
    <Svg>
      <circle cx={cx} cy={cy} r={r} fill="none" stroke={P.faint} strokeWidth={64} />
      <circle cx={cx} cy={cy} r={r} fill="none" stroke={P.green} strokeWidth={64} strokeDasharray={`${(C * v * t) / 100} ${C}`} transform={`rotate(-90 ${cx} ${cy})`} />
      <circle cx={cx} cy={cy} r={r} fill="none" stroke={P.red} strokeWidth={64} strokeDasharray={`${(C * (100 - v) * rest) / 100} ${C}`} transform={`rotate(${-90 + 3.6 * v} ${cx} ${cy})`} />
      <T x={cx} y={cy + 40} s={130} c={P.ink} f={headFont(m)} w={900}>
        {Math.round(v * t)}%
      </T>
      <g opacity={rest}>
        <rect x={1150} y={250} width={28} height={28} rx={6} fill={P.green} />
        <T x={1195} y={274} s={30} c={P.ink} f={F.head} w={800} a="start">
          {p.labels?.[0] ?? "ҚАЙТА ОПЕРАЦИЯСИЗ"}
        </T>
        <rect x={1150} y={310} width={28} height={28} rx={6} fill={P.red} />
        <T x={1195} y={334} s={30} c={P.ink} f={F.head} w={800} a="start">
          {p.labels?.[1] ?? "ҚАЙТА ОПЕРАЦИЯ ≈ 5%"}
        </T>
      </g>
    </Svg>
  );
};

const Scale: Obj = ({ p }) => {
  const { P, m, ts } = useShot();
  const span = useSpan();
  const drops: number[] = p.drops ?? [0, 0];
  const tilt = p.tilt ? 0.12 * span(0.35, 0.7) : 0.012 * Math.sin(ts * 2);
  const px = 800;
  const py = 170;
  const L = 420;
  const lx = px - L * Math.cos(tilt);
  const ly = py + L * Math.sin(tilt);
  const rx = px + L * Math.cos(tilt);
  const ry = py - L * Math.sin(tilt);
  const pan = (x: number, y: number, label: string, n: number, side: number) => (
    <g>
      <line x1={x} y1={y} x2={x - 120} y2={y + 200} stroke={P.line} strokeWidth={3} />
      <line x1={x} y1={y} x2={x + 120} y2={y + 200} stroke={P.line} strokeWidth={3} />
      <path d={`M ${x - 150} ${y + 200} Q ${x} ${y + 290} ${x + 150} ${y + 200} Z`} fill={P.card} stroke={P.line} strokeWidth={4} />
      {Array.from({ length: n }, (_, i) => {
        const at = 0.1 + i * 0.04 + side * 0.02;
        const t = span(at, at + 0.08);
        if (t <= 0) return null;
        const dx = (i % 3 - 1) * 56;
        const dy = Math.floor(i / 3) * -46;
        return <Drop key={i} x={x + dx} y={lerp(y - 100, y + 200 + dy, t)} r={20} fill={P.red} />;
      })}
      <T x={x} y={y + 340} s={44} c={P.ink} f={headFont(m)} w={900}>
        {label}
      </T>
    </g>
  );
  return (
    <Svg>
      <path d={`M ${px} ${py} L ${px} 620 M ${px - 140} 640 L ${px + 140} 640`} stroke={P.line} strokeWidth={10} strokeLinecap="round" />
      <path d={`M ${px - 60} 640 L ${px} 600 L ${px + 60} 640 Z`} fill={P.line} />
      <line x1={lx} y1={ly} x2={rx} y2={ry} stroke={P.ink} strokeWidth={12} strokeLinecap="round" />
      <circle cx={px} cy={py} r={16} fill={P.shine} />
      {pan(lx, ly, p.labels?.[0] ?? "ТУР", drops[0], 0)}
      {pan(rx, ry, p.labels?.[1] ?? "ХОЛЕП", drops[1], 1)}
    </Svg>
  );
};

const Clocks: Obj = ({ p }) => {
  const { P, m } = useShot();
  const span = useSpan();
  const items: { label: string; h: number }[] = p.items;
  return (
    <Svg>
      {items.map((it, i) => {
        const cx = 500 + i * 600;
        const cy = 300;
        const t = span(0.12 + i * 0.12, 0.6 + i * 0.12);
        const back = it.h * t;
        const minA = -back * 360;
        const hrA = -back * 30 + 120;
        return (
          <g key={i}>
            <circle cx={cx} cy={cy} r={190} fill={P.card} stroke={P.line} strokeWidth={8} />
            {Array.from({ length: 12 }, (_, j) => (
              <line key={j} x1={cx + 160 * Math.cos((j * Math.PI) / 6)} y1={cy + 160 * Math.sin((j * Math.PI) / 6)} x2={cx + 178 * Math.cos((j * Math.PI) / 6)} y2={cy + 178 * Math.sin((j * Math.PI) / 6)} stroke={P.line} strokeWidth={j % 3 ? 3 : 7} />
            ))}
            <path d={`M ${cx} ${cy - 150} A 150 150 0 ${((back % 1) * 360) > 180 ? 1 : 0} 0 ${cx + 150 * Math.sin(rad(minA))} ${cy - 150 * Math.cos(rad(minA))}`} fill="none" stroke={P.shine} strokeWidth={10} opacity={0.35} />
            <line x1={cx} y1={cy} x2={cx + 95 * Math.sin(rad(hrA))} y2={cy - 95 * Math.cos(rad(hrA))} stroke={P.ink} strokeWidth={12} strokeLinecap="round" />
            <line x1={cx} y1={cy} x2={cx + 145 * Math.sin(rad(minA))} y2={cy - 145 * Math.cos(rad(minA))} stroke={P.shine} strokeWidth={7} strokeLinecap="round" />
            <circle cx={cx} cy={cy} r={14} fill={P.ink} />
            <T x={cx} y={cy + 270} s={40} c={P.muted} f={F.head} w={800} ls={2}>
              {it.label}
            </T>
            <T x={cx} y={cy + 340} s={64} c={P.green} f={headFont(m)} w={900}>
              −{Math.round(back)} СОАТ
            </T>
          </g>
        );
      })}
    </Svg>
  );
};

const Flow: Obj = ({ p }) => {
  const { P, m } = useShot();
  const x0 = 260;
  const x1 = 1340;
  const base = 580;
  const peakY = 200;
  const curve = (dx: number) => `M ${x0 + dx} ${base} C ${x0 + 200 + dx} ${base} ${x0 + 260 + dx} ${peakY} ${x0 + 480 + dx} ${peakY} C ${x0 + 700 + dx} ${peakY} ${x0 + 760 + dx} ${base} ${x1 - 120 + dx} ${base}`;
  const span = useSpan();
  return (
    <Svg>
      <line x1={x0} y1={base} x2={x1} y2={base} stroke={P.line} strokeWidth={4} />
      <line x1={x0} y1={base} x2={x0} y2={140} stroke={P.line} strokeWidth={4} />
      <T x={x0 - 20} y={130} s={24} c={P.muted} f={F.mono} w={400} a="end">
        мл/с
      </T>
      <Draw d={curve(0)} a={0.12} b={0.55} c={P.muted} w={9} />
      <Draw d={curve(24)} a={0.18} b={0.6} c={P.shine} w={9} />
      <g opacity={span(0.6, 0.72)}>
        <line x1={x0} y1={peakY} x2={x1} y2={peakY} stroke={P.ink} strokeWidth={3} strokeDasharray="12 10" />
        <T x={x1} y={peakY - 18} s={40} c={P.ink} f={headFont(m)} w={900} a="end">
          {dec(Number(p.value))} мл/с — ИККАЛАСИДА
        </T>
      </g>
      <g opacity={span(0.2, 0.3)}>
        <rect x={x0 + 40} y={620} width={26} height={26} rx={6} fill={P.muted} />
        <T x={x0 + 80} y={643} s={30} c={P.ink} f={F.head} w={800} a="start">
          {p.labels?.[0] ?? "ОЧИҚ ОПЕРАЦИЯ"}
        </T>
        <rect x={x0 + 500} y={620} width={26} height={26} rx={6} fill={P.shine} />
        <T x={x0 + 540} y={643} s={30} c={P.ink} f={F.head} w={800} a="start">
          {p.labels?.[1] ?? "ХОЛЕП"}
        </T>
      </g>
    </Svg>
  );
};

const TwoGrids: Obj = ({ p }) => {
  const { P, m } = useShot();
  const span = useSpan();
  const sides = [p.left, p.right];
  return (
    <Svg>
      {sides.map((s: any, si: number) => {
        const x0 = si === 0 ? 150 : 900;
        const order = Array.from({ length: s.total }, (_, i) => i).sort((a, b) => random(`tg${a}`) - random(`tg${b}`));
        const marked = new Map(order.slice(0, s.mark).map((idx: number, j: number) => [idx, j]));
        const shown = Math.round(span(0.2, 0.55) * s.mark);
        const good = s.mark === 0;
        return (
          <g key={si}>
            <T x={x0 + 275} y={110} s={40} c={P.ink} f={headFont(m)} w={900}>
              {s.label}
            </T>
            {Array.from({ length: s.total }, (_, i) => {
              const j = marked.get(i);
              const on = j !== undefined && j < shown;
              const g = good && span(0.6, 0.7) > 0;
              return <Person key={i} x={x0 + (i % 10) * 55 + 27} y={190 + Math.floor(i / 10) * 64} s={22} fill={on ? P.red : g ? P.green : P.muted} o={span(0.02, 0.15) * (on || g ? 1 : 0.55)} />;
            })}
            <T x={x0 + 275} y={640} s={64} c={good ? P.green : P.red} f={headFont(m)} w={900} o={span(0.55, 0.68)}>
              {good ? "0" : shown} / {s.total}
            </T>
            {good ? <Annot x={x0 + 275} y={618} rx={150} ry={55} at={0.72} seed="tg" /> : null}
          </g>
        );
      })}
    </Svg>
  );
};

/* ------------------------------------------------------------------ IV. MiLEP */

const Sizes: Obj = ({ p }) => {
  const { P, m } = useShot();
  const span = useSpan();
  const items: { fr: number; mm: string }[] = p.items;
  const scale = 40;
  const over = span(0.62, 0.85);
  return (
    <Svg>
      {items.map((it, i) => {
        const r = (it.fr / 3) * scale / 2;
        const cx = i === 0 ? 520 : lerp(1080, 520, over);
        const pop = span(0.08 + i * 0.18, 0.25 + i * 0.18);
        return (
          <g key={i} opacity={pop}>
            <circle cx={cx} cy={320} r={r * pop} fill={i === 0 ? P.metal : "none"} opacity={i === 0 ? 0.35 : 1} stroke={i === 0 ? P.line : P.accent} strokeWidth={i === 0 ? 6 : 8} />
            <circle cx={cx} cy={320} r={r * 0.45 * pop} fill="none" stroke={P.faint} strokeWidth={4} />
            <T x={i === 0 ? 520 : 1080} y={580} s={60} c={i === 0 ? P.ink : P.accent} f={headFont(m)} w={900}>
              {it.fr} Fr
            </T>
            <T x={i === 0 ? 520 : 1080} y={636} s={36} c={P.muted} f={F.mono} w={400}>
              ≈ {it.mm} мм
            </T>
          </g>
        );
      })}
      <Annot x={860} y={312} rx={150} ry={60} at={0.86} seed="sz" />
      <g opacity={span(0.82, 0.92)}>
        <T x={860} y={330} s={54} c={P.green} f={headFont(m)} w={900}>
          −1,4 мм
        </T>
      </g>
    </Svg>
  );
};

const Urethra: Obj = () => {
  const { P, m } = useShot();
  const span = useSpan();
  const t = span(0.12, 0.5);
  const panel = (cx: number, inst: number, label: string, note: string, bad: boolean) => {
    const lumen = Math.max(90, inst * t + 4);
    const wallArea = Math.PI * (160 * 160 - 90 * 90);
    const outer = Math.sqrt(wallArea / Math.PI + lumen * lumen);
    const stress = clamp((lumen - 90) / 60);
    return (
      <g>
        <circle cx={cx} cy={300} r={outer} fill={bad ? `rgba(248,113,113,${0.2 + 0.5 * stress})` : P.tissue} stroke={P.tissueDark} strokeWidth={4} />
        <circle cx={cx} cy={300} r={outer} fill={P.tissue} opacity={1 - (bad ? stress * 0.6 : 0)} />
        <circle cx={cx} cy={300} r={lumen} fill={P.bg1} />
        <circle cx={cx} cy={300} r={inst * t} fill={P.metal} opacity={0.9} />
        <T x={cx} y={555} s={56} c={P.ink} f={headFont(m)} w={900}>
          {label}
        </T>
        <T x={cx} y={610} s={32} c={bad ? P.red : P.green} f={F.head} w={800} o={span(0.55, 0.68)}>
          {note}
        </T>
      </g>
    );
  };
  return (
    <Svg>
      {panel(480, 146, "26 Fr", "КЎПРОҚ ЧЎЗИЛАДИ", true)}
      {panel(1120, 123, "22 Fr", "КАМРОҚ ЧЎЗИЛАДИ", false)}
    </Svg>
  );
};

const SplitGrid: Obj = ({ p }) => {
  const { P, m } = useShot();
  const span = useSpan();
  const total = Number(p.total);
  const split = span(0.35, 0.75);
  const order = Array.from({ length: total }, (_, i) => i).sort((a, b) => random(`sg${a}`) - random(`sg${b}`));
  const group = new Map(order.map((idx, j) => [idx, j < total / 2 ? 0 : 1]));
  const slot = new Map<number, number>();
  const cnt = [0, 0];
  for (let i = 0; i < total; i++) {
    const g = group.get(i)!;
    slot.set(i, cnt[g]++);
  }
  return (
    <Svg>
      {Array.from({ length: total }, (_, i) => {
        const g = group.get(i)!;
        const s = slot.get(i)!;
        const ax = 380 + (i % 15) * 60;
        const ay = 170 + Math.floor(i / 15) * 66;
        const bx = (g === 0 ? 110 : 880) + (s % 9) * 66;
        const by = 170 + Math.floor(s / 9) * 74;
        const col = split > 0.05 ? (g === 0 ? P.muted : P.accent) : P.muted;
        return <Person key={i} x={lerp(ax, bx, split)} y={lerp(ay, by, split)} s={22} fill={col} o={span(0.02 + (i / total) * 0.15, 0.06 + (i / total) * 0.15)} />;
      })}
      <g opacity={span(0.72, 0.85)}>
        <T x={375} y={600} s={48} c={P.ink} f={headFont(m)} w={900}>
          {p.labels?.[0] ?? "ХОЛЕП"} · {Math.ceil(total / 2)}
        </T>
        <T x={1145} y={600} s={48} c={P.shine} f={headFont(m)} w={900}>
          {p.labels?.[1] ?? "МИЛЕП"} · {Math.floor(total / 2)}
        </T>
      </g>
    </Svg>
  );
};

const Shrink: Obj = ({ p }) => {
  const { P, m } = useShot();
  const span = useSpan();
  const a = Number(p.from);
  const b = Number(p.to);
  const ta = span(0.08, 0.35);
  const tb = span(0.35, 0.65);
  const ra = 30 * Math.sqrt(a) * ta;
  const rb = 30 * Math.sqrt(b) * tb;
  return (
    <Svg>
      <circle cx={430} cy={300} r={ra} fill={P.muted} opacity={0.55} />
      <T x={430} y={318} s={72} c={P.ink} f={headFont(m)} w={900} o={ta} halo={false}>
        {Math.round(a * ta)}%
      </T>
      <T x={430} y={600} s={44} c={P.ink} f={headFont(m)} w={900}>
        {p.labels?.[0] ?? "ХОЛЕП"}
      </T>
      <circle cx={1170} cy={300} r={rb} fill={P.green} opacity={0.85} />
      <T x={1170} y={318} s={64} c={P.bg1} f={headFont(m)} w={900} o={tb}>
        {Math.round(b * tb)}%
      </T>
      <T x={1170} y={600} s={44} c={P.shine} f={headFont(m)} w={900}>
        {p.labels?.[1] ?? "МИЛЕП"}
      </T>
      <Annot x={850} y={384} rx={120} at={0.78} kind="underline" seed="sh" />
      <g opacity={span(0.7, 0.8)}>
        <T x={850} y={300} s={40} c={P.green} f={F.head} w={900}>
          ≈ 3 БАРОБАР
        </T>
        <T x={850} y={350} s={40} c={P.green} f={F.head} w={900}>
          КАМ
        </T>
      </g>
    </Svg>
  );
};

const Converge: Obj = ({ p }) => {
  const { P, m } = useShot();
  const span = useSpan();
  const a: number[] = p.a;
  const b: number[] = p.b;
  const xs: string[] = p.x;
  const x0 = 300;
  const x1 = 1300;
  const base = 560;
  const top = 160;
  const X = (i: number) => lerp(x0, x1, i / (xs.length - 1));
  const Y = (v: number) => base - (v / 60) * (base - top);
  const path = (vals: number[]) => vals.map((v, i) => `${i ? "L" : "M"} ${X(i)} ${Y(v)}`).join(" ");
  return (
    <Svg>
      <line x1={x0 - 40} y1={base} x2={x1 + 10} y2={base} stroke={P.line} strokeWidth={4} />
      {xs.map((x, i) => (
        <T key={i} x={X(i)} y={base + 80} s={30} c={P.ink} f={F.head} w={800}>
          {x}
        </T>
      ))}
      <Draw d={path(a)} a={0.1} b={0.6} c={P.muted} w={8} />
      <Draw d={path(b)} a={0.15} b={0.65} c={P.green} w={8} />
      {a.map((v, i) => (
        <g key={`a${i}`} opacity={span(0.1 + i * 0.22, 0.18 + i * 0.22)}>
          <circle cx={X(i)} cy={Y(v)} r={12} fill={P.muted} />
          <T x={X(i) + 18} y={Y(v) - 16} s={32} c={P.ink} f={headFont(m)} w={900} a="start">
            {dec(v)}%
          </T>
        </g>
      ))}
      {b.map((v, i) => (
        <g key={`b${i}`} opacity={span(0.15 + i * 0.22, 0.23 + i * 0.22)}>
          <circle cx={X(i)} cy={Y(v)} r={12} fill={P.green} />
          <T x={i === b.length - 1 ? X(i) + 24 : X(i) - 18} y={i === b.length - 1 ? Y(v) + 6 : Y(v) + 44} s={32} c={P.green} f={headFont(m)} w={900} a={i === b.length - 1 ? "start" : "end"}>
            {dec(v)}%
          </T>
        </g>
      ))}
      <Glow x={X(xs.length - 1)} y={Y(a[a.length - 1])} r={10} c={P.glow} o={span(0.72, 0.82)} />
      <Glow x={X(xs.length - 1)} y={Y(b[b.length - 1])} r={10} c={P.green} o={span(0.72, 0.82)} />
      <g opacity={span(0.15, 0.25)}>
        <rect x={x0} y={90} width={26} height={26} rx={6} fill={P.muted} />
        <T x={x0 + 40} y={113} s={30} c={P.ink} f={F.head} w={800} a="start">
          {p.labels?.[0] ?? "ХОЛЕП"}
        </T>
        <rect x={x0 + 240} y={90} width={26} height={26} rx={6} fill={P.green} />
        <T x={x0 + 280} y={113} s={30} c={P.ink} f={F.head} w={800} a="start">
          {p.labels?.[1] ?? "МИЛЕП"}
        </T>
      </g>
    </Svg>
  );
};

const Book: Obj = ({ p }) => {
  const { P, m, ts } = useShot();
  const span = useSpan();
  const cx = 800;
  const cy = 330;
  const flip = (ts * 0.9) % 1;
  const years: string[] = p.years ?? ["2023", "2025", "2026", "…"];
  return (
    <Svg>
      <path d={`M ${cx} ${cy - 170} Q ${cx - 200} ${cy - 210} ${cx - 400} ${cy - 170} L ${cx - 400} ${cy + 170} Q ${cx - 200} ${cy + 130} ${cx} ${cy + 170} Z`} fill={P.card} stroke={P.line} strokeWidth={4} />
      <path d={`M ${cx} ${cy - 170} Q ${cx + 200} ${cy - 210} ${cx + 400} ${cy - 170} L ${cx + 400} ${cy + 170} Q ${cx + 200} ${cy + 130} ${cx} ${cy + 170} Z`} fill={P.card} stroke={P.line} strokeWidth={4} />
      {[0, 1, 2, 3, 4].map((i) => (
        <g key={i}>
          <line x1={cx - 350} y1={cy - 110 + i * 50} x2={cx - 60 - (i % 2) * 60} y2={cy - 110 + i * 50} stroke={P.faint} strokeWidth={10} strokeLinecap="round" />
          <line x1={cx + 60} y1={cy - 110 + i * 50} x2={cx + 350 - (i % 3) * 50} y2={cy - 110 + i * 50} stroke={P.faint} strokeWidth={10} strokeLinecap="round" />
        </g>
      ))}
      <g transform={`translate(${cx} 0) scale(${Math.cos(flip * Math.PI)} 1) translate(${-cx} 0)`} opacity={0.9}>
        <path d={`M ${cx} ${cy - 170} Q ${cx + 200} ${cy - 220} ${cx + 390} ${cy - 175} L ${cx + 390} ${cy + 165} Q ${cx + 200} ${cy + 120} ${cx} ${cy + 170} Z`} fill={P.bg0} stroke={P.line} strokeWidth={3} opacity={0.7} />
      </g>
      {years.map((y, i) => {
        const t = span(0.15 + i * 0.15, 0.25 + i * 0.15);
        const x = 380 + i * 280;
        return (
          <g key={y} opacity={t} transform={`translate(0 ${(1 - t) * 20})`}>
            <rect x={x - 100} y={560} width={200} height={70} rx={35} fill={i === 3 ? "none" : P.accent} stroke={P.shine} strokeWidth={3} />
            <T x={x} y={608} s={36} c={i === 3 ? P.accent : P.bg1} f={headFont(m)} w={900}>
              {y}
            </T>
          </g>
        );
      })}
    </Svg>
  );
};

/* ------------------------------------------------------------------ epilog */

const Table: Obj = ({ p }) => {
  const { P } = useShot();
  const span = useSpan();
  // cols = column heads; rows[].cells = [text, "bad" | "mid" | "good" | "muted"]; the last `hi` columns are gold-framed
  const cols: string[] = p.cols ?? ["ОЧИҚ ОПЕРАЦИЯ", "ТУР", "ХОЛЕП", "МИЛЕП"];
  const hiFrom = cols.length - Number(p.hi ?? 2);
  const tone: Record<string, string> = { bad: P.red, mid: P.gold, good: P.green, muted: P.muted };
  const rows: { name: string; cells: [string, string][] }[] = (p.rows ?? [
    { name: "ҚОН ЙЎҚОТИШ", cells: [["кўп", "bad"], ["ўртача", "mid"], ["кам", "good"], ["кам", "good"]] },
    { name: "ШИФОХОНАДА ЁТИШ", cells: [["узоқ", "bad"], ["ўртача", "mid"], ["қисқа", "good"], ["қисқа", "good"]] },
    { name: "ҚАЙТА МУОЛАЖА", cells: [["кам", "good"], ["кўпроқ", "bad"], ["кам", "good"], ["ўрганилмоқда", "muted"]] },
  ]).map((r: { name: string; cells: [string, string][] }) => ({ ...r, cells: r.cells.map(([x, k]) => [x, tone[k] ?? k] as [string, string]) }));
  return (
    <div style={{ width: W, height: H, display: "grid", gridTemplateColumns: `320px repeat(${cols.length}, 1fr)`, gridAutoRows: "120px", gap: 14, alignContent: "center", fontFamily: F.head }}>
      <div />
      {cols.map((c, i) => (
        <div key={c} style={{ display: "flex", alignItems: "center", justifyContent: "center", textAlign: "center", fontWeight: 900, fontSize: 32, color: i >= hiFrom ? P.accent : P.ink, opacity: span(0.03 + i * 0.03, 0.1 + i * 0.03), borderBottom: `4px solid ${i >= hiFrom ? P.accent : P.line}` }}>
          {c}
        </div>
      ))}
      {rows.map((r, ri) => {
        const o = span(0.15 + ri * 0.18, 0.28 + ri * 0.18);
        return (
          <React.Fragment key={r.name}>
            <div style={{ display: "flex", alignItems: "center", fontWeight: 800, fontSize: 28, color: P.ink, opacity: o, letterSpacing: 1 }}>{r.name}</div>
            {r.cells.map(([txt, col], ci) => (
              <div key={ci} style={{ display: "flex", alignItems: "center", justifyContent: "center", gap: 14, borderRadius: 16, background: P.card, border: `2px solid ${ci >= hiFrom ? P.accent : P.faint}`, opacity: o, transform: `perspective(900px) rotateX(${(1 - o) * 85}deg)`, transformOrigin: "50% 0%", boxShadow: ci >= hiFrom ? "0 0 18px rgba(255,190,60,0.35)" : undefined }}>
                <span style={{ width: 22, height: 22, borderRadius: "50%", background: col }} />
                <span style={{ fontSize: 34, fontWeight: 800, color: P.ink }}>{txt}</span>
              </div>
            ))}
          </React.Fragment>
        );
      })}
    </div>
  );
};

const LaserWrite: Obj = ({ p }) => {
  const { P, m } = useShot();
  const span = useSpan();
  const words: string[] = p.words;
  return (
    <div style={{ position: "relative", width: W, height: H }}>
      <div style={{ position: "absolute", top: 70, left: 0, right: 0, textAlign: "center", fontFamily: F.head, fontWeight: 900, fontSize: 40, letterSpacing: 4, color: P.muted, opacity: span(0.02, 0.12) }}>{p.kicker}</div>
      <div style={{ position: "absolute", top: 230, left: 0, right: 0, display: "flex", justifyContent: "center", gap: 120 }}>
        {words.map((w, i) => {
          const t = span(0.15 + i * 0.3, 0.45 + i * 0.3);
          return (
            <div key={w} style={{ position: "relative", fontFamily: headFont(m), fontWeight: 900, fontSize: 190, color: P.ink, letterSpacing: 6 }}>
              <span style={{ opacity: 0.08 }}>{w}</span>
              <span style={{ position: "absolute", left: 0, top: 0, clipPath: `inset(0 ${100 - t * 100}% -20% 0)`, color: P.ink, textShadow: [...Array.from({ length: 10 }, (_, j) => `${j + 1}px ${(j + 1) * 1.3}px 0 hsl(40, 90%, ${42 - j * 2.2}%)`), `0 0 34px ${P.glow}`].join(", ") }}>{w}</span>
              {t > 0 && t < 1 ? (
                <span style={{ position: "absolute", top: "50%", left: `${t * 100}%`, width: 26, height: 26, translate: "-50% -50%", borderRadius: "50%", background: "#fff", boxShadow: `0 0 24px 10px ${P.glow}` }} />
              ) : null}
            </div>
          );
        })}
      </div>
      <div style={{ position: "absolute", top: 520, left: 0, right: 0, textAlign: "center", fontFamily: F.head, fontWeight: 800, fontSize: 40, color: P.accent, opacity: span(0.8, 0.9) }}>{p.foot ?? "НАВОИЙ"}</div>
    </div>
  );
};

const Doctor: Obj = () => {
  const { P } = useShot();
  const span = useSpan();
  const pulse = "M 160 620 L 600 620 L 640 560 L 690 680 L 740 520 L 790 620 L 1440 620";
  return (
    <Svg>
      <Draw d="M 640 80 C 640 260 700 340 800 340 C 900 340 960 260 960 80" a={0.05} b={0.35} c={P.ink} w={14} />
      <Draw d="M 800 340 L 800 420 C 800 520 920 540 1010 500 C 1080 470 1100 420 1100 380" a={0.3} b={0.55} c={P.ink} w={14} />
      <circle cx={640} cy={72} r={16 * span(0.05, 0.15)} fill={P.ink} />
      <circle cx={960} cy={72} r={16 * span(0.05, 0.15)} fill={P.ink} />
      <g opacity={span(0.52, 0.62)}>
        <circle cx={1100} cy={330} r={62} fill={P.metal} stroke={P.ink} strokeWidth={8} />
        <circle cx={1100} cy={330} r={30} fill={P.card} />
      </g>
      <Draw d={pulse} a={0.55} b={0.95} c={P.shine} w={6} />
    </Svg>
  );
};

/* ------------------------------------------------------------------ added content (bipolar TUR, learning curve, time, irrigation) */

const Fluids: Obj = ({ p }) => {
  const { P, m, ts } = useShot();
  const span = useSpan();
  const sides = [p.left, p.right];
  return (
    <Svg>
      {sides.map((s: any, i: number) => {
        const cx = i === 0 ? 470 : 1130;
        const o = span(0.05 + i * 0.2, 0.2 + i * 0.2);
        const level = 0.2 + 0.6 * span(0.08 + i * 0.2, 0.4 + i * 0.2);
        const top = 90;
        const h = 330;
        const liquid = i === 0 ? "rgba(214,190,110,0.75)" : "rgba(125,211,252,0.75)";
        const zig = (x0: number, x1: number, y: number, n: number) =>
          Array.from({ length: n + 1 }, (_, j) => `${j ? "L" : "M"} ${lerp(x0, x1, j / n)} ${y + (j % 2 ? -14 : 14) * (j === 0 || j === n ? 0 : 1)}`).join(" ");
        const arcO = span(0.45 + i * 0.12, 0.55 + i * 0.12) * (0.6 + 0.4 * Math.sin(ts * 18 + i));
        return (
          <g key={i} opacity={o}>
            <T x={cx} y={50} s={44} c={i === 0 ? P.ink : P.accent} f={headFont(m)} w={900}>
              {s.label}
            </T>
            <rect x={cx - 36} y={top} width={72} height={40} rx={8} fill={P.card} stroke={P.line} strokeWidth={4} />
            <path d={`M ${cx - 36} ${top + 40} L ${cx - 120} ${top + 110} L ${cx - 120} ${top + h} Q ${cx - 120} ${top + h + 24} ${cx - 96} ${top + h + 24} L ${cx + 96} ${top + h + 24} Q ${cx + 120} ${top + h + 24} ${cx + 120} ${top + h} L ${cx + 120} ${top + 110} L ${cx + 36} ${top + 40}`} fill={P.card} stroke={P.line} strokeWidth={5} />
            <rect x={cx - 116} y={top + h + 20 - (h - 90) * level} width={232} height={(h - 90) * level} fill={liquid} />
            {Array.from({ length: 6 }, (_, j) => {
              const ph = (ts * 0.6 + random(`fb${i}${j}`)) % 1;
              return <circle key={j} cx={cx - 80 + random(`fx${i}${j}`) * 160} cy={top + h + 10 - ph * (h - 90) * level} r={5} fill="#fff" opacity={0.5 * (1 - ph)} />;
            })}
            <T x={cx} y={top + h + 74} s={30} c={P.ink} f={F.head} w={800}>
              {s.liquid}
            </T>
            <path d={zig(cx - (i === 0 ? 230 : 40), cx + (i === 0 ? 230 : 40), 560, i === 0 ? 14 : 4)} fill="none" stroke={P.shine} strokeWidth={5} opacity={arcO} />
            <circle cx={cx - (i === 0 ? 230 : 40)} cy={560} r={10} fill={P.line} />
            <circle cx={cx + (i === 0 ? 230 : 40)} cy={560} r={10} fill={P.line} />
            <T x={cx} y={630} s={28} c={P.muted} f={F.head} w={800} o={span(0.5 + i * 0.12, 0.6 + i * 0.12)}>
              {i === 0 ? "ТОК ТАНА ОРҚАЛИ ЎТАДИ" : "ТОК ФАҚАТ АСБОБ УЧИДА"}
            </T>
          </g>
        );
      })}
    </Svg>
  );
};

const Dots1000: Obj = ({ p }) => {
  const { P, m } = useShot();
  const span = useSpan();
  const cols = 50;
  const gap = 21;
  const x0 = 180;
  const y0 = 120;
  const order = Array.from({ length: 1000 }, (_, i) => i).sort((a, b) => random(`d1k${a}`) - random(`d1k${b}`));
  const red = new Map(order.slice(0, Number(p.red)).map((idx, j) => [idx, j]));
  const redT = span(0.12, 0.3);
  const fadeT = span(0.45, 0.78);
  const nFade = Number(p.fade);
  const chip = usePopAt(0.8);
  return (
    <Svg>
      {Array.from({ length: 1000 }, (_, i) => {
        const x = x0 + (i % cols) * gap;
        const y = y0 + Math.floor(i / cols) * gap;
        const j = red.get(i);
        let fill = P.muted;
        let r = 4.5;
        let o = 0.35;
        if (j !== undefined && redT >= (j + 1) / Number(p.red)) {
          const faded = j < nFade && fadeT >= (j + 1) / nFade;
          fill = faded ? P.green : P.red;
          r = faded ? 8 : 10;
          o = 1;
        }
        return <circle key={i} cx={x} cy={y} r={r} fill={fill} opacity={o} />;
      })}
      <g opacity={clamp(chip)} transform={`translate(1360 300) scale(${0.6 + 0.4 * clamp(chip)})`}>
        <rect x={-120} y={-70} width={240} height={130} rx={24} fill={P.green} />
        <T x={0} y={22} s={76} c="#fff" f={headFont(m)} w={900}>
          −20
        </T>
      </g>
      <T x={1360} y={420} s={30} c={P.ink} f={F.head} w={800} o={span(0.82, 0.9)}>
        / 1000 БЕМОР
      </T>
    </Svg>
  );
};

const Question: Obj = ({ p }) => {
  const { P, m } = useShot();
  const span = useSpan();
  const pop = usePopAt(0.03, 11);
  return (
    <div style={{ position: "relative", width: W, height: H }}>
      <div style={{ position: "absolute", left: W / 2 - 200, top: 0, width: 400, height: 400, scale: String(clamp(pop)) }}>
        <LottieAsset file="doc_question.json" style={{ width: 400, height: 400 }} />
      </div>
      <div style={{ position: "absolute", top: 410, left: 0, right: 0, textAlign: "center", fontFamily: headFont(m), fontWeight: 900, fontSize: 96, color: P.ink, opacity: span(0.15, 0.3) }}>{p.text}</div>
    </div>
  );
};

const Learning: Obj = ({ p }) => {
  const { P, m } = useShot();
  const span = useSpan();
  const x0 = 240;
  const x1 = 1360;
  const base = 560;
  const top = 120;
  const X = (n: number) => lerp(x0, x1, n / 100);
  const Y = (s: number) => base - s * (base - top);
  const skill = (n: number) => 1 - Math.exp(-n / 18);
  const pts = Array.from({ length: 51 }, (_, i) => i * 2);
  const d = pts.map((n, i) => `${i ? "L" : "M"} ${X(n).toFixed(1)} ${Y(skill(n)).toFixed(1)}`).join(" ");
  const run = span(0.15, 0.7);
  const nRun = run * 100;
  const a = Number(p.from);
  const b = Number(p.to);
  return (
    <Svg>
      <rect x={X(a)} y={top - 20} width={X(b) - X(a)} height={base - top + 20} fill={P.shine} opacity={0.14 * span(0.5, 0.65)} />
      <line x1={x0} y1={base} x2={x1} y2={base} stroke={P.line} strokeWidth={4} />
      <line x1={x0} y1={base} x2={x0} y2={top - 30} stroke={P.line} strokeWidth={4} />
      <T x={x0 - 20} y={top - 40} s={26} c={P.muted} f={F.head} w={800} a="start">
        МАҲОРАТ
      </T>
      <T x={x1} y={base + 90} s={26} c={P.muted} f={F.head} w={800} a="end">
        ОПЕРАЦИЯЛАР СОНИ
      </T>
      {[0, 25, 50, 75, 100].map((n) => (
        <T key={n} x={X(n)} y={base + 44} s={30} c={n === a || n === b ? P.ink : P.muted} f={headFont(m)} w={900}>
          {n}
        </T>
      ))}
      <Draw d={d} a={0.15} b={0.7} c={P.shine} w={8} />
      {run > 0 && run < 1 ? <circle cx={X(nRun)} cy={Y(skill(nRun))} r={14} fill={P.shine} /> : null}
      <T x={(X(a) + X(b)) / 2} y={top + 20} s={40} c={P.shine} f={headFont(m)} w={900} o={span(0.55, 0.68)}>
        {a}–{b}
      </T>
    </Svg>
  );
};

const Stopwatch: Obj = ({ p }) => {
  const { P, m } = useShot();
  const span = useSpan();
  const n = Math.round(Number(p.plus) * span(0.15, 0.55));
  const base = span(0.1, 0.35);
  const extra = span(0.4, 0.65);
  return (
    <div style={{ position: "relative", width: W, height: H }}>
      <div style={{ position: "absolute", left: 120, top: 40, width: 420, height: 420 }}>
        <LottieAsset file="doc_stopwatch.json" style={{ width: 420, height: 420 }} />
      </div>
      <div style={{ position: "absolute", left: 640, top: 60, fontFamily: headFont(m), fontWeight: 900, fontSize: 200, color: P.ink, lineHeight: 1 }}>+{n}</div>
      <div style={{ position: "absolute", left: 650, top: 270, fontFamily: F.head, fontWeight: 800, fontSize: 48, color: P.muted, letterSpacing: 4 }}>ДАҚИҚА</div>
      <div style={{ position: "absolute", left: 650, top: 380, width: 820 }}>
        {[
          { l: p.labels?.[0] ?? "ТУР", e: 0 },
          { l: p.labels?.[1] ?? "ХОЛЕП", e: 1 },
        ].map((r) => (
          <div key={r.l} style={{ display: "flex", alignItems: "center", gap: 20, marginBottom: 26 }}>
            <div style={{ width: 150, fontFamily: F.head, fontWeight: 900, fontSize: 34, color: r.e ? P.accent : P.ink }}>{r.l}</div>
            <div style={{ height: 46, width: 480 * base, borderRadius: 10, background: P.muted, opacity: 0.7 }} />
            {r.e ? <div style={{ height: 46, width: 130 * extra, borderRadius: 10, background: P.gold, marginLeft: -14 }} /> : null}
            {r.e && extra > 0.9 ? <div style={{ fontFamily: F.head, fontWeight: 900, fontSize: 30, color: P.gold }}>+{p.plus}</div> : null}
          </div>
        ))}
      </div>
    </div>
  );
};

const Tanks: Obj = ({ p }) => {
  const { P, m, ts } = useShot();
  const span = useSpan();
  const items: { label: string; v: number }[] = p.items;
  const max = 26;
  const top = 80;
  const bot = 560;
  const chip = usePopAt(0.78);
  return (
    <Svg>
      {items.map((it, i) => {
        const cx = i === 0 ? 520 : 1000;
        const t = span(0.12 + i * 0.15, 0.55 + i * 0.15);
        const lv = it.v * t;
        const y = bot - (lv / max) * (bot - top);
        const wave = `M ${cx - 140} ${y} Q ${cx - 70} ${y - 8 * Math.sin(ts * 3)} ${cx} ${y} T ${cx + 140} ${y} L ${cx + 140} ${bot} L ${cx - 140} ${bot} Z`;
        return (
          <g key={i}>
            <path d={wave} fill={P.water} opacity={i === 0 ? 0.5 : 0.85} />
            <rect x={cx - 140} y={top} width={280} height={bot - top} rx={16} fill="none" stroke={P.line} strokeWidth={5} />
            {[5, 10, 15, 20, 25].map((g) => (
              <g key={g}>
                <line x1={cx + 110} y1={bot - (g / max) * (bot - top)} x2={cx + 140} y2={bot - (g / max) * (bot - top)} stroke={P.line} strokeWidth={3} />
                <T x={cx + 160} y={bot - (g / max) * (bot - top) + 9} s={24} c={P.muted} f={F.mono} w={400} a="start">
                  {g}
                </T>
              </g>
            ))}
            <T x={cx} y={y + 70} s={56} c="#ffffff" f={headFont(m)} w={900} o={t}>
              {Math.round(lv)} Л
            </T>
            <T x={cx} y={bot + 60} s={44} c={i === 0 ? P.ink : P.accent} f={headFont(m)} w={900}>
              {it.label}
            </T>
          </g>
        );
      })}
      <g opacity={clamp(chip)} transform={`translate(1360 250) scale(${0.6 + 0.4 * clamp(chip)})`}>
        <rect x={-110} y={-62} width={220} height={116} rx={22} fill={P.green} />
        <T x={0} y={20} s={64} c="#fff" f={headFont(m)} w={900}>
          −8 Л
        </T>
      </g>
    </Svg>
  );
};

export const OBJECTS: Record<string, Obj> = {
  fluids: Fluids,
  dots1000: Dots1000,
  question: Question,
  learning: Learning,
  stopwatch: Stopwatch,
  tanks: Tanks,
  calendar: Calendar,
  titleTimeline: TitleTimeline,
  chapter: Chapter,
  clipping: Clipping,
  incision: Incision,
  gauge: Gauge,
  bloodDrop: BloodDrop,
  peopleGrid: PeopleGrid,
  bedCounter: BedCounter,
  blueprint: Blueprint,
  globe: Globe,
  pathway: Pathway,
  loopCut: LoopCut,
  section: Section,
  clinics: Clinics,
  counter: Counter,
  fluid: Fluid,
  bars: Bars,
  orange: Orange,
  morcellation: MorcellationObj,
  ring: Ring,
  scale: Scale,
  clocks: Clocks,
  flow: Flow,
  twoGrids: TwoGrids,
  sizes: Sizes,
  urethra: Urethra,
  splitGrid: SplitGrid,
  shrink: Shrink,
  converge: Converge,
  book: Book,
  table: Table,
  laserWrite: LaserWrite,
  doctor: Doctor,
};

export type { Pal };
