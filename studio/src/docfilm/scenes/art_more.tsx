/** More illustrations for the full-frame scenes: people, things of the day, the body (see scenes/art.tsx). */
import React from "react";
import { random } from "remotion";
import { look } from "../theme";
import { ArtProps, bonePath } from "./art_kit";
import { clamp, INOUT, OUT, useBeat } from "./ui";

const Shadow: React.FC<{ y: number; w: number; x?: number }> = ({ y, w, x = 400 }) => <ellipse cx={x} cy={y} rx={w} ry={w * 0.075} fill="#000000" opacity={0.16} />;

// ------------------------------------------------------------------ a blood pressure reading, done right or with one mistake
type Err = "talk" | "legs" | "arm" | "cloth" | "back" | "bladder";
const BpSeat: React.FC<ArtProps> = ({ p }) => {
  const { frame, k, go } = useBeat();
  const err: Err | undefined = p.err;
  const plus = p.plus ?? 0;
  const skin = "#eab08c", skinD = "#d4946e", shirt = "#3f86d8", shirtD = "#2c68b4", trousers = "#2f3a55";
  const armDown = err === "arm", cloth = err === "cloth", legs = err === "legs", back = err === "back";
  const lean = back ? 9 : 0;
  const breathe = Math.sin(frame / 22) * 2.5;
  const squeeze = 1 + 0.05 * Math.max(0, Math.sin(frame / 10));
  const sh = { x: 318, y: 330 }, el = armDown ? { x: 356, y: 470 } : { x: 424, y: 452 }, ha = armDown ? { x: 372, y: 606 } : { x: 566, y: 440 };
  const cu = { x: (sh.x + el.x) / 2 + 4, y: (sh.y + el.y) / 2 + 4, a: (Math.atan2(el.y - sh.y, el.x - sh.x) * 180) / Math.PI };
  const read = Math.round(120 + plus * INOUT(clamp((k - 0.16) / 0.34)));
  const ring: Record<Err, [number, number, number]> = { talk: [408, 236, 74], legs: [470, 600, 104], arm: [368, 590, 70], cloth: [cu.x, cu.y, 82], back: [206, 392, 90], bladder: [322, 496, 58] };
  const mouth = err === "talk" ? 4 + 9 * Math.abs(Math.sin(frame / 4)) : 3;
  const R = err ? ring[err] : null;
  return (
    <>
      <defs>
        <linearGradient id="bpT" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#c98f56" /><stop offset="1" stopColor="#9c6733" /></linearGradient>
      </defs>
      <Shadow y={756} w={360} />
      {/* chair */}
      <g stroke="#6d4a2b" strokeWidth={18} strokeLinecap="round" fill="none">
        <path d="M 176 566 L 160 748 M 346 566 L 362 748" />
        {back ? null : <path d="M 176 560 L 158 262" />}
      </g>
      {back ? null : <rect x={140} y={262} width={38} height={196} rx={16} fill="#8a5f38" />}
      <rect x={150} y={546} width={218} height={30} rx={14} fill="#8a5f38" />
      {/* table */}
      <rect x={470} y={470} width={310} height={26} rx={10} fill="url(#bpT)" /><path d="M 744 496 L 744 748 M 520 496 L 520 748" stroke="#9c6733" strokeWidth={20} strokeLinecap="round" />
      <g transform={`rotate(${lean} 270 540)`}>
        {/* far leg */}
        <path d={legs ? "M 270 536 L 440 548 L 452 736" : "M 270 540 L 452 548 L 462 736"} fill="none" stroke="#222b42" strokeWidth={64} strokeLinecap="round" strokeLinejoin="round" />
        <path d={legs ? "M 432 744 L 520 744" : "M 444 744 L 532 744"} stroke="#1a1f2e" strokeWidth={34} strokeLinecap="round" />
        {/* body */}
        <path d={`M 206 556 C 196 470 206 384 236 330 C 256 294 340 284 366 324 C 388 360 376 460 366 556 Z`} fill={shirt} transform={`translate(0 ${breathe * 0.4})`} />
        <path d="M 206 556 C 196 470 206 384 236 330 C 226 420 236 490 246 556 Z" fill={shirtD} opacity={0.7} />
        <rect x={284} y={256} width={48} height={64} rx={20} fill={skinD} />
        <g transform={`rotate(${err === "talk" ? Math.sin(frame / 8) * 2.4 : 0} 310 270)`}>
          <path d="M 246 200 C 246 146 288 118 330 124 C 374 130 392 168 386 214 C 384 256 356 288 318 286 C 274 284 246 250 246 200 Z" fill={skin} />
          <path d="M 240 214 C 226 130 288 88 350 108 C 384 118 396 150 388 172 C 356 164 316 160 290 176 C 280 184 276 206 272 226 C 262 216 250 214 240 214 Z" fill="#3a2a22" />
          <ellipse cx={272} cy={222} rx={13} ry={18} fill={skinD} />
          <circle cx={352} cy={204} r={6.5} fill="#2a1d17" /><path d="M 340 186 L 366 184" stroke="#3a2a22" strokeWidth={7} strokeLinecap="round" />
          <path d="M 384 204 C 398 214 398 226 382 228" fill={skin} stroke={skinD} strokeWidth={4} />
          <ellipse cx={360} cy={252} rx={13} ry={mouth} fill={err === "talk" ? "#7a2b22" : "#b0644a"} />
        </g>
        {/* near leg */}
        {legs ? (
          <>
            <path d="M 280 540 L 468 520 L 548 640" fill="none" stroke={trousers} strokeWidth={66} strokeLinecap="round" strokeLinejoin="round" />
            <path d={`M 548 652 L ${618 + Math.sin(frame / 12) * 5} ${672 + Math.sin(frame / 12) * 8}`} stroke="#1a1f2e" strokeWidth={34} strokeLinecap="round" />
          </>
        ) : (
          <>
            <path d="M 280 548 L 424 556 L 430 736" fill="none" stroke={trousers} strokeWidth={66} strokeLinecap="round" strokeLinejoin="round" />
            <path d="M 414 744 L 504 744" stroke="#1a1f2e" strokeWidth={34} strokeLinecap="round" />
          </>
        )}
      </g>
      {/* arm with the cuff */}
      <g>
        <path d={`M ${sh.x} ${sh.y} L ${el.x} ${el.y}`} stroke={cloth ? "#d9843b" : shirt} strokeWidth={62} strokeLinecap="round" />
        <path d={`M ${el.x} ${el.y} L ${ha.x} ${ha.y}`} stroke={cloth ? "#d9843b" : skin} strokeWidth={cloth ? 56 : 44} strokeLinecap="round" />
        {cloth ? null : <path d={`M ${sh.x + (el.x - sh.x) * 0.36} ${sh.y + (el.y - sh.y) * 0.36} L ${el.x} ${el.y}`} stroke={skin} strokeWidth={50} strokeLinecap="round" />}
        {cloth ? <path d={`M ${sh.x - 6} ${sh.y - 16} C ${sh.x + 20} ${sh.y + 40} ${sh.x + 40} ${sh.y + 30} ${el.x - 30} ${el.y - 6}`} fill="none" stroke="#b5672a" strokeWidth={7} strokeLinecap="round" /> : null}
        <circle cx={ha.x + (armDown ? 0 : 16)} cy={ha.y + (armDown ? 14 : 0)} r={27} fill={skin} />
        <g transform={`translate(${cu.x} ${cu.y}) rotate(${cu.a}) scale(1 ${squeeze})`}>
          <rect x={-42} y={-40} width={84} height={80} rx={14} fill="#26324d" /><rect x={-42} y={-40} width={84} height={80} rx={14} fill="none" stroke="#5b6f9c" strokeWidth={5} />
          <path d="M -18 -40 L -18 40 M 20 -40 L 20 40" stroke="#3d4d74" strokeWidth={6} />
        </g>
        <path d={`M ${cu.x + 18} ${cu.y + 34} C ${cu.x + 60} ${cu.y + 120} ${armDown ? 480 : 520} ${armDown ? 560 : 470} 606 442`} fill="none" stroke="#1c2436" strokeWidth={9} strokeLinecap="round" />
      </g>
      {/* the monitor shows what this mistake adds */}
      <g transform="translate(596 312)">
        <rect x={0} y={0} width={180} height={158} rx={20} fill="#f4f7fb" stroke="#a9b7cc" strokeWidth={6} />
        <rect x={18} y={18} width={144} height={90} rx={10} fill={plus && k > 0.3 ? "#4a1518" : "#17304a"} />
        <text x={90} y={82} textAnchor="middle" fontFamily={look().skin.num()} fontWeight={800} fontSize={62} fill={plus && k > 0.3 ? "#ff8d85" : "#a8f0c0"}>{read}</text>
        <circle cx={48} cy={133} r={11} fill="#3f86d8" /><rect x={74} y={124} width={84} height={18} rx={9} fill="#cdd8e8" />
      </g>
      {err === "talk" ? (
        <g opacity={go(0.05, 0.4)} transform={`translate(${Math.sin(frame / 16) * 3} 0)`}>
          <path d="M 440 60 L 640 60 C 668 60 680 74 680 100 L 680 156 C 680 182 668 196 640 196 L 500 196 L 440 226 L 456 194 C 428 190 420 178 420 156 L 420 100 C 420 74 430 60 440 60 Z" fill="#ffffff" />
          {[0, 1, 2].map((i) => <rect key={i} x={456} y={90 + i * 28} width={[186, 150, 96][i] * clamp(((frame + i * 9) % 60) / 26)} height={13} rx={6} fill="#8fa3bf" />)}
        </g>
      ) : null}
      {err === "bladder" ? (
        <g transform="translate(322 500)">
          <path d="M 0 -44 C 26 -10 36 8 36 24 C 36 44 20 58 0 58 C -20 58 -36 44 -36 24 C -36 8 -26 -10 0 -44 Z" fill="#ffd45c" stroke="#a87400" strokeWidth={5} />
        </g>
      ) : null}
      {R ? (
        <g opacity={go(0.12, 0.3)}>
          <circle cx={R[0]} cy={R[1]} r={R[2] + 5 * Math.sin(frame / 7)} fill="none" stroke="#e5262b" strokeWidth={11} />
        </g>
      ) : null}
    </>
  );
};

