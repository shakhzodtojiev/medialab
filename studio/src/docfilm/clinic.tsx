/**
 * Clinic objects: short, situational mentions of the clinic inside a film.
 * clinicCall: big logo + clinic name + phone (data only from medkit/brand.ts)
 * clinicTeam: experienced doctors in white coats + chips (p.items)
 * clinicCare: "everything in one place": clinic in the centre, services around it (p.items, p.banner)
 */
import React from "react";
import { Img, staticFile } from "remotion";
import { CLINIC } from "../medkit/brand";
import { clamp, usePopAt, useShot, useSpan } from "./kit";
import { H, Obj, Svg, T, W } from "./objects";
import { F, headFont, look } from "./theme";
import { ICON } from "./care";
import { useLogo, useTx } from "./script";


/** Logo disc with a gold rim and a slow light sweep. */
const LogoDisc: React.FC<{ size: number; pop: number; ts: number }> = ({ size, pop, ts }) => {
  const logo = useLogo();
  const g = ((ts * 0.35) % 1) * 2.4 - 1.2;
  return (
    <div style={{ width: size, height: size, position: "relative", scale: String(0.6 + 0.4 * pop), opacity: clamp(pop * 1.4), rotate: `${(1 - pop) * -25}deg` }}>
      <div style={{ position: "absolute", inset: -size * 0.09, borderRadius: "50%", background: "radial-gradient(closest-side, rgba(255,200,70,0.55), transparent)" }} />
      <div style={{ position: "absolute", inset: -8, borderRadius: "50%", background: "linear-gradient(160deg,#ffe27a,#c98a00 55%,#8a5a00)", boxShadow: "0 18px 40px rgba(0,0,0,0.35)" }} />
      <div style={{ position: "absolute", inset: 0, borderRadius: "50%", overflow: "hidden" }}>
        <Img src={staticFile(logo)} style={{ width: "100%", height: "100%" }} />
        <div style={{ position: "absolute", inset: 0, mixBlendMode: "screen", background: `linear-gradient(115deg, transparent ${42 + g * 50}%, rgba(255,255,255,0.8) ${50 + g * 50}%, transparent ${58 + g * 50}%)` }} />
      </div>
    </div>
  );
};

const PhoneIcon: React.FC<{ size: number; c: string; shake: number }> = ({ size, c, shake }) => (
  <svg width={size} height={size} viewBox="0 0 24 24" style={{ rotate: `${shake}deg` }}>
    <path fill={c} d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2a1 1 0 0 1 1-.25 11.4 11.4 0 0 0 3.6.57 1 1 0 0 1 1 1V20a1 1 0 0 1-1 1A17 17 0 0 1 3 4a1 1 0 0 1 1-1h3.5a1 1 0 0 1 1 1c0 1.25.2 2.45.57 3.57a1 1 0 0 1-.25 1z" />
  </svg>
);

const ClinicCall: Obj = ({ p }) => {
  const { P, m, ts } = useShot();
  const span = useSpan();
  const pop = usePopAt(0.02, 16);
  const phone: string = p.phone ?? CLINIC.phone;
  const shown = Math.round(phone.length * span(0.3, 0.55));
  const ring = span(0.3, 1) > 0 && span(0.3, 1) < 1 ? Math.sin(ts * 38) * 14 * (Math.sin(ts * 3) > 0.3 ? 1 : 0) : 0;
  const tx = useTx();
  const name: string[] = (p.name ?? ["ЯНГИ ЗАМОН", "УРОЛОГИЯ ТИББИЁТ МАРКАЗИ"]).map(tx);
  return (
    <div style={{ position: "relative", width: W, height: H, display: "flex", alignItems: "center", justifyContent: "center", gap: 80 }}>
      <LogoDisc size={400} pop={clamp(pop)} ts={ts} />
      <div style={{ display: "flex", flexDirection: "column", gap: 18 }}>
        <div style={{ fontFamily: headFont(m), fontWeight: 900, fontSize: 92, color: P.ink, letterSpacing: 3, lineHeight: 1, opacity: span(0.1, 0.22), translate: `0 ${(1 - span(0.1, 0.22)) * 24}px` }}>{name[0]}</div>
        <div style={{ fontFamily: F.head, fontWeight: 800, fontSize: 38, color: P.muted, letterSpacing: 3, opacity: span(0.16, 0.28) }}>{name[1]}</div>
        <div style={{ marginTop: 26, display: "flex", alignItems: "center", gap: 24, padding: "22px 40px 22px 30px", borderRadius: 26,
          background: look().name === "golden" ? "linear-gradient(180deg,#ffe27a,#ffc94a 45%,#e39a12)" : look().chip, boxShadow: `0 0 40px ${P.glow}, 0 14px 30px rgba(0,0,0,0.3)`,
          opacity: span(0.24, 0.32), scale: String(0.9 + 0.1 * span(0.24, 0.34)) }}>
          <div style={{ width: 86, height: 86, borderRadius: "50%", background: look().chipInk, display: "flex", alignItems: "center", justifyContent: "center" }}>
            <PhoneIcon size={52} c={look().name === "golden" ? "#ffc94a" : P.accent} shake={ring} />
          </div>
          <div style={{ fontFamily: F.head, fontWeight: 900, fontSize: 76, color: look().chipInk, letterSpacing: 2, minWidth: 640, whiteSpace: "nowrap" }}>
            {phone.slice(0, shown)}
            <span style={{ opacity: 0 }}>{phone.slice(shown)}</span>
          </div>
        </div>
        {p.sub ? <div style={{ marginTop: 12, fontFamily: F.head, fontWeight: 800, fontSize: 36, color: P.accent, letterSpacing: 2, opacity: span(0.55, 0.65) }}>{p.sub}</div> : null}
      </div>
    </div>
  );
};

