/**
 * One renderer per beat type. Layout adapts to vertical (reel, safe area y 290-1480) and horizontal (film).
 * Signature looks per template (giant numerals in neon, hazard banner in hazard, …) are switched on `st.id`.
 */
import React, { useContext } from "react";
import { AbsoluteFill, Easing, interpolate } from "remotion";
import { ScriptCtx, Tx, useTx } from "../docfilm/script";
import { CLINIC, CLINIC_LATIN } from "../medkit/brand";
import { ArtPanel, EASE, Hi, Icon, Kinetic, PeopleGrid, VCtx, clamp, extrude, fit, plain, pop, shineBg, span, useV } from "./parts";
import { HandRing } from "./vfx";
import type { Beat } from "./types";
import { T, words } from "./timing";

/** content box */
const useBox = () => {
  const v = useV();
  // vertical: the content stays clear of the apps' header (pill at y 272) and their caption and buttons below
  return v.V ? { ...v, x: 70, y: 340, w: 940, h: 1100 } : { ...v, x: 110, y: 130, w: 1700, h: 830 };
};

const Box: React.FC<{ children: React.ReactNode; row?: boolean; gap?: number }> = ({ children, row, gap = 40 }) => {
  const b = useBox();
  return (
    <div style={{ position: "absolute", left: b.x, top: b.y, width: b.w, height: b.h, display: "flex", flexDirection: row && !b.V ? "row" : "column", alignItems: "center", justifyContent: "center", gap }}>
      {children}
    </div>
  );
};

const Pill: React.FC<{ text: string; bg: string; color: string; size?: number; rot?: number; o?: number; s?: number }> = ({ text, bg, color, size = 34, rot = 0, o = 1, s = 1 }) => {
  const { st } = useV();
  return (
    <div style={{ display: "inline-block", padding: `${size * 0.28}px ${size * 0.8}px`, borderRadius: size, background: bg, color, fontSize: size, fontWeight: st.weight, fontStyle: st.italic ? "italic" : undefined,
      letterSpacing: 1.5, textTransform: "uppercase", transform: `rotate(${st.clean ? 0 : rot}deg) scale(${s})`, opacity: o, whiteSpace: "nowrap", boxShadow: st.clean ? undefined : "0 10px 30px -10px rgba(0,0,0,0.5)" }}>
      {text}
    </div>
  );
};

/* ------------------------------------------------------------------ hook */
const Hook: React.FC<{ b: Beat }> = ({ b }) => {
  const v = useBox();
  const text = b.text ?? "";
  const q = plain(text).trim().endsWith("?");
  const size = fit(text, v.w, v.V ? 130 : 120, v.V ? 4 : 2.6, v.st);
  // the opening beat stands complete on frame 0: pill and object are there at once, the object animates in place
  const sp = (a: number, z: number) => (v.open && v.st.clean ? 1 : span(v.k, a, z));
  return (
    <>
      {q ? (
        <div style={{ position: "absolute", left: 0, right: 0, top: v.V ? 240 : 0, textAlign: "center", fontSize: v.V ? 1100 : 900, lineHeight: 1, fontWeight: 900, color: v.st.accent,
          opacity: (v.st.clean ? 0.05 : 0.1) * sp(0, 0.15), transform: v.st.clean ? `scale(${1 + v.k * 0.04})` : `rotate(${Math.sin(v.frame / 25) * 6}deg) scale(${1 + v.k * 0.08})` }}>?</div>
      ) : null}
      <Box gap={v.V ? (b.art ? 36 : 50) : 40} row={!!b.art}>
        <div style={{ display: "flex", flexDirection: "column", alignItems: b.art && !v.V ? "flex-start" : "center", gap: b.art ? 22 : 30, flex: b.art && !v.V ? 1 : undefined }}>
          {b.sub ? <Pill text={b.sub} bg={v.st.accent} color={v.st.accentInk} o={sp(0, 0.08)} /> : null}
          <Kinetic text={text} size={b.art ? Math.min(size, v.V ? (b.sub ? 96 : 104) : 96) : size} {...words(b, v.dur, v.st.anim === "type")} align={b.art && !v.V ? "left" : "center"} />
        </div>
        {b.art ? <div style={{ opacity: sp(0.1, 0.25), transform: `translateY(${(1 - sp(0.1, 0.3)) * 60}px)` }}><ArtPanel art={b.art} w={v.V ? 900 : 820} h={v.V ? 420 : 600} /></div> : null}
      </Box>
    </>
  );
};

/* ------------------------------------------------------------------ point */
const Numeral: React.FC<{ n: number; size: number }> = ({ n, size }) => {
  const v = useV();
  const s = pop(v.frame, 0, v.fps, 10);
  if (v.st.id === "neon")
    return (
      <div style={{ fontSize: size, fontWeight: 800, lineHeight: 0.9, color: "transparent", WebkitTextStroke: `${size * 0.025}px ${v.st.accent}`, backgroundImage: `linear-gradient(180deg, ${v.st.accent2}, ${v.st.accent} 90%)`,
        WebkitBackgroundClip: "text", backgroundClip: "text", filter: `drop-shadow(0 0 30px ${v.st.accent2}aa)`, transform: `translateX(${(1 - s) * -400}px) skewX(${(1 - clamp(s)) * -20}deg)` }}>
        {n}
      </div>
    );
  if (v.st.id === "hazard")
    return (
      <div style={{ display: "flex", alignItems: "center", gap: 24, transform: `rotate(-3deg) scale(${interpolate(clamp(v.frame / 6), [0, 1], [2, 1])})`, opacity: clamp(v.frame / 3) }}>
        <div style={{ background: v.st.accent, color: v.st.accentInk, padding: "6px 30px", fontSize: size * 0.32, fontWeight: 700, letterSpacing: 3, boxShadow: "0 10px 0 rgba(0,0,0,0.5)" }}><Tx>ХАТО</Tx> №{n}</div>
        <svg width={size * 0.34} height={size * 0.34} viewBox="-50 -50 100 100">
          <g stroke={v.st.accent2} strokeWidth={22} strokeLinecap="round"><path d="M -32 -32 L 32 32" strokeDasharray="91" strokeDashoffset={91 * (1 - span(v.k, 0.05, 0.12))} /><path d="M 32 -32 L -32 32" strokeDasharray="91" strokeDashoffset={91 * (1 - span(v.k, 0.1, 0.17))} /></g>
        </svg>
      </div>
    );
  const d = size * 0.6;
  if (v.st.clean)
    return (
      <div style={{ width: d, height: d, borderRadius: "50%", background: `linear-gradient(135deg, ${v.st.accent}, ${v.st.accent2})`, color: "#ffffff", display: "flex", alignItems: "center", justifyContent: "center",
        fontSize: d * 0.5, fontWeight: 700, opacity: clamp(v.frame / 8), transform: `scale(${0.9 + 0.1 * EASE(clamp(v.frame / 12))})`,
        boxShadow: `0 0 ${36 + 10 * Math.sin(v.frame / 24)}px ${v.st.accent}77` }}>
        {n}
      </div>
    );
  return (
    <div style={{ width: d, height: d, borderRadius: "50%", backgroundColor: v.st.accent, ...shineBg(v.frame, 90, 0.5), color: v.st.accentInk, display: "flex", alignItems: "center", justifyContent: "center", fontSize: d * 0.55, fontWeight: 900,
      transform: `scale(${s}) rotateY(${Math.sin(v.frame / 30) * 14}deg)`, boxShadow: `0 ${d * 0.07}px 0 ${v.st.edge}, 0 ${d * 0.16}px ${d * 0.2}px rgba(0,0,0,0.4), 0 0 0 ${10 + 6 * Math.sin(v.frame / 6)}px ${v.st.accent}33` }}>
      {n}
    </div>
  );
};

