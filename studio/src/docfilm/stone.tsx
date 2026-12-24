/**
 * Kidney-stone film objects (2026-12-18):
 * urinaryTract – both kidneys, ureters and the bladder; a stone in the kidney or the ureter, colic pain, urine flow,
 *                a swollen (blocked) kidney, the instrument's route (rigid / flexible / through the skin) with the
 *                laser breaking the stone at its tip, a double-J stent, a stone passing on its own
 * stoneLaser   – operating-room monitor with the camera view of a stone: find | laser | dust | basket | clear
 */
import React from "react";
import { random } from "remotion";
import { clamp, useShot, useSpan } from "./kit";
import { Glow, Obj, Svg, T } from "./objects";
import { headFont, onInk } from "./theme";

type Pt = { x: number; y: number };
const bz = (a: Pt, b: Pt, c: Pt, d: Pt, t: number): Pt => {
  const u = 1 - t;
  return {
    x: u * u * u * a.x + 3 * u * u * t * b.x + 3 * u * t * t * c.x + t * t * t * d.x,
    y: u * u * u * a.y + 3 * u * u * t * b.y + 3 * u * t * t * c.y + t * t * t * d.y,
  };
};
const poly = (pts: Pt[]) => pts.map((q, i) => `${i ? "L" : "M"} ${q.x.toFixed(1)} ${q.y.toFixed(1)}`).join(" ");
/** the first fraction t (by length) of a polyline, and its end point */
const partial = (pts: Pt[], t: number): { pts: Pt[]; tip: Pt } => {
  const seg = pts.slice(1).map((q, i) => Math.hypot(q.x - pts[i].x, q.y - pts[i].y));
  const total = seg.reduce((a, b) => a + b, 0);
  let left = clamp(t) * total;
  const out: Pt[] = [pts[0]];
  for (let i = 0; i < seg.length; i++) {
    if (left >= seg[i]) {
      out.push(pts[i + 1]);
      left -= seg[i];
      continue;
    }
    const f = seg[i] ? left / seg[i] : 0;
    out.push({ x: pts[i].x + (pts[i + 1].x - pts[i].x) * f, y: pts[i].y + (pts[i + 1].y - pts[i].y) * f });
    break;
  }
  return { pts: out, tip: out[out.length - 1] };
};

/** An irregular stone (seeded polygon) at (x, y), radius r. */
export const Stone: React.FC<{ x: number; y: number; r: number; seed?: string; o?: number; rot?: number }> = ({ x, y, r, seed = "s", o = 1, rot = 0 }) => {
  if (r <= 0.5) return null;
  const n = 9;
  const pts = Array.from({ length: n }, (_, i) => {
    const a = rot + (i / n) * Math.PI * 2;
    const rr = r * (0.78 + 0.3 * random(`${seed}${i}`));
    return { x: x + Math.cos(a) * rr, y: y + Math.sin(a) * rr };
  });
  return (
    <g opacity={o}>
      <path d={poly(pts) + " Z"} fill="#e3b450" stroke="#7a4d12" strokeWidth={Math.max(1.5, r * 0.08)} strokeLinejoin="round" />
      {[0, 1, 2, 3].map((k) => (
        <circle key={k} cx={x + r * 0.5 * (random(`${seed}x${k}`) - 0.5) * 1.6} cy={y + r * 0.5 * (random(`${seed}y${k}`) - 0.5) * 1.6}
          r={r * (0.07 + 0.06 * random(`${seed}r${k}`))} fill="#8a5a1a" opacity={0.75} />
      ))}
      <path d={`M ${x - r * 0.45} ${y - r * 0.35} Q ${x - r * 0.1} ${y - r * 0.6} ${x + r * 0.25} ${y - r * 0.42}`} fill="none" stroke="#fff1c2" strokeWidth={Math.max(1.5, r * 0.1)} strokeLinecap="round" opacity={0.7} />
    </g>
  );
};

/* ------------------------------------------------------------------ urinaryTract */