// ------------------------------------------------------------------ night
const Sleeper: React.FC<ArtProps> = () => {
  const { frame } = useBeat();
  const b = Math.sin(frame / 26) * 7;
  return (
    <>
      <defs>
        <linearGradient id="slB" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#7c8ff0" /><stop offset="1" stopColor="#3f4fb0" /></linearGradient>
        <linearGradient id="slW" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#a87850" /><stop offset="1" stopColor="#6b4630" /></linearGradient>
        <radialGradient id="slM"><stop offset="0" stopColor="#fff1cc" stopOpacity={0.5} /><stop offset="1" stopColor="#fff1cc" stopOpacity={0} /></radialGradient>
      </defs>
      <circle cx={400} cy={420} r={360} fill="#ffffff" opacity={0.07} />
      {/* window with the moon */}
      <g>
        <rect x={470} y={70} width={220} height={250} rx={18} fill="#0c1440" stroke="#d9c6a4" strokeWidth={14} />
        <circle cx={606} cy={160} r={92} fill="url(#slM)" /><circle cx={606} cy={160} r={40} fill="#fdf3d6" /><circle cx={624} cy={148} r={36} fill="#0c1440" />
        {[[510, 120], [540, 250], [650, 262], [520, 190], [598, 280]].map(([x, y], i) => <circle key={i} cx={x} cy={y} r={3 + Math.sin(frame / 15 + i) * 1.4} fill="#ffffff" />)}
        <path d="M 580 77 L 580 313 M 477 195 L 683 195" stroke="#d9c6a4" strokeWidth={9} />
      </g>
      {/* bed */}
      <Shadow y={724} w={350} />
      <path d="M 70 330 C 70 300 92 286 118 286 C 144 286 160 302 160 330 L 160 700 L 70 700 Z" fill="url(#slW)" />
      <rect x={120} y={606} width={620} height={62} rx={14} fill="url(#slW)" /><path d="M 712 560 L 760 560 L 760 712 L 712 712 Z" fill="url(#slW)" />
      <rect x={96} y={690} width={36} height={34} rx={8} fill="#5a3a26" /><rect x={708} y={690} width={36} height={34} rx={8} fill="#5a3a26" />
      <rect x={150} y={540} width={572} height={76} rx={26} fill="#f3efe6" />
      <path d="M 162 520 C 150 466 190 446 250 452 C 318 456 344 470 344 510 C 344 548 306 556 250 556 C 196 556 168 548 162 520 Z" fill="#ffffff" /><path d="M 176 536 C 220 552 300 552 336 528" fill="none" stroke="#d7dbe8" strokeWidth={7} strokeLinecap="round" />
      {/* head on the pillow, face up */}
      <g transform="translate(262 446) rotate(-8)">
        <path d="M -66 14 C -78 -40 -36 -78 14 -72 C 58 -66 72 -30 66 6 C 60 44 26 58 -10 54 C -44 50 -60 40 -66 14 Z" fill="#eab08c" />
        <path d="M -72 22 C -92 -50 -36 -96 24 -80 C 8 -62 -26 -56 -40 -28 C -48 -10 -46 14 -52 36 Z" fill="#33241d" />
        <path d="M 6 -34 C 14 -26 26 -26 34 -34" fill="none" stroke="#33241d" strokeWidth={6} strokeLinecap="round" />
        <path d="M 60 -22 C 78 -20 80 -4 64 0" fill="#eab08c" stroke="#d4946e" strokeWidth={4} /><path d="M 38 18 C 44 22 50 22 56 18" fill="none" stroke="#a65b45" strokeWidth={5} strokeLinecap="round" />
        <ellipse cx={18} cy={4} rx={14} ry={9} fill="#e58f76" opacity={0.5} />
      </g>
      {/* the blanket breathes */}
      <path d={`M 306 566 C 300 ${488 - b} 352 ${444 - b} 432 ${446 - b} C 520 ${448 - b * 0.7} 560 486 620 482 C 680 478 728 506 736 560 L 736 628 L 306 628 Z`} fill="url(#slB)" />
      <path d={`M 306 566 C 300 ${488 - b} 352 ${444 - b} 432 ${446 - b} C 452 ${446 - b} 470 ${449 - b} 486 ${454 - b} C 420 ${470 - b} 384 520 380 628 L 306 628 Z`} fill="#ffffff" opacity={0.18} />
      {[[430, 520], [520, 560], [610, 530], [690, 580], [470, 596], [580, 600]].map(([x, y], i) => <path key={i} transform={`translate(${x} ${y - b * 0.4}) scale(0.9)`} d="M 0 -15 L 4 -4 L 15 0 L 4 4 L 0 15 L -4 4 L -15 0 L -4 -4 Z" fill="#ffe3a3" opacity={0.85} />)}
      {[0, 1, 2].map((i) => {
        const t = ((frame + i * 34) % 102) / 102;
        return <text key={i} x={336 + t * 96 + Math.sin(t * 9) * 12} y={388 - t * 230} fontFamily={look().fonts.head} fontWeight={800} fontSize={40 + t * 44} fill="#ffe3a3" opacity={Math.sin(t * Math.PI) * 0.95}>z</text>;
      })}
    </>
  );
};