const Point: React.FC<{ b: Beat }> = ({ b }) => {
  const v = useBox();
  const text = b.text ?? "";
  const size = fit(text, b.art && !v.V ? 820 : v.w, v.V ? 104 : 92, v.V ? 3.5 : 2.4, v.st);
  const numSize = v.st.id === "neon" ? (v.V ? (b.art ? 250 : 420) : 380) : v.V ? 230 : 200;
  return (
    <Box gap={v.V ? 46 : 60} row={!!b.art || v.st.id === "neon"}>
      <div style={{ display: "flex", flexDirection: v.V || v.st.id !== "neon" ? "column" : "row", alignItems: "center", gap: v.V ? 30 : 50, flex: !v.V ? 1 : undefined }}>
        {b.n != null ? <Numeral n={b.n} size={numSize} /> : null}
        <div style={{ display: "flex", flexDirection: "column", alignItems: v.V || (!b.art && v.st.id !== "neon") ? "center" : "flex-start", gap: 22 }}>
          {b.icon && !b.art ? <div style={{ transform: `scale(${pop(v.frame, 6, v.fps)})` }}><Icon name={b.icon} size={v.V ? 150 : 130} color={v.st.accent} /></div> : null}
          <Kinetic text={text} size={size} {...words(b, v.dur, false)} align={v.V || (!b.art && v.st.id !== "neon") ? "center" : "left"} />
          {b.sub ? <div style={{ fontSize: size * 0.42, fontWeight: 500, color: v.st.id === "dusk" ? v.ink : v.st.muted, opacity: span(v.k, 0.3, 0.4), textAlign: v.V ? "center" : undefined, maxWidth: v.V ? 900 : 1000 }}>{b.sub}</div> : null}
        </div>
      </div>
      {b.art ? <div style={{ opacity: span(v.k, 0.12, 0.25) }}><ArtPanel art={b.art} w={v.V ? 900 : 760} h={v.V ? (b.n != null ? 440 : 520) : 560} /></div> : null}
    </Box>
  );
};

/* ------------------------------------------------------------------ stat */
const Stat: React.FC<{ b: Beat }> = ({ b }) => {
  const v = useBox();
  const val = Math.round((b.value ?? 0) * span(v.k, T.statCount[0], T.statCount[1], (x) => 1 - Math.pow(1 - x, 3)));
  const numSize = v.V ? 250 : 280;
  const text = b.text ?? "";
  const size = fit(text, v.V ? v.w : 900, v.V ? 68 : 70, 3, v.st);
  return (
    <Box row={!!b.grid} gap={v.V ? 40 : 90}>
      <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 20, flex: !v.V && b.grid ? 1 : undefined }}>
        <div style={v.st.clean ? { position: "relative", fontSize: numSize * 1.1, fontWeight: 800, lineHeight: 0.95, letterSpacing: "-0.04em", fontVariantNumeric: "tabular-nums", backgroundImage: `linear-gradient(180deg, ${v.st.accent2}, ${v.st.accent})`, WebkitBackgroundClip: "text", backgroundClip: "text", color: "transparent", filter: `drop-shadow(0 0 ${30 + 10 * Math.sin(v.frame / 24)}px ${v.st.accent}88)` } : { fontSize: numSize, fontWeight: 900, lineHeight: 0.95, color: v.st.accent, fontVariantNumeric: "tabular-nums", transform: `scale(${0.9 + 0.1 * pop(v.frame, 0, v.fps)})`,
          textShadow: `${extrude(v.st.edge, numSize, 10)}, 0 0 60px ${v.st.accent}66` }}>
          {b.prefix ?? ""}{val}<span style={{ fontSize: numSize * 0.55 }}>{b.suffix ?? ""}</span>
          {v.st.clean && v.vx.marker ? <HandRing k={span(v.k, T.statCount[1], T.statCount[1] + 0.14)} color={v.st.accent2} /> : null}
        </div>
        <Kinetic text={text} size={size} {...words(b, v.dur, false)} />
      </div>
      {b.art && !b.grid ? <div style={{ opacity: span(v.k, 0.15, 0.3) }}><ArtPanel art={b.art} w={v.V ? 900 : 760} h={v.V ? 460 : 560} /></div> : null}
      {b.grid ? (
        <div style={{ opacity: span(v.k, 0.15, 0.3) }}>
          <PeopleGrid total={b.grid.total} mark={b.grid.mark} k={span(v.k, 0.2, 0.7)} size={v.V ? 560 : 620} color={v.st.accent} off={v.st.dark ? "rgba(255,255,255,0.16)" : "rgba(0,0,0,0.14)"} />
        </div>
      ) : null}
    </Box>
  );
};

