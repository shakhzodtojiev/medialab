/**
 * Kidney-stone film: people (2026-12-19). Kidney stones strike women and men, young and middle-aged, slim and heavy,
 * so this file has its own cast instead of the prostate films' elderly man.
 *
 * Human     – flat illustrated person: gender, age, build, skin, hair or headscarf, top colour, mood, pose, white coat
 * colic     – night room, a person bent over with a hand on the flank, pain pulsing, bedside clock
 * crowd     – eleven different people in a row, one lights up gold with a stone badge ("1 in 11")
 * menWomen  – a man and a woman with their lifetime shares counting up
 * heat      – sun, thermometer rising to 30 °C, a person wiping sweat, "+40%" counting up
 * consult   – patient and urologist at a desk, ultrasound screen with the stone, question and answer bubbles
 * redFlags  – a person with three red call-outs (no urine, severe pain, fever)
 * spinal    – patient lying calm on the table, spine drawn in, the lower body numb (soft blue), chip
 */
import React from "react";
import { useShot, useSpan, usePopAt } from "./kit";
import { Tx } from "./script";
import { Obj, Svg, T, Text3D, dec } from "./objects";
import { Stone } from "./stone";
import { headFont, pal, onInk } from "./theme";

/* ------------------------------------------------------------------ the cast */

export type Who = {
  g: "m" | "f"; age: "young" | "mid" | "old"; build: "slim" | "avg" | "heavy"; skin: number; top: string;
  hair?: string; scarf?: string; beard?: boolean; glasses?: boolean;
};

const SKINS = ["#f3cba8", "#e3ad86", "#c98c62", "#9f6a46"];
const PANTS = "#2c3442";

/** Named presets so shots.json can say `"who": "aziza"`. Names never appear on screen. */
export const CAST: Record<string, Who> = {
  aziza: { g: "f", age: "young", build: "slim", skin: 0, top: "#e0715a", hair: "#3a2418" },
  malika: { g: "f", age: "mid", build: "avg", skin: 1, top: "#8a4f7d", scarf: "#d8b45a" },
  rano: { g: "f", age: "old", build: "heavy", skin: 2, top: "#4f9a6a", scarf: "#efe6d4" },
  dilnoza: { g: "f", age: "young", build: "avg", skin: 2, top: "#2f8f9d", hair: "#1d130c" },
  javlon: { g: "m", age: "young", build: "slim", skin: 1, top: "#2f8f9d", hair: "#1d130c" },
  bahrom: { g: "m", age: "mid", build: "heavy", skin: 2, top: "#3a4f7a", hair: "#2a1d14", beard: true },
  said: { g: "m", age: "old", build: "avg", skin: 1, top: "#d9a441", hair: "#d6d2ca", glasses: true },
  timur: { g: "m", age: "mid", build: "avg", skin: 3, top: "#c0573f", hair: "#1d130c" },
  doctor: { g: "m", age: "mid", build: "avg", skin: 1, top: "#5d8fb8", hair: "#2a1d14" },
  doctorF: { g: "f", age: "mid", build: "slim", skin: 0, top: "#5d8fb8", scarf: "#ffffff" },
};
export const who = (x: string | Who | undefined, fallback = "malika"): Who => (typeof x === "object" && x ? x : CAST[(x as string) ?? fallback] ?? CAST[fallback]);

type Pose = "stand" | "flank" | "wipe" | "drink" | "wave";
type Mood = "ok" | "smile" | "pain" | "worry";