/** Brain tissue through a lens: in sleep the space between the cells grows and fluid washes through it. */
const BrainWash: React.FC<ArtProps> = () => {
  const { frame, k } = useBeat();
  const open = INOUT(clamp((k - 0.2) / 0.3));
  const cells = Array.from({ length: 37 }, (_, i) => {
    // hexagonal packing
    let n = i, r = 0;
    while (n >= (r === 0 ? 1 : 6 * r)) { n -= r === 0 ? 1 : 6 * r; r++; }
    if (r === 0) return [0, 0];
    const s = Math.floor(n / r), o = n % r;
    const c = (q: number) => [Math.cos((q * Math.PI) / 3) * r, Math.sin((q * Math.PI) / 3) * r];
    const [x1, y1] = c(s), [x2, y2] = c(s + 1);
    return [x1 + ((x2 - x1) * o) / r, y1 + ((y2 - y1) * o) / r];
  });
  const step = 116;
  return (
    <>
      <defs>
        <clipPath id="bwC"><circle cx={400} cy={400} r={336} /></clipPath>
        <radialGradient id="bwN" cx="0.4" cy="0.35"><stop offset="0" stopColor="#ffc9bd" /><stop offset="1" stopColor="#e2806f" /></radialGradient>
        <linearGradient id="bwF" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#7cc8ff" /><stop offset="1" stopColor="#2f79dc" /></linearGradient>
      </defs>
      <g clipPath="url(#bwC)">
        <rect width={800} height={800} fill="url(#bwF)" />
        {Array.from({ length: 34 }, (_, i) => {
          const x = ((random(`bw${i}`) * 900 + frame * (1.2 + 3.4 * open)) % 900) - 50, y = random(`by${i}`) * 800 + Math.sin(frame / 20 + i) * 14;
          return <circle key={i} cx={x} cy={y} r={3 + random(`br${i}`) * 4} fill="#ffffff" opacity={0.3 + 0.5 * open} />;
        })}
        {/* waste carried away */}
        {Array.from({ length: 12 }, (_, i) => { const x = ((random(`wx${i}`) * 900 + frame * (0.4 + 3 * open)) % 900) - 50; return <circle key={i} cx={x} cy={random(`wy${i}`) * 800} r={8} fill="#ffcf5c" opacity={0.95} />; })}
        {cells.map(([x, y], i) => {
          const s = 1.12 - 0.19 * open + 0.012 * Math.sin(frame / 16 + i);
          return (
            <g key={i} transform={`translate(${400 + x * step} ${400 + y * step}) scale(${s}) rotate(${i * 37})`}>
              <path d="M -50 -8 C -52 -40 -22 -54 6 -52 C 38 -50 56 -26 52 4 C 48 38 22 54 -8 52 C -36 50 -49 24 -50 -8 Z" fill="url(#bwN)" />
              <circle cx={6} cy={-4} r={15} fill="#a84a44" /><circle cx={2} cy={-9} r={5} fill="#ffd9d0" />
            </g>
          );
        })}
      </g>
      <circle cx={400} cy={400} r={336} fill="none" stroke="#ffffff" strokeWidth={18} /><circle cx={400} cy={400} r={356} fill="none" stroke="#ffffff" strokeWidth={4} opacity={0.4} />
      <path d="M 196 214 C 236 156 296 118 360 104" fill="none" stroke="#ffffff" strokeWidth={14} strokeLinecap="round" opacity={0.6} />
    </>
  );
};

