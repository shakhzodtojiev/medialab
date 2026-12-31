/**
 * A patient's guide: the man it speaks to (a gray-haired man past sixty, awake at night or calm in the morning, at the doctor's),
 * the road he goes from the first sign to home, and the papers he carries: the bladder diary, the sheet of questions for the
 * doctor; what the ultrasound and the flow test show, and why a gland's size alone says little.
 */
import React, { useId } from "react";
import { getLength } from "@remotion/paths";
import { look } from "../theme";
import { ArtProps, Flow, pointAt } from "./art_kit";
import { Tag } from "./art_ureter";
import { Icon } from "./icons";
import { INOUT, clamp, useBeat } from "./ui";

const mix = (a: number, b: number, t: number) => a + (b - a) * t;
const words = (v: unknown): string[] => (Array.isArray(v) ? v.map(String) : v ? [String(v)] : []);
const SKIN = "#dba47c", SKIN_DARK = "#bd8059", GRAY = "#b5b1aa", GRAY_DARK = "#87827a", INK = "#2b1c13";

// ------------------------------------------------------------------ the man
type Mood = "tired" | "calm" | "talk";
/** His head, the middle of the face at (0, 0), 300 px high. */
const Head: React.FC<{ mood: Mood; cap?: boolean }> = ({ mood, cap }) => {
  const { frame } = useBeat();
  const tired = mood === "tired", blink = frame % 118 < 5 ? 1 : 0;
  const lid = blink ? 1 : tired ? 0.5 + 0.1 * Math.sin(frame / 23) : 0, open = !tired && !blink; // awake: the lid is a bow above the eye
  return (
    <g>
      {[-1, 1].map((d) => <g key={d}><ellipse cx={d * 112} cy={12} rx={23} ry={35} fill={SKIN} /><path d={`M ${d * 114} -6 Q ${d * 126} 12 ${d * 113} 30`} fill="none" stroke={SKIN_DARK} strokeWidth={6} strokeLinecap="round" /></g>)}
      <path d="M -108 -40 C -112 40 -92 118 0 134 C 92 118 112 40 108 -40 C 104 -122 60 -152 0 -152 C -60 -152 -104 -122 -108 -40 Z" fill={SKIN} />
      <path d="M -108 6 C -104 86 -72 146 0 152 C 72 146 104 86 108 6 C 98 52 82 72 64 76 C 34 60 -34 60 -64 76 C -82 72 -98 52 -108 6 Z" fill="#cfccc6" />
      <path d="M -116 6 C -130 -84 -98 -164 0 -170 C 98 -164 130 -84 116 6 C 110 -30 102 -62 84 -86 C 60 -114 32 -122 0 -119 C -32 -122 -60 -114 -84 -86 C -102 -62 -110 -30 -116 6 Z" fill={GRAY} />
      {cap ? (
        <g>
          <path d="M -114 -74 C -110 -120 -96 -178 -82 -186 C -40 -204 40 -204 82 -186 C 96 -178 110 -120 114 -74 C 60 -98 -60 -98 -114 -74 Z" fill="#1c2430" />
          {[-66, -22, 22, 66].map((x) => <path key={x} d={`M ${x} -104 C ${x - 16} -122 ${x - 12} -150 ${x + 2} -164 C ${x + 16} -148 ${x + 10} -138 ${x + 2} -136 C ${x + 10} -126 ${x + 10} -112 ${x} -104 Z`} fill="#ffffff" />)}
        </g>
      ) : <g fill="none" stroke={SKIN_DARK} strokeWidth={5} strokeLinecap="round" opacity={0.6}><path d="M -44 -88 Q 0 -98 44 -88" /><path d="M -36 -68 Q 0 -77 36 -68" /></g>}
      {[-1, 1].map((d) => (
        <g key={d} transform={`translate(${d * 46} -6)`}>
          <ellipse rx={23} ry={16} fill="#fffdf8" />
          <circle cx={tired ? 0 : 1} cy={1} r={11} fill={INK} /><circle cx={4} cy={-3} r={3.4} fill="#ffffff" />
          {open ? null : <path d={`M -27 -20 L 27 -20 L 27 ${mix(-17, 16, lid)} Q 0 ${mix(-17, 16, lid) + 5} -27 ${mix(-17, 16, lid)} Z`} fill={SKIN} />}
          <path d={open ? "M -25 -3 C -18 -21 18 -21 25 -3" : `M -25 ${mix(-15, 16, lid)} Q 0 ${mix(-15, 16, lid) + 5} 25 ${mix(-15, 16, lid)}`} fill="none" stroke={INK} strokeWidth={6} strokeLinecap="round" />
          <path d="M -22 24 Q 0 34 22 24" fill="none" stroke={SKIN_DARK} strokeWidth={5} strokeLinecap="round" opacity={tired ? 1 : 0.25} />
          <path d={tired ? `M ${-34} ${d < 0 ? -30 : -48} Q 0 -52 34 ${d < 0 ? -48 : -30}` : "M -34 -40 Q 0 -58 34 -40"} fill="none" stroke={GRAY_DARK} strokeWidth={14} strokeLinecap="round" />
        </g>
      ))}
      <path d="M -5 2 C -12 28 -27 40 -19 52 C -10 60 10 60 19 52 C 27 40 12 28 5 2" fill={SKIN_DARK} opacity={0.35} /><path d="M -19 52 C -10 61 10 61 19 52" fill="none" stroke={SKIN_DARK} strokeWidth={5} strokeLinecap="round" />
      <path d={tired ? "M -24 104 Q 0 92 24 104" : "M -28 96 Q 0 120 28 96"} fill="none" stroke="#8a3f2e" strokeWidth={8} strokeLinecap="round" />
      <path d="M 0 68 C -22 56 -60 62 -72 88 C -44 86 -18 90 0 82 C 18 90 44 86 72 88 C 60 62 22 56 0 68 Z" fill={GRAY} stroke={GRAY_DARK} strokeWidth={3} />
    </g>
  );
};
const Hand: React.FC<{ x: number; y: number; a?: number; s?: number }> = ({ x, y, a = 0, s = 1 }) => (
  <g transform={`translate(${x} ${y}) rotate(${a}) scale(${s})`}>
    <path d="M -34 -20 C -20 -30 26 -30 40 -18 C 52 -6 52 12 40 20 C 20 30 -18 28 -34 18 C -42 8 -42 -10 -34 -20 Z" fill={SKIN} />
    <path d="M 14 -14 L 44 -10 M 14 0 L 48 2 M 14 13 L 42 14" stroke={SKIN_DARK} strokeWidth={4} strokeLinecap="round" />
  </g>
);