/** Doctor in a white coat with a stethoscope (front view), feet at (x, y). */
export const Doc: React.FC<{ x: number; y: number; s: number; skin: string; hair: string; o: number; lift: number }> = ({ x, y, s, skin, hair, o, lift }) => (
  <g transform={`translate(${x} ${y - lift}) scale(${s})`} opacity={o}>
    <ellipse cx={0} cy={6} rx={70} ry={12} fill="rgba(0,0,0,0.18)" />
    <path d="M -30 -10 L -26 -150 L 26 -150 L 30 -10 Z" fill="#2e3a55" />
    <path d="M -78 -150 Q -80 -300 -40 -330 L 40 -330 Q 80 -300 78 -150 Z" fill="#ffffff" stroke="#d8dde6" strokeWidth={4} />
    <path d="M -22 -330 L 0 -270 L 22 -330 Z" fill="#7fb3e6" />
    <path d="M 0 -270 L 0 -160" stroke="#d8dde6" strokeWidth={4} />
    <path d="M -24 -322 Q -40 -250 -14 -230 Q 10 -220 18 -250" fill="none" stroke="#2b2b2b" strokeWidth={6} />
    <circle cx={18} cy={-252} r={10} fill="#c9cdd4" stroke="#2b2b2b" strokeWidth={4} />
    <rect x={30} y={-300} width={30} height={20} rx={4} fill="#ffc94a" />
    <path d="M -78 -300 Q -100 -230 -86 -170" fill="none" stroke="#ffffff" strokeWidth={30} strokeLinecap="round" />
    <path d="M 78 -300 Q 100 -230 86 -170" fill="none" stroke="#ffffff" strokeWidth={30} strokeLinecap="round" />
    <circle cx={-86} cy={-160} r={14} fill={skin} />
    <circle cx={86} cy={-160} r={14} fill={skin} />
    <rect x={-14} y={-352} width={28} height={26} fill={skin} />
    <circle cx={0} cy={-392} r={46} fill={skin} />
    <path d="M -46 -398 Q -44 -446 0 -446 Q 44 -446 46 -398 Q 30 -424 0 -424 Q -30 -424 -46 -398 Z" fill={hair} />
    <circle cx={-16} cy={-392} r={5} fill="#2b2118" />
    <circle cx={16} cy={-392} r={5} fill="#2b2118" />
    <path d="M -14 -370 Q 0 -360 14 -370" fill="none" stroke="#8a4a3a" strokeWidth={4} strokeLinecap="round" />
  </g>
);