/** A person, feet at (x, y), about 300·s px tall. */
export const Human: React.FC<{ x: number; y: number; s?: number; w: Who; pose?: Pose; mood?: Mood; coat?: boolean; o?: number; flip?: boolean; ph?: number; glow?: string }> = ({ x, y, s = 1, w, pose = "stand", mood = "ok", coat, o = 1, flip, ph = 0, glow }) => {
  const skin = SKINS[w.skin % SKINS.length];
  const shade = "rgba(0,0,0,0.16)";
  const sh = w.build === "slim" ? 37 : w.build === "heavy" ? 49 : 43;
  const wa = w.build === "slim" ? 27 : w.build === "heavy" ? 50 : 33;
  const old = w.age === "old";
  const lean = pose === "flank" ? -8 + 1.5 * Math.sin(ph * 5) : 0;
  const bob = pose === "wave" ? Math.sin(ph * 6) * 10 : 0;
  const top = coat ? "#fbfbf8" : w.top;
  const hipY = -128;
  // torso: shoulders -> waist (heavy: belly bulge)
  const torso = `M ${-sh} -206 Q ${-sh} -226 ${-sh + 16} -226 L ${sh - 16} -226 Q ${sh} -226 ${sh} -206 Q ${wa + (w.build === "heavy" ? 16 : 4)} -165 ${wa} ${hipY} L ${-wa} ${hipY} Q ${-wa - (w.build === "heavy" ? 16 : 4)} -165 ${-sh} -206 Z`;
  const dressBottom = -58;
  const dress = `M ${-sh} -206 Q ${-sh} -226 ${-sh + 16} -226 L ${sh - 16} -226 Q ${sh} -226 ${sh} -206 L ${wa + 22} ${dressBottom} Q 0 ${dressBottom + 8} ${-wa - 22} ${dressBottom} Z`;
  const coatPath = `M ${-sh - 2} -206 Q ${-sh - 2} -228 ${-sh + 14} -228 L ${sh - 14} -228 Q ${sh + 2} -228 ${sh + 2} -206 L ${wa + 16} -66 L ${-wa - 16} -66 Z`;
  // arms: [shoulder, control, hand]
  const L = { s: [-sh + 6, -214], c: [-sh - 12, -170], h: [-sh - 6, -120] };
  let R = { s: [sh - 6, -214], c: [sh + 12, -170], h: [sh + 6, -120] };
  if (pose === "flank") R = { s: [sh - 6, -214], c: [sh + 30, -178], h: [wa + 8, -150] };
  if (pose === "wipe") R = { s: [sh - 6, -214], c: [sh + 40, -250], h: [14, -286] };
  if (pose === "drink") R = { s: [sh - 6, -214], c: [sh + 34, -200], h: [20, -244] };
  if (pose === "wave") R = { s: [sh - 6, -214], c: [sh + 40, -250], h: [sh + 30, -300 + bob] };
  const arm = (a: typeof L, k: string) => (
    <g key={k}>
      <path d={`M ${a.s[0]} ${a.s[1]} Q ${a.c[0]} ${a.c[1]} ${a.h[0]} ${a.h[1]}`} fill="none" stroke={top} strokeWidth={17} strokeLinecap="round" />
      <path d={`M ${a.s[0]} ${a.s[1]} Q ${a.c[0]} ${a.c[1]} ${a.h[0]} ${a.h[1]}`} fill="none" stroke={shade} strokeWidth={17} strokeLinecap="round" strokeDasharray="0 1000" />
      <circle cx={a.h[0]} cy={a.h[1]} r={9} fill={skin} />
    </g>
  );
  const hairC = w.hair ?? (old ? "#d6d2ca" : "#2a1d14");
  const eyeY = -258;
  const face = (
    <g>
      {mood === "pain" ? (
        <g stroke="#2a1a10" strokeWidth={3} strokeLinecap="round" fill="none">
          <path d={`M -14 ${eyeY - 1} L -5 ${eyeY + 2}`} />
          <path d={`M 14 ${eyeY - 1} L 5 ${eyeY + 2}`} />
          <path d={`M -15 ${eyeY - 11} L -5 ${eyeY - 7}`} />
          <path d={`M 15 ${eyeY - 11} L 5 ${eyeY - 7}`} />
          <path d={`M -8 ${eyeY + 20} Q -4 ${eyeY + 14} 0 ${eyeY + 18} Q 4 ${eyeY + 14} 8 ${eyeY + 20}`} />
        </g>
      ) : (
        <g>
          <circle cx={-9} cy={eyeY} r={3} fill="#2a1a10" />
          <circle cx={9} cy={eyeY} r={3} fill="#2a1a10" />
          <path d={mood === "worry" ? `M -15 ${eyeY - 8} L -5 ${eyeY - 11} M 15 ${eyeY - 8} L 5 ${eyeY - 11}` : `M -15 ${eyeY - 10} Q -9 ${eyeY - 13} -4 ${eyeY - 10} M 15 ${eyeY - 10} Q 9 ${eyeY - 13} 4 ${eyeY - 10}`} stroke="#2a1a10" strokeWidth={2.5} fill="none" strokeLinecap="round" />
          <path d={mood === "smile" ? `M -10 ${eyeY + 13} Q 0 ${eyeY + 24} 10 ${eyeY + 13}` : mood === "worry" ? `M -7 ${eyeY + 18} Q 0 ${eyeY + 14} 7 ${eyeY + 18}` : `M -7 ${eyeY + 15} Q 0 ${eyeY + 20} 7 ${eyeY + 15}`} stroke="#8a3b2a" strokeWidth={3} fill="none" strokeLinecap="round" />
        </g>
      )}
      <circle cx={-15} cy={eyeY + 10} r={5} fill="#ff8a7a" opacity={0.35} />
      <circle cx={15} cy={eyeY + 10} r={5} fill="#ff8a7a" opacity={0.35} />
      {w.glasses ? (
        <g fill="none" stroke="#3a3a3a" strokeWidth={2.5}>
          <circle cx={-10} cy={eyeY} r={8} />
          <circle cx={10} cy={eyeY} r={8} />
          <path d={`M -2 ${eyeY} L 2 ${eyeY}`} />
        </g>
      ) : null}
      {old ? <path d={`M -10 ${eyeY - 20} Q 0 ${eyeY - 23} 10 ${eyeY - 20}`} stroke="rgba(90,50,30,0.35)" strokeWidth={2} fill="none" /> : null}
      {mood === "pain" ? <path d={`M 26 ${eyeY - 14} Q 31 ${eyeY - 4} 26 ${eyeY - 1} Q 21 ${eyeY - 4} 26 ${eyeY - 14} Z`} fill="#6fd0ff" opacity={0.85 * (0.6 + 0.4 * Math.sin(ph * 4))} /> : null}
    </g>
  );
  const head = (
    <g>
      {w.g === "f" && !w.scarf ? <path d={`M -31 -258 Q -36 -302 0 -296 Q 36 -302 31 -258 L 34 -214 Q 0 -204 -34 -214 Z`} fill={hairC} /> : null}
      <rect x={-9} y={-240} width={18} height={18} fill={skin} />
      <ellipse cx={0} cy={-258} rx={26} ry={29} fill={skin} />
      {w.scarf ? (
        <g>
          <path d={`M -34 -252 Q -38 -304 0 -302 Q 38 -304 34 -252 L 40 -214 Q 0 -202 -40 -214 Z`} fill={w.scarf} />
          <path d={`M -34 -252 Q -38 -304 0 -302 Q 38 -304 34 -252 L 40 -214 Q 0 -202 -40 -214 Z`} fill="none" stroke={shade} strokeWidth={3} />
          <ellipse cx={0} cy={-256} rx={20} ry={24} fill={skin} />
        </g>
      ) : w.g === "f" ? (
        <path d={`M -27 -262 Q -22 -294 4 -290 Q 26 -288 27 -262 Q 14 -280 -4 -276 Q -18 -274 -27 -262 Z`} fill={hairC} />
      ) : (
        <path d={old ? `M -27 -258 Q -28 -280 -14 -284 L -10 -276 Q -22 -272 -27 -258 Z M 27 -258 Q 28 -280 14 -284 L 10 -276 Q 22 -272 27 -258 Z` : `M -27 -260 Q -28 -292 0 -292 Q 28 -292 27 -260 Q 16 -278 0 -277 Q -16 -278 -27 -260 Z`} fill={hairC} />
      )}
      {w.beard ? <path d={`M -22 -250 Q -20 -222 0 -220 Q 20 -222 22 -250 Q 12 -238 0 -238 Q -12 -238 -22 -250 Z`} fill={hairC} opacity={0.9} /> : null}
      {face}
    </g>
  );
  const legs = (
    <g>
      <path d={`M ${-wa + 4} ${hipY} L -4 ${hipY} L -8 -6 L -26 -6 Z`} fill={PANTS} />
      <path d={`M ${wa - 4} ${hipY} L 4 ${hipY} L 8 -6 L 26 -6 Z`} fill={PANTS} />
      <ellipse cx={-20} cy={-3} rx={17} ry={7} fill="#1a1a1a" />
      <ellipse cx={20} cy={-3} rx={17} ry={7} fill="#1a1a1a" />
    </g>
  );
  return (
    <g transform={`translate(${x} ${y}) scale(${flip ? -s : s} ${s})`} opacity={o}>
      {glow ? <ellipse cx={0} cy={-150} rx={sh + 60} ry={190} fill={glow} opacity={0.22} /> : null}
      <ellipse cx={0} cy={0} rx={sh + 14} ry={9} fill="rgba(0,0,0,0.18)" />
      {legs}
      <g transform={`rotate(${lean} 0 ${hipY})`}>
        {arm(L, "l")}
        {w.g === "f" ? <path d={dress} fill={top} /> : <path d={torso} fill={top} />}
        {coat ? (
          <g>
            <path d={coatPath} fill="#fbfbf8" stroke="#d9d6cf" strokeWidth={2} />
            <path d={`M -12 -226 L 0 -180 L 12 -226`} fill={w.top} />
            <path d="M 0 -180 L 0 -70" stroke="#d9d6cf" strokeWidth={2} />
            <path d={`M -16 -222 Q -26 -170 -6 -160 Q 6 -156 8 -168`} fill="none" stroke="#3b4a5a" strokeWidth={4} />
            <circle cx={8} cy={-170} r={6} fill="#8a96a3" />
          </g>
        ) : null}
        {w.g === "m" && !coat ? <path d={`M -10 -226 L 0 -212 L 10 -226`} fill="none" stroke={shade} strokeWidth={3} /> : null}
        {head}
        {arm(R, "r")}
        {pose === "drink" ? (
          <g transform="translate(26 -262)">
            <path d="M -10 0 L 10 0 L 8 34 L -8 34 Z" fill="rgba(140,210,255,0.55)" stroke="#e8f6ff" strokeWidth={2.5} />
            <path d="M -8 12 L 8 12 L 7 32 L -7 32 Z" fill="#4cc3ff" opacity={0.8} />
          </g>
        ) : null}
      </g>
    </g>
  );
};

