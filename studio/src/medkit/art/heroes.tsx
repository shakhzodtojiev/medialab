/**
 * Medical hero illustrations as frame-driven SVG (viewBox 0..100), ported 1:1 from
 * the former Python illustrations (Remotion is now the only renderer):
 *   anatomy          bladder + prostate + urethra, growth 0 healthy .. 1 enlarged (BPH)
 *   prostate_section cross-section: holep (whole adenoma enucleated) | turp (channel scraped)
 *   morcellation     freed tissue minced and suctioned, then sent to the lab
 * `prog` is the scene progress (0..1) and every window in params is in that unit.
 */
import React from "react";
import { ART, FONT_HEAD, T, mix, tint } from "../theme";
import { useScene } from "../ui/kit";
import { MedIcon } from "./icons";
import { bladderShape, blob, checkPath, clamp, dropShape, easeInOutCubic, easeOutBack, easeOutCubic, pulse, sub, toPath } from "../util";

type P = Record<string, any>;

const Arrow: React.FC<{ x1: number; y1: number; x2: number; y2: number; col: string; w?: number; head?: number }> = ({
  x1, y1, x2, y2, col, w = 1.1, head = 2.6,
}) => {
  const ang = Math.atan2(y2 - y1, x2 - x1);
  const bx = x2 - head * 0.8 * Math.cos(ang);
  const by = y2 - head * 0.8 * Math.sin(ang);
  const l = [x2 - head * Math.cos(ang - 0.5), y2 - head * Math.sin(ang - 0.5)];
  const r = [x2 - head * Math.cos(ang + 0.5), y2 - head * Math.sin(ang + 0.5)];
  return (
    <g>
      <line x1={x1} y1={y1} x2={bx} y2={by} stroke={col} strokeWidth={w} strokeLinecap="round" />
      <polygon points={`${x2},${y2} ${l[0]},${l[1]} ${r[0]},${r[1]}`} fill={col} />
    </g>
  );
};

/** Leader line from an anatomy point to a pill label; slides left to stay inside the art. */
const Label: React.FC<{ x: number; y: number; tx: number; ty: number; text: string; col: string; t: number; size?: number }> = ({
  x, y, tx, ty, text, col, t, size = 4.2,
}) => {
  if (t <= 0.02 || !text) return null;
  const k = easeOutCubic(t);
  const w = text.length * size * 0.56 + 3;
  const lx = Math.min(tx, 98.5 - w);
  const ex = x + (lx - x) * k;
  const ey = y + (ty - y) * k;
  const show = clamp((k - 0.8) / 0.2);
  return (
    <g>
      <circle cx={x} cy={y} r={1.1} fill={ART.ink} />
      <line x1={x} y1={y} x2={ex} y2={ey} stroke={ART.ink} strokeWidth={0.45} />
      <g opacity={show} transform={`translate(${lx} ${ty}) scale(${0.85 + 0.15 * show})`}>
        <rect x={-0.4} y={-size * 0.78} width={w} height={size * 1.56} rx={size * 0.5} fill="#fff" stroke={col} strokeWidth={0.4} />
        <text x={1.4} y={size * 0.36} fontSize={size} fontFamily={FONT_HEAD} fontWeight={700} fill={ART.ink}>
          {text}
        </text>
      </g>
    </g>
  );
};

const Check: React.FC<{ cx: number; cy: number; r: number; k: number; draw: number }> = ({ cx, cy, r, k, draw }) =>
  k <= 0.01 ? null : (
    <g>
      <circle cx={cx} cy={cy} r={r * k * 1.35} fill={tint(ART.green, 0.75)} opacity={0.5} />
      <circle cx={cx} cy={cy} r={r * k} fill={ART.green} />
      <path d={toPath(checkPath(cx, cy, r * 0.43 * k, draw), false)} stroke="#fff" strokeWidth={r * 0.24} fill="none" strokeLinecap="round" strokeLinejoin="round" />
    </g>
  );

