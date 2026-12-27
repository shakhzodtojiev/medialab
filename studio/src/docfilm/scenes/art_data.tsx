/** Illustrations that make an amount visible: bottles of water, people, dots, a stopwatch, a password form, a curve (see scenes/art.tsx). */
import { evolvePath, getLength } from "@remotion/paths";
import React from "react";
import { random, useVideoConfig } from "remotion";
import { look } from "../theme";
import { ArtProps, pointAt } from "./art_kit";
import { Icon } from "./icons";
import { bodyType, clamp, INOUT, inkOn, numType, OUT, textW, useBeat } from "./ui";

/** One line of small type under a drawing: what one dot or one figure stands for. */
const Legend: React.FC<{ t?: string; y?: number; c: string }> = ({ t, y = 772, c }) => {
  const { width, height } = useVideoConfig();
  if (!t) return null;
  const tall = height > width; // a Short draws the picture smaller, and has room beside it
  const size = Math.min(tall ? 66 : 48, (tall ? 1180 : 780) / (textW(t, 100, bodyType(700)) / 100));
  return <text x={400} y={y} textAnchor="middle" fontFamily={look().fonts.head} fontWeight={700} fontSize={size} fill={c}>{t}</text>;
};
/** Arrange `n` things in a `w` x `h` field: the largest cells that fit. */
const field = (n: number, w: number, h: number, ratio = 1) => {
  let cols = 1, step = 0;
  for (let c = 1; c <= n; c++) { const s = Math.min(w / c, h / (Math.ceil(n / c) * ratio)); if (s > step) { step = s; cols = c; } }
  return { cols, step, rows: Math.ceil(n / cols) };
};

/** Big water bottles filling one after another: { n, cols, text: what is written on each }. */
const Bottles: React.FC<ArtProps> = ({ p, tx }) => {
  const { frame, k, P } = useBeat();
  const n = p.n ?? 9, cols = p.cols ?? 3, rows = Math.ceil(n / cols);
  const cw = 800 / cols, ch = 800 / rows, z = Math.min(cw / 200, ch / 262) * 0.95;
  const g = clamp((k - 0.04) / 0.5) * n;
  return (
    <>
      <defs>
        <linearGradient id="boW" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stopColor="#4aa9ee" /><stop offset="0.35" stopColor="#9ad8ff" /><stop offset="1" stopColor="#2f86d6" /></linearGradient>
        <clipPath id="boC"><path d="M -30 -112 L 30 -112 C 32 -84 78 -84 80 -50 L 80 98 Q 80 118 60 118 L -60 118 Q -80 118 -80 98 L -80 -50 C -78 -84 -32 -84 -30 -112 Z" /></clipPath>
      </defs>
      {Array.from({ length: n }, (_, i) => {
        const f = OUT(clamp(g - i)), y = 118 - 214 * f, w = Math.sin(frame / 8 + i * 1.7) * 4 * (f < 1 ? 1 : 0.5);
        return (
          <g key={i} transform={`translate(${(i % cols) * cw + cw / 2} ${Math.floor(i / cols) * ch + ch / 2 + 6}) scale(${z})`}>
            <g clipPath="url(#boC)">
              <rect x={-84} y={-116} width={168} height={240} fill="#d9effc" opacity={0.55} />
              {f > 0 ? <path d={`M -84 ${y + w} C -40 ${y - w * 2} 40 ${y + w * 2} 84 ${y - w} L 84 130 L -84 130 Z`} fill="url(#boW)" /> : null}
              <path d="M -84 -14 L 84 -14 M -84 40 L 84 40 M -84 86 L 84 86" stroke="#ffffff" strokeWidth={6} opacity={0.5} />
              <path d="M -60 -56 C -66 -30 -66 60 -60 100" stroke="#ffffff" strokeWidth={11} strokeLinecap="round" fill="none" opacity={0.75} />
            </g>
            <path d="M -30 -112 L 30 -112 C 32 -84 78 -84 80 -50 L 80 98 Q 80 118 60 118 L -60 118 Q -80 118 -80 98 L -80 -50 C -78 -84 -32 -84 -30 -112 Z" fill="none" stroke="#2a78bd" strokeWidth={7} />
            <rect x={-36} y={-134} width={72} height={26} rx={8} fill={P.accent} />
            {p.text ? <text x={0} y={34} textAnchor="middle" fontFamily={numType().font} fontWeight={800} fontSize={50} fill="#0b3f73" opacity={clamp((f - 0.5) * 3)}>{tx(p.text)}</text> : null}
          </g>
        );
      })}
    </>
  );
};

