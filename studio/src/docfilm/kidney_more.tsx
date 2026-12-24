/**
 * Kidney-stone film, second set (2026-12-19): hook tease, who gets stones, why colic hurts, stone types,
 * three myths, diet, drinks, urine colour. Own objects for this disease (see CATALOG.md).
 * sizeTease ageSex colicPressure stoneTypes mythCard dietPlate drinks urineColor
 */
import React from "react";
import { random } from "remotion";
import { useShot, useSpan } from "./kit";
import { Obj, Svg, T, Text3D } from "./objects";
import { Stone } from "./stone";
import { Human, who } from "./kidney_people";
import { Chip, Lines, beanPath, useCard } from "./kidney";
import { headFont, onInk } from "./theme";

const poly = (pts: { x: number; y: number }[]) => pts.map((q, i) => `${i ? "L" : "M"} ${q.x.toFixed(1)} ${q.y.toFixed(1)}`).join(" ") + " Z";

/** A stone in any colour: seeded polygon, darker specks, a light rim. spiky = sharp crystal edges. */
const TintStone: React.FC<{ x: number; y: number; r: number; c: string; d: string; seed: string; spiky?: boolean; o?: number }> = ({ x, y, r, c, d, seed, spiky, o = 1 }) => {
  const n = spiky ? 16 : 10;
  const pts = Array.from({ length: n }, (_, i) => {
    const a = (i / n) * Math.PI * 2;
    const rr = r * (spiky ? (i % 2 ? 0.7 : 1.08) : 0.82 + 0.25 * random(`${seed}${i}`));
    return { x: x + Math.cos(a) * rr, y: y + Math.sin(a) * rr };
  });
  return (
    <g opacity={o}>
      <path d={poly(pts)} fill={c} stroke={d} strokeWidth={Math.max(2, r * 0.07)} strokeLinejoin="round" />
      {[0, 1, 2].map((k) => (
        <circle key={k} cx={x + r * 0.8 * (random(`${seed}x${k}`) - 0.5)} cy={y + r * 0.8 * (random(`${seed}y${k}`) - 0.5)} r={r * 0.09} fill={d} opacity={0.6} />
      ))}
      <path d={`M ${x - r * 0.45} ${y - r * 0.3} Q ${x - r * 0.1} ${y - r * 0.58} ${x + r * 0.25} ${y - r * 0.4}`} fill="none" stroke="#ffffff" strokeWidth={Math.max(2, r * 0.09)} strokeLinecap="round" opacity={0.55} />
    </g>
  );
};

const Check: React.FC<{ x: number; y: number; r: number; ok: boolean; o?: number }> = ({ x, y, r, ok, o = 1 }) => {
  const { P } = useShot();
  return (
    <g opacity={o} transform={`translate(${x} ${y})`}>
      <circle r={r} fill={ok ? P.green : P.red} />
      {ok ? (
        <path d={`M ${-r * 0.45} 0 L ${-r * 0.1} ${r * 0.35} L ${r * 0.5} ${-r * 0.35}`} fill="none" stroke="#fff" strokeWidth={r * 0.22} strokeLinecap="round" strokeLinejoin="round" />
      ) : (
        <path d={`M ${-r * 0.38} ${-r * 0.38} L ${r * 0.38} ${r * 0.38} M ${r * 0.38} ${-r * 0.38} L ${-r * 0.38} ${r * 0.38}`} stroke="#fff" strokeWidth={r * 0.22} strokeLinecap="round" />
      )}
    </g>
  );
};

/* ------------------------------------------------------------------ sizeTease */

/** Hook: a small stone that passes (check), a big one that does not (cross), and "yours?" glowing between.
 *  p.items [{mm, label, chip}] (2), p.ask ("SIZNIKI?") */