// ------------------------------------------------------------------ news
const Newspaper: React.FC<ArtProps> = ({ p, tx }) => {
  const { frame, m } = useBeat();
  const f = look().titleFont(m);
  const ink = "#1a1a1a";
  const lines = (x: number, y: number, w: number, n: number, seed: string) => Array.from({ length: n }, (_, i) => <rect key={`${seed}${i}`} x={x} y={y + i * 19} width={i === n - 1 ? w * 0.6 : w * (0.93 + random(`${seed}${i}`) * 0.07)} height={8} fill={ink} opacity={0.28} />);
  // the same person at five ages
  const ages = [[0.44, 0], [0.7, 0], [1, 0], [0.98, 0], [0.9, 7]];
  return (
    <g transform={`translate(400 400) rotate(${-4 + Math.sin(frame / 70) * 0.7}) translate(-400 -400)`}>
      <rect x={104} y={34} width={620} height={758} fill="#000000" opacity={0.18} transform="translate(12 16)" />
      <path d="M 96 24 L 716 24 L 716 776 L 700 770 L 660 778 L 600 770 L 540 777 L 470 770 L 400 778 L 330 770 L 260 777 L 190 770 L 130 778 L 96 770 Z" fill="#fbf7ec" />
      <rect x={124} y={48} width={564} height={6} fill={ink} />
      <text x={406} y={118} textAnchor="middle" fontFamily={f} fontWeight={900} fontSize={62} fill={ink}>{tx(p.name ?? "Bugungi dunyo")}</text>
      <rect x={124} y={138} width={564} height={2.5} fill={ink} /><rect x={124} y={174} width={564} height={2.5} fill={ink} />
      <text x={128} y={166} fontFamily={look().fonts.head} fontWeight={700} fontSize={22} fill={ink}>{tx(p.date ?? "")}</text>
      <text x={684} y={166} textAnchor="end" fontFamily={look().fonts.head} fontWeight={700} fontSize={22} fill={ink}>{tx(p.right ?? "")}</text>
      <text x={128} y={260} fontFamily={f} fontWeight={900} fontSize={p.size ?? 74} letterSpacing={-1.5} fill={ink}>{tx(p.head ?? "")}</text>
      <rect x={124} y={290} width={564} height={262} fill="#e3dccb" />
      <path d="M 124 520 L 688 500 L 688 552 L 124 552 Z" fill="#cbbf9f" />
      {ages.map(([s, bend], i) => {
        const x = 186 + i * 110, h = 208 * s, y = 530;
        const c = i === 4 ? "#d62828" : ink;
        const sway = Math.sin(frame / 18 + i * 1.3) * 1.4;
        return (
          <g key={i} transform={`translate(${x} ${y}) rotate(${bend + sway})`}>
            <circle cx={bend * 1.6} cy={-h * 0.88} r={h * 0.12 + 7} fill={c} />
            <path d={`M ${-h * 0.15} 0 L ${-h * 0.19} ${-h * 0.56} C ${-h * 0.18} ${-h * 0.76} ${h * 0.18 + bend} ${-h * 0.76} ${h * 0.19} ${-h * 0.56} L ${h * 0.15} 0 L ${h * 0.03} 0 L 0 ${-h * 0.32} L ${-h * 0.03} 0 Z`} fill={c} />
            {i === 4 ? <path d={`M ${h * 0.22} ${-h * 0.42} C ${h * 0.36} ${-h * 0.5} ${h * 0.4} ${-h * 0.44} ${h * 0.36} ${-h * 0.36} L ${h * 0.36} 0`} fill="none" stroke={ink} strokeWidth={8} strokeLinecap="round" /> : null}
          </g>
        );
      })}
      {lines(124, 580, 176, 9, "na")}
      {lines(318, 580, 176, 9, "nb")}
      <rect x={512} y={580} width={176} height={160} fill="#d62828" />
      <text x={600} y={682} textAnchor="middle" fontFamily={f} fontWeight={900} fontSize={92} fill="#ffffff">{p.big ?? "73"}</text>
      <text x={600} y={722} textAnchor="middle" fontFamily={look().fonts.head} fontWeight={700} fontSize={26} fill="#ffffff">{tx(p.unit ?? "yosh")}</text>
    </g>
  );
};