/* ------------------------------------------------------------------ myth / fact */
const Myth: React.FC<{ b: Beat; fact?: boolean }> = ({ b, fact }) => {
  const tx = useTx();
  const v = useBox();
  const text = b.text ?? "";
  const size = fit(text, v.V ? 820 : 1300, v.V ? 88 : 84, 3, v.st);
  const st = v.st;
  const stampK = clamp((v.frame - v.dur * T.mythStamp) / 6);
  const shake = !fact && stampK > 0 && stampK < 1 ? Math.sin(v.frame * 3) * 10 : 0;
  const color = fact ? st.good : st.bad;
  return (
    <Box gap={40}>
      <Pill text={tx(fact ? "ҲАҚИҚАТ" : "АФСОНА?")} bg={color} color="#ffffff" size={v.V ? 46 : 42} s={pop(v.frame, 0, v.fps)} rot={fact ? 0 : -2} />
      <div style={{ position: "relative", background: st.panel, color: st.panelInk, borderRadius: 28, padding: v.V ? "60px 50px" : "60px 80px", maxWidth: v.V ? 940 : 1450,
        transform: st.clean ? undefined : `translateX(${shake}px) rotate(${fact ? 0 : -1}deg)`,
        boxShadow: st.clean ? `inset 0 1px 0 rgba(255,255,255,0.08), 0 0 0 1px rgba(255,255,255,0.06), 0 30px 60px -24px rgba(0,0,0,0.9)` : `0 30px 70px -30px rgba(0,0,0,0.6), 0 0 0 4px ${color}, 0 0 50px ${color}66`,
        opacity: span(v.k, 0, 0.1) }}>
        {fact ? (
          <div style={{ position: "absolute", top: -60, right: -30, transform: `scale(${pop(v.frame, T.factTick, v.fps, 9)})` }}>
            <svg width={130} height={130} viewBox="-50 -50 100 100"><circle r={46} fill={st.good} /><path d="M -22 2 L -6 18 L 24 -16" fill="none" stroke="#fff" strokeWidth={11} strokeLinecap="round" strokeLinejoin="round" strokeDasharray="70" strokeDashoffset={70 * (1 - span(v.k, 0.1, 0.25))} /></svg>
          </div>
        ) : null}
        <div style={{ position: "relative", opacity: !fact && st.dark ? 1 - 0.55 * stampK : 1 }}>
          {/* a claim that gets struck out keeps its key word without the marker stroke */}
          <VCtx.Provider value={{ st, font: v.font, V: v.V, dur: v.dur, still: v.still, night: v.night, vx: fact ? v.vx : { ...v.vx, marker: false } }}>
            <Kinetic text={text} size={size} {...words(b, v.dur, false)} color={st.panelInk} />
          </VCtx.Provider>
          {!fact && st.clean ? <div style={{ position: "absolute", left: -10, right: -10, top: "50%", height: 8, borderRadius: 4, background: st.bad, transform: `scaleX(${EASE(stampK)})`, transformOrigin: "0 50%" }} /> : null}
        </div>
        {!fact && !st.clean ? (
          <div style={{ position: "absolute", left: "50%", top: "50%", transform: `translate(-50%,-50%) rotate(-14deg) scale(${interpolate(stampK, [0, 1], [2.6, 1])})`, opacity: stampK,
            border: `10px solid ${st.bad}`, color: st.bad, padding: "8px 34px", borderRadius: 18, fontSize: v.V ? 110 : 120, fontWeight: 800, letterSpacing: 6,
            ...(st.dark ? { background: "transparent", boxShadow: `0 0 40px ${st.bad}, inset 0 0 24px ${st.bad}66`, textShadow: `0 0 24px ${st.bad}, 0 0 4px #000` } : { background: "rgba(255,255,255,0.75)", mixBlendMode: "multiply" as const }) }}>
            <Tx>АФСОНА</Tx>
          </div>
        ) : null}
      </div>
      {b.sub ? <div style={{ fontSize: size * 0.5, color: st.muted, fontWeight: 500, maxWidth: v.V ? 900 : 1300, textAlign: "center", opacity: span(v.k, 0.35, 0.5) }}>{b.sub}</div> : null}
      {b.art ? <div style={{ opacity: span(v.k, 0.15, 0.3), transform: `translateY(${(1 - span(v.k, 0.15, 0.35)) * 50}px)` }}><ArtPanel art={b.art} w={v.V ? 880 : 900} h={v.V ? 440 : 420} /></div> : null}
    </Box>
  );
};