/* ------------------------------------------------------------------ helpers */

const Chip: React.FC<{ x: number; y: number; text: string; tone?: string; w?: number; o?: number; s?: number }> = ({ x, y, text, tone, w, o = 1, s = 28 }) => {
  const { P, m } = useShot();
  const width = w ?? Math.max(220, text.length * s * 0.68 + 70);
  const fill = tone === "red" ? P.red : tone === "green" ? P.green : "#111";
  return (
    <g opacity={o} transform={`translate(${x} ${y})`}>
      <rect x={-width / 2} y={-s * 1.1} width={width} height={s * 2.1} rx={s * 1.05} fill={fill} stroke={P.shine} strokeWidth={tone ? 0 : 4} />
      <T x={0} y={s * 0.32} s={s} c={onInk(fill)} f={headFont(m)} w={900} ls={2}>{text}</T>
    </g>
  );
};

const Lines: React.FC<{ x: number; y: number; text: string; s: number; c: string; lh?: number; a?: "start" | "middle" | "end"; w?: number }> = ({ x, y, text, s, c, lh = 1.18, a = "middle", w = 800 }) => {
  const { m } = useShot();
  return (
    <>
      {text.split("|").map((ln, i) => (
        <T key={i} x={x} y={y + i * s * lh} s={s} c={c} a={a} w={w} f={headFont(m)}>{ln}</T>
      ))}
    </>
  );
};