/** A field of dots, some of them lit: { n, hi, note: what one dot is }. */
const Dots: React.FC<ArtProps> = ({ p, tx }) => {
  const { frame, k, P } = useBeat();
  const n = p.n ?? 1000, hi = p.hi ?? n, H = p.note ? 706 : 800;
  const { cols, step, rows } = field(n, 800, H);
  const seq = clamp((k - 0.03) / 0.34);
  const one = hi === 1, at = one ? Math.floor(rows / 2) * cols + Math.floor(cols / 2) : -1;
  const lit = OUT(clamp((k - 0.34) / 0.12));
  const ox = (800 - cols * step) / 2;
  return (
    <>
      <g fill={P.accent}>
        {Array.from({ length: n }, (_, i) => {
          const r = Math.floor(i / cols), c = i % cols;
          const d = Math.hypot(c - cols / 2, r - rows / 2) / Math.hypot(cols / 2, rows / 2);
          const e = clamp((seq * 1.25 - d) / 0.25);
          const on = one ? false : i < hi;
          if (e <= 0 || i === at) return null;
          const wave = on ? 0.86 + 0.14 * Math.sin(frame / 12 - d * 7) : 1;
          return <circle key={i} cx={ox + (c + 0.5) * step} cy={(r + 0.5) * step} r={step * 0.34 * e * wave} fill={on ? undefined : P.line} opacity={on ? 1 : one ? 0.55 : 0.7} />;
        })}
      </g>
      {one ? (() => {
        const x = ox + ((at % cols) + 0.5) * step, y = (Math.floor(at / cols) + 0.5) * step, pulse = (frame % 50) / 50;
        return <g opacity={lit}><circle cx={x} cy={y} r={step * 0.5 + 60 * pulse} fill="none" stroke={P.accent} strokeWidth={6} opacity={1 - pulse} /><circle cx={x} cy={y} r={Math.max(step * 0.62, 15) * lit} fill={P.accent} stroke={P.bg0} strokeWidth={5} /></g>;
      })() : null}
      <Legend t={p.note ? tx(p.note) : undefined} c={P.muted} />
    </>
  );
};

/** A crowd filling up: { n, note: whom one figure stands for }. */
const Persons: React.FC<ArtProps> = ({ p, tx }) => {
  const { frame, k, P } = useBeat();
  const n = p.n ?? 100, H = p.note ? 706 : 800;
  const { cols, step } = field(n, 800, H, 1.24);
  const g = clamp((k - 0.04) / 0.5) * n;
  const ox = (800 - cols * step) / 2, z = step / 24;
  return (
    <>
      {Array.from({ length: n }, (_, i) => {
        const e = clamp(g - i + 1), hop = (1 - OUT(e)) * 10, child = random(`cd${i}`) < 0.42, s = child ? 0.76 : 1;
        if (e <= 0) return null;
        const c = [P.accent, P.alt, P.ink][Math.floor(random(`cc${i}`) * 2.999)];
        return (
          <g key={i} transform={`translate(${ox + (i % cols) * step + step * 0.5} ${Math.floor(i / cols) * step * 1.24 + step * 1.12 + hop}) scale(${z * s * 0.94})`} opacity={e} fill={c}>
            <g transform={`rotate(${(Math.sin(frame / 20 + i) * 2).toFixed(2)})`}><circle cx={0} cy={-20} r={5.4} /><path d="M -9.4 0 C -9.4 -8.6 -6 -12.4 0 -12.4 C 6 -12.4 9.4 -8.6 9.4 0 Z" /></g>
          </g>
        );
      })}
      <Legend t={p.note ? tx(p.note) : undefined} c={P.muted} />
    </>
  );
};