// ------------------------------------------------------------------ digital life
const Lock: React.FC<ArtProps> = ({ p }) => {
  const { frame, k, P } = useBeat();
  const open = p.open ? OUT(clamp((k - 0.4) / 0.18)) : 0;
  const n = p.dots ?? 8;
  const on = Math.floor((frame / 7) % (n + 6));
  return (
    <>
      <defs>
        <linearGradient id="lkA" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor={P.accent} /><stop offset="1" stopColor={P.alt} /></linearGradient>
        <linearGradient id="lkS" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stopColor="#f1f3ff" /><stop offset="0.5" stopColor="#a9aee0" /><stop offset="1" stopColor="#e6e8ff" /></linearGradient>
      </defs>
      <Shadow y={700} w={230} />
      {/* digits that fall and miss */}
      {Array.from({ length: 22 }, (_, i) => {
        const x = random(`lx${i}`) * 760 + 20, y = ((random(`ly${i}`) * 860 + frame * (1 + random(`lv${i}`) * 1.6)) % 860) - 30;
        const calm = clamp(Math.abs(x - 400) / 230 - 0.75);
        return <text key={i} x={x} y={y} fontFamily={look().skin.num()} fontWeight={700} fontSize={30 + random(`ls${i}`) * 16} fill={i % 3 ? P.muted : P.accent} opacity={0.6 * calm}>{Math.floor(random(`ld${i}${Math.floor(frame / 12)}`) * 10)}</text>;
      })}
      <g transform={`translate(0 ${-open * 54}) rotate(${open * -18} 510 330)`}>
        <path d="M 290 350 L 290 236 C 290 164 338 116 400 116 C 462 116 510 164 510 236 L 510 350" fill="none" stroke="url(#lkS)" strokeWidth={48} strokeLinecap="round" />
      </g>
      <rect x={216} y={318} width={368} height={310} rx={56} fill="url(#lkA)" />
      <rect x={216} y={318} width={368} height={310} rx={56} fill="none" stroke="#ffffff" strokeWidth={5} opacity={0.4} />
      <path d="M 238 372 C 240 344 256 336 286 334 L 440 334" fill="none" stroke="#ffffff" strokeWidth={12} strokeLinecap="round" opacity={0.55} />
      <circle cx={400} cy={446} r={40} fill="#14113f" /><path d="M 384 466 L 416 466 L 428 556 L 372 556 Z" fill="#14113f" />
      <g transform="translate(150 658)">
        <rect width={500} height={96} rx={26} fill="#ffffff" /><rect width={500} height={96} rx={26} fill="none" stroke={P.accent} strokeWidth={6} />
        {Array.from({ length: n }, (_, i) => <circle key={i} cx={52 + i * ((396) / Math.max(1, n - 1))} cy={48} r={i <= on ? 17 : 10} fill={i <= on ? "#14113f" : "#b9bddf"} />)}
      </g>
    </>
  );
};