const SizeTease: Obj = ({ p }) => {
  const { P, m, ts } = useShot();
  const span = useSpan();
  const items: { mm: string; chip: string }[] = p.items ?? [
    { mm: "4 ММ", chip: "КЎПИНЧА ЎЗИ ТУШАДИ" },
    { mm: "7 ММ", chip: "ДЕЯРЛИ ТУШМАЙДИ" },
  ];
  const card = useCard();
  const q = span(0.5, 0.62);
  const pulse = 1 + 0.04 * Math.sin(ts * 4);
  const side = (i: number) => {
    const a = span(0.04 + i * 0.22, 0.16 + i * 0.22);
    const x = i === 0 ? 270 : 1330;
    const r = i === 0 ? 34 : 78;
    return (
      <g key={i} opacity={a} transform={`translate(0 ${(1 - a) * 30})`}>
        <circle cx={x} cy={300} r={150} fill={card.fill} stroke={i === 0 ? P.green : P.red} strokeWidth={6} />
        <Stone x={x} y={300} r={r * (0.7 + 0.3 * a)} seed={`tease${i}`} rot={0.3} />
        <Check x={x + 110} y={190} r={34} ok={i === 0} o={span(0.12 + i * 0.22, 0.2 + i * 0.22)} />
        <Text3D x={x} y={530} s={72} f={headFont(m)}>{items[i].mm}</Text3D>
        <Chip x={x} y={610} text={items[i].chip} tone={i === 0 ? "green" : "red"} s={24} o={span(0.14 + i * 0.22, 0.24 + i * 0.22)} />
      </g>
    );
  };
  return (
    <Svg>
      {side(0)}
      {side(1)}
      <g opacity={q} transform={`translate(800 320) scale(${(0.7 + 0.3 * q) * pulse})`}>
        <circle r={190} fill={P.glow} opacity={0.12} />
        <circle r={150} fill={card.fill} stroke={P.shine} strokeWidth={8} />
        <circle r={172} fill="none" stroke={P.gold} strokeWidth={4} strokeDasharray="10 16" transform={`rotate(${ts * 30})`} />
        <Stone x={0} y={-10} r={52} seed="tease-q" rot={1.1} />
        <T x={0} y={128} s={44} c={P.gold} w={900} f={headFont(m)}>?</T>
      </g>
      <T x={800} y={600} s={44} c={P.ink} w={900} ls={3} f={headFont(m)} o={span(0.62, 0.74)}>{p.ask ?? "СИЗНИКИ ҚАЙСИ?"}</T>
    </Svg>
  );
};

/* ------------------------------------------------------------------ ageSex */

/** Women vs men among stone patients by age group. p.groups [{age, f}] (f = women %), p.labels [women, men], p.note */
const AgeSex: Obj = ({ p }) => {
  const { P, m, ts } = useShot();
  const span = useSpan();
  const groups: { age: string; f: number }[] = p.groups ?? [{ age: "10–19 ЁШ", f: 63 }, { age: "20–29 ЁШ", f: 62 }];
  const labels: string[] = p.labels ?? ["АЁЛЛАР", "ЭРКАКЛАР"];
  const W0 = 360, W1 = 1240, BW = W1 - W0;
  const FC = "#e0715a", MC = "#3f7fbf";
  return (
    <Svg>
      <g opacity={span(0, 0.12)}>
        <Human x={180} y={600} s={1.3} w={who("aziza")} mood="ok" ph={ts} />
        <T x={180} y={660} s={32} c={P.ink} w={900} ls={2} f={headFont(m)}>{labels[0]}</T>
        <rect x={120} y={672} width={120} height={6} rx={3} fill={FC} />
        <Human x={1420} y={600} s={1.3} w={who("javlon")} mood="ok" ph={ts + 1} flip />
        <T x={1420} y={660} s={32} c={P.ink} w={900} ls={2} f={headFont(m)}>{labels[1]}</T>
        <rect x={1360} y={672} width={120} height={6} rx={3} fill={MC} />
      </g>
      {groups.map((g, i) => {
        const y = 200 + i * 230;
        const a = span(0.08 + i * 0.2, 0.2 + i * 0.2);
        const f = span(0.12 + i * 0.2, 0.45 + i * 0.2);
        const fw = (BW * g.f) / 100;
        return (
          <g key={i} opacity={a}>
            <T x={800} y={y - 40} s={38} c={P.ink} w={900} ls={3} f={headFont(m)}>{g.age}</T>
            <rect x={W0} y={y} width={BW} height={96} rx={48} fill={P.faint} />
            <rect x={W0} y={y} width={fw * f} height={96} rx={48} fill={FC} />
            <rect x={W1 - (BW - fw) * f} y={y} width={(BW - fw) * f} height={96} rx={48} fill={MC} opacity={0.85} />
            <T x={W0 + 40} y={y + 66} s={58} c={onInk(FC)} w={900} a="start" f={headFont(m)} halo={false}>{`${Math.round(g.f * f)}%`}</T>
            <T x={W1 - 40} y={y + 66} s={44} c={onInk(MC)} w={900} a="end" f={headFont(m)} halo={false} o={f}>{`${Math.round((100 - g.f) * f)}%`}</T>
          </g>
        );
      })}
      {p.note ? <T x={800} y={680} s={28} c={P.muted} w={800} ls={2} f={headFont(m)} o={span(0.7, 0.82)}>{p.note}</T> : null}
    </Svg>
  );
};