/** He sits on the edge of his bed at three in the morning, or by the window in the morning light with a cup of tea. */
const GuideMan: React.FC<ArtProps> = ({ p }) => {
  const { frame, sec } = useBeat();
  const id = useId().replace(/:/g, ""), mood: string = p.mood ?? "tired", tired = mood === "tired";
  if (!["tired", "calm"].includes(mood)) throw new Error(`guideMan: no mood '${mood}'. Moods: tired, calm`);
  const breath = Math.sin(frame / 26) * 3, cloth = tired ? "#7f9fc6" : "#3f8f86", dark = tired ? "#6484ad" : "#2f716a", frameC = tired ? "#8a6a48" : "#a87a4c";
  const sleeve = { fill: "none", strokeWidth: 66, strokeLinecap: "round" as const, strokeLinejoin: "round" as const };
  return (
    <>
      <defs>
        <clipPath id={`${id}c`}><rect x={10} y={130} width={780} height={660} rx={44} /></clipPath>
        <clipPath id={`${id}t`}><path d="M 250 470 C 262 416 330 398 400 398 C 470 398 538 416 550 470 L 566 800 L 234 800 Z" /></clipPath>
        <linearGradient id={`${id}w`} x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor={tired ? "#1b2a4d" : "#fbe3b0"} /><stop offset="1" stopColor={tired ? "#33466f" : "#fff4da"} /></linearGradient>
        <radialGradient id={`${id}l`}><stop offset="0" stopColor="#ffdf9a" stopOpacity={0.75} /><stop offset="1" stopColor="#ffdf9a" stopOpacity={0} /></radialGradient>
      </defs>
      <g clipPath={`url(#${id}c)`}>
        <rect x={10} y={130} width={780} height={660} fill={`url(#${id}w)`} />
        {/* the window */}
        <rect x={52} y={186} width={176} height={232} rx={12} fill={tired ? "#0c1730" : "#bfe3f7"} stroke={frameC} strokeWidth={12} />
        {tired ? <><circle cx={168} cy={250} r={30} fill="#fff3cf" /><circle cx={155} cy={242} r={27} fill="#0c1730" />{[[86, 226], [104, 330], [186, 356], [80, 382]].map(([x, y], i) => <circle key={i} cx={x} cy={y} r={3.6} fill="#fff3cf" opacity={0.6 + 0.4 * Math.sin(frame / 17 + i * 2)} />)}</> : <><circle cx={174} cy={246} r={30} fill="#ffc93f" /><path d="M 58 412 L 58 372 Q 100 340 140 366 Q 180 342 222 374 L 222 412 Z" fill="#7dbb74" /></>}
        <path d="M 140 192 L 140 412 M 58 302 L 222 302" stroke={frameC} strokeWidth={9} />
        {/* the night table */}
        {tired ? <circle cx={690} cy={400} r={210} fill={`url(#${id}l)`} /> : null}
        <path d="M 648 410 L 732 410 L 712 340 L 668 340 Z" fill={tired ? "#ffd98a" : "#f2e3c4"} /><path d="M 690 410 L 690 470" stroke="#6b5136" strokeWidth={12} />
        <rect x={596} y={552} width={194} height={26} rx={8} fill={frameC} /><rect x={612} y={578} width={170} height={230} fill={tired ? "#6b5136" : "#c29768"} />
        <rect x={600} y={468} width={182} height={84} rx={18} fill="#10151d" />
        <text x={691} y={531} textAnchor="middle" fontFamily={look().fonts.head} fontWeight={800} fontSize={62} fill={tired ? "#ff7d5c" : "#8ee6a2"}>{String(p.time ?? (tired ? "03:10" : "07:00")).replace(":", sec % 2 < 1.4 ? ":" : " ")}</text>
        {/* the bed */}
        <rect x={-20} y={610} width={630} height={210} rx={26} fill={tired ? "#d9dfeb" : "#f7efe2"} /><path d="M -20 660 C 120 628 220 690 330 654 L 330 830 L -20 830 Z" fill={tired ? "#4c6ba0" : "#e4a35f"} />
        <g transform={`translate(0 ${breath})`}>
          <path d="M 352 340 L 448 340 L 452 440 L 348 440 Z" fill={SKIN_DARK} />
          <g clipPath={`url(#${id}t)`}>
            <rect x={200} y={380} width={400} height={440} fill={cloth} />
            {tired ? Array.from({ length: 9 }, (_, i) => <path key={i} d={`M ${236 + i * 41} 380 L ${224 + i * 44} 820`} stroke="#a9c1df" strokeWidth={9} />) : null}
          </g>
          <path d="M 340 398 L 400 470 L 460 398 L 436 392 L 400 432 L 364 392 Z" fill={tired ? "#dfe9f5" : "#ffffff"} />
          {tired ? [500, 560, 620].map((y) => <circle key={y} cx={400} cy={y} r={8} fill="#ffffff" />) : null}
          {tired ? (
            <>
              <path d="M 282 462 C 224 520 190 590 206 676" stroke={dark} {...sleeve} /><Hand x={210} y={706} a={82} />
              <path d="M 520 462 C 594 520 606 608 486 654" stroke={dark} {...sleeve} /><Hand x={450} y={664} a={172} s={1.12} />
            </>
          ) : (
            <>
              <path d="M 282 462 C 218 530 236 634 336 640" stroke={dark} {...sleeve} /><path d="M 518 462 C 582 530 564 634 464 640" stroke={dark} {...sleeve} />
              <path d="M 338 560 L 462 560 C 458 626 436 650 400 650 C 364 650 342 626 338 560 Z" fill="#ffffff" stroke="#2f6fb5" strokeWidth={6} /><path d="M 344 588 Q 400 604 456 588" fill="none" stroke="#2f6fb5" strokeWidth={8} />
              <ellipse cx={400} cy={561} rx={60} ry={10} fill="#c98a3a" />
              <Hand x={344} y={622} a={-20} s={0.95} /><Hand x={456} y={622} a={200} s={0.95} />
              {[0, 1, 2].map((i) => { const t = (frame / 70 + i / 3) % 1; return <path key={i} d={`M ${372 + i * 28} ${545 - t * 60} q 10 -12 0 -24 q -10 -12 0 -24`} fill="none" stroke="#ffffff" strokeWidth={6} strokeLinecap="round" opacity={0.8 * Math.sin(Math.PI * t)} />; })}
            </>
          )}
        </g>
        {tired ? <path d="M 236 800 C 226 716 268 690 326 694 C 384 698 398 740 396 800 Z M 404 800 C 402 740 416 698 474 694 C 532 690 574 716 564 800 Z" fill={dark} stroke="#4f6d95" strokeWidth={5} /> : null}
      </g>
      {/* the head rises above the picture's edge */}
      <g transform={`translate(400 ${242 + breath * 1.3}) rotate(${tired ? 4 + Math.sin(frame / 41) * 1.6 : Math.sin(frame / 44)})`}><Head mood={tired ? "tired" : "calm"} cap={!tired} /></g>
    </>
  );
};