const BladderWithFluid: React.FC<{ cx: number; cy: number; rx: number; ry: number; level: number; ts: number; fluid?: string; id: string; width?: number }> = ({
  cx, cy, rx, ry, level, ts, fluid = ART.urine, id, width = 1.1,
}) => {
  const shape = toPath(bladderShape(cx, cy, rx, ry, rx * 0.34));
  const inner = toPath(bladderShape(cx, cy + 0.4, rx * 0.84, ry * 0.82, rx * 0.22));
  const top = cy + ry * 0.82 - level * ry * 1.66;
  const wave: [number, number][] = [];
  for (let i = 0; i <= 40; i++) {
    const x = cx - rx + (2 * rx * i) / 40;
    wave.push([x, top + 1.4 * Math.sin(ts * 3.2 + i * 0.45)]);
  }
  wave.push([cx + rx, cy + ry * 1.3], [cx - rx, cy + ry * 1.3]);
  return (
    <g>
      <defs>
        <clipPath id={id}>
          <path d={inner} />
        </clipPath>
      </defs>
      <path d={shape} fill={ART.wall} />
      <path d={inner} fill={mix(ART.wall, "#ffffff", 0.55)} />
      <path d={toPath(wave)} fill={fluid} clipPath={`url(#${id})`} />
      <path d={inner} fill="none" stroke={mix(ART.wall, ART.wallDark, 0.3)} strokeWidth={0.35} />
      <path d={shape} fill="none" stroke={ART.wallDark} strokeWidth={width} />
    </g>
  );
};

/**
 * Draw-in (motion layer "primary" for art): the outline traces itself over SLOW (1.2 s), the fills
 * settle in behind it, like an illustrator sketching then colouring. Frame-driven, so exact.
 */
function useDraw() {
  const { frame, fps } = useScene();
  const line = easeInOutCubic(clamp((frame - 3) / (1.2 * fps)));
  const fill = easeOutCubic(clamp((frame - 3 - 0.5 * fps) / (0.8 * fps)));
  return { line, fill };
}

const Outline: React.FC<{ d: string; k: number; col: string; w?: number }> = ({ d, k, col, w = 0.9 }) =>
  k <= 0 ? null : (
    <path d={d} fill="none" stroke={col} strokeWidth={w} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - k}
      strokeLinecap="round" strokeLinejoin="round" opacity={1 - 0.6 * k * k} />
  );

const rectPath = (x: number, y: number, w: number, h: number) => `M${x} ${y} h${w} v${h} h${-w} Z`;

const Glow: React.FC<{ cx: number; cy: number; r: number; col: string }> = ({ cx, cy, r, col }) => (
  <circle cx={cx} cy={cy} r={r} fill={tint(col, 0.85)} />
);