/** A stopwatch or a clock face whose hand runs to a value: { v, max: 60 | 12, unit, watch: true }. */
const Dial: React.FC<ArtProps> = ({ p, tx }) => {
  const { frame, k, P } = useBeat();
  const max = p.max ?? 60, v = p.v ?? 21, watch = p.watch !== false;
  const g = INOUT(clamp((k - 0.06) / 0.42)), a = (v / max) * 360 * g;
  const R = 300, cx = 400, cy = 436, rad = ((a - 90) * Math.PI) / 180;
  const arc = `M ${cx} ${cy} L ${cx} ${cy - R + 34} A ${R - 34} ${R - 34} 0 ${a > 180 ? 1 : 0} 1 ${cx + Math.cos(rad) * (R - 34)} ${cy + Math.sin(rad) * (R - 34)} Z`;
  const marks = max === 60 ? 60 : max * 5, big = 5;
  const ty = numType();
  const shake = g > 0 && g < 1 ? Math.sin(frame * 1.7) * 0.5 : 0;
  return (
    <g transform={`rotate(${shake} ${cx} ${cy})`}>
      <ellipse cx={cx} cy={778} rx={210} ry={14} fill="#000000" opacity={0.16} />
      {watch ? <><rect x={366} y={44} width={68} height={60} rx={12} fill="#c5ccd8" /><rect x={342} y={24} width={116} height={42} rx={16} fill={P.accent} /><g transform={`rotate(40 ${cx} ${cy})`}><rect x={378} y={88} width={44} height={46} rx={10} fill="#c5ccd8" /></g></> : null}
      <circle cx={cx} cy={cy} r={R + 24} fill="#dfe4ed" /><circle cx={cx} cy={cy} r={R + 24} fill="none" stroke="#aeb7c6" strokeWidth={6} />
      <circle cx={cx} cy={cy} r={R - 6} fill="#ffffff" />
      {a > 0.5 ? <path d={arc} fill={P.accent} opacity={0.32} /> : null}
      {Array.from({ length: marks }, (_, i) => { const q = (i / marks) * Math.PI * 2, b = i % big === 0; return <line key={i} x1={cx + Math.sin(q) * (R - 18)} y1={cy - Math.cos(q) * (R - 18)} x2={cx + Math.sin(q) * (R - (b ? 52 : 34))} y2={cy - Math.cos(q) * (R - (b ? 52 : 34))} stroke="#1c2433" strokeWidth={b ? 9 : 4} strokeLinecap="round" opacity={b ? 1 : 0.45} />; })}
      {Array.from({ length: 4 }, (_, i) => { const q = (i / 4) * Math.PI * 2, t = max === 60 ? (i ? i * 15 : 60) : i ? (i * max) / 4 : max; return <text key={i} x={cx + Math.sin(q) * (R - 92)} y={cy - Math.cos(q) * (R - 92) + 17} textAnchor="middle" fontFamily={ty.font} fontWeight={700} fontSize={48} fill="#1c2433">{t}</text>; })}
      <g transform={`rotate(${a} ${cx} ${cy})`}><path d={`M ${cx - 10} ${cy + 50} L ${cx - 5} ${cy - R + 62} L ${cx + 5} ${cy - R + 62} L ${cx + 10} ${cy + 50} Z`} fill="#e5383b" /></g>
      <circle cx={cx} cy={cy} r={24} fill="#1c2433" /><circle cx={cx} cy={cy} r={9} fill="#ffffff" />
      {p.unit ? <text x={cx} y={cy + 128} textAnchor="middle" fontFamily={look().fonts.head} fontWeight={700} fontSize={40} fill="#5c6678">{tx(p.unit)}</text> : null}
    </g>
  );
};

/** A wall clock whose hands run from one time of the day to another: { from: "14:44", to: "15:59" }. The way of the minute hand is marked,
 *  its first round pale and what goes over it strong, so an hour and a quarter is seen as one round and a quarter; the time stands below. */