// ------------------------------------------------------------------ the road
const ROAD = "M 330 812 C 304 790 296 752 300 716 C 420 694 520 660 500 582 C 484 520 316 540 300 460 C 286 384 520 400 504 318 C 490 246 316 268 300 192 C 288 128 400 110 500 74";
const ROAD_LEN = getLength(ROAD);
/** share of the road at which a station stands */
const STOPS = (() => {
  const want: [number, number][] = [[300, 716], [500, 582], [300, 460], [504, 318], [300, 192], [500, 74]], n = 600;
  const pts = Array.from({ length: n + 1 }, (_, i) => pointAt(ROAD, (i / n) * ROAD_LEN, ROAD_LEN));
  return want.map(([x, y]) => pts.reduce((best, q, i) => (Math.hypot(q.x - x, q.y - y) < Math.hypot(pts[best].x - x, pts[best].y - y) ? i : best), 0) / n);
})();
const STATIONS = [["Белги", "eye"], ["Шифокор", "doctor"], ["Текширув", "search"], ["Даво", "pill"], ["Операция", "zap"], ["Уй", "home"]];

/** The whole way of a patient; he goes from the station `from` to `at`, what lies behind him is lit. */
const CareRoad: React.FC<ArtProps> = ({ p, tx }) => {
  const { k, P, S, go } = useBeat();
  const at: number = p.at ?? 0, from: number = p.from ?? at, all = !!p.all, names: string[] = p.names ?? STATIONS.map((q) => q[0]);
  const t = INOUT(clamp((k - 0.1) / 0.5)), u = mix(STOPS[from], STOPS[at], t), me = pointAt(ROAD, u * ROAD_LEN, ROAD_LEN);
  const lit = all ? go(0.1, 1.6) : u, bob = Math.abs(Math.sin(k * 34)) * (t > 0 && t < 1 ? 7 : 0);
  return (
    <>
      <path d={ROAD} fill="none" stroke={P.line} strokeWidth={58} strokeLinecap="round" opacity={0.32} />
      <path d={ROAD} fill="none" stroke={P.accent} strokeWidth={58} strokeLinecap="round" strokeDasharray={`${ROAD_LEN * lit} ${ROAD_LEN * 2}`} opacity={0.9} />
      <path d={ROAD} fill="none" stroke="#ffffff" strokeWidth={6} strokeDasharray="22 24" strokeLinecap="round" opacity={0.85} />
      {STOPS.map((s, i) => {
        const q = pointAt(ROAD, s * ROAD_LEN, ROAD_LEN), left = i % 2 === 0, on = clamp((lit - s) / 0.02 + 1), here = !all && i === at && t > 0.9;
        return (
          <g key={i}>
            <circle cx={q.x} cy={q.y} r={50} fill={S.bg} stroke={on > 0.5 ? P.accent : P.line} strokeWidth={8} />
            <g transform={`translate(${q.x - 27} ${q.y - 27})`}><Icon name={STATIONS[i][1]} size={54} color={on > 0.5 ? P.accent : P.muted} /></g>
            <Tag t={tx(names[i])} x={left ? q.x - 74 : q.x + 74} y={q.y + 17} end={left} o={1} c={here ? P.accent : on > 0.5 ? P.ink : P.muted} size={here ? 58 : 48} />
          </g>
        );
      })}
      {all ? null : <g transform={`translate(${me.x + (me.x > 400 ? -120 : 120)} ${me.y - 24 - bob}) scale(0.36)`}><circle r={186} fill={S.bg} stroke={P.accent} strokeWidth={18} /><g transform="translate(0 16)"><Head mood="talk" cap /></g></g>}
    </>
  );
};