const LK = { x: 545, y: 195 }; // left kidney (the one that has the stone)
const RK = { x: 1055, y: 195 };
const L_URETER: [Pt, Pt, Pt, Pt] = [{ x: 585, y: 215 }, { x: 640, y: 330 }, { x: 690, y: 430 }, { x: 738, y: 528 }];
const R_URETER: [Pt, Pt, Pt, Pt] = [{ x: 1015, y: 215 }, { x: 960, y: 330 }, { x: 910, y: 430 }, { x: 862, y: 528 }];
const BLADDER = { x: 800, y: 582, rx: 122, ry: 80 };
const STONE_T = 0.5; // where a ureter stone sits
const CALYX_STONE = { x: 528, y: 262 }; // lower calyx of the left kidney
const BEAN = "M 0 -112 C 72 -112 82 -42 77 0 C 82 42 72 112 0 112 C -52 112 -62 60 -36 30 C -21 14 -21 -14 -36 -30 C -62 -60 -52 -112 0 -112 Z";

const ureterPts = (u: [Pt, Pt, Pt, Pt], t0 = 0, t1 = 1, n = 40) => Array.from({ length: n + 1 }, (_, i) => bz(...u, t0 + ((t1 - t0) * i) / n));

/** p.stone "kidney" | "ureter" | "none"; p.pain; p.flow; p.swell; p.tool "rigid" | "flexible" | "pcnl"; p.laser (default
 *  true with a tool); p.stent; p.passing (the stone travels down into the bladder); p.labels (default true); p.chips[]; p.tone */