/* ------------------------------------------------------------------ colicPressure */

/** Why colic hurts: the stone blocks the ureter, urine backs up, the kidney swells (gauge rises), the ureter
 *  squeezes in waves to push the stone. p.chips [pressure, squeeze] */
const ColicPressure: Obj = ({ p }) => {
  const { P, ts } = useShot();
  const span = useSpan();
  const chips: string[] = p.chips ?? ["БОСИМ ОШАДИ", "НАЙ ҚИСҚАРАДИ"];
  const press = span(0.12, 0.6);
  const kx = 440, ky = 230;
  // ureter: from the hilum, out and down (cubic), the stone sits at ST
  const U = [{ x: 560, y: 260 }, { x: 680, y: 330 }, { x: 640, y: 470 }, { x: 670, y: 690 }];
  const bz = (t: number) => {
    const u = 1 - t;
    const f = (k: "x" | "y") => u * u * u * U[0][k] + 3 * u * u * t * U[1][k] + 3 * u * t * t * U[2][k] + t * t * t * U[3][k];
    return { x: f("x"), y: f("y") };
  };
  const ST = 0.55;
  const path = (t0: number, t1: number) => Array.from({ length: 31 }, (_, i) => bz(t0 + ((t1 - t0) * i) / 30)).map((q, i) => `${i ? "L" : "M"} ${q.x.toFixed(1)} ${q.y.toFixed(1)}`).join(" ");
  const st = bz(ST);
  const sw = 1 + 0.06 * press;
  const wave = (ts / 1.1) % 1; // a squeeze ring runs down to the stone every 1.1 s
  const wq = bz(0.08 + wave * (ST - 0.14));
  const th = Math.PI * (1 - 0.88 * press) + 0.05 * Math.sin(ts * 9) * press; // pi = low (left) .. 0 = high (right)
  const gx = 1170, gy = 330, R = 170;
  return (
    <Svg>
      <defs>
        <radialGradient id="cp-k" cx="40%" cy="35%" r="75%">
          <stop offset="0%" stopColor="#ff9f86" />
          <stop offset="100%" stopColor="#c8463a" />
        </radialGradient>
      </defs>
      <g opacity={span(0, 0.1)}>
        {/* ureter: swollen with backed-up urine above the stone, thin below it */}
        <path d={path(0, 1)} fill="none" stroke="#ffc9bc" strokeWidth={26} strokeLinecap="round" />
        <path d={path(0, ST)} fill="none" stroke="#ffc9bc" strokeWidth={26 + 22 * press} strokeLinecap="round" />
        <path d={path(0, ST - 0.02)} fill="none" stroke={P.water} strokeWidth={12 + 18 * press} strokeLinecap="round" opacity={0.65} />
        <g transform={`translate(${kx} ${ky}) scale(${sw}) translate(${-kx} ${-ky})`}>
          <path d={beanPath(kx, ky, 170, 190)} fill="url(#cp-k)" stroke={P.capsule} strokeWidth={7} />
          {/* renal pelvis fills and widens */}
          <path d={`M ${kx + 125} ${ky + 20} Q ${kx + 60} ${ky - 20 - 40 * press} ${kx + 10} ${ky - 50 - 30 * press} Q ${kx - 10 - 30 * press} ${ky + 10} ${kx + 20} ${ky + 70 + 30 * press} Q ${kx + 80} ${ky + 70} ${kx + 125} ${ky + 40} Z`}
            fill={P.water} opacity={0.45 + 0.3 * press} stroke="#ffe7df" strokeWidth={4} />
        </g>
        <Stone x={st.x} y={st.y} r={28} seed="cp" rot={0.6} />
        {press > 0.15 ? <ellipse cx={wq.x} cy={wq.y} rx={30 + 12 * press} ry={11} fill="none" stroke="#ffffff" strokeWidth={5} opacity={0.85 * Math.sin(wave * Math.PI)} /> : null}
        {[0, 1].map((k) => {
          const ph = (ts * 0.8 + k * 0.5) % 1;
          return <circle key={k} cx={kx} cy={ky} r={210 + ph * 70} fill="none" stroke={P.red} strokeWidth={4} opacity={press * (1 - ph) * 0.55} />;
        })}
      </g>
      {/* gauge */}
      <g opacity={span(0.06, 0.18)}>
        <path d={`M ${gx - R} ${gy} A ${R} ${R} 0 0 1 ${gx} ${gy - R}`} fill="none" stroke={P.green} strokeWidth={34} opacity={0.8} />
        <path d={`M ${gx} ${gy - R} A ${R} ${R} 0 0 1 ${gx + R * 0.7} ${gy - R * 0.71}`} fill="none" stroke="#ffb02e" strokeWidth={34} opacity={0.85} />
        <path d={`M ${gx + R * 0.7} ${gy - R * 0.71} A ${R} ${R} 0 0 1 ${gx + R} ${gy}`} fill="none" stroke={P.red} strokeWidth={34} />
        <line x1={gx} y1={gy} x2={gx + (R - 30) * Math.cos(th)} y2={gy - (R - 30) * Math.sin(th)} stroke={P.ink} strokeWidth={9} strokeLinecap="round" />
        <circle cx={gx} cy={gy} r={18} fill={P.ink} />
      </g>
      <Chip x={gx} y={440} text={chips[0]} tone="red" s={28} o={span(0.35, 0.45)} />
      <Chip x={gx} y={560} text={chips[1]} s={28} o={span(0.6, 0.7)} />
    </Svg>
  );
};