const ClockRun: React.FC<ArtProps> = ({ p }) => {
  const { k, P } = useBeat();
  const minutes = (t: string) => { const [h, m] = t.split(":").map(Number); return h * 60 + m; };
  const a = minutes(p.from ?? "10:00"), b = minutes(p.to ?? "11:30"), t = a + (b - a) * INOUT(clamp((k - 0.08) / 0.6));
  const X = 400, Y = 332, R = 286, r = R - 68, round = 2 * Math.PI * r, rounds = (t - a) / 60, start = (a % 60) * 6 - 90, ty = numType();
  const hand = (turn: number, len: number, w: number) => <path d={`M ${X - w} ${Y + 40} L ${X - w * 0.45} ${Y - len} C ${X - w * 0.45} ${Y - len - w * 0.6} ${X + w * 0.45} ${Y - len - w * 0.6} ${X + w * 0.45} ${Y - len} L ${X + w} ${Y + 40} C ${X + w} ${Y + 40 + w} ${X - w} ${Y + 40 + w} ${X - w} ${Y + 40} Z`} transform={`rotate(${turn} ${X} ${Y})`} fill="#1c2433" />;
  return (
    <>
      <circle cx={X} cy={Y} r={R} fill="#ffffff" stroke="#24303d" strokeWidth={30} /><circle cx={X} cy={Y} r={R + 15} fill="none" stroke="#8fa0b0" strokeWidth={5} />
      <g fill="none" stroke={P.accent} strokeWidth={52} transform={`rotate(${start} ${X} ${Y})`}>
        <circle cx={X} cy={Y} r={r} strokeDasharray={`${round * Math.min(1, rounds)} ${round * 2}`} opacity={0.42} />
        {rounds > 1 ? <circle cx={X} cy={Y} r={r} strokeDasharray={`${round * Math.min(1, rounds - 1)} ${round * 2}`} /> : null}
      </g>
      {Array.from({ length: 60 }, (_, i) => { const q = (i / 60) * Math.PI * 2, big = i % 5 === 0, end = R - (i % 15 === 0 ? 78 : big ? 56 : 38); return <line key={i} x1={X + Math.sin(q) * (R - 26)} y1={Y - Math.cos(q) * (R - 26)} x2={X + Math.sin(q) * end} y2={Y - Math.cos(q) * end} stroke="#1c2433" strokeWidth={i % 15 === 0 ? 13 : big ? 9 : 4} strokeLinecap="round" opacity={big ? 1 : 0.4} />; })}
      {hand((t % 720) / 2, R - 156, 15)}{hand((t % 60) * 6, R - 72, 11)}
      <circle cx={X} cy={Y} r={21} fill="#1c2433" /><circle cx={X} cy={Y} r={8} fill={P.accent} />
      <text x={X} y={752} textAnchor="middle" fontFamily={ty.font} fontWeight={ty.weight} fontSize={104} fill={P.ink} style={{ fontVariantNumeric: "tabular-nums" }}>{`${Math.floor(t / 60)}:${String(Math.floor(t % 60)).padStart(2, "0")}`}</text>
    </>
  );
};