const UrinaryTract: Obj = ({ p }) => {
  const { P, m, ts } = useShot();
  const span = useSpan();
  const inT = span(0, 0.14);
  const stoneAt: string = p.passing ? "ureter" : p.stone ?? "none";
  const tool: string | undefined = p.tool;
  const laser = tool ? p.laser !== false : false;
  const toolT = tool ? span(0.12, 0.55) : 0;
  const laserT = laser ? span(0.55, 0.92) : 0;
  const swellT = p.swell ? span(0.2, 0.7) : 0;
  const kidneyScale = 1 + 0.14 * swellT;
  // stone position
  const passT = p.passing ? span(0.15, 0.85) : 0;
  const ureterStone = bz(...L_URETER, p.passing ? 0.08 + passT * 0.95 : STONE_T);
  const stonePos = stoneAt === "kidney" ? CALYX_STONE : ureterStone;
  const inBladder = p.passing && passT > 0.97;
  const stoneR = (stoneAt === "kidney" ? 26 : 20) * (1 - 0.85 * laserT);
  // instrument route
  let route: Pt[] = [];
  if (tool === "pcnl") {
    route = [{ x: 250, y: 360 }, { x: 330, y: 330 }, { x: CALYX_STONE.x - 26, y: CALYX_STONE.y + 6 }];
  } else if (tool) {
    const toStone = stoneAt === "kidney" ? 0 : STONE_T + 0.04;
    route = [{ x: 800, y: 700 }, { x: 800, y: 640 }, { x: 772, y: 572 }, ...ureterPts(L_URETER, 1, toStone)];
    if (stoneAt === "kidney") route.push({ x: 568, y: 232 }, { x: 548, y: 252 }, { x: CALYX_STONE.x + 18, y: CALYX_STONE.y - 4 });
  }
  const shown = tool ? partial(route, toolT) : null;
  const flowStop = stoneAt === "ureter" && !p.passing && laserT < 0.9 ? STONE_T - 0.04 : 1;
  const chips: string[] = p.chips ?? [];
  const kidney = (c: Pt, mirror: boolean, scale: number, blocked: boolean) => (
    <g transform={`translate(${c.x} ${c.y}) scale(${(mirror ? -1 : 1) * scale} ${scale})`}>
      <path d={BEAN} fill="url(#ut-kid)" stroke={P.capsule} strokeWidth={4} />
      {/* renal pelvis + calyces */}
      <path d="M -40 -22 Q -2 -12 8 0 Q -2 14 -40 24 Z" fill={blocked ? P.water : "#ffd9cf"} opacity={blocked ? 0.75 : 0.9} transform={blocked ? "scale(1.35)" : undefined} />
      {[-62, 0, 62].map((y, i) => (
        <g key={i}>
          <path d={`M -6 ${y * 0.3} L 26 ${y}`} stroke={blocked ? P.water : "#ffd9cf"} strokeWidth={blocked ? 14 : 9} strokeLinecap="round" opacity={0.9} />
          <circle cx={28} cy={y} r={blocked ? 16 : 12} fill={blocked ? P.water : "#ffd9cf"} opacity={0.9} />
        </g>
      ))}
    </g>
  );
  return (
    <Svg>
      <defs>
        <radialGradient id="ut-kid" cx="40%" cy="35%" r="75%">
          <stop offset="0%" stopColor="#ff9f86" />
          <stop offset="100%" stopColor="#c8463a" />
        </radialGradient>
        <radialGradient id="ut-bl" cx="45%" cy="35%" r="70%">
          <stop offset="0%" stopColor="#ffc7b8" />
          <stop offset="100%" stopColor="#e0786a" />
        </radialGradient>
      </defs>
      <g opacity={inT} transform={`translate(0 ${(1 - inT) * 30})`}>
        {/* pain: the colic runs from the flank down to the groin */}
        {p.pain ? (
          <g>
            <g opacity={span(0.05, 0.2) * (0.6 + 0.3 * Math.sin(ts * 6))}>
              <circle cx={545} cy={200} r={150 + 8 * Math.sin(ts * 6)} fill={P.red} opacity={0.14} />
              <circle cx={545} cy={200} r={105 + 6 * Math.sin(ts * 6)} fill={P.red} opacity={0.28} />
            </g>
            <path d="M 440 250 C 470 360 560 470 680 650" fill="none" stroke={P.red} strokeWidth={9} strokeDasharray="22 16"
              strokeDashoffset={-ts * 60} strokeLinecap="round" opacity={span(0.2, 0.4) * 0.9} />
            <path d="M 664 628 L 684 656 L 650 654" fill="none" stroke={P.red} strokeWidth={9} strokeLinecap="round" strokeLinejoin="round" opacity={span(0.3, 0.45)} />
          </g>
        ) : null}
        {/* ureters */}
        {[L_URETER, R_URETER].map((u, i) => (
          <g key={i}>
            <path d={poly(ureterPts(u))} fill="none" stroke={P.capsule} strokeWidth={22} strokeLinecap="round" />
            <path d={poly(ureterPts(u))} fill="none" stroke="#ffcfc4" strokeWidth={9} strokeLinecap="round" />
          </g>
        ))}
        {/* swollen ureter above a blocking stone */}
        {p.swell && stoneAt === "ureter" ? (
          <path d={poly(ureterPts(L_URETER, 0, STONE_T - 0.03))} fill="none" stroke={P.water} strokeWidth={9 + 8 * swellT} strokeLinecap="round" opacity={0.85} />
        ) : null}
        {/* stent: a thin tube with a curl in the kidney and in the bladder */}
        {p.stent ? (() => {
          const st = span(0.15, 0.6);
          const pts = [{ x: 552, y: 186 }, { x: 572, y: 205 }, ...ureterPts(L_URETER, 0.02, 0.98), { x: 760, y: 560 }];
          const sh = partial(pts, st);
          return (
            <g>
              <path d={poly(sh.pts)} fill="none" stroke="#2e7bff" strokeWidth={7} strokeLinecap="round" />
              <circle cx={540} cy={186} r={16} fill="none" stroke="#2e7bff" strokeWidth={7} opacity={span(0.15, 0.25)} />
              <circle cx={770} cy={572} r={16} fill="none" stroke="#2e7bff" strokeWidth={7} opacity={span(0.55, 0.62)} />
            </g>
          );
        })() : null}
        {/* kidneys */}
        {kidney(LK, true, kidneyScale, p.swell)}
        {kidney(RK, false, 1, false)}
        {/* bladder + urethra */}
        <rect x={789} y={650} width={22} height={50} rx={10} fill={P.capsule} />
        <ellipse cx={BLADDER.x} cy={BLADDER.y} rx={BLADDER.rx} ry={BLADDER.ry} fill="url(#ut-bl)" stroke={P.capsule} strokeWidth={4} />
        {/* urine flow: drops going down each ureter (stopped above a blocking stone) */}
        {p.flow
          ? [L_URETER, R_URETER].flatMap((u, i) =>
              Array.from({ length: 6 }, (_, k) => {
                const lim = i === 0 ? flowStop : 1;
                const ph = ((k / 6 + ts * 0.28) % 1) * lim;
                const q = bz(...u, ph);
                return <circle key={`${i}-${k}`} cx={q.x} cy={q.y} r={6} fill={P.water} opacity={0.9} />;
              }),
            )
          : null}
        {/* instrument */}
        {shown && shown.pts.length > 1 ? (
          <g>
            {tool === "pcnl" ? (
              <g opacity={span(0.05, 0.15)}>
                <path d="M 360 120 C 345 250 345 420 365 560" fill="none" stroke={P.muted} strokeWidth={4} strokeDasharray="12 10" />
                <T x={360} y={600} s={28} c={P.muted} f={headFont(m)} w={800}>ТЕРИ</T>
              </g>
            ) : null}
            <path d={poly(shown.pts)} fill="none" stroke="#3b4048" strokeWidth={tool === "pcnl" ? 20 : 14} strokeLinecap="round" />
            <path d={poly(shown.pts)} fill="none" stroke={P.metal} strokeWidth={tool === "pcnl" ? 12 : 7} strokeLinecap="round" />
          </g>
        ) : null}
        {/* stone and the laser at the instrument's tip */}
        {stoneAt !== "none" && !inBladder && laserT < 0.5 ? (
          <circle cx={stonePos.x} cy={stonePos.y} r={stoneR * (1.9 + 0.25 * Math.sin(ts * 5))} fill="#ffd56b" opacity={0.22 * (1 - 2 * laserT)} />
        ) : null}
        {stoneAt !== "none" && !inBladder ? <Stone x={stonePos.x} y={stonePos.y} r={stoneR} seed="kid" rot={ts * (p.passing ? 1.5 : 0)} /> : null}
        {inBladder ? <Stone x={800} y={612} r={14} seed="kid" /> : null}
        {laserT > 0 && laserT < 0.98 && shown ? (
          <g>
            <Glow x={stonePos.x} y={stonePos.y} r={8 + 6 * Math.abs(Math.sin(ts * 18))} c="#ffd56b" o={0.9} />
            {Array.from({ length: 10 }, (_, k) => {
              const a = k * 0.63 + ts * 2;
              const d = 10 + ((ts * 60 + k * 13) % 34);
              return <circle key={k} cx={stonePos.x + Math.cos(a) * d} cy={stonePos.y + Math.sin(a) * d} r={2.5} fill="#e3b450" opacity={1 - d / 44} />;
            })}
          </g>
        ) : null}
        {/* labels on the healthy side */}
        {p.labels !== false ? (
          <g opacity={span(0.1, 0.25)}>
            <T x={1150} y={118} s={30} c={P.ink} f={headFont(m)} w={800} a="start">БУЙРАК</T>
            <T x={975} y={392} s={30} c={P.ink} f={headFont(m)} w={800} a="start">СИЙДИК НАЙИ</T>
            <T x={940} y={624} s={30} c={P.ink} f={headFont(m)} w={800} a="start">ҚОВУҚ</T>
          </g>
        ) : null}
        {chips.map((c, i) => {
          const ct = span(0.35 + i * 0.18, 0.47 + i * 0.18);
          return (
            <g key={i} opacity={ct} transform={`translate(1330 ${470 + i * 78})`}>
              <rect x={-215} y={-34} width={430} height={60} rx={30} fill={p.tone === "red" ? P.red : p.tone === "green" ? P.green : "#111"} stroke={P.shine} strokeWidth={p.tone ? 0 : 4} />
              <T x={0} y={8} s={28} c={onInk(p.tone === "red" ? P.red : p.tone === "green" ? P.green : "#111")} f={headFont(m)} w={900} ls={2}>{c}</T>
            </g>
          );
        })}
      </g>
    </Svg>
  );
};

