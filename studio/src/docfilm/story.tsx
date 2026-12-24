/**
 * Second-film objects (HoLEP + MiLEP, 2026-12-11), so a new film never repeats the first film's frames:
 * report       – a research report card: country/year kicker, headline, rows filling in, magnifier, seal stamp
 * endoscope    – operating-room monitor with the camera view inside the urethra; stages narrow / enter / laser / morcel / clear
 * crossSection – two urethra cross-sections around a thick and a thin instrument; mode "tools" or "stretch"
 * askDoctor    – the patient asks (bubble), the doctor answers (bubble + answer chip)
 */
import React from "react";
import { clamp, useShot, useSpan } from "./kit";
import { Doc } from "./clinic";
import { Man } from "./life";
import { Obj, Svg, T } from "./objects";
import { headFont, onInk } from "./theme";

const toneC = (P: Record<string, string>, t?: string) => (t === "good" ? P.green : t === "bad" ? P.red : t === "muted" ? P.muted : P.accent);

/* ------------------------------------------------------------------ report */

/** p.kicker ("ИСРОИЛ · 2026"), p.head ("90 БЕМОР · ҚУРЪА БИЛАН"), p.rows [{label, value, tone}] (≤ 4), p.stamp, p.hi (row index) */
const Report: Obj = ({ p }) => {
  const { P, m, ts } = useShot();
  const span = useSpan();
  const rows: { label: string; value: string; tone?: string }[] = (p.rows ?? []).slice(0, 4);
  const n = Math.max(1, rows.length);
  const x0 = 330, x1 = 1270, y0 = 40, y1 = 660;
  const inT = span(0, 0.14);
  const rowY = (i: number) => 250 + i * (n >= 4 ? 92 : 108);
  const rowT = (i: number) => span(0.16 + (i / n) * 0.5, 0.28 + (i / n) * 0.5);
  const scanI = Math.min(n - 1, Math.floor(clamp((span(0.16, 0.7) * n), 0, n - 0.001)));
  const stampT = span(0.74, 0.84);
  const rot = (1 - inT) * 4 - 1.2;
  return (
    <Svg>
      <g opacity={inT} transform={`translate(0 ${(1 - inT) * 40}) rotate(${rot} 800 350)`}>
        <rect x={x0 + 14} y={y0 + 16} width={x1 - x0} height={y1 - y0} rx={26} fill="rgba(0,0,0,0.18)" />
        <rect x={x0} y={y0} width={x1 - x0} height={y1 - y0} rx={26} fill={P.card} stroke={P.shine} strokeWidth={6} />
        <rect x={x0} y={y0} width={x1 - x0} height={118} rx={26} fill={P.faint} />
        <T x={800} y={y0 + 54} s={34} c={P.accent} f={headFont(m)} w={900} ls={4}>{p.kicker ?? ""}</T>
        <T x={800} y={y0 + 100} s={40} c={P.ink} f={headFont(m)} w={900}>{p.head ?? ""}</T>
        {rows.map((r, i) => {
          const t = rowT(i);
          const y = rowY(i);
          const hi = p.hi === i;
          return (
            <g key={i} opacity={0.15 + 0.85 * t}>
              {hi ? <rect x={x0 + 30} y={y - 46} width={(x1 - x0 - 60) * t} height={72} rx={14} fill={P.glow} opacity={0.22} /> : null}
              <line x1={x0 + 40} y1={y + 34} x2={x1 - 40} y2={y + 34} stroke={P.line} strokeWidth={2} opacity={0.35} />
              <T x={x0 + 56} y={y} s={32} c={P.ink} f={headFont(m)} w={800} a="start">{r.label}</T>
              <g transform={`translate(${x1 - 56} ${y}) scale(${0.6 + 0.4 * t})`}>
                <T x={0} y={0} s={42} c={toneC(P, r.tone)} f={headFont(m)} w={900} a="end">{r.value}</T>
              </g>
            </g>
          );
        })}
        {/* magnifier gliding over the row being read */}
        {rows.length ? (
          <g opacity={1 - stampT} transform={`translate(${x0 + 90 + 30 * Math.sin(ts * 1.3)} ${rowY(scanI) - 12})`}>
            <circle r={34} fill="none" stroke={P.accent} strokeWidth={6} />
            <circle r={30} fill={P.glow} opacity={0.12} />
            <line x1={24} y1={24} x2={52} y2={52} stroke={P.accent} strokeWidth={10} strokeLinecap="round" />
          </g>
        ) : null}
        {/* seal */}
        <g opacity={stampT} transform={`translate(800 ${y1 - 52}) rotate(-6) scale(${1.6 - 0.6 * stampT})`}>
          <rect x={-150} y={-30} width={300} height={56} rx={10} fill="none" stroke={P.red} strokeWidth={5} />
          <T x={0} y={8} s={26} c={P.red} f={headFont(m)} w={900} ls={3}>{p.stamp ?? "ИЛМИЙ ТАДҚИҚОТ"}</T>
        </g>
      </g>
    </Svg>
  );
};