/** Clip everything below the stage floor (people stand on y = 700 and lower). */
const Floor: React.FC<{ id: string; children: React.ReactNode }> = ({ id, children }) => (
  <g>
    <defs>
      <clipPath id={id}><rect x={-200} y={-200} width={2000} height={900} /></clipPath>
    </defs>
    <g clipPath={`url(#${id})`}>{children}</g>
  </g>
);

/* ------------------------------------------------------------------ colic */

/** p.who (cast name), p.time ("03:00"), p.chips[], p.layer: "bg" = the room only, "fg" = the person and the pain only
 *  (cover pop-out), default both */
const Colic: Obj = ({ p }) => {
  const { P, m, ts } = useShot();
  const span = useSpan();
  const inT = span(0, 0.15);
  const w = who(p.who, "aziza");
  const pulse = 0.5 + 0.5 * Math.sin(ts * 5);
  const s = 1.55;
  const px = 720, py = 690;
  const flank = { x: px + (w.build === "heavy" ? 58 : 40) * s, y: py - 150 * s };
  const chips: string[] = p.chips ?? [];
  const room = p.layer !== "fg";
  const person = p.layer !== "bg";
  return (
    <Svg>
      <g opacity={inT}>
        {room && (<>
        {/* night window */}
        <g transform="translate(250 110)">
          <rect x={-150} y={-90} width={300} height={260} rx={16} fill={m < 0.5 ? "#0d1830" : "#1d2c4f"} stroke={P.shine} strokeWidth={6} />
          <path d="M 0 -90 L 0 170 M -150 40 L 150 40" stroke={P.shine} strokeWidth={5} />
          <circle cx={70} cy={-30} r={34} fill="#fff4cf" />
          <circle cx={84} cy={-40} r={30} fill={m < 0.5 ? "#0d1830" : "#1d2c4f"} />
          {[[-90, -40], [-40, -60], [-100, 100], [40, 110], [100, 80]].map(([sx, sy], i) => (
            <circle key={i} cx={sx} cy={sy} r={3 + (i % 2)} fill="#fff4cf" opacity={0.5 + 0.5 * Math.sin(ts * 2 + i)} />
          ))}
        </g>
        {/* bed with a pushed-back blanket */}
        <g transform="translate(1250 560)">
          <rect x={-230} y={-40} width={460} height={70} rx={14} fill={m < 0.5 ? "#3a2f22" : "#d8c3a0"} />
          <rect x={-230} y={-130} width={40} height={160} rx={10} fill={m < 0.5 ? "#4a3b2a" : "#bfa57a"} />
          <rect x={-180} y={-70} width={120} height={40} rx={18} fill="#f4efe6" />
          <path d="M -40 -46 Q 60 -88 220 -50 L 220 -20 L -40 -20 Z" fill={m < 0.5 ? "#41658c" : "#7fa6cf"} />
        </g>
        {/* bedside clock */}
        <g transform="translate(1040 470)">
          <rect x={-70} y={-38} width={140} height={62} rx={12} fill="#0b0b0b" stroke={P.shine} strokeWidth={3} />
          <text x={0} y={8} textAnchor="middle" fontSize={36} fontFamily="monospace" fontWeight={800} fill="#ff4d5e" opacity={0.75 + 0.25 * pulse}>{p.time ?? "03:00"}</text>
        </g>
        </>)}
        {person && (<>
        {/* the person and the pain */}
        <circle cx={flank.x} cy={flank.y} r={70 + 14 * pulse} fill={P.red} opacity={0.18 + 0.12 * pulse} />
        <circle cx={flank.x} cy={flank.y} r={38 + 8 * pulse} fill={P.red} opacity={0.28 + 0.15 * pulse} />
        <Human x={px} y={py} s={s} w={w} pose="flank" mood="pain" ph={ts} />
        {[0, 1, 2].map((i) => {
          const ph = (ts * 0.9 + i / 3) % 1;
          return <path key={i} d={`M ${flank.x + 50 + ph * 60} ${flank.y - 40 - ph * 30} q 16 20 0 40 q -16 20 0 40`} fill="none" stroke={P.red} strokeWidth={6} strokeLinecap="round" opacity={(1 - ph) * span(0.15, 0.3)} />;
        })}
        </>)}
        {room && chips.map((c, i) => <Chip key={i} x={1250} y={250 + i * 84} text={c} tone="red" o={span(0.35 + i * 0.15, 0.5 + i * 0.15)} />)}
      </g>
    </Svg>
  );
};