/* ------------------------------------------------------------------ stoneTypes */

const TYPE_LOOK: Record<string, { c: string; d: string; spiky?: boolean }> = {
  oxalate: { c: "#d9a441", d: "#7a4d12", spiky: true },
  phosphate: { c: "#efe3c8", d: "#9a8a68" },
  uric: { c: "#e08a3c", d: "#8a4512" },
  struvite: { c: "#cfd6c4", d: "#6f7a63" },
};

/** Donut of stone types + a row per type with its own-looking stone. p.items [{k, label, v}], p.total, p.unit */
const StoneTypes: Obj = ({ p }) => {
  const { P, m } = useShot();
  const span = useSpan();
  const items: { k: string; label: string; v: number }[] = p.items ?? [];
  const cx = 400, cy = 330, R = 210;
  const sweep = span(0.08, 0.55);
  let acc = 0;
  const arc = (a0: number, a1: number) => {
    const p0 = { x: cx + R * Math.sin(a0), y: cy - R * Math.cos(a0) };
    const p1 = { x: cx + R * Math.sin(a1), y: cy - R * Math.cos(a1) };
    return `M ${p0.x} ${p0.y} A ${R} ${R} 0 ${a1 - a0 > Math.PI ? 1 : 0} 1 ${p1.x} ${p1.y}`;
  };
  return (
    <Svg>
      <circle cx={cx} cy={cy} r={R} fill="none" stroke={P.faint} strokeWidth={70} opacity={span(0, 0.1)} />
      {items.map((it, i) => {
        const a0 = (acc / 100) * Math.PI * 2;
        acc += it.v;
        const a1 = Math.min((acc / 100) * Math.PI * 2, sweep * Math.PI * 2);
        if (a1 <= a0) return null;
        return <path key={i} d={arc(a0, a1 - 0.015)} fill="none" stroke={TYPE_LOOK[it.k]?.c ?? P.gold} strokeWidth={i === 0 ? 84 : 70} />;
      })}
      <g opacity={span(0.1, 0.25)}>
        <Text3D x={cx} y={cy + 12} s={74} f={headFont(m)}>{p.total ?? "43 545"}</Text3D>
        <T x={cx} y={cy + 62} s={30} c={P.muted} w={800} ls={3} f={headFont(m)}>{p.unit ?? "ТОШ"}</T>
      </g>
      {items.map((it, i) => {
        const y = 150 + i * 135;
        const a = span(0.2 + i * 0.1, 0.32 + i * 0.1);
        const look = TYPE_LOOK[it.k] ?? TYPE_LOOK.oxalate;
        const big = i === 0;
        return (
          <g key={i} opacity={a} transform={`translate(${(1 - a) * 40} 0)`}>
            <TintStone x={800} y={y} r={big ? 50 : 38} c={look.c} d={look.d} spiky={look.spiky} seed={`ty${i}`} />
            <T x={880} y={y + 14} s={big ? 42 : 34} c={P.ink} w={900} a="start" f={headFont(m)}>{it.label}</T>
            <T x={1450} y={y + 18} s={big ? 64 : 48} c={big ? P.gold : P.ink} w={900} a="end" f={headFont(m)}>{`${it.v}%`}</T>
          </g>
        );
      })}
    </Svg>
  );
};