/* ------------------------------------------------------------------ endoscope */

const VX = 800, VY = 318, VR = 228;

/** Camera view inside the urethra on an operating-room monitor. p.stage narrow | enter | laser | morcel | clear, p.chip */
const Endoscope: Obj = ({ p }) => {
  const { P, m, ts } = useShot();
  const span = useSpan();
  const st: string = p.stage ?? "enter";
  const inT = span(0, 0.12);
  const t = span(0.1, 0.85);
  const id = `endo-${st}`;
  // lobe opening (half-width of the slit between the two side lobes)
  const gap = st === "narrow" ? 16 + 4 * Math.sin(ts * 2) : st === "enter" ? 40 + 30 * t : st === "laser" ? 46 : st === "morcel" ? 230 : 230;
  const lobesO = st === "morcel" || st === "clear" ? 0 : 1;
  const cutLen = st === "laser" ? t : 0;
  const lobe = (side: 1 | -1) => {
    const x = VX + side * (gap + 150);
    return <ellipse cx={x} cy={VY + 6} rx={170} ry={250} fill={`url(#${id}-lobe)`} stroke="#9b3446" strokeWidth={3} />;
  };
  const chips: string[] = p.chips ?? [];
  return (
    <Svg>
      <defs>
        <radialGradient id={`${id}-wall`} cx="50%" cy="50%" r="55%">
          <stop offset="0%" stopColor="#2a0d12" />
          <stop offset="45%" stopColor="#7a2434" />
          <stop offset="100%" stopColor="#e6919a" />
        </radialGradient>
        <radialGradient id={`${id}-lobe`} cx="40%" cy="40%" r="70%">
          <stop offset="0%" stopColor="#f2a9ae" />
          <stop offset="100%" stopColor="#c45a6a" />
        </radialGradient>
        <clipPath id={`${id}-clip`}><circle cx={VX} cy={VY} r={VR} /></clipPath>
      </defs>
      <g opacity={inT} transform={`translate(0 ${(1 - inT) * 30})`}>
        {/* monitor */}
        <rect x={VX - 50} y={600} width={100} height={60} fill="#2b2f36" />
        <rect x={VX - 170} y={652} width={340} height={22} rx={11} fill="#2b2f36" />
        <rect x={VX - 380} y={50} width={760} height={560} rx={28} fill="#1a1d22" stroke={P.shine} strokeWidth={6} />
        <rect x={VX - 356} y={74} width={712} height={512} rx={14} fill="#050607" />
        {/* camera view */}
        <g clipPath={`url(#${id}-clip)`}>
          <circle cx={VX} cy={VY} r={VR} fill={`url(#${id}-wall)`} />
          {/* tunnel rings: moving towards the viewer */}
          {[0, 1, 2, 3, 4].map((k) => {
            const ph = ((k / 5 + ts * (st === "enter" ? 0.35 : 0.08)) % 1);
            return <circle key={k} cx={VX} cy={VY} r={20 + ph * 260} fill="none" stroke="#f3b3b8" strokeWidth={2 + ph * 6} opacity={0.35 * (1 - ph)} />;
          })}
          <g opacity={lobesO}>
            {lobe(-1)}
            {lobe(1)}
          </g>
          {/* laser: gold cut running along the left lobe's capsule */}
          {st === "laser" ? (() => {
            const x0 = VX - gap - 10, y0 = VY - 220, cx = VX - gap - 190, y2 = VY + 230;
            const u = cutLen;
            const tx = (1 - u) * (1 - u) * x0 + 2 * (1 - u) * u * cx + u * u * x0;
            const ty = (1 - u) * (1 - u) * y0 + 2 * (1 - u) * u * VY + u * u * y2;
            return (
              <g>
                <path d={`M ${x0} ${y0} Q ${cx} ${VY} ${x0} ${y2}`} fill="none" stroke="#ffd23f" strokeWidth={14}
                  strokeDasharray="1000" strokeDashoffset={1000 * (1 - u)} pathLength={1000} strokeLinecap="round" style={{ filter: "drop-shadow(0 0 10px #ffd56b)" }} />
                <path d={`M ${VX + 40} ${VY + 260} L ${tx} ${ty}`} stroke="#d9dde3" strokeWidth={14} strokeLinecap="round" />
                <circle cx={tx} cy={ty} r={48} fill="#ffd56b" opacity={0.35} />
                <circle cx={tx} cy={ty} r={16 + 6 * Math.sin(ts * 20)} fill="#fff3c4" opacity={0.95} />
              </g>
            );
          })() : null}
          {/* morcellation: tissue pieces drawn into the tube */}
          {st === "morcel"
            ? Array.from({ length: 14 }, (_, k) => {
                const ph = (k / 14 + ts * 0.25) % 1;
                const a = k * 2.4;
                const rr = 210 * (1 - ph);
                return <ellipse key={k} cx={VX + Math.cos(a) * rr} cy={VY + Math.sin(a) * rr} rx={22 * (1 - ph * 0.6)} ry={16 * (1 - ph * 0.6)} fill="#e88f98" stroke="#9b3446" strokeWidth={2} opacity={1 - ph * 0.4} />;
              })
            : null}
          {st === "morcel" ? <circle cx={VX} cy={VY} r={34} fill="#0b0b0b" stroke="#d9dde3" strokeWidth={8} /> : null}
          {/* flow: blue particles streaming through the opening */}
          {st === "clear" || st === "narrow"
            ? Array.from({ length: st === "clear" ? 26 : 5 }, (_, k) => {
                const ph = (k / 26 + ts * (st === "clear" ? 0.5 : 0.12)) % 1;
                const a = k * 1.9;
                const rr = (st === "clear" ? 200 : 14) * ph;
                return <circle key={k} cx={VX + Math.cos(a) * rr} cy={VY + Math.sin(a) * rr} r={3 + ph * 9} fill="#8fd3ff" opacity={0.85 * (1 - ph)} />;
              })
            : null}
          <circle cx={VX} cy={VY} r={VR} fill="none" stroke="rgba(0,0,0,0.55)" strokeWidth={40} />
        </g>
        <circle cx={VX} cy={VY} r={VR} fill="none" stroke="#3b3f46" strokeWidth={6} />
        {/* HUD */}
        <circle cx={VX - 316} cy={112} r={9} fill="#ff4d5e" opacity={0.5 + 0.5 * Math.sin(ts * 4)} />
        <text x={VX - 298} y={121} fontSize={26} fontWeight={800} fill="#d9dde3" fontFamily="monospace">REC</text>
        {st === "laser" ? <text x={VX + 316} y={121} fontSize={26} fontWeight={800} fill="#ffd56b" fontFamily="monospace" textAnchor="end">LASER ●</text> : null}
        {chips.map((c, i) => {
          const ct = span(0.3 + i * 0.2, 0.42 + i * 0.2);
          return (
            <g key={i} opacity={ct} transform={`translate(${VX} ${560 - (chips.length - 1 - i) * 0})`}>
              <rect x={-250} y={-34} width={500} height={60} rx={30} fill={p.tone === "red" ? P.red : p.tone === "green" ? P.green : "#111"} stroke={P.shine} strokeWidth={p.tone ? 0 : 4} />
              <T x={0} y={8} s={30} c={onInk(p.tone === "red" ? P.red : p.tone === "green" ? P.green : "#111")} f={headFont(m)} w={900} ls={2}>{c}</T>
            </g>
          );
        })}
      </g>
    </Svg>
  );
};