// ------------------------------------------------------------------ papers
const Sheet: React.FC<{ children: React.ReactNode; id: string }> = ({ children, id }) => {
  const { S } = useBeat();
  return (
    <g transform="translate(6 46) scale(0.945)">
      <defs><filter id={`${id}s`} x="-10%" y="-10%" width="120%" height="125%"><feDropShadow dx={0} dy={12} stdDeviation={14} floodColor="#1a1208" floodOpacity={0.22} /></filter></defs>
      <rect x={30} y={14} width={740} height={772} rx={26} fill={S.bg} filter={`url(#${id}s)`} />
      {children}
    </g>
  );
};
/** Three days written down: when, how much was drunk, how much came. */
const VoidDiary: React.FC<ArtProps> = ({ p, tx }) => {
  const { go, P, S, k } = useBeat();
  const id = useId().replace(/:/g, "");
  const rows: [string, string, string, boolean?][] = p.rows ?? [["07:00", "—", "250"], ["09:30", "200", "150"], ["13:00", "300", "180"], ["19:00", "200", "160"], ["01:20", "—", "220", true], ["03:10", "—", "200", true]];
  const L = { title: "Сийдик кундалиги", days: ["1-кун", "2-кун", "3-кун"], time: "Соат", drunk: "Ичдим", came: "Сийдик", example: "Мисол, мл", ...(p.labels ?? {}) };
  const X = [84, 346, 566], y0 = 272, dy = 78, at = (i: number) => 0.14 + i * 0.1, now = clamp((k - 0.14) / 0.1, 0, rows.length - 0.01), row = Math.floor(now);
  return (
    <Sheet id={id}>
      <Tag t={tx(L.title)} x={84} y={92} o={1} c={S.ink} size={52} />
      {(L.days as string[]).map((d, i) => <g key={i}><rect x={84 + i * 146} y={118} width={132} height={56} rx={28} fill={i ? "none" : P.accent} stroke={P.accent} strokeWidth={4} /><Tag t={tx(d)} x={150 + i * 146} y={158} mid o={1} c={i ? P.accent : S.bg} size={36} /></g>)}
      <Tag t={tx(L.example)} x={716} y={158} end o={1} c={S.muted} size={36} />
      {[L.time, L.drunk, L.came].map((t, i) => <Tag key={i} t={tx(t)} x={i === 2 ? 716 : X[i]} y={224} end={i === 2} o={1} c={S.muted} size={36} />)}
      <path d="M 70 242 L 730 242" stroke={S.ink} strokeWidth={4} />
      {rows.map(([a, b, c, night], i) => {
        const o = go(at(i), 0.35), y = y0 + i * dy;
        return (
          <g key={i}>
            {night ? <rect x={64} y={y - 24} width={672} height={dy - 6} rx={12} fill={P.accent} opacity={0.13 * o} /> : null}
            <path d={`M 70 ${y + 52} L 730 ${y + 52}`} stroke={S.line} strokeWidth={3} />
            <g opacity={o}><Tag t={a} x={X[0]} y={y + 32} o={1} c={S.ink} size={50} />{night ? <g transform={`translate(${X[0] + 158} ${y - 8})`}><Icon name="moon" size={44} color={P.accent} /></g> : null}<Tag t={b} x={X[1]} y={y + 32} o={1} c={S.ink} size={50} /><Tag t={c} x={716} y={y + 32} end o={1} c={P.accent} size={50} /></g>
          </g>
        );
      })}
      {k < 0.76 && k > 0.12 ? (
        <g transform={`translate(${mix(130, 690, INOUT(now - row))} ${y0 + row * dy + 34}) rotate(38)`}><path d="M 0 0 L -13 -30 L -13 -190 L 13 -190 L 13 -30 Z" fill="#f2b632" stroke="#8c5a12" strokeWidth={4} /><path d="M 0 0 L -13 -30 L 13 -30 Z" fill="#f3d8b0" stroke="#8c5a12" strokeWidth={4} /><path d="M 0 0 L -5 -11 L 5 -11 Z" fill="#2b1c13" /><rect x={-13} y={-206} width={26} height={22} rx={6} fill="#e4705f" /></g>
      ) : null}
    </Sheet>
  );
};
/** The questions a patient takes to the doctor; `from` of them stand already, `to` are there at the end, `lines` stay empty. */
const AskSheet: React.FC<ArtProps> = ({ p, tx }) => {
  const { go, P, S } = useBeat();
  const id = useId().replace(/:/g, ""), items: (string | string[])[] = p.items ?? [], n: number = p.n ?? Math.max(5, items.length), from: number = p.from ?? 0, to: number = p.to ?? items.length;
  const dy = 700 / n;
  return (
    <Sheet id={id}>
      {Array.from({ length: n }, (_, i) => {
        const fresh = i >= from && i < to, o = i < from ? 1 : fresh ? go(p.at?.[i - from] ?? 0.1 + ((i - from) * 0.7) / Math.max(1, to - from), 0.45) : 0, y = 50 + dy * (i + 0.5), t = words(items[i]), on = o > 0.5;
        return (
          <g key={i}>
            {i ? <path d={`M 70 ${y - dy / 2} L 730 ${y - dy / 2}`} stroke={S.line} strokeWidth={3} /> : null}
            <circle cx={116} cy={y} r={42} fill={on ? P.accent : "none"} stroke={on ? P.accent : S.muted} strokeWidth={5} />
            <Tag t={String(i + 1)} x={116} y={y + 18} mid o={1} c={on ? S.bg : S.muted} size={52} />
            {t.map((w, j) => <Tag key={j} t={tx(w)} x={186} y={y + 16 + (j - (t.length - 1) / 2) * 52} o={o} c={S.ink} size={45} />)}
            {o < 1 ? <g opacity={1 - o} stroke={S.muted} strokeWidth={14} strokeLinecap="round"><path d={`M 192 ${y - 20} L ${600 + (i % 2) * 70} ${y - 20} M 192 ${y + 22} L ${460 - (i % 3) * 40} ${y + 22}`} opacity={0.3} /></g> : null}
          </g>
        );
      })}
    </Sheet>
  );
};