/* ------------------------------------------------------------------ crowd */

const MIX: Who[] = [
  CAST.javlon, CAST.malika, CAST.said, CAST.dilnoza, CAST.bahrom, CAST.aziza, CAST.timur, CAST.rano,
  { g: "m", age: "young", build: "avg", skin: 0, top: "#6b5fb5", hair: "#3a2418" },
  { g: "f", age: "mid", build: "heavy", skin: 3, top: "#d9a441", scarf: "#3a4f7a" },
  { g: "m", age: "mid", build: "slim", skin: 2, top: "#4f9a6a", hair: "#1d130c", glasses: true },
];

/** p.n (11), p.mark (index lit, 5), p.label (under the row) */
const Crowd: Obj = ({ p }) => {
  const { P, m, ts } = useShot();
  const span = useSpan();
  const n: number = p.n ?? 11;
  const mark: number = p.mark ?? 5;
  const lit = span(0.45, 0.62);
  const gap = 1440 / n;
  const pop = usePopAt(0.5);
  return (
    <Svg>
      {Array.from({ length: n }, (_, i) => {
        const a = span(0.02 + i * 0.03, 0.12 + i * 0.03);
        const x = 80 + gap * (i + 0.5);
        const on = i === mark;
        return (
          <g key={i} opacity={a * (on ? 1 : 1 - 0.45 * lit)} transform={`translate(0 ${(1 - a) * 30})`}>
            <Human x={x} y={600} s={0.92} w={MIX[i % MIX.length]} pose={on && lit > 0.5 ? "wave" : "stand"} mood={on ? "worry" : "ok"} ph={ts} glow={on && lit > 0 ? P.glow : undefined} />
          </g>
        );
      })}
      {lit > 0 ? (
        <g transform={`translate(${80 + gap * (mark + 0.5)} 245) scale(${0.4 + 0.6 * Math.min(1.1, pop)})`} opacity={lit}>
          <circle r={44} fill={pal(m).card} stroke={P.shine} strokeWidth={5} />
          <Stone x={0} y={0} r={24} seed="crowd" />
        </g>
      ) : null}
      <T x={800} y={672} s={34} c={P.muted} f={headFont(m)} w={800} ls={3} o={span(0.6, 0.75)}>{p.label ?? "ЭРКАК ВА АЁЛ, ЁШ ВА КАТТА"}</T>
    </Svg>
  );
};

/* ------------------------------------------------------------------ menWomen */