export const Anatomy: React.FC<{ params: P; uid: string }> = ({ params, uid }) => {
  const { progress: prog, ts } = useScene();
  const g0 = Number(params.growth_from ?? params.growth ?? 1);
  const g1 = Number(params.growth ?? 1);
  const gw = params.grow_window ?? [0.08, 0.55];
  const g = g0 + (g1 - g0) * easeInOutCubic(sub(prog, Number(gw[0]), Number(gw[1])));
  const fill = Number(params.bladder_fill ?? 0.55 + 0.25 * g);
  const flow = clamp(1 - 0.85 * g);
  const tIn = easeOutCubic(sub(prog, 0, 0.18));
  const lab = params.labels ?? {};
  const cx = 42;
  const lumen = 2.6 * (1 - 0.72 * g);
  const prRx = 9.5 + 8.5 * g;
  const prRy = 7 + 6 * g;
  const prCy = 64 - 1.5 * g;
  const pcol = mix(ART.prostate, ART.prostateBig, g);
  const lobe = mix(pcol, ART.prostateLine, 0.4);
  const nDrops = 1 + Math.round(3 * flow);
  const la = Number(params.labels_at ?? 0.12);
  const squeeze = g > 0.35 ? clamp((g - 0.35) / 0.4) * tIn : 0;
  const sk = pulse(ts, 1.4);
  const dr = useDraw();
  const prostatePath = toPath(blob(cx, prCy, prRx, prRy, 0.035 * g, ts * 0.5));
  return (
    <svg viewBox="0 0 100 100" style={{ width: "100%", height: "100%", overflow: "visible" }}>
      <Glow cx={cx} cy={46} r={40} col={T.primary} />
      <g opacity={dr.fill}>
      <rect x={cx - 4.2} y={56} width={8.4} height={32} rx={3} fill={ART.wall} stroke={ART.wallDark} strokeWidth={0.6} />
      <BladderWithFluid cx={cx} cy={34} rx={27} ry={22} level={fill} ts={ts} id={`bl-${uid}`} />
      <path d={prostatePath} fill={pcol} stroke={ART.prostateLine} strokeWidth={0.7} />
      <line x1={cx - prRx * 0.55} y1={prCy - prRy * 0.5} x2={cx - prRx * 0.25} y2={prCy + prRy * 0.6} stroke={lobe} strokeWidth={0.5} />
      <line x1={cx + prRx * 0.55} y1={prCy - prRy * 0.5} x2={cx + prRx * 0.25} y2={prCy + prRy * 0.6} stroke={lobe} strokeWidth={0.5} />
      <rect x={cx - lumen} y={54} width={lumen * 2} height={36} rx={lumen} fill={mix(ART.wall, "#ffffff", 0.5)} stroke={ART.wallDark} strokeWidth={0.4} />
      {Array.from({ length: nDrops }).map((_, k) => {
        const ph = (ts * (0.35 + 0.75 * flow) + k / nDrops) % 1;
        return <ellipse key={k} cx={cx} cy={56 + ph * 33} rx={Math.max(0.6, lumen * 0.65)} ry={1.4} fill={ART.urineDark} />;
      })}
      {flow > 0.6 ? (
        <g>
          <path
            d={toPath(Array.from({ length: 9 }).map((_, i) => [cx + 0.6 * Math.sin(ts * 9 + i), 90.5 + (i * 7.5) / 8] as [number, number]), false)}
            stroke={ART.urineDark}
            strokeWidth={1 + 1.6 * flow}
            fill="none"
            strokeLinecap="round"
          />
          <ellipse cx={cx} cy={90.5 + 7.5 + 1.5} rx={4 + 3 * flow} ry={1.2} fill={mix(ART.urine, "#ffffff", 0.3)} />
        </g>
      ) : (
        Array.from({ length: flow > 0.3 ? 2 : 1 }).map((_, k, arr) => {
          const ph = (ts * (0.5 + flow) + k / arr.length) % 1;
          return ph > 0.8 ? null : <path key={k} d={toPath(dropShape(cx, 92.5 + ph * 7.5, 1 + 0.4 * flow))} fill={ART.urineDark} />;
        })
      )}
      {squeeze > 0
        ? [-1, 1].map((s) => {
            const x0 = cx + s * (prRx + 6.5 + 1.2 * sk);
            return <Arrow key={s} x1={x0} y1={prCy} x2={x0 - s * 4.5} y2={prCy} col={mix("#ffffff", ART.red, squeeze)} />;
          })
        : null}
      </g>
      <Outline d={rectPath(cx - 4.2, 56, 8.4, 32)} k={dr.line} col={ART.wallDark} />
      <Outline d={toPath(bladderShape(cx, 34, 27, 22, 27 * 0.34))} k={dr.line} col={ART.wallDark} w={1.1} />
      <Outline d={prostatePath} k={dr.line} col={ART.prostateLine} />
      <Label x={cx + 20} y={26} tx={74} ty={18} text={String(lab.bladder ?? "")} col={T.primary} t={sub(prog, la, la + 0.16)} />
      <Label x={cx + prRx * 0.8} y={prCy} tx={74} ty={g < 0.6 ? 52 : 56} text={String(lab.prostate ?? "")} col={T.gold} t={sub(prog, la + 0.06, la + 0.22)} />
      <Label x={cx + 3.5} y={82} tx={74} ty={84} text={String(lab.urethra ?? "")} col={T.secondary} t={sub(prog, la + 0.12, la + 0.28)} />
      {params.check && prog > 0.4 ? (
        <Check cx={80} cy={62} r={7.5} k={easeOutBack(sub(prog, 0.4, 0.6))} draw={sub(prog, 0.45, 0.65)} />
      ) : null}
    </svg>
  );
};