/* ------------------------------------------------------------------ mythCard */

const MythIcon: React.FC<{ k: string }> = ({ k }) => {
  const { P, ts } = useShot();
  if (k === "milk")
    return (
      <g>
        <path d="M -70 -60 L -40 -100 L 0 -100 L 30 -60 L 30 90 Q 30 104 16 104 L -56 104 Q -70 104 -70 90 Z" fill="#ffffff" stroke="#c9cdd4" strokeWidth={5} />
        <rect x={-52} y={-122} width={44} height={24} rx={6} fill="#3f7fbf" />
        <rect x={-70} y={-10} width={100} height={50} fill="#3f7fbf" opacity={0.85} />
        <path d="M 50 40 L 140 90 L 50 104 Z" fill="#ffd24a" stroke="#c99a10" strokeWidth={4} strokeLinejoin="round" />
        <circle cx={80} cy={84} r={7} fill="#e9b52a" />
        <path d="M 60 -20 Q 60 -60 100 -70 Q 140 -60 140 -20 L 140 10 L 60 10 Z" fill="#fff8ec" stroke="#d8cfbf" strokeWidth={4} />
      </g>
    );
  if (k === "calm")
    return (
      <g>
        <path d="M -150 60 A 150 150 0 0 1 150 60" fill="none" stroke={P.faint} strokeWidth={30} />
        <path d="M -150 60 A 150 150 0 0 1 -75 -70" fill="none" stroke={P.green} strokeWidth={30} />
        <line x1={0} y1={60} x2={-118} y2={20} stroke={P.ink} strokeWidth={8} strokeLinecap="round" />
        <circle cx={0} cy={60} r={14} fill={P.ink} />
        <circle cx={0} cy={-34} r={44} fill="#ffd56b" />
        <circle cx={-15} cy={-42} r={5} fill="#3a2a10" />
        <circle cx={15} cy={-42} r={5} fill="#3a2a10" />
        <path d="M -18 -24 Q 0 -8 18 -24" fill="none" stroke="#3a2a10" strokeWidth={5} strokeLinecap="round" />
      </g>
    );
  if (k === "soda")
    return (
      <g>
        <rect x={-58} y={-100} width={116} height={200} rx={22} fill="#d8343f" />
        <rect x={-58} y={-100} width={116} height={24} rx={10} fill="#c9cdd4" />
        <rect x={-58} y={76} width={116} height={24} rx={10} fill="#c9cdd4" />
        <path d="M -40 10 Q 0 -30 40 10 Q 0 50 -40 10 Z" fill="#ffffff" opacity={0.9} />
        {[0, 1, 2, 3].map((i) => {
          const y = -120 - ((ts * 60 + i * 30) % 90);
          return <circle key={i} cx={-20 + i * 14} cy={y} r={6} fill="none" stroke="#d8343f" strokeWidth={3} opacity={0.6} />;
        })}
      </g>
    );
  if (k === "us")
    return (
      <g>
        <rect x={-130} y={-100} width={260} height={180} rx={18} fill="#14161c" stroke={P.shine} strokeWidth={5} />
        <path d="M -100 60 L 0 -80 L 100 60 Q 0 90 -100 60 Z" fill="#2b2f38" />
        <ellipse cx={0} cy={10} rx={46} ry={30} fill="#59606d" />
        <circle cx={10} cy={14} r={12} fill="#f3f3f3" />
        <circle cx={10} cy={14} r={22 + 4 * Math.sin(ts * 4)} fill="none" stroke="#ffd56b" strokeWidth={4} />
        <rect x={-20} y={80} width={40} height={30} fill="#6b7280" />
      </g>
    );
  if (k === "tea")
    return (
      <g>
        {/* piala with green tea + a glass of water */}
        <path d="M -150 0 L 10 0 Q 0 90 -70 96 Q -140 90 -150 0 Z" fill="#ffffff" stroke="#3f7fbf" strokeWidth={5} />
        <path d="M -136 10 Q -70 30 -4 10" fill="none" stroke="#3f7fbf" strokeWidth={6} />
        <ellipse cx={-70} cy={2} rx={78} ry={12} fill="#b9b04a" />
        {[0, 1].map((i) => (
          <path key={i} d={`M ${-90 + i * 36} -20 Q ${-104 + i * 36} ${-50 - 6 * Math.sin(ts * 3 + i)} ${-88 + i * 36} -80`} fill="none" stroke={P.muted} strokeWidth={5} strokeLinecap="round" opacity={0.6} />
        ))}
        <path d="M 50 -90 L 150 -90 L 140 96 L 60 96 Z" fill="rgba(140,210,255,0.25)" stroke="#7fb8e0" strokeWidth={5} />
        <path d="M 56 -20 L 144 -20 L 140 96 L 60 96 Z" fill="#4cc3ff" opacity={0.75} />
      </g>
    );
  // plate: less salt and meat, dairy stays
  return (
    <g>
      <circle r={120} fill="#ffffff" stroke="#d8cfbf" strokeWidth={6} />
      <circle r={86} fill="none" stroke="#efe6d4" strokeWidth={4} />
      <path d="M -60 -20 Q -40 -60 0 -50 Q 30 -40 20 0 Q 0 30 -40 20 Q -70 10 -60 -20 Z" fill="#4f9a6a" />
      <circle cx={40} cy={30} r={30} fill="#ff8a5a" />
      <rect x={-30} y={30} width={50} height={36} rx={10} fill="#fff8dc" stroke="#d8cfbf" strokeWidth={3} />
    </g>
  );
};