/** p.items [{who, v, label}] (two), p.hi (index) */
const MenWomen: Obj = ({ p }) => {
  const { P, m, ts } = useShot();
  const span = useSpan();
  const items: { who: string; v: number; label: string }[] = p.items ?? [
    { who: "timur", v: 10.6, label: "ЭРКАКЛАР" },
    { who: "dilnoza", v: 7.1, label: "АЁЛЛАР" },
  ];
  return (
    <Svg>
      {items.map((it, i) => {
        const a = span(0.04 + i * 0.12, 0.2 + i * 0.12);
        const c = span(0.15 + i * 0.12, 0.6 + i * 0.12);
        const bx = i === 0 ? 230 : 970;
        return (
          <g key={i} opacity={a}>
            <ellipse cx={bx} cy={610} rx={150} ry={26} fill={P.faint} />
            <Human x={bx} y={640} s={1.45} w={who(it.who)} mood="ok" ph={ts + i} />
            {/* number + label start a clear gap right of the figure (arm ends ~bx+86), whatever the style's font width */}
            <Text3D x={bx + 125} y={420} s={150} f={headFont(m)} a="start">{dec(it.v * c)}%</Text3D>
            <T x={bx + 131} y={490} s={38} c={P.ink} f={headFont(m)} w={900} ls={3} a="start">{it.label}</T>
          </g>
        );
      })}
      <T x={800} y={680} s={30} c={P.muted} f={headFont(m)} w={700} ls={2} o={span(0.65, 0.8)}>{p.note ?? "УМРИДА БИР МАРТА БЎЛСА ҲАМ"}</T>
    </Svg>
  );
};

/* ------------------------------------------------------------------ heat */

/** p.temp (30), p.plus (40), p.who */
const Heat: Obj = ({ p }) => {
  const { P, m, ts } = useShot();
  const span = useSpan();
  const temp: number = p.temp ?? 30;
  const rise = span(0.1, 0.55);
  const cnt = span(0.4, 0.85);
  const tx = 560, ty0 = 600, ty1 = 130;
  const level = ty0 - (ty0 - ty1) * (0.15 + 0.85 * (temp / 40) * rise);
  return (
    <Svg>
      {/* sun */}
      <g transform={`translate(230 190) rotate(${ts * 12})`} opacity={span(0, 0.15)}>
        {Array.from({ length: 12 }, (_, i) => (
          <path key={i} d="M 0 -120 L 14 -96 L -14 -96 Z" fill="#ffb02e" transform={`rotate(${i * 30})`} opacity={0.85} />
        ))}
        <circle r={82} fill="#ffc94a" />
        <circle r={82} fill="#ff8a1e" opacity={0.25 + 0.15 * Math.sin(ts * 3)} />
      </g>
      {/* thermometer */}
      <g opacity={span(0.05, 0.2)}>
        <rect x={tx - 28} y={ty1 - 30} width={56} height={ty0 - ty1 + 40} rx={28} fill={pal(m).card} stroke={P.shine} strokeWidth={5} />
        <circle cx={tx} cy={ty0 + 30} r={48} fill={P.red} />
        <rect x={tx - 14} y={level} width={28} height={ty0 + 30 - level} rx={14} fill={P.red} />
        {[10, 20, 30, 40].map((v) => {
          const yy = ty0 - (ty0 - ty1) * (0.15 + 0.85 * (v / 40));
          return (
            <g key={v}>
              <path d={`M ${tx + 34} ${yy} L ${tx + 56} ${yy}`} stroke={P.line} strokeWidth={4} />
              <T x={tx + 66} y={yy + 11} s={30} c={v === temp ? P.red : P.muted} a="start" w={800} f={headFont(m)}>{`${v}°`}</T>
            </g>
          );
        })}
      </g>
      <Human x={900} y={690} s={1.38} w={who(p.who, "javlon")} pose="wipe" mood="worry" ph={ts} />
      {[0, 1, 2].map((i) => {
        const ph = (ts * 0.7 + i / 3) % 1;
        return <path key={i} d={`M ${860 + i * 40} ${300 - ph * 60} q 8 10 0 20 q -8 -10 0 -20 Z`} fill="#6fd0ff" opacity={(1 - ph) * span(0.2, 0.35)} />;
      })}
      <g opacity={span(0.35, 0.5)}>
        <Text3D x={1320} y={400} s={170} f={headFont(m)}>{`+${Math.round((p.plus ?? 40) * cnt)}%`}</Text3D>
        <Lines x={1320} y={470} text={p.label ?? "ТОШ БИЛАН|МУРОЖААТ"} s={36} c={P.ink} />
      </g>
    </Svg>
  );
};

/* ------------------------------------------------------------------ consult */

const Bubble: React.FC<{ x: number; y: number; w: number; text: string; tail: "left" | "right"; o: number; tone?: string }> = ({ x, y, w, text, tail, o, tone }) => {
  const { P, m } = useShot();
  const lines = text.split("|");
  const h = 40 + lines.length * 44;
  const border = tone === "green" ? P.green : tone === "red" ? P.red : P.shine;
  const tx = tail === "left" ? x + 60 : x + w - 60;
  return (
    <g opacity={o} transform={`translate(0 ${(1 - o) * 16})`}>
      <path d={`M ${tx - 18} ${y + h - 2} L ${tx + (tail === "left" ? -10 : 10)} ${y + h + 34} L ${tx + 18} ${y + h - 2} Z`} fill={pal(m).card} stroke={border} strokeWidth={4} />
      <rect x={x} y={y} width={w} height={h} rx={26} fill={pal(m).card} stroke={border} strokeWidth={4} />
      <rect x={tx - 16} y={y + h - 6} width={32} height={10} fill={pal(m).card} />
      {lines.map((ln, i) => (
        <T key={i} x={x + w / 2} y={y + 56 + i * 44} s={34} c={P.ink} f={headFont(m)} w={800}>{ln}</T>
      ))}
    </g>
  );
};