/** A page of a scientific journal: { name, year }. */
const Journal: React.FC<ArtProps> = ({ p, tx }) => {
  const { frame, k, P } = useBeat();
  const name = tx(p.name ?? ""), size = Math.min(46, 470 / (textW(name || "x", 100, bodyType(800)) / 100));
  const d = "M 250 560 C 300 556 320 520 360 500 C 410 474 420 410 470 392 C 510 378 540 372 572 366";
  const ev = evolvePath(INOUT(clamp((k - 0.16) / 0.3)), d);
  const line = (x: number, y: number, w: number, i: number) => <rect key={i} x={x} y={y} width={w * OUT(clamp((k - 0.03 - i * 0.004) / 0.08))} height={9} rx={4} fill="#b9c1cf" />;
  return (
    <g transform={`rotate(${(-3 + Math.sin(frame / 70) * 0.5).toFixed(3)} 400 400)`}>
      <path d="M 150 36 L 700 48 L 688 780 L 138 768 Z" fill="#c6cede" transform="rotate(4 400 400)" />
      <rect x={140} y={24} width={540} height={752} rx={6} fill="#ffffff" stroke="#d3d9e4" strokeWidth={3} />
      <rect x={140} y={24} width={540} height={92} fill={P.accent} />
      <text x={174} y={70 + size * 0.36} fontFamily={look().fonts.head} fontWeight={800} fontSize={size} fill={inkOn(P.accent)}>{name}</text>
      {[150, 178].map((y, i) => <rect key={y} x={174} y={y} width={(i ? 300 : 440) * OUT(clamp((k - 0.02) / 0.1))} height={17} rx={5} fill="#2a3344" />)}
      {Array.from({ length: 5 }, (_, i) => line(174, 226 + i * 20, i === 4 ? 150 : 222, i))}
      {Array.from({ length: 5 }, (_, i) => line(424, 226 + i * 20, i === 4 ? 120 : 222, i + 5))}
      {/* the figure */}
      <rect x={174} y={344} width={472} height={258} rx={5} fill="#f2f5fa" /><path d="M 224 366 L 224 572 L 620 572" fill="none" stroke="#8b96a9" strokeWidth={5} strokeLinecap="round" />
      {[[270, 548], [318, 528], [364, 492], [412, 458], [464, 404], [520, 372], [566, 372]].map(([x, y], i) => <circle key={i} cx={x} cy={y} r={9 * OUT(clamp((k - 0.14 - i * 0.03) / 0.06))} fill="#8b96a9" />)}
      <path d={d} fill="none" stroke="#e5383b" strokeWidth={9} strokeLinecap="round" strokeDasharray={ev.strokeDasharray} strokeDashoffset={ev.strokeDashoffset} />
      {Array.from({ length: 6 }, (_, i) => line(174, 632 + i * 20, i === 5 ? 110 : 222, i + 10))}
      {Array.from({ length: 6 }, (_, i) => line(424, 632 + i * 20, i === 5 ? 170 : 222, i + 16))}
    </g>
  );
};

/** A sign-in form: { pw, level: 1..3, need: how many characters it takes, tag: a remark on a label }. */
const Login: React.FC<ArtProps> = ({ p, tx }) => {
  const { frame, k, P, fps, dur } = useBeat();
  const pw: string = p.pw ?? "123456", need = p.need ?? 0, level = p.level ?? 1;
  const t = (k * dur) / fps, typed = Math.floor(clamp((t - 0.25) / 0.8) * pw.length);
  const g = OUT(clamp((t - 1.1) / 0.6));
  const c = [P.red, "#ffb020", P.green][level - 1], f = numType().font;
  const cell = need ? Math.min(78, 620 / need) : 0;
  const size = Math.min(74, 470 / (textW(pw, 100, { ...numType(), track: 0 }) / 100));
  return (
    <g transform={`translate(0 ${Math.sin(frame / 40) * 4})`}>
      <rect x={40} y={96} width={720} height={620} rx={34} fill="#0c0f2c" stroke={P.accent} strokeWidth={5} />
      <path d="M 40 178 L 760 178" stroke={P.accent} strokeWidth={3} opacity={0.5} />
      {[84, 122, 160].map((x, i) => <circle key={x} cx={x} cy={138} r={12} fill={["#ff5f57", "#febc2e", "#28c840"][i]} />)}
      <circle cx={400} cy={262} r={52} fill={P.alt} /><g transform="translate(364 226)"><Icon name="user" size={72} color="#ffffff" /></g>
      <rect x={90} y={350} width={620} height={122} rx={20} fill="#1b2150" stroke={t > 1.1 ? c : "#4a55a8"} strokeWidth={5} />
      <text x={122} y={411 + size * 0.36} fontFamily={f} fontWeight={700} fontSize={size} fill="#ffffff">{pw.slice(0, typed)}</text>
      {typed < pw.length || Math.floor(frame / 15) % 2 ? <rect x={126 + textW(pw.slice(0, typed), size, { ...numType(), track: 0 })} y={376} width={6} height={70} fill={P.accent} /> : null}
      <g transform="translate(628 381)"><Icon name="eye" size={60} color="#8f9bea" /></g>
      {need ? (
        <g>{Array.from({ length: need }, (_, i) => {
          const on = i < typed, x = 90 + (620 - cell * need) / 2 + i * cell;
          return <rect key={i} x={x + 5} y={520} width={cell - 10} height={cell - 6} rx={9} fill={on ? c : "none"} stroke={on ? c : "#7d88d8"} strokeWidth={4} strokeDasharray={on ? undefined : "8 7"} />;
        })}</g>
      ) : (
        <g>{[0, 1, 2].map((i) => <rect key={i} x={90 + i * 212} y={520} width={196} height={26} rx={13} fill={i < level ? c : "#2a3170"} opacity={i < level ? g : 1} />)}</g>
      )}
      {p.tag ? <g opacity={g}><text x={400} y={652} textAnchor="middle" fontFamily={look().fonts.head} fontWeight={800} fontSize={Math.min(52, 600 / (textW(tx(p.tag), 100, bodyType(800)) / 100))} fill={c}>{tx(p.tag)}</text></g> : null}
    </g>
  );
};