/* ------------------------------------------------------------------ split (before / after) */
const Split: React.FC<{ b: Beat }> = ({ b }) => {
  const v = useV();
  const div = span(v.k, T.splitDivider[0], T.splitDivider[1]);
  const sides = [b.left, b.right];
  const half = (i: number): React.CSSProperties =>
    v.V ? { position: "absolute", left: 0, right: 0, top: i ? v.height / 2 : 0, height: v.height / 2 } : { position: "absolute", top: 0, bottom: 0, left: i ? v.width / 2 : 0, width: v.width / 2 };
  return (
    <AbsoluteFill>
      {sides.map((s, i) => {
        if (!s) return null;
        const bad = (s.tone ?? (i ? "good" : "bad")) === "bad";
        const o = i ? div : 1;
        const kk = i ? span(v.k, 0.45, 0.65) : span(v.k, 0, 0.2);
        return (
          <div key={i} style={{ ...half(i), background: bad ? "linear-gradient(160deg, #1f2730, #3b4552)" : `linear-gradient(160deg, ${v.st.accent}, #ff7b00)`, opacity: o,
            clipPath: i ? (v.V ? `inset(0 0 ${100 - div * 100}% 0)` : `inset(0 ${100 - div * 100}% 0 0)`) : undefined,
            display: "flex", flexDirection: v.V ? "row" : "column", alignItems: "center", justifyContent: "center", gap: v.V ? 30 : 34, padding: v.V ? (i ? "40px 50px 430px" : "300px 50px 40px") : "120px 70px" }}>
            {s.art ? <div style={{ transform: `scale(${0.85 + 0.15 * kk})` }}><ArtPanel art={s.art} w={v.V ? 430 : 700} h={v.V ? 430 : 380} dark={bad} gray={bad ? 0.8 : 0} /></div> : null}
            <div style={{ display: "flex", flexDirection: "column", gap: 18, alignItems: v.V ? "flex-start" : "center", maxWidth: v.V ? 470 : 760 }}>
              <Pill text={s.label} bg={bad ? "#0d1117" : "#ffffff"} color={bad ? "#8ecae6" : "#1d1d1d"} size={v.V ? 28 : 32} s={0.8 + 0.2 * kk} />
              {s.text ? <div style={{ fontSize: v.V ? 54 : 60, fontWeight: 800, lineHeight: 1.08, color: bad ? "#e6edf3" : "#1d1d1d", textAlign: v.V ? "left" : "center", opacity: kk }}>{s.text}</div> : null}
              {(s.items ?? []).map((it, j) => (
                <div key={j} style={{ display: "flex", alignItems: "center", gap: 14, fontSize: v.V ? 38 : 40, fontWeight: 700, color: bad ? "#c9d4df" : "#1d1d1d", opacity: span(v.k, (i ? 0.55 : 0.1) + j * 0.06, (i ? 0.62 : 0.17) + j * 0.06) }}>
                  <span style={{ width: 46, height: 46, borderRadius: 23, flex: "none", background: bad ? "#ff4d5e" : "#1d1d1d", color: bad ? "#fff" : v.st.accent, display: "flex", alignItems: "center", justifyContent: "center", fontSize: 30 }}>{bad ? "✕" : "✓"}</span>
                  {it}
                </div>
              ))}
            </div>
          </div>
        );
      })}
      <div style={v.V ? { position: "absolute", left: 0, top: v.height / 2 - 5, height: 10, width: v.width * div, background: "#ffffff", boxShadow: "0 0 30px #fff" }
        : { position: "absolute", top: 0, left: v.width / 2 - 5, width: 10, height: v.height * div, background: "#ffffff", boxShadow: "0 0 30px #fff" }} />
      <div style={{ position: "absolute", left: v.width / 2 - 70, top: v.height / 2 - 70, width: 140, height: 140, borderRadius: 70, background: "#ffffff", color: "#1d1d1d", display: "flex", alignItems: "center", justifyContent: "center",
        fontSize: 70, fontWeight: 900, transform: `scale(${pop(v.frame, Math.round(v.dur * T.splitArrow), v.fps)}) rotate(${v.V ? 90 : 0}deg)`, boxShadow: "0 0 40px rgba(255,255,255,0.7)" }}>➜</div>
    </AbsoluteFill>
  );
};

/* ------------------------------------------------------------------ slider (before / after over two objects) */
const INOUT = Easing.bezier(0.65, 0, 0.35, 1);
const Slider: React.FC<{ b: Beat }> = ({ b }) => {
  const v = useBox();
  const st = v.st;
  const W = v.V ? 940 : 1400, H = v.V ? 600 : 620;
  // the divider starts on the right (left object), sweeps to the left edge (right object), then rests in the middle
  const a = span(v.k, 0.12, 0.42, INOUT), c = span(v.k, 0.5, 0.64);
  const x = interpolate(a, [0, 1], [0.97, 0.03]) + 0.47 * c;
  const ctx = { st, font: v.font, V: v.V, dur: v.dur, still: v.still, night: v.night, vx: { ...v.vx, parallax: false } };
  const label = (t: string | undefined, right: boolean, o: number) => (
    <div style={{ position: "absolute", top: 26, [right ? "right" : "left"]: 26, padding: "10px 24px", borderRadius: 999, background: right ? `linear-gradient(135deg, ${st.accent}, ${st.accent2})` : "rgba(255,255,255,0.14)",
      color: "#ffffff", fontSize: v.V ? 34 : 36, fontWeight: 700, letterSpacing: 1, opacity: o, zIndex: 3 }}>{t}</div>
  );
  const sideText = (s: Beat["left"], right: boolean, o: number) => (
    <div style={{ flex: 1, display: "flex", flexDirection: "column", gap: 10, alignItems: "flex-start", opacity: o, transform: `translateY(${(1 - o) * 20}px)`,
      paddingLeft: right ? 26 : 0, borderLeft: right ? `3px solid ${st.accent}66` : undefined }}>
      <div style={{ fontSize: v.V ? 30 : 32, fontWeight: 700, letterSpacing: 2, color: right ? st.accent : st.muted, textTransform: "uppercase" }}>{s?.label}</div>
      {s?.text ? <Kinetic text={s.text} size={v.V ? 46 : 50} at={0} per={0} align="left" upper={false} lineHeight={1.12} /> : null}
    </div>
  );
  return (
    <Box gap={v.V ? 40 : 34}>
      {b.text ? <Kinetic text={b.text} size={fit(b.text, v.w, v.V ? 92 : 84, 2, st)} {...words(b, v.dur, false)} /> : null}
      <div style={{ position: "relative", width: W, height: H, opacity: span(v.k, 0.02, 0.1) }}>
        <VCtx.Provider value={ctx}>
          {b.right?.art ? <div style={{ position: "absolute", inset: 0 }}><ArtPanel art={b.right.art} w={W} h={H} /></div> : null}
          {b.left?.art ? <div style={{ position: "absolute", inset: 0, clipPath: `inset(0 ${(1 - x) * 100}% 0 0)` }}><ArtPanel art={b.left.art} w={W} h={H} gray={0.25} /></div> : null}
        </VCtx.Provider>
        {label(b.left?.label, false, clamp((x - 0.2) / 0.15))}
        {label(b.right?.label, true, clamp((0.8 - x) / 0.15))}
        <div style={{ position: "absolute", left: x * W - 3, top: -12, bottom: -12, width: 6, borderRadius: 3, background: "#ffffff", boxShadow: `0 0 24px rgba(255,255,255,0.8), 0 0 60px ${st.accent}` , zIndex: 4 }} />
        <div style={{ position: "absolute", left: x * W - 46, top: H / 2 - 46, width: 92, height: 92, borderRadius: 46, background: "#ffffff", display: "flex", alignItems: "center", justifyContent: "center", zIndex: 5,
          boxShadow: `0 10px 30px rgba(0,0,0,0.5), 0 0 40px ${st.accent}88` }}>
          <svg width={56} height={56} viewBox="-50 -50 100 100"><g fill="none" stroke="#1c1c1e" strokeWidth={10} strokeLinecap="round" strokeLinejoin="round"><path d="M -14 -22 L -34 0 L -14 22" /><path d="M 14 -22 L 34 0 L 14 22" /></g></svg>
        </div>
      </div>
      <div style={{ display: "flex", gap: 40, width: W }}>
        {sideText(b.left, false, span(v.k, 0.04, 0.14))}
        {sideText(b.right, true, span(v.k, 0.3, 0.42))}
      </div>
    </Box>
  );
};