// ------------------------------------------------------------------ at the doctor's
/** The man asks, the doctor answers: two bubbles above two people at a desk. */
const Visit: React.FC<ArtProps> = ({ p, tx }) => {
  const { go, P, S, frame } = useBeat();
  const q = words(p.q), a = words(p.a), at: number[] = p.at ?? [0.06, 0.42], O = 48, L = 56;
  const wide = (t: string[]) => Math.max(...t.map((w) => w.length)) * O * 0.62 + 84;
  const bubble = (t: string[], x: number, y: number, o: number, tail: string, c: string) => {
    if (!t.length) return null; // only one of the two speaks
    const w = wide(t), h = t.length * L + 40, bx = x < 0 ? 790 - w : 10, edge = x < 0 ? "none" : P.accent;
    return (
      <g opacity={o} transform={`translate(0 ${(1 - o) * 18})`}>
        <rect x={bx} y={y} width={w} height={h} rx={34} fill={c} stroke={edge} strokeWidth={5} /><path d={tail} fill={c} stroke={edge} strokeWidth={5} strokeLinejoin="round" />
        {t.map((s, i) => <Tag key={i} t={tx(s)} x={bx + w / 2} y={y + 62 + i * L} mid o={1} c={x < 0 ? "#ffffff" : S.ink} size={O} />)}
      </g>
    );
  };
  const nod = Math.sin(frame / 30) * 2;
  return (
    <>
      <g transform={`translate(0 ${nod})`}>
        <path d="M 60 720 C 60 600 120 572 206 572 C 292 572 352 600 352 720 Z" fill="#3f8f86" /><path d="M 172 574 L 206 616 L 240 574 Z" fill="#ffffff" />
        <g transform="translate(206 496) scale(0.6)"><rect x={-44} y={110} width={88} height={60} fill={SKIN_DARK} /><Head mood="talk" cap /></g>
      </g>
      <g transform={`translate(0 ${-nod})`}>
        <path d="M 440 720 C 440 596 504 566 594 566 C 684 566 748 596 748 720 Z" fill="#ffffff" stroke="#c9d2da" strokeWidth={5} /><path d="M 556 568 L 594 640 L 632 568 Z" fill="#4f9bc4" />
        <path d="M 540 574 C 520 650 560 676 590 672 M 648 574 C 672 640 650 668 636 676" fill="none" stroke="#33414e" strokeWidth={8} strokeLinecap="round" /><circle cx={636} cy={682} r={13} fill="#8a99a6" stroke="#33414e" strokeWidth={5} />
        <g transform="translate(594 490) scale(0.6)">
          <rect x={-42} y={100} width={84} height={64} fill="#cf9670" />
          {[-1, 1].map((d) => <ellipse key={d} cx={d * 108} cy={10} rx={20} ry={32} fill="#e7b490" />)}
          <path d="M -104 -40 C -108 44 -84 124 0 142 C 84 124 108 44 104 -40 C 100 -120 58 -150 0 -150 C -58 -150 -100 -120 -104 -40 Z" fill="#e7b490" />
          <path d="M -112 -34 C -122 -120 -84 -182 0 -184 C 84 -182 122 -120 112 -34 C 70 -62 -70 -62 -112 -34 Z" fill="#4f9bc4" /><path d="M -112 -34 C -70 -62 70 -62 112 -34 L 112 -56 C 70 -86 -70 -86 -112 -56 Z" fill="#3b82a8" />
          {[-1, 1].map((d) => <g key={d}><circle cx={d * 42} cy={0} r={11} fill={INK} /><circle cx={d * 42 + 4} cy={-4} r={3.4} fill="#ffffff" /><path d={`M ${d * 42 - 26} -27 Q ${d * 42} -40 ${d * 42 + 26} -27`} fill="none" stroke="#3a281c" strokeWidth={10} strokeLinecap="round" /></g>)}
          <path d="M -14 50 Q 0 60 14 50" fill="none" stroke="#c08259" strokeWidth={6} strokeLinecap="round" /><path d="M -34 84 Q 0 114 34 84" fill="none" stroke="#a0483a" strokeWidth={8} strokeLinecap="round" />
        </g>
      </g>
      <rect x={10} y={700} width={780} height={34} rx={12} fill="#c29768" /><rect x={40} y={734} width={720} height={66} fill="#a87a4c" />
      <path d="M 340 700 L 356 668 L 470 668 L 462 700 Z" fill={S.bg} stroke={S.line} strokeWidth={3} />
      {bubble(q, 1, 0, go(at[0], 0.45), `M 52 ${q.length * L + 37} L 104 372 L 100 ${q.length * L + 37}`, S.bg)}
      {bubble(a, -1, q.length * L + 62, go(at[1], 0.45), `M 700 ${(q.length + a.length) * L + 98} L 692 ${(q.length + a.length) * L + 142} L 746 ${(q.length + a.length) * L + 98}`, P.accent)}
    </>
  );
};