/* ------------------------------------------------------------------ crossSection */

/** Two urethra cross-sections around a thick (left) and a thin (right) instrument.
 *  p.mode "tools" (instruments slide in) | "stretch" (ring tension shown); p.items [{fr, mm, label}] */
const CrossSection: Obj = ({ p }) => {
  const { P, m, ts } = useShot();
  const span = useSpan();
  const items: { fr: number; mm: string; label: string }[] = p.items ?? [
    { fr: 26, mm: "8,7", label: "ОДДИЙ АСБОБ" },
    { fr: 22, mm: "7,3", label: "МИЛЕП АСБОБИ" },
  ];
  const stretch = p.mode === "stretch";
  const rest = 70; // relaxed lumen radius
  const area = Math.PI * (150 * 150 - rest * rest);
  return (
    <Svg>
      {items.map((it, i) => {
        const cx = i === 0 ? 520 : 1080, cy = 300;
        const t = span(0.06 + i * 0.16, 0.36 + i * 0.16);
        const toolR = it.fr * 5 * (stretch ? 1 : t);
        const inner = Math.max(rest, toolR + 4);
        const outer = Math.sqrt(area / Math.PI + inner * inner);
        const tension = clamp((inner - rest) / 70);
        const ring = stretch ? (i === 0 ? P.red : P.green) : "#e6919a";
        const k = stretch ? span(0.1, 0.4) : 0;
        return (
          <g key={i}>
            <circle cx={cx} cy={cy} r={outer + 18} fill={P.faint} />
            <circle cx={cx} cy={cy} r={outer} fill="#e6919a" />
            {stretch ? <circle cx={cx} cy={cy} r={outer} fill={ring} opacity={0.45 * k} /> : null}
            <circle cx={cx} cy={cy} r={inner} fill="#3a0f17" />
            {/* instrument */}
            <circle cx={cx} cy={cy} r={toolR} fill="#c9ced6" stroke="#7d848f" strokeWidth={5} />
            <circle cx={cx - toolR * 0.35} cy={cy - toolR * 0.2} r={toolR * 0.22} fill="#20242a" />
            <circle cx={cx + toolR * 0.38} cy={cy + toolR * 0.28} r={toolR * 0.12} fill="#ffd56b" />
            {stretch && i === 0
              ? [0, 1, 2, 3, 4, 5, 6, 7].map((a) => {
                  const ang = (a * Math.PI) / 4;
                  const d = outer + 22 + 8 * Math.sin(ts * 5);
                  return (
                    <path key={a} d={`M ${cx + Math.cos(ang) * (outer + 6)} ${cy + Math.sin(ang) * (outer + 6)} L ${cx + Math.cos(ang) * d} ${cy + Math.sin(ang) * d}`}
                      stroke={P.red} strokeWidth={7} strokeLinecap="round" opacity={k * tension} />
                  );
                })
              : null}
            <T x={cx} y={560} s={58} c={P.accent} f={headFont(m)} w={900} o={t}>{`≈ ${it.mm} ММ`}</T>
            <T x={cx} y={612} s={30} c={P.ink} f={headFont(m)} w={900} o={t}>{it.label}</T>
            {stretch ? (
              <T x={cx} y={660} s={30} c={i === 0 ? P.red : P.green} f={headFont(m)} w={900} o={span(0.45, 0.6)}>
                {i === 0 ? (p.tags?.[0] ?? "КЎПРОҚ ЧЎЗИЛАДИ") : (p.tags?.[1] ?? "КАМРОҚ ЧЎЗИЛАДИ")}
              </T>
            ) : null}
          </g>
        );
      })}
      <T x={800} y={312} s={44} c={P.muted} f={headFont(m)} w={900} o={span(0.5, 0.6)}>{stretch ? "≠" : "VS"}</T>
    </Svg>
  );
};