const PhoneMsg: React.FC<ArtProps> = ({ p, tx }) => {
  const { frame } = useBeat();
  const ring = Math.sin(frame / 2.6) * Math.max(0, Math.sin(frame / 24)) * 1.7;
  const f = look().fonts.head;
  const rows: string[] = p.lines ?? [];
  return (
    <g transform={`rotate(${-5 + ring} 400 400)`}>
      <defs><linearGradient id="phB" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#3b4a5e" /><stop offset="1" stopColor="#141c27" /></linearGradient><linearGradient id="phS" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#eaf4fd" /><stop offset="1" stopColor="#c8e0f4" /></linearGradient></defs>
      <rect x={196} y={20} width={408} height={776} rx={66} fill="#0b1522" opacity={0.2} transform="translate(12 18)" />
      <rect x={196} y={12} width={408} height={776} rx={66} fill="url(#phB)" />
      <rect x={214} y={30} width={372} height={740} rx={50} fill="url(#phS)" /><rect x={340} y={46} width={120} height={28} rx={14} fill="#141c27" />
      <g transform="translate(236 104)">
        <circle cx={36} cy={36} r={36} fill="#e08a1e" /><path d="M 20 32 L 52 32 L 52 54 L 20 54 Z M 16 24 L 56 24 L 56 33 L 16 33 Z M 34 24 L 38 24 L 38 54 L 34 54 Z" fill="#ffffff" />
        <text x={88} y={32} fontFamily={f} fontWeight={800} fontSize={28} fill="#12202e">{tx(p.name ?? "")}</text>
        <text x={88} y={62} fontFamily={f} fontWeight={600} fontSize={22} fill="#5f7486">{tx(p.sub ?? "hozir")}</text>
      </g>
      <g>
        <path d={`M 262 208 L 538 208 C 556 208 566 218 566 236 L 566 ${300 + rows.length * 42} C 566 ${318 + rows.length * 42} 556 ${328 + rows.length * 42} 538 ${328 + rows.length * 42} L 262 ${328 + rows.length * 42} L 236 ${342 + rows.length * 42} L 240 236 C 240 218 246 208 262 208 Z`} fill="#ffffff" />
        <text x={266} y={262} fontFamily={f} fontWeight={800} fontSize={40} fill="#12202e">{tx(p.head ?? "")}</text>
        {rows.map((r, i) => <text key={i} x={266} y={310 + i * 42} fontFamily={f} fontWeight={600} fontSize={29} fill="#33475a">{tx(r)}</text>)}
      </g>
      <g transform={`translate(400 ${470 + rows.length * 26}) scale(${1 + 0.03 * Math.sin(frame / 8)})`}>
        <rect x={-150} y={-42} width={300} height={84} rx={42} fill="#1f78c1" /><text x={0} y={12} textAnchor="middle" fontFamily={f} fontWeight={800} fontSize={34} fill="#ffffff">{tx(p.cta ?? "")}</text>
      </g>
      <g transform="translate(586 60)"><circle r={52} fill="#d93a3a" /><text x={0} y={19} textAnchor="middle" fontFamily={f} fontWeight={800} fontSize={54} fill="#ffffff">1</text></g>
    </g>
  );
};