/** p.q, p.a ("|" = new line), p.tone (answer border), p.patient (cast), p.doctor (cast), p.screen "stone" | "clear" */
const Consult: Obj = ({ p }) => {
  const { P, m, ts } = useShot();
  const span = useSpan();
  const inT = span(0, 0.15);
  const pat = who(p.patient, "malika");
  const doc = who(p.doctor, "doctor");
  const scan = span(0.2, 0.6);
  return (
    <Svg>
      <g opacity={inT}>
        <Floor id="cons-floor">
          <Human x={430} y={720} s={1.3} w={pat} mood={p.mood ?? "worry"} ph={ts} />
          <Human x={1170} y={720} s={1.3} w={doc} coat mood="smile" ph={ts + 1} flip />
        </Floor>
        {/* desk */}
        <rect x={230} y={560} width={1140} height={28} rx={10} fill={m < 0.5 ? "#5a4630" : "#c9a874"} />
        <rect x={260} y={588} width={1080} height={112} fill={m < 0.5 ? "#3d2f20" : "#b08f5c"} opacity={0.95} />
        {/* ultrasound screen */}
        <g transform="translate(800 400)">
          <rect x={-8} y={60} width={16} height={100} fill="#3b3f46" />
          <rect x={-170} y={-120} width={340} height={200} rx={14} fill="#0b0d10" stroke={P.shine} strokeWidth={4} />
          <path d="M 0 -100 L -120 60 Q 0 100 120 60 Z" fill="#1d2228" />
          <ellipse cx={0} cy={0} rx={70 * scan} ry={38 * scan} fill="none" stroke="#c9cdd2" strokeWidth={5} opacity={0.85} />
          {p.screen !== "clear" ? (
            <g opacity={span(0.45, 0.6)}>
              <circle cx={10} cy={6} r={12} fill="#ffffff" />
              <path d="M 0 18 L -12 60 L 32 60 L 20 18 Z" fill="#000" opacity={0.6} />
            </g>
          ) : null}
          <text x={-150} y={-96} fontSize={18} fill="#9aa3ad" fontFamily="monospace"><Tx>УЗИ</Tx></text>
        </g>
        <Bubble x={150} y={30} w={430} text={p.q ?? "ТОШИМ ЎЗИ|ТУШАДИМИ?"} tail="left" o={span(0.12, 0.28)} />
        <Bubble x={1010} y={70} w={440} text={p.a ?? "ЎЛЧАМИГА ВА|ЖОЙИГА ҚАРАБ"} tail="right" o={span(0.5, 0.66)} tone={p.tone} />
      </g>
    </Svg>
  );
};

/* ------------------------------------------------------------------ redFlags */

/** p.who, p.items [label, label, label] (fever / no urine / severe pain) */
const RedFlags: Obj = ({ p }) => {
  const { P, m, ts } = useShot();
  const span = useSpan();
  const items: string[] = p.items ?? ["ИСИТМА", "СИЙДИК ЧИҚМАСА", "КУЧЛИ ОҒРИҚ"];
  const w = who(p.who, "bahrom");
  const s = 1.5, px = 800, py = 690;
  const pts = [
    { x: px - 14 * s, y: py - 284 * s },
    { x: px, y: py - 135 * s },
    { x: px + 48 * s, y: py - 150 * s },
  ];
  const cards = [{ x: 330, y: 170 }, { x: 330, y: 480 }, { x: 1280, y: 330 }];
  const pulse = 0.5 + 0.5 * Math.sin(ts * 6);
  return (
    <Svg>
      <Human x={px} y={py} s={s} w={w} pose="flank" mood="pain" ph={ts} />
      {items.map((t, i) => {
        const a = span(0.12 + i * 0.2, 0.26 + i * 0.2);
        const c = cards[i];
        const toX = c.x < px ? c.x + 230 : c.x - 230;
        return (
          <g key={i} opacity={a}>
            <circle cx={pts[i].x} cy={pts[i].y} r={22 + 8 * pulse} fill={P.red} opacity={0.35} />
            <circle cx={pts[i].x} cy={pts[i].y} r={9} fill={P.red} />
            <path d={`M ${pts[i].x} ${pts[i].y} L ${toX} ${c.y}`} stroke={P.red} strokeWidth={4} strokeDasharray="10 8" />
            <rect x={c.x - 230} y={c.y - 46} width={460} height={92} rx={22} fill={pal(m).card} stroke={P.red} strokeWidth={5} />
            <circle cx={c.x - 180} cy={c.y} r={24} fill={P.red} />
            <T x={c.x - 180} y={c.y + 11} s={32} c={onInk(P.red)} w={900} f={headFont(m)} halo={false}>!</T>
            <T x={c.x - 140} y={c.y + 12} s={32} c={P.ink} a="start" w={900} f={headFont(m)}>{t}</T>
          </g>
        );
      })}
    </Svg>
  );
};