/* ------------------------------------------------------------------ versus */
const Versus: React.FC<{ b: Beat }> = ({ b }) => {
  const v = useBox();
  const rows = b.rows ?? [];
  const colW = v.V ? 380 : 620;
  const head = (s: Beat["left"], i: number) => (
    <div style={{ width: colW, textAlign: "center", fontSize: v.V ? 72 : 80, fontWeight: 900, fontStyle: v.st.clean ? "normal" : "italic", color: "#fff", textShadow: v.st.clean ? undefined : extrude(v.st.edge, v.V ? 72 : 80),
      transform: `translateX(${(1 - EASE(span(v.k, 0, 0.12))) * (i ? 500 : -500)}px)` }}>
      {s?.label}
    </div>
  );
  return (
    <Box gap={v.V ? 34 : 30}>
      {b.text ? <Kinetic text={b.text} size={v.V ? 64 : 60} {...words(b, v.dur, false)} /> : null}
      <div style={{ display: "flex", alignItems: "center", justifyContent: "center", gap: v.V ? 20 : 60 }}>
        {head(b.left, 0)}
        <div style={{ width: v.V ? 130 : 160, height: v.V ? 130 : 160, flex: "none", borderRadius: "50%", background: v.st.accent, color: v.st.accentInk, display: "flex", alignItems: "center", justifyContent: "center",
          fontSize: v.V ? 64 : 80, fontWeight: 900, fontStyle: "italic", transform: `scale(${pop(v.frame, T.vsBadge, v.fps, 8) * (1 + 0.05 * Math.sin(v.frame / 4))}) rotate(-8deg)`, boxShadow: `0 10px 0 ${v.st.edge}, 0 0 50px ${v.st.accent}`,
          ...(v.st.clean ? { width: v.V ? 96 : 120, height: v.V ? 96 : 120, background: "rgba(255,255,255,0.1)", color: "#f5f5f7", fontSize: v.V ? 40 : 48, fontWeight: 600, fontStyle: "normal", transform: "none", boxShadow: "none", opacity: span(v.k, 0.05, 0.12) } : {}) }}>VS</div>
        {head(b.right, 1)}
      </div>
      {rows.map((r, i) => {
        const at = T.rowAt(i, rows.length);
        const k = span(v.k, at, at + 0.08);
        const cell = (t: string, win: boolean, side: number) => (
          <div style={{ width: colW, padding: "16px 10px", borderRadius: v.st.clean ? 22 : 18, textAlign: "center", fontSize: v.V ? 48 : 52, fontWeight: v.st.clean ? 700 : 900, fontStyle: v.st.clean ? "normal" : "italic",
            background: win ? (v.st.clean ? `linear-gradient(135deg, ${v.st.accent}, ${v.st.accent2})` : v.st.accent) : v.st.clean ? "#1c1c1e" : "rgba(0,0,0,0.35)", color: win ? v.st.accentInk : "#ffffff",
            transform: `translateX(${(1 - k) * (side ? (v.st.clean ? 40 : 120) : v.st.clean ? -40 : -120)}px)`, opacity: k,
            boxShadow: v.st.clean ? (win ? `0 0 34px ${v.st.accent}55` : "0 0 0 1px rgba(255,255,255,0.06)") : win ? `0 0 34px ${v.st.accent}aa` : undefined }}>
            {win ? "✓ " : ""}{t}
          </div>
        );
        return (
          <div key={i} style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 8 }}>
            <div style={{ fontSize: v.V ? 32 : 34, fontWeight: 600, color: "#ffffff", opacity: k, letterSpacing: 2, textTransform: "uppercase", padding: "4px 22px", borderRadius: 999, background: "rgba(0,0,0,0.5)" }}>{r.label}</div>
            <div style={{ display: "flex", gap: v.V ? 20 : 220 }}>{cell(r.l, r.win === "l", 0)}{cell(r.r, r.win === "r", 1)}</div>
          </div>
        );
      })}
    </Box>
  );
};