const ClinicTeam: Obj = ({ p }) => {
  const { P, m, ts } = useShot();
  const span = useSpan();
  const items: string[] = p.items ?? ["ТАЖРИБАЛИ УРОЛОГЛАР", "ЗАМОНАВИЙ ЛАЗЕР УСКУНАСИ"];
  const docs = [
    { x: 530, s: 1.14, skin: "#e9b48f", hair: "#8d8d8d" },
    { x: 800, s: 1.27, skin: "#e2a77f", hair: "#3a2a1e" },
    { x: 1070, s: 1.14, skin: "#eab995", hair: "#5a4a3a" },
  ];
  return (
    <Svg>
      <circle cx={800} cy={320} r={320} fill={P.faint} opacity={span(0, 0.15)} />
      {docs.map((d, i) => {
        const t = span(0.04 + i * 0.07, 0.2 + i * 0.07);
        return <Doc key={i} x={d.x} y={585} s={d.s} skin={d.skin} hair={d.hair} o={t} lift={(1 - t) * -30 + Math.sin(ts * 1.4 + i) * 2} />;
      })}
      {items.map((it, i) => {
        const t = span(0.35 + i * 0.15, 0.48 + i * 0.15);
        const y = 668;
        const x = items.length === 1 ? 800 : i === 0 ? 470 : 1130;
        return (
          <g key={it} opacity={t} transform={`translate(0 ${(1 - t) * 20})`}>
            <rect x={x - 300} y={y - 44} width={600} height={74} rx={37} fill={P.card} stroke={P.shine} strokeWidth={5} />
            <circle cx={x - 258} cy={y - 7} r={22} fill={P.green} />
            <path d={`M ${x - 270} ${y - 8} l 9 9 l 16 -18`} fill="none" stroke="#fff" strokeWidth={6} strokeLinecap="round" strokeLinejoin="round" />
            <T x={x + 18} y={y + 6} s={34} c={P.ink} f={headFont(m)} w={900}>{it}</T>
          </g>
        );
      })}
    </Svg>
  );
};

const ClinicCare: Obj = ({ p }) => {
  const { P, m, ts } = useShot();
  const span = useSpan();
  const pop = usePopAt(0.02, 14);
  const items: { icon: string; label: string }[] = p.items ?? [
    { icon: "scan", label: "ТЕКШИРУВ" }, { icon: "lab", label: "ТАҲЛИЛЛАР" }, { icon: "laser", label: "ОПЕРАЦИЯ" },
    { icon: "bed", label: "ПАЛАТА" }, { icon: "care", label: "ПАРВАРИШ" },
  ];
  const cx = 800, cy = 300, R = 262;
  const n = items.length;
  return (
    <div style={{ position: "relative", width: W, height: H }}>
      <Svg>
        {items.map((_, i) => {
          const a = -Math.PI / 2 + (i * 2 * Math.PI) / n;
          const t = span(0.14 + i * 0.08, 0.26 + i * 0.08);
          return <line key={i} x1={cx} y1={cy} x2={cx + Math.cos(a) * R * t} y2={cy + Math.sin(a) * R * t} stroke={P.shine} strokeWidth={5} opacity={0.8} />;
        })}
        {items.map((it, i) => {
          const a = -Math.PI / 2 + (i * 2 * Math.PI) / n;
          const x = cx + Math.cos(a) * R, y = cy + Math.sin(a) * R;
          const t = span(0.2 + i * 0.08, 0.3 + i * 0.08);
          return (
            <g key={it.label} opacity={t} transform={`translate(${x} ${y + Math.sin(ts * 1.6 + i) * 3}) scale(${0.7 + 0.3 * t})`}>
              <circle r={80} fill={P.card} stroke={P.shine} strokeWidth={6} />
              <g transform="translate(0 -4) scale(1.3)">{(ICON[it.icon] ?? ICON.care)(P.accent)}</g>
              <T x={0} y={124} s={34} c={P.ink} f={headFont(m)} w={900}>{it.label}</T>
            </g>
          );
        })}
        {p.banner !== null ? (
          <g opacity={span(0.7, 0.8)}>
            <T x={800} y={706} s={48} c={P.accent} f={headFont(m)} w={900} ls={3}>{p.banner ?? "ҲАММАСИ БИР ЖОЙДА"}</T>
          </g>
        ) : null}
      </Svg>
      <div style={{ position: "absolute", left: cx - 120, top: cy - 120 }}>
        <LogoDisc size={240} pop={clamp(pop)} ts={ts} />
      </div>
    </div>
  );
};

export const CLINIC_OBJECTS: Record<string, Obj> = {
  clinicCall: ClinicCall,
  clinicTeam: ClinicTeam,
  clinicCare: ClinicCare,
};