/** Myth -> stamped "wrong" -> the fact. p.n ("1"), p.myth, p.truth ("|" = new line), p.icons [myth, truth]
 *  (milk | calm | soda | us | tea | plate), p.tags [myth header, truth header, stamp] */
const MythCard: Obj = ({ p }) => {
  const { P, m } = useShot();
  const span = useSpan();
  const card = useCard();
  const tags: string[] = p.tags ?? ["НОТЎҒРИ ФИКР", "АСЛИДА", "НОТЎҒРИ"];
  const icons: string[] = p.icons ?? ["milk", "plate"];
  const a = span(0.02, 0.14);
  const stamp = span(0.3, 0.36);
  const b = span(0.42, 0.56);
  const card1 = (x: number, head: string, tone: string, icon: string, text: string, o: number, dx: number, dim: number) => (
    <g opacity={o * dim} transform={`translate(${dx} 0)`}>
      <rect x={x} y={70} width={620} height={520} rx={34} fill={card.fill} stroke={tone} strokeWidth={6} />
      <path d={`M ${x} 140 L ${x} 104 Q ${x} 70 ${x + 34} 70 L ${x + 586} 70 Q ${x + 620} 70 ${x + 620} 104 L ${x + 620} 140 Z`} fill={tone} />
      <T x={x + 310} y={118} s={32} c={onInk(tone)} w={900} ls={4} f={headFont(m)} halo={false}>{head}</T>
      <g transform={`translate(${x + 310} 290) scale(0.95)`}><MythIcon k={icon} /></g>
      <Lines x={x + 310} y={460} text={text} s={36} c={P.ink} w={900} />
    </g>
  );
  return (
    <Svg>
      {card1(110, tags[0], P.red, icons[0], p.myth ?? "", a, 0, stamp > 0 ? 1 - 0.35 * span(0.42, 0.56) : 1)}
      {p.n ? (
        <g opacity={a}>
          <circle cx={130} cy={80} r={44} fill={P.gold} stroke={card.fill} strokeWidth={6} />
          <T x={130} y={98} s={50} c="#15110a" w={900} f={headFont(m)} halo={false}>{p.n}</T>
        </g>
      ) : null}
      {stamp > 0 ? (
        <g transform={`translate(420 330) rotate(-14) scale(${1.7 - 0.7 * stamp})`} opacity={stamp}>
          <rect x={-200} y={-52} width={400} height={104} rx={14} fill="none" stroke={P.red} strokeWidth={10} />
          <T x={0} y={22} s={60} c={P.red} w={900} ls={6} f={headFont(m)} halo={false}>{tags[2]}</T>
        </g>
      ) : null}
      <path d="M 760 330 L 840 330 M 815 305 L 840 330 L 815 355" fill="none" stroke={P.gold} strokeWidth={8} strokeLinecap="round" strokeLinejoin="round" opacity={b} />
      {card1(870, tags[1], P.green, icons[1], p.truth ?? "", b, (1 - b) * 60, 1)}
    </Svg>
  );
};

/* ------------------------------------------------------------------ dietPlate */