/* ------------------------------------------------------------------ chat */
const Chat: React.FC<{ b: Beat }> = ({ b }) => {
  const v = useBox();
  const msgs = b.messages ?? [];
  const W = v.V ? 940 : 1100;
  const fs = v.V ? 44 : 42;
  return (
    <Box gap={0}>
      <div style={{ width: W, background: v.st.clean ? "#111113" : v.st.dark ? "rgba(10,16,30,0.78)" : "rgba(255,255,255,0.55)", borderRadius: v.st.clean ? 48 : 40, overflow: "hidden", opacity: span(v.k, 0, 0.08),
        border: v.st.clean ? "1px solid rgba(255,255,255,0.08)" : v.st.dark ? `2px solid ${v.st.accent}66` : undefined, boxShadow: v.st.clean ? "0 30px 60px -24px rgba(0,0,0,0.9)" : v.st.dark ? `0 30px 80px -30px rgba(0,0,0,0.8), 0 0 60px ${v.st.accent}33` : "0 30px 80px -30px rgba(20,33,43,0.45)" }}>
        <div style={{ display: "flex", alignItems: "center", gap: 20, padding: "22px 30px", background: v.st.clean ? "rgba(255,255,255,0.05)" : v.st.accent, color: "#fff", borderBottom: v.st.clean ? "1px solid rgba(255,255,255,0.06)" : undefined }}>
          <div style={{ width: 72, height: 72, borderRadius: 36, background: "#ffffff", display: "flex", alignItems: "center", justifyContent: "center" }}><Icon name={b.icon ?? "doctor"} size={56} color={v.st.accent} /></div>
          <div style={{ display: "flex", flexDirection: "column" }}>
            <div style={{ fontSize: 38, fontWeight: 800 }}>{b.name ?? <Tx>Уролог</Tx>}</div>
            <div style={{ fontSize: 26, opacity: 0.85 }}><Tx>онлайн</Tx></div>
          </div>
        </div>
        <div style={{ display: "flex", flexDirection: "column", gap: 22, padding: v.V ? "34px 26px 40px" : "30px 34px 34px", minHeight: v.V ? 800 : 520, justifyContent: "flex-end" }}>
          {msgs.map((m, i) => {
            const at = T.msgAt(i, msgs.length);
            const typing = m.who === "a" && v.k > at - T.typing && v.k < at;
            if (v.k < at && !typing) return null;
            const q = m.who === "q";
            // at least one letter: an empty bubble for one frame makes the whole chat jump
            const chars = Math.max(1, Math.round(plain(m.text).length * span(v.k, at, at + 0.1, (x) => x)));
            return (
              <div key={i} style={{ alignSelf: q ? "flex-start" : "flex-end", maxWidth: "82%", transform: `scale(${pop(v.frame, Math.round(at * v.dur) - (typing ? 10 : 0), v.fps, 13)})`, transformOrigin: q ? "0 100%" : "100% 100%" }}>
                <div style={{ padding: "20px 28px", borderRadius: 30, borderBottomLeftRadius: q ? 8 : 30, borderBottomRightRadius: q ? 30 : 8, background: q ? (v.st.clean ? "#2c2c2e" : v.st.dark ? "#18243a" : "#ffffff") : v.st.clean ? v.st.accent : `linear-gradient(135deg, ${v.st.accent}, #1f6fe0)`, color: q ? v.st.ink : "#ffffff",
                  fontSize: fs, fontWeight: v.st.clean ? 500 : 600, lineHeight: 1.25, boxShadow: v.st.clean ? (q ? undefined : `0 0 30px ${v.st.accent}44`) : q ? "0 6px 16px rgba(0,0,0,0.25)" : `0 0 30px ${v.st.accent}66` }}>
                  {typing ? (
                    <span style={{ letterSpacing: 8 }}>{[0, 1, 2].map((d) => <span key={d} style={{ opacity: 0.35 + 0.65 * Math.abs(Math.sin(v.frame / 5 + d)) }}>●</span>)}</span>
                  ) : (
                    <TypeText text={m.text} chars={chars} />
                  )}
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </Box>
  );
};

/** reveals `chars` characters; *starred* words keep the highlight */
const TypeText: React.FC<{ text: string; chars: number }> = ({ text, chars }) => {
  let left = chars;
  const parts = text.split(/(\*[^*]+\*)/).filter(Boolean);
  return (
    <>
      {parts.map((p, i) => {
        const hi = p.startsWith("*");
        const t = p.replace(/\*/g, "");
        const shown = t.slice(0, Math.max(0, left));
        left -= t.length;
        return hi ? <b key={i} style={{ color: "inherit", textDecoration: "underline", textDecorationThickness: 4, textUnderlineOffset: 8 }}>{shown}</b> : <span key={i}>{shown}</span>;
      })}
    </>
  );
};

/* ------------------------------------------------------------------ time (a day) */
const Time: React.FC<{ b: Beat }> = ({ b }) => {
  const v = useBox();
  const t = b.time ?? "00:00";
  const text = b.text ?? "";
  const size = fit(text, b.art && !v.V ? 800 : v.w, v.V ? 84 : 76, 3, v.st);
  const night = !!b.night;
  return (
    <Box row={!!b.art} gap={v.V ? 40 : 70}>
      <div style={{ display: "flex", flexDirection: "column", alignItems: v.V || !b.art ? "center" : "flex-start", gap: 26, flex: b.art && !v.V ? 1 : undefined }}>
        <div style={{ display: "flex", alignItems: "center", gap: 20, padding: "16px 34px", background: v.st.clean ? "#1c1c1e" : night || v.st.dark ? "rgba(10,10,32,0.78)" : "rgba(255,255,255,0.85)", border: v.st.clean ? "1px solid rgba(255,255,255,0.08)" : v.st.dark ? `2px solid ${v.st.accent}88` : undefined,
          borderRadius: v.st.clean ? 40 : 30, boxShadow: v.st.clean ? "0 30px 60px -24px rgba(0,0,0,0.9)" : v.st.dark ? `0 0 40px ${v.st.accent}55, 0 20px 50px -20px rgba(0,0,0,0.6)` : "0 20px 50px -20px rgba(0,0,0,0.4)" }}>
          <svg width={86} height={86} viewBox="-50 -50 100 100">
            <circle r={44} fill="none" stroke={night ? v.st.accent2 : v.st.accent} strokeWidth={8} />
            <path d={`M 0 0 L 0 -28`} stroke={night || v.st.dark ? "#fff" : v.st.ink} strokeWidth={8} strokeLinecap="round" transform={`rotate(${v.frame * 6})`} />
            <path d={`M 0 0 L 20 0`} stroke={night || v.st.dark ? "#fff" : v.st.ink} strokeWidth={8} strokeLinecap="round" transform={`rotate(${v.frame * 0.5})`} />
          </svg>
          <div style={{ display: "flex", fontSize: v.V ? 150 : 140, fontWeight: 800, fontVariantNumeric: "tabular-nums", color: night || v.st.dark ? "#ffffff" : v.st.ink, lineHeight: 1, textShadow: v.st.dark && !v.st.clean ? `0 0 30px ${v.st.accent}` : undefined }}>
            {t.split("").map((c, i) => {
              const kk = clamp((v.frame - i * 3) / 8);
              return <span key={i} style={{ display: "inline-block", transform: `translateY(${(1 - EASE(kk)) * -60}px)`, opacity: kk }}>{c}</span>;
            })}
          </div>
        </div>
        <Kinetic text={text} size={size} {...words(b, v.dur, false)} align={v.V || !b.art ? "center" : "left"} />
        {b.sub ? <div style={{ fontSize: size * 0.45, color: v.ink, opacity: 0.75 * span(v.k, 0.35, 0.5), fontWeight: 500, textAlign: v.V ? "center" : undefined }}>{b.sub}</div> : null}
      </div>
      {b.art ? <div style={{ opacity: span(v.k, 0.12, 0.25) }}><ArtPanel art={b.art} w={v.V ? 900 : 780} h={v.V ? 500 : 560} dark={night} /></div> : null}
    </Box>
  );
};

/* ------------------------------------------------------------------ quiz */
const Quiz: React.FC<{ b: Beat }> = ({ b }) => {
  const tx = useTx();
  const v = useBox();
  const st = v.st;
  const text = b.text ?? "";
  const size = fit(text, v.V ? 780 : 1200, v.V ? 72 : 70, 3, st, false);
  const of = b.of ?? 5, n = b.n ?? 1;
  const btn = (label: string, c: string, ph: number) => (
    <div style={{ flex: 1, padding: v.V ? "28px 0" : "26px 0", borderRadius: 26, background: c, color: "#ffffff", textAlign: "center", fontSize: v.V ? 64 : 60,
      transform: st.clean ? undefined : `scale(${(0.9 + 0.1 * pop(v.frame, 12 + ph * 4, v.fps)) * (1 + 0.04 * Math.max(0, Math.sin(v.frame / 7 + ph * Math.PI)))})`, boxShadow: st.clean ? undefined : `0 10px 0 rgba(0,0,0,0.2), 0 0 40px ${c}66`,
      fontWeight: st.clean ? 700 : 900 }}>
      {label}
    </div>
  );
  return (
    <Box gap={v.V ? 40 : 34}>
      <div style={{ display: "flex", gap: 14 }}>
        {Array.from({ length: of }, (_, i) => (
          <div key={i} style={{ width: i + 1 === n ? 70 : 26, height: 26, borderRadius: 13, background: i + 1 < n ? st.accent : i + 1 === n ? "#ffffff" : "rgba(255,255,255,0.35)" }} />
        ))}
      </div>
      <div style={{ position: "relative", width: v.V ? 920 : 1360, background: st.panel, color: st.panelInk, borderRadius: 44, padding: v.V ? "70px 60px 50px" : "60px 80px 50px", display: "flex", flexDirection: "column", gap: 44,
        boxShadow: st.clean ? "inset 0 1px 0 rgba(255,255,255,0.08), 0 0 0 1px rgba(255,255,255,0.06), 0 30px 60px -24px rgba(0,0,0,0.9)" : st.dark ? `0 40px 80px -30px rgba(0,0,0,0.7), 0 0 0 3px ${st.accent2}88, 0 0 60px ${st.accent2}44` : "0 40px 80px -30px rgba(0,0,0,0.5)",
        transform: st.clean ? `translateY(${(1 - EASE(clamp(v.frame / 12))) * 40}px)` : `scale(${pop(v.frame, 0, v.fps, 11)}) rotate(${(1 - clamp(v.frame / 10)) * -4}deg)`, opacity: st.clean ? clamp(v.frame / 10) : undefined }}>
        <div style={{ position: "absolute", top: -36, left: "50%", transform: "translateX(-50%)" }}>
          <Pill text={tx(`Савол ${n}/${of}`)} bg={st.accent} color={st.accentInk} size={v.V ? 38 : 34} />
        </div>
        <Kinetic text={text} size={size} {...words(b, v.dur, false)} color={st.panelInk} upper={false} />
        <div style={{ display: "flex", gap: 30 }}>{btn(tx("ҲА"), st.good, 0)}{btn(tx("ЙЎҚ"), st.bad, 1)}</div>
        <div style={{ height: 14, borderRadius: 7, background: st.dark ? "rgba(255,255,255,0.1)" : "rgba(0,0,0,0.08)", overflow: "hidden" }}>
          <div style={{ height: "100%", width: `${(1 - span(v.k, T.quizTimer[0], T.quizTimer[1], (x) => x)) * 100}%`, background: `linear-gradient(90deg, ${st.accent2}, ${st.bg2})` }} />
        </div>
      </div>
      {b.art ? <div style={{ opacity: span(v.k, 0.1, 0.25) }}><ArtPanel art={b.art} w={v.V ? 880 : 900} h={v.V ? 380 : 380} /></div> : null}
    </Box>
  );
};

/* ------------------------------------------------------------------ quiz result */
const Result: React.FC<{ b: Beat }> = ({ b }) => {
  const v = useBox();
  const st = v.st;
  const frac = clamp((b.score ?? 3) / (b.of ?? 5));
  const a = -180 + 180 * frac * span(v.k, T.resultNeedle[0], T.resultNeedle[1]);
  const R = v.V ? 360 : 320;
  const text = b.text ?? "";
  const size = fit(text, v.V ? v.w : 1400, v.V ? 80 : 76, 3, st);
  return (
    <Box gap={v.V ? 40 : 30}>
      <svg width={R * 2 + 60} height={R + 80} viewBox={`${-R - 30} ${-R - 30} ${R * 2 + 60} ${R + 80}`}>
        <defs><linearGradient id="vResG" x1="0" x2="1"><stop offset="0" stopColor={st.good} /><stop offset="0.5" stopColor={st.accent} /><stop offset="1" stopColor={st.bad} /></linearGradient></defs>
        <path d={`M ${-R} 0 A ${R} ${R} 0 0 1 ${R} 0`} fill="none" stroke="url(#vResG)" strokeWidth={56} strokeLinecap="round" />
        <g transform={`rotate(${a})`}><path d={`M 0 -14 L ${R - 50} 0 L 0 14 Z`} fill="#ffffff" /><circle r={30} fill="#ffffff" /></g>
      </svg>
      <Kinetic text={text} size={size} {...words(b, v.dur, false)} />
      {b.sub ? <Pill text={b.sub} bg={st.accent} color={st.accentInk} size={v.V ? 44 : 42} s={pop(v.frame, Math.round(v.dur * T.resultPill), v.fps)} /> : null}
    </Box>
  );
};

/* ------------------------------------------------------------------ art */
const ArtBeat: React.FC<{ b: Beat }> = ({ b }) => {
  const v = useBox();
  const text = b.text ?? "";
  const size = fit(text, v.w, v.V ? 84 : 76, v.V ? 2.6 : 1.4, v.st);
  return (
    <Box gap={v.V ? 50 : 36}>
      {text ? <Kinetic text={text} size={size} {...words(b, v.dur, false)} /> : null}
      {b.art ? <div style={{ opacity: span(v.k, 0.03, 0.15) }}><ArtPanel art={b.art} w={v.V ? 940 : 1500} h={v.V ? 720 : 640} /></div> : null}
    </Box>
  );
};

/* ------------------------------------------------------------------ clinic call */
const Cta: React.FC<{ b: Beat }> = ({ b }) => {
  const v = useBox();
  const st = v.st;
  const ring = Math.sin(v.frame / 2.2) * 12 * (Math.floor(v.frame / 25) % 2);
  const contact = useContext(ScriptCtx) === "latin" ? CLINIC_LATIN : CLINIC;
  const clinic = v.clinic === false ? null : contact;
  const name = b.name ?? clinic?.name;
  const phone = b.phone ?? clinic?.phone;
  const address = b.address ?? clinic?.address.join(" ");
  return (
    <Box gap={v.V ? 44 : 34}>
      {b.text ? <Kinetic text={b.text} size={v.V ? 88 : 84} {...words(b, v.dur, false)} /> : null}
      {name ? <div style={{ fontSize: v.V ? 46 : 44, fontWeight: 800, letterSpacing: 2, textAlign: "center", color: v.ink, maxWidth: v.V ? 900 : 1400, opacity: span(v.k, 0.08, 0.2), textTransform: "uppercase" }}>{name}</div> : null}
      {phone ? <div style={st.clean ? { display: "flex", alignItems: "center", gap: 28, padding: v.V ? "26px 48px" : "26px 60px", borderRadius: 999, background: `linear-gradient(135deg, ${st.accent}, ${st.accent2})`, color: "#ffffff",
        opacity: clamp((v.frame - v.dur * T.ctaPhone) / 10), transform: `translateY(${(1 - EASE(clamp((v.frame - v.dur * T.ctaPhone) / 14))) * 30}px)`, boxShadow: `0 30px 60px -24px rgba(0,0,0,0.9), 0 0 ${50 + 14 * Math.sin(v.frame / 20)}px ${st.accent}77` }
        : { display: "flex", alignItems: "center", gap: 28, padding: v.V ? "26px 44px" : "26px 56px", borderRadius: 999, backgroundColor: st.accent, ...shineBg(v.frame, 75, 0.55), color: st.accentInk,
        transform: `scale(${pop(v.frame, Math.round(v.dur * T.ctaPhone), v.fps, 10)})`, boxShadow: `0 12px 0 ${st.edge}, 0 0 0 ${12 + 8 * Math.sin(v.frame / 5)}px ${st.accent}40, 0 30px 50px -10px rgba(0,0,0,0.5)` }}>
        <svg width={v.V ? 84 : 80} height={v.V ? 84 : 80} viewBox="-50 -50 100 100" style={{ transform: `rotate(${st.clean ? 0 : ring}deg)` }}>
          <path fill={st.clean ? "#ffffff" : st.accentInk} d="M -30 -38 c 8 -6 16 -4 20 4 l 8 16 c 3 6 1 12 -4 16 l -8 6 c 6 14 16 24 30 30 l 6 -8 c 4 -5 10 -7 16 -4 l 16 8 c 8 4 10 12 4 20 l -8 10 c -6 7 -16 10 -26 6 c -36 -14 -58 -36 -72 -72 c -4 -10 -1 -20 6 -26 Z" transform="scale(0.85)" />
        </svg>
        <span style={{ fontSize: v.V ? 76 : 84, fontWeight: st.clean ? 700 : 900, fontVariantNumeric: "tabular-nums", whiteSpace: "nowrap", letterSpacing: st.clean ? "-0.02em" : undefined }}>{phone}</span>
      </div> : null}
      {address ? (
        <div style={{ fontSize: v.V ? 34 : 32, fontWeight: 500, textAlign: "center", color: v.ink, opacity: 0.85 * span(v.k, 0.3, 0.45), maxWidth: 900 }}>
          {address}
        </div>
      ) : null}
      {b.sub ? <div style={{ fontSize: v.V ? 40 : 38, fontWeight: 800, color: st.accent, opacity: span(v.k, 0.4, 0.55) }}>{b.sub}</div> : null}
      {b.share ? (
        <div style={{ display: "flex", alignItems: "center", gap: 16, padding: "14px 30px", borderRadius: 999, background: "rgba(255,255,255,0.08)", color: v.ink,
          fontSize: v.V ? 38 : 36, fontWeight: 600, opacity: span(v.k, 0.42, 0.56), transform: `translateY(${(1 - EASE(span(v.k, 0.42, 0.6))) * 16}px)` }}>
          <svg width={v.V ? 40 : 38} height={v.V ? 40 : 38} viewBox="0 0 24 24" fill="none" stroke={st.accent} strokeWidth={2.2} strokeLinecap="round" strokeLinejoin="round">
            <path d="M22 2 11 13" /><path d="M22 2 15 22l-4-9-9-4 20-7Z" />
          </svg>
          {b.share}
        </div>
      ) : null}
    </Box>
  );
};

export const BeatView: React.FC<{ b: Beat }> = ({ b }) => <BeatBody b={b} />;

const BeatBody: React.FC<{ b: Beat }> = ({ b }) => {
  switch (b.type) {
    case "hook": return <Hook b={b} />;
    case "point": return <Point b={b} />;
    case "stat": return <Stat b={b} />;
    case "myth": return <Myth b={b} />;
    case "fact": return <Myth b={b} fact />;
    case "split": return <Split b={b} />;
    case "slider": return <Slider b={b} />;
    case "versus": return <Versus b={b} />;
    case "chat": return <Chat b={b} />;
    case "time": return <Time b={b} />;
    case "quiz": return <Quiz b={b} />;
    case "result": return <Result b={b} />;
    case "art": return <ArtBeat b={b} />;
    case "cta": return <Cta b={b} />;
  }
  return null;
};

export { Hi };