/** A bank card and the notes that leave it. */
const CardOut: React.FC<ArtProps> = ({ p, tx }) => {
  const { frame, P } = useBeat();
  return (
    <>
      <defs>
        <linearGradient id="cdA" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#2f7df0" /><stop offset="1" stopColor="#0f3f9e" /></linearGradient>
        <clipPath id="cdC"><rect x={-60} y={436} width={920} height={400} /></clipPath>
      </defs>
      <ellipse cx={400} cy={778} rx={250} ry={14} fill="#000000" opacity={0.12} />
      <g clipPath="url(#cdC)">
        {Array.from({ length: 7 }, (_, i) => {
          const t = ((frame * 0.011 + i / 7) % 1), x = 400 + (random(`nx${i}`) - 0.5) * 460 * (0.35 + t), y = 400 + t * 330;
          return (
            <g key={i} transform={`translate(${x} ${y}) rotate(${(random(`nr${i}`) - 0.5) * 90 * t + Math.sin(frame / 12 + i) * 8})`} opacity={clamp(t * 6) * clamp((1 - t) * 5)}>
              <rect x={-86} y={-42} width={172} height={84} rx={9} fill="#3fae6b" stroke="#ffffff" strokeWidth={5} /><circle r={25} fill="#e9f8ee" /><text y={13} textAnchor="middle" fontFamily={look().fonts.head} fontWeight={800} fontSize={26} fill="#23804a">{tx(p.cur ?? "so‘m")}</text>
            </g>
          );
        })}
      </g>
      <g transform={`rotate(${-7 + Math.sin(frame / 44)} 400 260)`}>
        <rect x={92} y={72} width={616} height={384} rx={38} fill="url(#cdA)" stroke="#ffffff" strokeWidth={6} />
        <path d="M 92 250 C 260 180 460 330 708 190 L 708 418 Q 708 456 670 456 L 130 456 Q 92 456 92 418 Z" fill="#ffffff" opacity={0.1} />
        <rect x={146} y={156} width={96} height={74} rx={14} fill="#ffd36b" /><path d="M 146 193 L 242 193 M 178 156 L 178 230 M 210 156 L 210 230" stroke="#c08f1e" strokeWidth={4} />
        <text x={146} y={326} fontFamily={numType().font} fontWeight={700} fontSize={54} fill="#ffffff" letterSpacing={3}>•••• •••• ••••</text>
        <text x={146} y={404} fontFamily={look().fonts.head} fontWeight={700} fontSize={34} fill="#cfe1ff">{tx(p.name ?? "Bank kartasi")}</text>
        <circle cx={604} cy={386} r={34} fill={P.red} opacity={0.95} /><circle cx={644} cy={386} r={34} fill="#ffb020" opacity={0.85} />
      </g>
    </>
  );
};