export const ProstateSection: React.FC<{ params: P; uid: string }> = ({ params }) => {
  const { progress: prog, ts } = useScene();
  const mode = String(params.mode ?? "holep");
  const cx = 50;
  const cy = 46;
  const R = 36;
  const tIn = easeOutCubic(sub(prog, 0, 0.15));
  const dr = useDraw();
  const work = easeInOutCubic(sub(prog, Number(params.start ?? 0.18), Number(params.end ?? 0.62)));
  const lab = params.labels ?? {};
  const inner = R - 0.5;
  let body: React.ReactNode;
  if (mode === "turp") {
    const ch = 4 + 13 * work;
    const pts: [number, number][] = [];
    for (let i = 0; i < 48; i++) {
      const a = (2 * Math.PI * i) / 48;
      const rr = ch * (1 + 0.12 * Math.sin(7 * a) + 0.06 * Math.sin(13 * a + 1));
      pts.push([cx + rr * Math.cos(a), cy + rr * Math.sin(a)]);
    }
    const a2 = easeOutCubic(sub(prog, 0.68, 0.8));
    const k = pulse(ts, 0.9);
    body = (
      <g>
        <path d={toPath(blob(cx, cy, R - 0.5, R - 0.5, 0, 0, 72))} fill={ART.prostate} />
        <path d={toPath(pts)} fill={mix(ART.wall, "#ffffff", 0.4)} stroke={ART.prostateLine} strokeWidth={0.6} />
        {work > 0.2
          ? [0, 1, 2].map((i) => {
              const q = (ts * 0.8 + i / 3) % 1;
              const a = i * 2.1 + 0.6;
              return <circle key={i} cx={cx + (ch + q * 6) * Math.cos(a)} cy={cy + (ch + q * 6) * Math.sin(a)} r={1.2 * (1 - q)} fill={ART.prostateLine} />;
            })
          : null}
        {prog > 0.68
          ? [0, 1, 2, 3].map((i) => {
              const a = (i * Math.PI) / 2 + Math.PI / 4;
              const r1 = ch + 9 + 2 * k;
              return (
                <Arrow key={i} x1={cx + r1 * Math.cos(a)} y1={cy + r1 * Math.sin(a)} x2={cx + (ch + 3) * Math.cos(a)} y2={cy + (ch + 3) * Math.sin(a)}
                  col={mix("#ffffff", ART.red, a2)} w={1} head={2.4} />
              );
            })
          : null}
      </g>
    );
  } else {
    const tissueR = inner * (1 - work);
    const a = ts * 3.2;
    const lx = cx + (inner - 1) * Math.cos(a);
    const ly = cy + (inner - 1) * Math.sin(a);
    const arcStart = a - Math.PI / 3;
    const arc = `M ${cx + (inner - 1) * Math.cos(arcStart)} ${cy + (inner - 1) * Math.sin(arcStart)} A ${inner - 1} ${inner - 1} 0 0 1 ${lx} ${ly}`;
    body = (
      <g>
        {tissueR > 1.2 ? (
          <g>
            <path d={toPath(blob(cx, cy, tissueR, tissueR * 0.96, 0.04 * work, ts * 0.6, 72))} fill={ART.prostate} />
            <circle cx={cx} cy={cy} r={Math.max(0, 4 * (1 - work))} fill={mix(ART.wall, "#ffffff", 0.4)} />
          </g>
        ) : null}
        {work > 0.02 && work < 0.98 ? (
          <g>
            <circle cx={lx} cy={ly} r={4.5} fill={ART.laser} opacity={0.47} />
            <path d={arc} stroke={ART.laser} strokeWidth={1.4} fill="none" opacity={0.8} strokeLinecap="round" />
            <circle cx={lx} cy={ly} r={1.3} fill="#fff" />
          </g>
        ) : null}
        {prog > 0.66 ? <Check cx={cx} cy={cy} r={9} k={easeOutBack(sub(prog, 0.66, 0.8))} draw={sub(prog, 0.7, 0.85)} /> : null}
      </g>
    );
  }
  return (
    <svg viewBox="0 0 100 100" style={{ width: "100%", height: "100%", overflow: "visible" }}>
      <g opacity={dr.fill}>
        <circle cx={cx} cy={cy} r={R + 3.5} fill={ART.capsule} />
        <circle cx={cx} cy={cy} r={R} fill={mix(ART.wall, "#ffffff", 0.55)} />
        {body}
        <circle cx={cx} cy={cy} r={R + 3.5} fill="none" stroke={mix(ART.capsule, ART.ink, 0.3)} strokeWidth={0.8} />
      </g>
      {dr.line > 0 ? (
        <circle cx={cx} cy={cy} r={R + 3.5} fill="none" stroke={mix(ART.capsule, ART.ink, 0.3)} strokeWidth={1.1} pathLength={1}
          strokeDasharray={1} strokeDashoffset={1 - dr.line} transform={`rotate(-90 ${cx} ${cy})`} opacity={1 - 0.6 * dr.line * dr.line} />
      ) : null}
      {lab.capsule && tIn > 0.5 ? (
        <text x={cx} y={cy + R + 10} fontSize={4.4} fontFamily={FONT_HEAD} fontWeight={700} fill={ART.ink} textAnchor="middle">
          {lab.capsule}
        </text>
      ) : null}
    </svg>
  );
};