const Food: React.FC<{ k: string }> = ({ k }) => {
  if (k === "salt")
    return (
      <g>
        <path d="M -40 -50 Q -40 -80 0 -80 Q 40 -80 40 -50 L 46 70 Q 0 84 -46 70 Z" fill="#ffffff" stroke="#c9cdd4" strokeWidth={5} />
        <path d="M -40 -50 Q 0 -66 40 -50" fill="none" stroke="#c9cdd4" strokeWidth={5} />
        {[-14, 0, 14].map((x) => <circle key={x} cx={x} cy={-66} r={4} fill="#9aa3ad" />)}
        <rect x={-46} y={0} width={92} height={30} fill="#3f7fbf" opacity={0.85} />
      </g>
    );
  if (k === "meat")
    return (
      <g>
        <path d="M -70 -10 Q -80 -60 -20 -66 Q 60 -70 70 -10 Q 76 50 0 56 Q -70 56 -70 -10 Z" fill="#c8463a" stroke="#8a2a20" strokeWidth={5} />
        <path d="M -40 -20 Q 0 -40 40 -14" fill="none" stroke="#ffd9cf" strokeWidth={8} strokeLinecap="round" />
        <circle cx={20} cy={20} r={14} fill="#ffe7df" />
      </g>
    );
  if (k === "milk") return <g transform="scale(0.7)"><MythIcon k="milk" /></g>;
  // veg
  return (
    <g>
      <circle cx={-26} cy={10} r={44} fill="#ff6b4a" />
      <path d="M -26 -34 L -36 -56 M -26 -34 L -16 -56" stroke="#2f8f4a" strokeWidth={8} strokeLinecap="round" />
      <path d="M 10 50 Q 40 -60 70 -50 Q 70 30 10 50 Z" fill="#4f9a6a" />
    </g>
  );
};

/** The plate in the middle, four foods around it with a verdict chip; optional big stat. p.items [{k: salt | meat
 *  | milk | veg, label, tone}] (tone red = less, green = keep), p.stat ("38% → 20%"), p.statLabel */
const DietPlate: Obj = ({ p }) => {
  const { P, m, ts } = useShot();
  const span = useSpan();
  const card = useCard();
  const items: { k: string; label: string; tone?: string }[] = p.items ?? [];
  const cx = p.stat ? 560 : 800, cy = 330;
  const spots = [{ x: -330, y: -130 }, { x: 330, y: -130 }, { x: -330, y: 170 }, { x: 330, y: 170 }];
  return (
    <Svg>
      <g transform={`translate(${cx} ${cy}) rotate(${Math.sin(ts * 0.6) * 2})`} opacity={span(0, 0.12)}>
        <circle r={160} fill={P.glow} opacity={0.12} />
        <MythIcon k="plate" />
      </g>
      {items.map((it, i) => {
        const s = spots[i % 4];
        const a = span(0.1 + i * 0.12, 0.22 + i * 0.12);
        const x = cx + s.x * (p.stat ? 0.78 : 1), y = cy + s.y;
        return (
          <g key={i} opacity={a} transform={`translate(${x} ${y}) scale(${0.85 + 0.15 * a})`}>
            <circle r={92} fill={card.fill} stroke={it.tone === "red" ? P.red : P.green} strokeWidth={6} />
            <g transform="scale(0.8)"><Food k={it.k} /></g>
            <Chip x={0} y={128} text={it.label} tone={it.tone === "red" ? "red" : "green"} s={22} />
          </g>
        );
      })}
      {p.stat ? (
        <g opacity={span(0.6, 0.72)}>
          <Text3D x={1270} y={330} s={104} f={headFont(m)}>{p.stat}</Text3D>
          <Lines x={1270} y={400} text={p.statLabel ?? ""} s={28} c={P.muted} w={800} />
        </g>
      ) : null}
    </Svg>
  );
};

/* ------------------------------------------------------------------ drinks */

/** Risk change by drink: bars up (more stones, red) or down (fewer, green) from a zero line. p.items [{k: soda |
 *  cola | tea | coffee, label, v}], p.note */