/* ------------------------------------------------------------------ stoneLaser */

const VX = 800, VY = 318, VR = 228;

/** The camera view of a stone on the operating-room monitor. p.stage find | laser | dust | basket | clear; p.chips[]; p.tone */
const StoneLaser: Obj = ({ p }) => {
  const { P, m, ts } = useShot();
  const span = useSpan();
  const st: string = p.stage ?? "laser";
  const inT = span(0, 0.12);
  const t = span(0.1, 0.88);
  const id = `sl-${st}`;
  const approach = st === "find" ? 0.6 + 0.4 * t : 1;
  const r0 = 120 * approach;
  const left = st === "laser" ? 1 - 0.55 * t : st === "basket" ? 0.38 : st === "dust" ? 0.45 * (1 - t) : st === "clear" ? 0 : 1;
  const fiberT = st === "laser" || st === "dust" ? span(0.04, 0.22) : 0;
  const tip = { x: VX + 60, y: VY + 70 };
  const chips: string[] = p.chips ?? [];
  // basket: wires close round the fragment, then it is drawn out (down-right, smaller)
  const close = st === "basket" ? span(0.15, 0.45) : 0;
  const pull = st === "basket" ? span(0.5, 0.9) : 0;
  const frag = { x: VX + pull * 150, y: VY + pull * 170, r: r0 * left * (1 - 0.45 * pull) };
  return (
    <Svg>
      <defs>
        <radialGradient id={`${id}-wall`} cx="50%" cy="50%" r="55%">
          <stop offset="0%" stopColor="#2a0d12" />
          <stop offset="45%" stopColor="#7a2434" />
          <stop offset="100%" stopColor="#e6919a" />
        </radialGradient>
        <clipPath id={`${id}-clip`}><circle cx={VX} cy={VY} r={VR} /></clipPath>
      </defs>
      <g opacity={inT} transform={`translate(0 ${(1 - inT) * 30})`}>
        <rect x={VX - 50} y={600} width={100} height={60} fill="#2b2f36" />
        <rect x={VX - 170} y={652} width={340} height={22} rx={11} fill="#2b2f36" />
        <rect x={VX - 380} y={50} width={760} height={560} rx={28} fill="#1a1d22" stroke={P.shine} strokeWidth={6} />
        <rect x={VX - 356} y={74} width={712} height={512} rx={14} fill="#050607" />
        <g clipPath={`url(#${id}-clip)`}>
          <circle cx={VX} cy={VY} r={VR} fill={`url(#${id}-wall)`} />
          {[0, 1, 2, 3, 4].map((k) => {
            const ph = (k / 5 + ts * (st === "find" ? 0.3 : 0.06)) % 1;
            return <circle key={k} cx={VX} cy={VY} r={20 + ph * 260} fill="none" stroke="#f3b3b8" strokeWidth={2 + ph * 6} opacity={0.3 * (1 - ph)} />;
          })}
          {/* the stone (or the fragment in the basket) */}
          {st === "basket" ? <Stone x={frag.x} y={frag.y} r={frag.r} seed="cam" rot={0.3} /> : <Stone x={VX} y={VY} r={r0 * left} seed="cam" rot={0.3} o={st === "dust" ? 1 - t : 1} />}
          {/* cracks while the laser works */}
          {st === "laser"
            ? [0, 1, 2].map((k) => {
                const ct = span(0.25 + k * 0.18, 0.4 + k * 0.18);
                const a = 0.8 + k * 2.1;
                const L = r0 * left * 0.9;
                return <path key={k} d={`M ${tip.x - 30} ${tip.y - 30} L ${VX + Math.cos(a) * L * 0.5} ${VY + Math.sin(a) * L * 0.5} L ${VX + Math.cos(a + 0.3) * L} ${VY + Math.sin(a + 0.3) * L}`}
                  fill="none" stroke="#5a3608" strokeWidth={4} opacity={ct} strokeDasharray="400" strokeDashoffset={400 * (1 - ct)} />;
              })
            : null}
          {/* fragments and dust */}
          {st === "laser" || st === "dust"
            ? Array.from({ length: st === "dust" ? 70 : 22 }, (_, k) => {
                const sp = st === "dust" ? 0.18 : 0.5;
                const ph = (random(`d${k}`) + ts * sp) % 1;
                const a = random(`a${k}`) * Math.PI * 2;
                const d = (st === "dust" ? 40 + 200 * ph : 30 + 150 * ph) * (st === "laser" ? t : 1);
                const rr = st === "dust" ? 2 + 4 * random(`r${k}`) : 4 + 9 * random(`r${k}`);
                const o = (1 - ph) * (st === "dust" ? 1 - span(0.6, 1) : clamp(t * 3));
                return <circle key={k} cx={VX + Math.cos(a) * d} cy={VY + Math.sin(a) * d + (st === "dust" ? ph * 40 : 0)} r={rr} fill="#e3b450" opacity={o} />;
              })
            : null}
          {/* laser fiber and flashes */}
          {fiberT > 0 && st !== "dust" ? (
            <g>
              <path d={`M ${VX + 260} ${VY + 300} L ${VX + 260 - (VX + 260 - tip.x) * fiberT} ${VY + 300 - (VY + 300 - tip.y) * fiberT}`} stroke="#d9dde3" strokeWidth={14} strokeLinecap="round" />
              {fiberT > 0.98 ? (
                <g opacity={0.6 + 0.4 * Math.abs(Math.sin(ts * 16))}>
                  <circle cx={tip.x} cy={tip.y} r={52} fill="#ffd56b" opacity={0.35} />
                  <circle cx={tip.x} cy={tip.y} r={18 + 6 * Math.sin(ts * 22)} fill="#fff3c4" />
                </g>
              ) : null}
            </g>
          ) : null}
          {/* basket wires */}
          {st === "basket"
            ? [-1, -0.35, 0.35, 1].map((s, k) => {
                const w = frag.r * (1.9 - 0.75 * close);
                return <path key={k} d={`M ${frag.x + 260 * (1 - pull) * 0 + 200} ${frag.y + 240} Q ${frag.x + s * w} ${frag.y + w * 0.2} ${frag.x - w * 0.15} ${frag.y - w * 0.9}`}
                  fill="none" stroke="#dfe4ea" strokeWidth={5} opacity={span(0.05, 0.15)} />;
              })
            : null}
          {/* clear view: urine flows freely */}
          {st === "clear"
            ? Array.from({ length: 24 }, (_, k) => {
                const ph = (k / 24 + ts * 0.45) % 1;
                const a = k * 1.9;
                const rr = 200 * ph;
                return <circle key={k} cx={VX + Math.cos(a) * rr} cy={VY + Math.sin(a) * rr} r={3 + ph * 9} fill="#8fd3ff" opacity={0.85 * (1 - ph)} />;
              })
            : null}
          <circle cx={VX} cy={VY} r={VR} fill="none" stroke="rgba(0,0,0,0.55)" strokeWidth={40} />
        </g>
        <circle cx={VX} cy={VY} r={VR} fill="none" stroke="#3b3f46" strokeWidth={6} />
        <circle cx={VX - 316} cy={112} r={9} fill="#ff4d5e" opacity={0.5 + 0.5 * Math.sin(ts * 4)} />
        <text x={VX - 298} y={121} fontSize={26} fontWeight={800} fill="#d9dde3" fontFamily="monospace">REC</text>
        {st === "laser" || st === "dust" ? <text x={VX + 316} y={121} fontSize={26} fontWeight={800} fill="#ffd56b" fontFamily="monospace" textAnchor="end">LASER ●</text> : null}
        {chips.map((c, i) => {
          const ct = span(0.3 + i * 0.2, 0.42 + i * 0.2);
          return (
            <g key={i} opacity={ct} transform={`translate(${VX} 560)`}>
              <rect x={-250} y={-34} width={500} height={60} rx={30} fill={p.tone === "red" ? P.red : p.tone === "green" ? P.green : "#111"} stroke={P.shine} strokeWidth={p.tone ? 0 : 4} />
              <T x={0} y={8} s={30} c={onInk(p.tone === "red" ? P.red : p.tone === "green" ? P.green : "#111")} f={headFont(m)} w={900} ls={2}>{c}</T>
            </g>
          );
        })}
      </g>
    </Svg>
  );
};

export const STONE_OBJECTS: Record<string, Obj> = {
  urinaryTract: UrinaryTract,
  stoneLaser: StoneLaser,
};