// ------------------------------------------------------------------ tea and coffee
const Steam: React.FC<{ x: number; y: number; n?: number; c?: string }> = ({ x, y, n = 3, c = "#ffffff" }) => {
  const { frame } = useBeat();
  return (
    <g fill="none" stroke={c} strokeWidth={15} strokeLinecap="round">
      {Array.from({ length: n }, (_, i) => {
        const t = ((frame + i * 26) % 78) / 78, sx = x + (i - (n - 1) / 2) * 66, w = Math.sin(t * 6 + i) * 10;
        return <path key={i} d={`M ${sx + w} ${y - t * 90} C ${sx - 22 + w} ${y - 34 - t * 90} ${sx + 22 + w} ${y - 62 - t * 90} ${sx + w} ${y - 98 - t * 90}`} opacity={Math.sin(t * Math.PI) * 0.6} />;
      })}
    </g>
  );
};
const Piyola: React.FC<ArtProps> = () => {
  const { frame } = useBeat();
  const boll = (x: number, y: number, s: number, i: number) => (
    <g key={i} transform={`translate(${x} ${y}) scale(${s})`}>
      {[-50, 0, 50].map((a) => <ellipse key={a} cx={0} cy={-26} rx={17} ry={26} fill="#ffffff" transform={`rotate(${a})`} />)}
      <path d="M -30 8 C -16 20 16 20 30 8 C 18 34 -18 34 -30 8 Z" fill="#ffffff" />
    </g>
  );
  return (
    <>
      <defs>
        <linearGradient id="pyB" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stopColor="#0f3c9c" /><stop offset="0.45" stopColor="#2766dd" /><stop offset="1" stopColor="#0c2f7d" /></linearGradient>
        <linearGradient id="pyT" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stopColor="#a9521a" /><stop offset="0.5" stopColor="#d98236" /><stop offset="1" stopColor="#a04a14" /></linearGradient>
        <clipPath id="pyC"><path d="M 118 352 C 128 520 220 644 316 664 L 484 664 C 580 644 672 520 682 352 Z" /></clipPath>
      </defs>
      <Shadow y={716} w={270} />
      <path d="M 300 660 L 500 660 L 486 706 L 314 706 Z" fill="#e9eef8" /><path d="M 314 706 L 486 706 L 484 714 L 316 714 Z" fill="#b8c4dc" />
      <path d="M 118 352 C 128 520 220 644 316 664 L 484 664 C 580 644 672 520 682 352 Z" fill="url(#pyB)" />
      <g clipPath="url(#pyC)">
        <path d="M 100 372 C 250 420 550 420 700 372 L 700 398 C 550 446 250 446 100 398 Z" fill="#ffd45c" />
        {[[172, 520, 1.1], [286, 552, 1.3], [400, 562, 1.4], [514, 552, 1.3], [628, 520, 1.1]].map(([x, y, s], i) => boll(x, y, s, i))}
        <path d="M 200 640 C 320 676 480 676 600 640" fill="none" stroke="#ffffff" strokeWidth={8} />
        <path d="M 150 380 C 160 500 220 610 300 650 L 250 660 C 160 600 120 480 116 372 Z" fill="#ffffff" opacity={0.2} />
      </g>
      <ellipse cx={400} cy={352} rx={282} ry={62} fill="#f6f8fd" /><ellipse cx={400} cy={356} rx={256} ry={50} fill="url(#pyT)" />
      <ellipse cx={400 + Math.sin(frame / 30) * 10} cy={350} rx={180} ry={26} fill="#f0b063" opacity={0.5} />
      <Steam x={400} y={290} />
    </>
  );
};
const CoffeeCup: React.FC<ArtProps> = () => {
  const { frame } = useBeat();
  return (
    <>
      <defs>
        <linearGradient id="cfC" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stopColor="#dfe3ec" /><stop offset="0.4" stopColor="#ffffff" /><stop offset="1" stopColor="#cdd3e0" /></linearGradient>
        <radialGradient id="cfK"><stop offset="0" stopColor="#c98a4e" /><stop offset="0.7" stopColor="#7a4420" /><stop offset="1" stopColor="#4a2410" /></radialGradient>
      </defs>
      <Shadow y={734} w={320} />
      <ellipse cx={390} cy={690} rx={318} ry={46} fill="#c4cad8" /><ellipse cx={390} cy={678} rx={318} ry={44} fill="#f7f9fd" /><ellipse cx={390} cy={676} rx={200} ry={24} fill="#dfe4ee" />
      <path d="M 612 412 C 740 392 750 560 588 566" fill="none" stroke="#dfe3ec" strokeWidth={44} strokeLinecap="round" />
      <path d="M 158 352 L 622 352 C 624 520 586 646 494 672 L 286 672 C 194 646 156 520 158 352 Z" fill="url(#cfC)" />
      <path d="M 160 430 L 620 430 C 618 456 614 480 608 502 L 172 502 C 166 480 162 456 160 430 Z" fill="#c0561c" />
      <ellipse cx={390} cy={352} rx={232} ry={56} fill="#ffffff" /><ellipse cx={390} cy={356} rx={208} ry={45} fill="url(#cfK)" />
      <g transform={`translate(390 356) rotate(${Math.sin(frame / 40) * 4}) scale(1 0.24)`} fill="#f3d9b4"><path d="M 0 96 C -120 20 -96 -84 -34 -80 C -12 -78 0 -56 0 -44 C 0 -56 12 -78 34 -80 C 96 -84 120 20 0 96 Z" /></g>
      <Steam x={390} y={290} />
      {[[92, 640, -20], [128, 700, 30], [672, 742, 10]].map(([x, y, a], i) => <g key={i} transform={`translate(${x} ${y}) rotate(${a})`}><ellipse rx={30} ry={20} fill="#5a2e14" /><path d="M -26 0 C -10 -8 10 8 26 0" fill="none" stroke="#2f1508" strokeWidth={5} /></g>)}
    </>
  );
};

/** Tea against coffee: both cups on one table. */
const Cups: React.FC<ArtProps> = (q) => (
  <>
    <g transform="translate(-20 250) scale(0.56)"><Piyola {...q} /></g>
    <g transform="translate(384 238) scale(0.56)"><CoffeeCup {...q} /></g>
  </>
);