// ------------------------------------------------------------------ what the tests show
/** The ultrasound's screen: a full bladder, then what is left in it after the visit to the toilet; the gland below it. */
const ScanRest: React.FC<ArtProps> = ({ p, tx }) => {
  const { k, go, frame } = useBeat();
  const id = useId().replace(/:/g, ""), L = { rest: "Қолган сийдик", gland: "Простата", ...(p.labels ?? {}) }, u = INOUT(clamp((k - 0.3) / 0.34));
  const rx = mix(176, 92, u), ry = mix(116, 46, u), cy = mix(330, 392, u), sweep = Math.sin(frame / 40) * 30, mark = go(0.68, 0.4);
  return (
    <>
      <defs>
        <clipPath id={`${id}f`}><path d="M 330 112 L 470 112 L 730 600 Q 400 730 70 600 Z" /></clipPath>
        <radialGradient id={`${id}g`} gradientUnits="userSpaceOnUse" cx={400} cy={60} r={640}><stop offset="0" stopColor="#8d99a6" /><stop offset="1" stopColor="#29323c" /></radialGradient>
      </defs>
      <rect x={10} y={40} width={780} height={660} rx={40} fill="#1a2029" /><rect x={34} y={64} width={732} height={612} rx={24} fill="#05080c" />
      <path d="M 320 700 L 480 700 L 510 780 L 290 780 Z" fill="#2c3540" /><rect x={240} y={772} width={320} height={22} rx={11} fill="#2c3540" />
      <g clipPath={`url(#${id}f)`}>
        <rect x={0} y={60} width={800} height={680} fill={`url(#${id}g)`} />
        {Array.from({ length: 26 }, (_, i) => <path key={i} d={`M ${60 + ((i * 97) % 640)} ${150 + ((i * 61) % 460)} q 34 -10 70 4`} fill="none" stroke="#c8d2dc" strokeWidth={5} opacity={0.17} strokeLinecap="round" />)}
        <path d={`M 400 70 L ${400 + sweep * 9 - 40} 760 L ${400 + sweep * 9 + 40} 760 Z`} fill="#ffffff" opacity={0.05} />
        <path d="M 290 500 C 300 452 360 440 400 446 C 440 440 500 452 510 500 C 516 560 460 596 400 594 C 340 596 284 560 290 500 Z" fill="#98a4b0" stroke="#dfe6ec" strokeWidth={5} />
        <ellipse cx={400} cy={cy} rx={rx} ry={ry} fill="#0a0f15" stroke="#e8eef3" strokeWidth={6} />
      </g>
      <g opacity={mark} stroke="#ffd34d" strokeWidth={5} strokeLinecap="round"><path d={`M ${400 - rx} ${cy} L ${400 + rx} ${cy}`} strokeDasharray="4 14" /><path d={`M ${400 - rx - 12} ${cy} h 24 M ${400 - rx} ${cy - 12} v 24 M ${400 + rx - 12} ${cy} h 24 M ${400 + rx} ${cy - 12} v 24`} /></g>
      <Tag t={tx(L.rest)} x={400} y={300} mid o={mark} c="#ffd34d" size={48} /><Tag t={tx(L.gland)} x={400} y={540} mid o={go(0.12, 0.4)} c="#10151b" size={44} />
    </>
  );
};
/** The paper of the flow test: a free stream is a high short hill, a narrowed way a low long one. */
const FlowCurve: React.FC<ArtProps> = ({ p, tx }) => {
  const { go, P } = useBeat();
  const id = useId().replace(/:/g, ""), L = { free: "Эркин оқим", tight: ["Йўл", "торайганда"], speed: "Тезлик", time: "Вақт", ...(p.labels ?? {}) }, a = go(0.1, 1.5), b = go(p.at ?? 0.48, 1.9);
  const free = "M 90 650 C 150 650 170 130 270 120 C 370 130 390 650 450 650", tight = "M 90 650 C 130 650 170 486 300 478 C 440 470 560 500 650 548 C 710 580 730 650 760 650";
  return (
    <>
      <defs><clipPath id={`${id}a`}><rect x={60} y={40} width={410 * a} height={640} /></clipPath><clipPath id={`${id}b`}><rect x={60} y={40} width={740 * b} height={640} /></clipPath></defs>
      {[1, 2, 3, 4, 5].map((i) => <path key={i} d={`M 90 ${650 - i * 100} L 770 ${650 - i * 100}`} stroke={P.line} strokeWidth={3} opacity={0.35} />)}
      <g clipPath={`url(#${id}a)`}><path d={`${free} Z`} fill={P.green} opacity={0.2} /><path d={free} fill="none" stroke={P.green} strokeWidth={13} strokeLinecap="round" /></g>
      <g clipPath={`url(#${id}b)`}><path d={`${tight} Z`} fill={P.red} opacity={0.2} /><path d={tight} fill="none" stroke={P.red} strokeWidth={13} strokeLinecap="round" /></g>
      <path d="M 90 70 L 90 652 L 776 652" fill="none" stroke={P.ink} strokeWidth={7} strokeLinecap="round" strokeLinejoin="round" />
      <Tag t={tx(L.speed)} x={90} y={44} o={1} c={P.muted} size={42} /><Tag t={tx(L.time)} x={776} y={712} end o={1} c={P.muted} size={42} />
      {words(L.free).map((t, i) => <Tag key={i} t={tx(t)} x={396} y={190 + i * 56} o={go(0.26, 0.4)} c={P.green} size={54} />)}
      {words(L.tight).map((t, i) => <Tag key={i} t={tx(t)} x={510} y={376 + i * 56} o={go((p.at ?? 0.48) + 0.18, 0.4)} c={P.red} size={54} />)}
    </>
  );
};
/** A large gland whose way stands open beside a small one that shuts it. */
const GlandPair: React.FC<ArtProps> = ({ p, tx }) => {
  const { go, P, frame } = useBeat();
  const L = { big: ["Катта без,", "йўл очиқ"], small: ["Кичик без,", "йўл қисилган"], ...(p.labels ?? {}) };
  const one = (cx: number, z: number, way: number, t: string[], c: string, o: number, free: boolean) => {
    const top = 226, w = 172 * z, h = 300 * z, mid = top + h / 2;
    return (
      <g opacity={o}>
        <path d={`M ${cx - 128} 40 C ${cx - 140} 150 ${cx - 70} 206 ${cx - 26} ${top + 6} L ${cx + 26} ${top + 6} C ${cx + 70} 206 ${cx + 140} 150 ${cx + 128} 40`} fill="#f6cf5a" stroke="#d98a75" strokeWidth={15} strokeLinejoin="round" />
        <path d={`M ${cx} ${top} C ${cx + w * 0.7} ${top - 14} ${cx + w * 1.12} ${mid - 40 * z} ${cx + w} ${mid + 20 * z} C ${cx + w * 0.86} ${top + h} ${cx + 40} ${top + h + 8} ${cx} ${top + h} C ${cx - 40} ${top + h + 8} ${cx - w * 0.86} ${top + h} ${cx - w} ${mid + 20 * z} C ${cx - w * 1.12} ${mid - 40 * z} ${cx - w * 0.7} ${top - 14} ${cx} ${top} Z`} fill={P.tissue} stroke={P.tissueDark} strokeWidth={9} />
        <path d={`M ${cx - 26} ${top - 4} C ${cx - way} ${top + 26} ${cx - way} ${top + h - 20} ${cx - 15} ${top + h + 4} L ${cx - 15} 590 L ${cx + 15} 590 L ${cx + 15} ${top + h + 4} C ${cx + way} ${top + h - 20} ${cx + way} ${top + 26} ${cx + 26} ${top - 4} Z`} fill="#fff6e2" stroke={P.tissueDark} strokeWidth={5} />
        {free ? <Flow d={`M ${cx} 170 L ${cx} 590`} n={16} r={9} c="#e0a30f" speed={3.4} /> : <><Flow d={`M ${cx} 170 L ${cx} 590`} n={3} r={5.5} c="#e0a30f" speed={1.1} /><g fill="none" stroke={P.red} strokeWidth={9} strokeLinecap="round" strokeLinejoin="round" opacity={0.65 + 0.35 * Math.sin(frame / 10)}><path d={`M ${cx - w - 62} ${mid} l 44 0 m -16 -15 l 16 15 l -16 15`} /><path d={`M ${cx + w + 62} ${mid} l -44 0 m 16 -15 l -16 15 l 16 15`} /></g></>}
        {t.map((s, i) => <Tag key={i} t={tx(s)} x={cx} y={682 + i * 58} mid o={1} c={i ? c : P.ink} size={50} />)}
      </g>
    );
  };
  return <>{one(200, 1, 17, words(L.big), P.green, go(0.03, 0.5), true)}{one(606, 0.6, 4, words(L.small), P.red, go(p.at ?? 0.42, 0.5), false)}</>;
};

export const ARTS_GUIDE: Record<string, React.FC<ArtProps>> = {
  guideMan: GuideMan, careRoad: CareRoad, voidDiary: VoidDiary, askSheet: AskSheet, visit: Visit, scanRest: ScanRest, flowCurve: FlowCurve, glandPair: GlandPair,
};