const Drinks: Obj = ({ p }) => {
  const { P, m } = useShot();
  const span = useSpan();
  const items: { k: string; label: string; v: number }[] = p.items ?? [];
  const base = 400, k = 7;
  const gap = 1300 / Math.max(1, items.length);
  return (
    <Svg>
      <line x1={150} y1={base} x2={1450} y2={base} stroke={P.line} strokeWidth={4} opacity={span(0, 0.1)} />
      {items.map((it, i) => {
        const x = 150 + gap * (i + 0.5);
        const a = span(0.08 + i * 0.14, 0.2 + i * 0.14);
        const g = span(0.12 + i * 0.14, 0.4 + i * 0.14);
        const h = Math.abs(it.v) * k * g;
        const up = it.v > 0;
        const c = up ? P.red : P.green;
        return (
          <g key={i} opacity={a}>
            <rect x={x - 70} y={up ? base - h : base} width={140} height={h} rx={14} fill={c} opacity={0.9} />
            <T x={x} y={up ? base - h - 24 : base + h + 60} s={52} c={c} w={900} f={headFont(m)}>{`${up ? "+" : "−"}${Math.round(Math.abs(it.v) * g)}%`}</T>
            <g transform={`translate(${x} ${up ? base + 110 : base - 100}) scale(${it.k === "tea" ? 0.55 : 0.6})`}>
              <MythIcon k={it.k === "tea" ? "tea" : "soda"} />
            </g>
            <T x={x} y={up ? base + 210 : base - 190} s={28} c={P.ink} w={900} ls={2} f={headFont(m)}>{it.label}</T>
          </g>
        );
      })}
      {p.note ? <T x={800} y={690} s={26} c={P.muted} w={800} ls={2} f={headFont(m)} o={span(0.7, 0.82)}>{p.note}</T> : null}
    </Svg>
  );
};

/* ------------------------------------------------------------------ urineColor */

const SHADES = ["#fbf8dc", "#f7efa2", "#f0dc6a", "#e7bf3c", "#d6922a", "#b5651a"];

/** Six cups from pale to dark amber; a drop marker slides from dark to pale; brackets "enough" / "drink more".
 *  p.labels [good, bad] */
const UrineColor: Obj = ({ p }) => {
  const { P, m, ts } = useShot();
  const span = useSpan();
  const labels: string[] = p.labels ?? ["СУВ ЕТАРЛИ", "КЎПРОҚ ИЧИНГ"];
  const x0 = 330, step = 188;
  const mv = span(0.35, 0.8);
  const mx = x0 + step * 5 * (1 - mv);
  return (
    <Svg>
      {SHADES.map((c, i) => {
        const x = x0 + i * step;
        const a = span(0.03 + i * 0.04, 0.12 + i * 0.04);
        return (
          <g key={i} opacity={a} transform={`translate(${x} 330)`}>
            <path d="M -62 -110 L 62 -110 L 52 100 Q 0 116 -52 100 Z" fill="rgba(255,255,255,0.35)" stroke={P.line} strokeWidth={4} />
            <path d={`M -58 -40 L 58 -40 L 52 100 Q 0 116 -52 100 Z`} fill={c} />
            <ellipse cx={0} cy={-40} rx={58} ry={9} fill={c} stroke="rgba(0,0,0,0.08)" strokeWidth={2} />
          </g>
        );
      })}
      {[0, 1].map((g) => {
        const a = span(0.2 + g * 0.08, 0.3 + g * 0.08);
        const xa = x0 + g * 3 * step - 70, xb = x0 + (g * 3 + 2) * step + 70;
        const c = g === 0 ? P.green : P.red;
        return (
          <g key={g} opacity={a}>
            <path d={`M ${xa} 500 L ${xa} 520 L ${xb} 520 L ${xb} 500`} fill="none" stroke={c} strokeWidth={6} strokeLinecap="round" />
            <Chip x={(xa + xb) / 2} y={580} text={labels[g]} tone={g === 0 ? "green" : "red"} s={28} />
          </g>
        );
      })}
      <g opacity={span(0.3, 0.38)} transform={`translate(${mx} ${150 + 6 * Math.sin(ts * 4)})`}>
        <path d="M 0 -60 Q 34 -10 0 22 Q -34 -10 0 -60 Z" fill={P.water} stroke="#ffffff" strokeWidth={4} />
        <path d="M 0 30 L -14 50 L 14 50 Z" fill={P.gold} />
      </g>
    </Svg>
  );
};

export const KIDNEY_MORE_OBJECTS: Record<string, Obj> = {
  sizeTease: SizeTease,
  ageSex: AgeSex,
  colicPressure: ColicPressure,
  stoneTypes: StoneTypes,
  mythCard: MythCard,
  dietPlate: DietPlate,
  drinks: Drinks,
  urineColor: UrineColor,
};