// ------------------------------------------------------------------ the body, drawn as a friendly skeleton
const Skeleton: React.FC<ArtProps> = ({ p }) => {
  const { frame } = useBeat();
  const s = Math.sin(frame / 11), c = "#ffffff", e = "#d9ccf7";
  const limb = (x: number, y: number, a: number, l1: number, a2: number, l2: number, w: number, end?: React.ReactNode) => (
    <g transform={`translate(${x} ${y}) rotate(${a})`}><path d={bonePath(l1, w)} fill={c} /><g transform={`translate(0 ${-l1 - 6}) rotate(${a2})`}><path d={bonePath(l2, w * 0.8)} fill={c} /><g transform={`translate(0 ${-l2 - 4})`}>{end}</g></g></g>
  );
  const hand = <g fill={c}>{[-34, -12, 10, 32].map((a, i) => <path key={i} d={bonePath(34, 11)} transform={`rotate(${a}) translate(0 -14)`} />)}<ellipse cy={-9} rx={16} ry={13} /></g>;
  const foot = <path d="M -14 4 C -20 -14 14 -22 22 -8 L 58 -2 C 72 2 70 18 54 18 L -8 18 C -16 18 -16 10 -14 4 Z" fill={c} />;
  return (
    <g transform={`translate(0 ${Math.abs(s) * -8}) rotate(${s * 2} 400 420)`}>
      <Shadow y={786} w={170} />
      {limb(366, 520, 186 + s * 2, 120, -8, 112, 26, <g transform="rotate(182) scale(-1 1)">{foot}</g>)}
      {limb(434, 520, 174 + s * 2, 120, 8, 112, 26, <g transform="rotate(178)">{foot}</g>)}
      {/* spine, ribs, pelvis */}
      <g fill={c}>{Array.from({ length: 8 }, (_, i) => <rect key={i} x={384} y={306 + i * 23} width={32} height={18} rx={7} />)}</g>
      <g fill="none" stroke={c} strokeWidth={14} strokeLinecap="round">{[0, 1, 2, 3].map((i) => <path key={i} d={`M 396 ${322 + i * 32} C ${330 - i * 2} ${306 + i * 32} ${308 + i * 5} ${346 + i * 30} ${362 + i * 3} ${364 + i * 26} M 404 ${322 + i * 32} C ${470 + i * 2} ${306 + i * 32} ${492 - i * 5} ${346 + i * 30} ${438 - i * 3} ${364 + i * 26}`} />)}</g>
      <path d="M 330 478 C 336 462 380 472 400 488 C 420 472 464 462 470 478 C 482 512 450 536 428 526 C 416 520 384 520 372 526 C 350 536 318 512 330 478 Z" fill={c} /><circle cx={368} cy={503} r={9} fill={e} /><circle cx={432} cy={503} r={9} fill={e} />
      <path d="M 316 300 C 350 288 450 288 484 300" fill="none" stroke={c} strokeWidth={17} strokeLinecap="round" />
      {limb(312, 306, -150 + s * 9, 92, 116 + s * 12, 88, 22, hand)}
      {limb(488, 306, 34 - s * 9, 92, -22 - s * 14, 88, 22, hand)}
      {/* skull */}
      <g transform={`rotate(${s * 5} 400 270)`}>
        <rect x={386} y={256} width={28} height={40} rx={9} fill={c} />
        <path d="M 288 146 C 286 74 336 34 400 34 C 464 34 514 74 512 146 C 512 180 498 200 476 210 L 474 246 C 472 262 460 268 446 268 L 354 268 C 340 268 328 262 326 246 L 324 210 C 302 200 288 180 288 146 Z" fill={c} />
        <path d="M 300 176 C 306 196 316 204 328 210 L 330 246 C 332 262 342 268 354 268 L 372 268 C 352 262 348 230 344 212 C 320 204 306 190 300 176 Z" fill={e} opacity={0.7} />
        <ellipse cx={350} cy={156} rx={30} ry={33} fill="#2a1450" /><ellipse cx={450} cy={156} rx={30} ry={33} fill="#2a1450" />
        <circle cx={350 + s * 7} cy={154} r={11} fill="#ffe14d" /><circle cx={450 + s * 7} cy={154} r={11} fill="#ffe14d" />
        <path d="M 400 182 L 388 206 L 412 206 Z" fill="#2a1450" />
        <path d="M 344 230 C 376 246 424 246 456 230" fill="none" stroke="#2a1450" strokeWidth={9} strokeLinecap="round" />{[368, 390, 411, 433].map((x) => <path key={x} d={`M ${x} 230 L ${x} 250`} stroke="#2a1450" strokeWidth={6} strokeLinecap="round" />)}
      </g>
      {p.ask === false ? null : [[176, 176, -14, 120], [640, 128, 12, 150], [664, 420, 8, 96]].map(([x, y, a, z], i) => <text key={i} x={x} y={y + Math.sin(frame / 16 + i * 2) * 12} textAnchor="middle" transform={`rotate(${a} ${x} ${y})`} fontFamily={look().fonts.head} fontWeight={900} fontSize={z} fill={["#ffe14d", "#7ce8ff", "#ffe14d"][i]}>?</text>)}
    </g>
  );
};

export const ARTS_MORE: Record<string, React.FC<ArtProps>> = {
  bpSeat: BpSeat, sleeper: Sleeper, brainWash: BrainWash, newspaper: Newspaper, lock: Lock, phoneMsg: PhoneMsg, piyola: Piyola, coffeeCup: CoffeeCup, cups: Cups, skeleton: Skeleton,
};