/** The same person in the morning and in the evening; the difference is drawn larger than it is: { text, a, b }. */
const Stature: React.FC<ArtProps> = ({ p, tx }) => {
  const { frame, k } = useBeat();
  const g = INOUT(clamp((k - 0.14) / 0.3)), ink = "#23123f";
  const top = 128, drop = 74 * g;
  const tagW = textW(tx(p.text ?? "19 mm"), 42, bodyType(900)) + 48;
  const person = (x: number, y: number, c: string, d: string, s: number) => (
    <g transform={`translate(${x} 0) rotate(${Math.sin(frame / 26 + x) * 0.8} 0 700)`}>
      <circle cx={0} cy={y + 74} r={70} fill="#f2b792" /><path d={`M -72 ${y + 66} C -74 ${y - 22} 74 ${y - 22} 72 ${y + 66} C 40 ${y + 30} -30 ${y + 34} -72 ${y + 66} Z`} fill={ink} />
      <circle cx={-24} cy={y + 80} r={7} fill={ink} /><circle cx={24} cy={y + 80} r={7} fill={ink} /><path d={s > 0 ? `M -20 ${y + 106} C -8 ${y + 118} 8 ${y + 118} 20 ${y + 106}` : `M -16 ${y + 112} L 16 ${y + 112}`} stroke={ink} strokeWidth={6} fill="none" strokeLinecap="round" />
      <path d={`M -64 ${y + 360} L -62 706 L -8 706 L -4 ${y + 440} L 4 ${y + 440} L 8 706 L 62 706 L 64 ${y + 360} Z`} fill={d} />
      <circle cx={-104} cy={y + 388} r={19} fill="#f2b792" /><circle cx={104} cy={y + 388} r={19} fill="#f2b792" />
      <path d={`M -76 ${y + 196} L -104 ${y + 366} M 76 ${y + 196} L 104 ${y + 366}`} stroke={c} strokeWidth={40} strokeLinecap="round" />
      <path d={`M -72 ${y + 390} L -78 ${y + 220} C -78 ${y + 170} -50 ${y + 152} 0 ${y + 152} C 50 ${y + 152} 78 ${y + 170} 78 ${y + 220} L 72 ${y + 390} Z`} fill={c} />
      <path d={`M -62 ${y + 230} L -64 ${y + 380} M 62 ${y + 230} L 64 ${y + 380}`} stroke="#000000" strokeWidth={5} strokeLinecap="round" opacity={0.12} />
      <path d="M -66 706 L -8 706 L -8 730 L -78 730 Z M 66 706 L 8 706 L 8 730 L 78 730 Z" fill={ink} />
    </g>
  );
  return (
    <>
      <rect x={20} y={730} width={760} height={14} rx={7} fill="#ffffff" />
      {person(200, top, "#ffe14d", "#2f6bff", 1)}
      {person(600, top + drop, "#7ce8ff", "#2f6bff", -1)}
      <path d={`M 60 ${top + 4} L 780 ${top + 4}`} stroke="#ffffff" strokeWidth={6} strokeDasharray="16 13" />
      {g > 0.05 ? <g opacity={clamp(g * 3)}><path d={`M 470 ${top + 8} L 470 ${top + 4 + drop} M 440 ${top + 4 + drop} L 780 ${top + 4 + drop}`} stroke="#ffffff" strokeWidth={8} strokeLinecap="round" /></g> : null}
      <g opacity={clamp((g - 0.4) * 2.5)}><rect x={380 - tagW / 2} y={top + 20 + drop / 2 - 40} width={tagW} height={76} rx={38} fill="#ffffff" /><text x={380} y={top + 20 + drop / 2 + 14} textAnchor="middle" fontFamily={look().fonts.head} fontWeight={900} fontSize={42} fill={ink}>{tx(p.text ?? "19 mm")}</text></g>
      {[[200, "sunrise", p.a ?? "Ertalab"], [600, "moon", p.b ?? "Kechqurun"]].map(([x, icon, t]) => (
        <g key={String(x)}><g transform={`translate(${Number(x) - 27} 14)`}><Icon name={String(icon)} size={54} color="#ffffff" stroke={2.6} /></g><text x={Number(x)} y={796} textAnchor="middle" fontFamily={look().fonts.head} fontWeight={800} fontSize={42} fill="#ffffff">{tx(String(t))}</text></g>
      ))}
    </>
  );
};

/**
 * How something rises and falls, without a scale (a schematic curve): { pts: [[0..100, 0..100]…], xt: [[0..100, "22"]…],
 * mark: { x, t }, icon }.
 */