/* ------------------------------------------------------------------ spinal */

/** p.chip, p.who */
const Spinal: Obj = ({ p }) => {
  const { P, m, ts } = useShot();
  const span = useSpan();
  const inT = span(0, 0.15);
  const numb = span(0.25, 0.6);
  const w = who(p.who, "timur");
  const skin = SKINS[w.skin % SKINS.length];
  const vert = Array.from({ length: 14 }, (_, i) => ({ x: 560 + i * 44, y: 300 + Math.sin(i / 13 * Math.PI) * -18 }));
  return (
    <Svg>
      <g opacity={inT}>
        {/* table */}
        <rect x={300} y={500} width={1000} height={34} rx={14} fill={m < 0.5 ? "#4a5560" : "#9aa7b3"} />
        <rect x={760} y={534} width={60} height={130} fill={m < 0.5 ? "#3a434c" : "#7d8a96"} />
        <rect x={640} y={660} width={300} height={22} rx={10} fill={m < 0.5 ? "#3a434c" : "#7d8a96"} />
        {/* pillow + head */}
        <ellipse cx={420} cy={478} rx={90} ry={28} fill="#f4efe6" />
        <ellipse cx={430} cy={430} rx={46} ry={50} fill={skin} />
        <path d="M 386 418 Q 392 372 436 376 Q 476 380 476 420 Q 456 398 430 400 Q 404 402 386 418 Z" fill={w.hair ?? "#2a1d14"} />
        <circle cx={420} cy={426} r={4} fill="#2a1a10" />
        <path d="M 404 448 Q 418 460 432 450" stroke="#8a3b2a" strokeWidth={4} fill="none" strokeLinecap="round" />
        {/* body under a sheet */}
        <path d="M 470 400 Q 520 360 640 372 L 1180 392 Q 1250 400 1250 450 L 1250 500 L 470 500 Z" fill={m < 0.5 ? "#2f6f86" : "#7cc1d6"} />
        <path d="M 470 400 Q 520 360 640 372 L 1180 392 Q 1250 400 1250 450 L 1250 500 L 470 500 Z" fill="none" stroke="rgba(0,0,0,0.15)" strokeWidth={3} />
        {/* numb lower half */}
        <defs>
          <linearGradient id="spinal-numb" x1="0" x2="1">
            <stop offset="0" stopColor="#8fd3ff" stopOpacity={0} />
            <stop offset="0.25" stopColor="#8fd3ff" stopOpacity={0.55} />
            <stop offset="1" stopColor="#8fd3ff" stopOpacity={0.55} />
          </linearGradient>
        </defs>
        <path d="M 820 380 L 1180 392 Q 1250 400 1250 450 L 1250 500 L 820 500 Z" fill="url(#spinal-numb)" opacity={numb * (0.75 + 0.25 * Math.sin(ts * 3))} />
        {/* spine drawn above the body */}
        {vert.map((v, i) => {
          const a = span(0.08 + i * 0.012, 0.16 + i * 0.012);
          const low = i >= 7;
          return <rect key={i} x={v.x - 16} y={v.y - 14} width={32} height={28} rx={8} fill={low && numb > 0 ? "#8fd3ff" : m < 0.5 ? "#e9e2d3" : "#ffffff"} stroke={low && numb > 0 ? "#2e7bff" : P.line} strokeWidth={3} opacity={a} />;
        })}
        <T x={890} y={250} s={30} c={P.muted} f={headFont(m)} w={800} ls={2} o={span(0.3, 0.45)}>БЕЛДАН ПАСТИ</T>
        <Chip x={1290} y={200} text={p.chip ?? "ОҒРИҚ СЕЗИЛМАЙДИ"} tone="green" o={span(0.55, 0.7)} />
      </g>
    </Svg>
  );
};

export const KIDNEY_PEOPLE_OBJECTS: Record<string, Obj> = {
  colic: Colic,
  crowd: Crowd,
  menWomen: MenWomen,
  heat: Heat,
  consult: Consult,
  redFlags: RedFlags,
  spinal: Spinal,
};