/* ------------------------------------------------------------------ askDoctor */

const Bubble: React.FC<{ x: number; y: number; w: number; lines: string[]; s: number; tailX: number; tailY: number; c: string; stroke: string; ink: string; f: string; o: number }> = ({ x, y, w, lines, s, tailX, tailY, c, stroke, ink, f, o }) => {
  const h = 44 + lines.length * (s + 12);
  return (
    <g opacity={o} transform={`translate(0 ${(1 - o) * 16})`}>
      <path d={`M ${x + w * 0.5 - 30} ${y + h - 2} L ${tailX} ${tailY} L ${x + w * 0.5 + 30} ${y + h - 2} Z`} fill={c} stroke={stroke} strokeWidth={5} strokeLinejoin="round" />
      <rect x={x} y={y} width={w} height={h} rx={34} fill={c} stroke={stroke} strokeWidth={5} />
      <rect x={x + w * 0.5 - 34} y={y + h - 8} width={68} height={12} fill={c} />
      {lines.map((l, j) => (
        <T key={j} x={x + w / 2} y={y + 30 + (j + 0.8) * (s + 12)} s={s} c={ink} f={f} w={900}>{l}</T>
      ))}
    </g>
  );
};

/** The patient asks, the doctor answers. p.q ("|" = line break), p.a, p.tone of the answer border (green/red/gold) */
const AskDoctor: Obj = ({ p }) => {
  const { P, m, ts } = useShot();
  const span = useSpan();
  const qT = span(0.02, 0.16);
  const aT = span(0.32, 0.46);
  const q: string[] = String(p.q ?? "").split("|");
  const a: string[] = String(p.a ?? "").split("|");
  const wOf = (ls: string[], s: number, min: number) => Math.max(min, Math.max(...ls.map((l) => l.length)) * s * 0.74 + 90);
  const qW = Math.min(760, wOf(q, 40, 560));
  const aW = Math.min(900, wOf(a, 34, 540));
  const aStroke = p.tone === "red" ? P.red : p.tone === "green" ? P.green : P.accent;
  return (
    <Svg>
      <ellipse cx={800} cy={668} rx={600} ry={22} fill={P.faint} />
      <Man x={330} y={666} s={1.9} c={P.muted} o={span(0, 0.1)} ph={ts} />
      <Doc x={1270} y={668} s={0.9} skin="#e2a77f" hair="#3a2a1e" o={span(0, 0.1)} lift={Math.sin(ts * 1.4) * 2} />
      <Bubble x={430} y={36} w={qW} lines={q} s={40} tailX={380} tailY={250} c={P.card} stroke={P.line} ink={P.ink} f={headFont(m)} o={qT} />
      <Bubble x={1190 - aW} y={250 - (a.length - 1) * 26} w={aW} lines={a} s={34} tailX={1190} tailY={300} c={P.card} stroke={aStroke} ink={P.ink} f={headFont(m)} o={aT} />
    </Svg>
  );
};

export const STORY_OBJECTS: Record<string, Obj> = {
  report: Report,
  endoscope: Endoscope,
  crossSection: CrossSection,
  askDoctor: AskDoctor,
};