const Curve: React.FC<ArtProps> = ({ p, tx }) => {
  const { frame, k, P } = useBeat();
  const pts: [number, number][] = p.pts ?? [[0, 70], [50, 10], [100, 70]];
  const X = (v: number) => 60 + v * 6.8, Y = (v: number) => 590 - v * 4.2;
  // a monotone curve: the slope at a point is that of its neighbours, flat at a top or a bottom, so it never overshoots
  const S = pts.map((_, i) => { const a = pts[i - 1], c = pts[i + 1], q = pts[i]; if (!a || !c || (q[1] - a[1]) * (c[1] - q[1]) <= 0) return 0; return (Y(c[1]) - Y(a[1])) / (X(c[0]) - X(a[0])); });
  let d = `M ${X(pts[0][0])} ${Y(pts[0][1])}`;
  for (let i = 1; i < pts.length; i++) { const a = pts[i - 1], c = pts[i], dx = (X(c[0]) - X(a[0])) / 2.6; d += ` C ${X(a[0]) + dx} ${Y(a[1]) + S[i - 1] * dx} ${X(c[0]) - dx} ${Y(c[1]) - S[i] * dx} ${X(c[0])} ${Y(c[1])}`; }
  const len = getLength(d), g = INOUT(clamp((k - 0.06) / 0.5)), ev = evolvePath(g, d), q = pointAt(d, len * g, len);
  const mark: { x: number; t: string } | undefined = p.mark;
  const near = mark ? pts.reduce((a, c) => (Math.abs(c[0] - mark.x) < Math.abs(a[0] - mark.x) ? c : a)) : null;
  const seen = near ? clamp((q.x - X(near[0])) / 40 + 0.6) : 0;
  const low = near ? near[1] < 40 : false; // under a valley, over a peak
  return (
    <>
      <defs>
        <linearGradient id="cuF" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor={P.accent} stopOpacity={0.4} /><stop offset="1" stopColor={P.accent} stopOpacity={0.02} /></linearGradient>
        <clipPath id="cuC"><rect x={0} y={0} width={q.x} height={800} /></clipPath>
      </defs>
      <path d="M 44 660 L 760 660" stroke={P.ink} strokeWidth={5} strokeLinecap="round" opacity={0.6} />
      {(p.xt ?? []).map(([v, t]: [number, string], i: number) => <g key={i} opacity={0.9}><path d={`M ${X(v)} 650 L ${X(v)} 672`} stroke={P.ink} strokeWidth={5} strokeLinecap="round" opacity={0.6} /><text x={X(v)} y={722} textAnchor="middle" fontFamily={numType().font} fontWeight={700} fontSize={42} fill={P.muted}>{tx(t)}</text></g>)}
      <path d={`${d} L ${X(pts[pts.length - 1][0])} 660 L ${X(pts[0][0])} 660 Z`} fill="url(#cuF)" clipPath="url(#cuC)" />
      <path d={d} fill="none" stroke={P.accent} strokeWidth={14} strokeLinecap="round" strokeLinejoin="round" strokeDasharray={ev.strokeDasharray} strokeDashoffset={ev.strokeDashoffset} />
      {near && seen > 0 ? <g opacity={seen}><circle cx={X(near[0])} cy={Y(near[1])} r={18} fill={P.bg0} stroke={P.ink} strokeWidth={8} /><text x={Math.max(170, Math.min(630, X(near[0])))} y={Y(near[1]) + (low ? 66 : -46)} textAnchor="middle" fontFamily={look().fonts.head} fontWeight={800} fontSize={46} fill={P.ink}>{tx(mark!.t)}</text></g> : null}
      <circle cx={q.x} cy={q.y} r={22} fill={P.accent} /><circle cx={q.x} cy={q.y} r={24 + 14 * (0.5 + 0.5 * Math.sin(frame / 8))} fill="none" stroke={P.accent} strokeWidth={5} opacity={0.5} />
      {p.icon ? <g transform="translate(348 24)"><Icon name={p.icon} size={104} color={P.accent} stroke={1.9} /></g> : null}
    </>
  );
};

export const ARTS_DATA: Record<string, React.FC<ArtProps>> = {
  bottles: Bottles, dots: Dots, persons: Persons, dial: Dial, clockRun: ClockRun, journal: Journal, login: Login, cardOut: CardOut, stature: Stature, curve: Curve,
};