export const Morcellation: React.FC<{ params: P; uid: string; labIcon?: string; labAccent?: string }> = ({ params, uid, labIcon, labAccent }) => {
  const { progress: prog, ts } = useScene();
  const lab = params.labels ?? {};
  const cx = 40;
  const cy = 40;
  const tipY = 52;
  const chunks: [number, number, number][] = [[-16, 34, 6.5], [14, 30, 7], [-6, 24, 5], [20, 44, 5.5], [-20, 46, 5], [6, 38, 4.5]];
  const mw = params.mince_window ?? [0.12, 0.75];
  const m0 = Number(mw[0]);
  const m1 = Number(mw[1]);
  const step = (m1 - m0 - 0.12) / Math.max(1, chunks.length - 1);
  const labAt = Number(params.lab_at ?? 0.58);
  const tl = easeOutBack(sub(prog, labAt, labAt + 0.14));
  const dr = useDraw();
  return (
    <div style={{ position: "relative", width: "100%", height: "100%" }}>
    <svg viewBox="0 0 100 100" style={{ width: "100%", height: "100%", overflow: "visible" }}>
      <Glow cx={cx} cy={cy + 4} r={40} col={T.primary} />
      <g opacity={dr.fill}>
      <rect x={cx - 4.5} y={62} width={9} height={34} rx={3} fill={ART.wall} stroke={ART.wallDark} strokeWidth={0.6} />
      <BladderWithFluid cx={cx} cy={cy} rx={32} ry={26} level={0.85} ts={ts} fluid="#fdecc8" id={`mc-${uid}`} />
      <rect x={cx - 2.6} y={52} width={5.2} height={45} rx={1.6} fill={ART.metal} stroke={ART.metalDark} strokeWidth={0.5} />
      <rect x={cx - 3.4} y={tipY - 2} width={6.8} height={5} rx={1.2} fill={ART.metalDark} />
      {[0, 1, 2].map((i) => {
        const a = ts * 9 + (i * 2 * Math.PI) / 3;
        return <line key={i} x1={cx} y1={tipY} x2={cx + 3.2 * Math.cos(a)} y2={tipY + 1.6 * Math.sin(a)} stroke="#fff" strokeWidth={0.6} />;
      })}
      {chunks.map(([dx, y, r], i) => {
        const s0 = m0 + i * step;
        const k = easeInOutCubic(sub(prog, s0, s0 + 0.12));
        if (k >= 0.999) return null;
        const bx = cx + dx + 1.2 * Math.sin(ts * 0.9 + i);
        const by = y + 1.0 * Math.cos(ts * 0.8 + i * 1.7);
        const x = bx + (cx - bx) * k;
        const yy = by + (tipY - 1 - by) * k;
        const rr = r * (1 - 0.85 * k);
        return (
          <g key={i}>
            <path d={toPath(blob(x, yy, rr, rr * 0.82, 0.14, i * 1.3 + ts * 0.4, 14))} fill={ART.prostate} stroke={ART.prostateLine} strokeWidth={0.4} />
            {k > 0.05 && k < 0.95
              ? [0, 1, 2].map((j) => {
                  const q = (k + j * 0.12) % 1;
                  return <circle key={j} cx={cx + (x - cx) * (1 - q)} cy={yy + (tipY - yy) * q} r={0.6} fill={ART.prostateLine} />;
                })
              : null}
          </g>
        );
      })}
      {prog > m0 && prog < m1 + 0.06
        ? [0, 1, 2, 3, 4].map((j) => <circle key={j} cx={cx} cy={56 + ((ts * 1.2 + j / 5) % 1) * 38} r={0.75} fill={ART.prostate} />)
        : null}
      </g>
      <Outline d={toPath(bladderShape(cx, cy, 32, 26, 32 * 0.34))} k={dr.line} col={ART.wallDark} w={1.1} />
      <Outline d={rectPath(cx - 2.6, 52, 5.2, 45)} k={dr.line} col={ART.metalDark} />
      <Label x={cx + 24} y={30} tx={76} ty={16} text={String(lab.tissue ?? "")} col={T.gold} t={sub(prog, 0.1, 0.3)} />
      <Label x={cx + 2.6} y={70} tx={76} ty={62} text={String(lab.tool ?? "")} col={T.primary} t={sub(prog, 0.18, 0.38)} />
      {tl > 0.8 && lab.lab ? (
        <text x={84} y={99} fontSize={4} fontFamily={FONT_HEAD} fontWeight={700} fill={ART.ink} textAnchor="middle">
          {lab.lab}
        </text>
      ) : null}
    </svg>
    {labIcon ? (
      <MedIcon
        name={labIcon}
        accent={labAccent ?? T.success}
        style={{ position: "absolute", left: "71%", top: "69%", width: "26%", height: "26%", scale: String(Math.max(0, tl)), opacity: tl > 0.01 ? 1 : 0 }}
      />
    ) : null}
    </div>
  );
};

export const HERO_ART: Record<string, React.FC<{ params: P; uid: string; labIcon?: string; labAccent?: string }>> = {
  anatomy: Anatomy,
  prostate_section: ProstateSection,
  morcellation: Morcellation,
};

export const HeroArt: React.FC<{ params: P; uid: string }> = ({ params, uid }) => {
  const C = HERO_ART[String(params.name)];
  if (!C) throw new Error(`MedKit: no hero art '${params.name}'. Add it to studio/src/medkit/art/heroes.tsx`);
  return <C params={params} uid={uid} labIcon={params.lab_icon} labAccent={params.lab_accent} />;
};
