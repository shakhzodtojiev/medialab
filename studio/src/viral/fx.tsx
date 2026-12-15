/**
 * Sound + visual effects, placed on the exact animation events of every beat (timing.ts).
 * Sounds: studio/public/sfx/viral/<template>/<role>.wav (made by `uv run python -m src.audio.viral_sfx`),
 * each template has its own sound character for the same roles. Visual effects (shake, shockwave ring,
 * particle burst, confetti, flash, red alarm flash, light streak, zoom pulse) are chosen per
 * template and role, so a stamp shakes the paper, a VS hit flashes, a correct answer throws confetti.
 */
import { Audio } from "@remotion/media";
import React from "react";
import { AbsoluteFill, Sequence, random, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { parseWords } from "./parts";
import type { Style } from "./styles";
import { T, layout, words } from "./timing";
import type { ViralSpec } from "./types";
import { Bloom, PAPER_HALF, cutOf, type Vx } from "./vfx";

export type Role =
  | "intro" | "cut" | "hi" | "num" | "count" | "land" | "stamp" | "good" | "bad" | "msg" | "typing" | "tick"
  | "split" | "vs" | "row" | "result" | "phone" | "sparkle" | "night"
  // keynote vfx: one sound per cut kind, the marker stroke and the sticker
  | "paper" | "zoom" | "whip" | "mask" | "marker" | "sticker";
export type Fx = "shake" | "ring" | "burst" | "confetti" | "flash" | "redflash" | "streak" | "pulse" | "bloom" | "nudge";
export type Cue = { f: number; role: Role; vol: number; fx: Fx[] };

const VOL: Record<Role, number> = {
  intro: 0.9, cut: 0.45, hi: 0.45, num: 0.9, count: 0.22, land: 0.9, stamp: 1, good: 0.7, bad: 0.6, msg: 0.6,
  typing: 0.22, tick: 0.3, split: 0.7, vs: 1, row: 0.6, result: 0.9, phone: 0.5, sparkle: 0.35, night: 0.5,
  paper: 0.75, zoom: 0.6, whip: 0.45, mask: 0.5, marker: 0.35, sticker: 0.6,
};

/** default visual effect per role, then per-template overrides */
const FX: Partial<Record<Role, Fx[]>> = {
  intro: ["flash", "shake"], num: ["shake", "ring"], land: ["shake", "ring"], stamp: ["shake", "ring"], good: ["burst"],
  vs: ["flash", "shake", "ring"], row: ["pulse"], result: ["confetti"], hi: ["pulse"], bad: ["redflash"], split: ["streak"],
};
const FX_TPL: Record<string, Partial<Record<Role, Fx[]>>> = {
  neon: { intro: ["streak", "ring"], num: ["shake", "ring", "streak"], hi: ["pulse"] },
  paper: { hi: [], intro: ["shake"] },
  messenger: { hi: [], msg: ["pulse"], intro: [] },
  dusk: { intro: ["streak"], hi: [] },
  hazard: { intro: ["redflash", "shake"], num: ["shake", "redflash", "ring"], hi: ["pulse"], cut: ["shake"] },
  arena: { intro: ["flash", "shake", "ring"], cut: ["flash"], hi: ["pulse"] },
  confetti: { good: ["confetti"], intro: ["confetti"] },
};

/** the keynote look's soft punch (vfx "punch"): zoom pulse and light bloom (no shake, no full-frame filters) */
const FX_KEY: Partial<Record<Role, Fx[]>> = {
  intro: ["bloom"], num: ["pulse", "bloom"], land: ["pulse", "bloom"], stamp: ["pulse"], vs: ["pulse", "bloom"],
  good: ["pulse"], split: ["bloom"], result: ["confetti"], phone: ["pulse", "bloom"],
};

/** sound pack folder: the keynote pack (real recorded sounds, src/audio/keynote_sfx.py) under the vfx, else the template's */
export const sfxPack = (st: Style, vx?: Vx) => (vx && Object.values(vx).some(Boolean) ? "keynote" : st.id);

export function cuesFor(spec: ViralSpec, st: Style, fps: number, vx?: Vx): Cue[] {
  const out: Cue[] = [];
  const key = !!vx && Object.values(vx).some(Boolean);
  const fxOf = (r: Role) => (vx?.punch ? FX_KEY[r] ?? [] : FX_TPL[st.id]?.[r] ?? FX[r] ?? []);
  const add = (f: number, role: Role, vol = 1) => out.push({ f: Math.max(0, Math.round(f)), role, vol: VOL[role] * vol, fx: fxOf(role) });
  const beats = layout(spec, fps);
  let wasNight = false;
  beats.forEach(({ b, from, dur }, i) => {
    const at = (k: number) => from + k * dur;
    if (i === 0) {
      // the modern look opens quietly: no intro hit and no bloom on frame 0 (the owner disliked the noisy opening)
      if (!key) add(0, "intro");
    } else if (!key || !vx) add(from - 3, "cut");
    else {
      const kind = cutOf(i, vx);
      if (kind === "paper") add(from - PAPER_HALF + 1, "paper");
      else if (kind !== "fade") add(from - 3, kind === "push" ? "whip" : kind);
      else add(from - 3, "cut");
    }
    if (key && vx?.stickers && b.sticker) add(from + 10, "sticker");
    if (key && vx?.light && i === beats.length - 1 && i > 0) add(from + 2, "sparkle", 0.8);
    // highlighted words land (max 3 per beat, 5 frames apart; one in the modern look)
    const text = b.type === "chat" ? "" : b.text ?? "";
    if (text) {
      const w0 = words(b, dur, st.anim === "type");
      // the modern word reveal starts right after the cut (parts.tsx Kinetic)
      const w = key && vx?.words && w0.at <= 10 ? { at: 1, per: Math.min(w0.per, 2) } : w0;
      let last = -99, n = 0, drawn = false;
      parseWords(text).forEach((wd, j) => {
        const f = from + w.at + j * w.per + 3;
        if (wd.hi && f - last >= 5 && n < (key ? 1 : 3)) { add(f, "hi"); last = f; n++; }
        if (wd.hi && !drawn && key && vx?.marker && b.type !== "myth") { add(f + 6, "marker"); drawn = true; }
      });
    }
    switch (b.type) {
      case "hook": if (b.art) add(at(0.1), "sparkle"); break;
      case "point":
        if (b.n != null) { add(from + 1, "num"); if (st.id === "hazard") add(at(0.05), "bad", 0.7); }
        else if (b.icon) add(from + 6, "sparkle");
        break;
      case "stat":
        for (let f = at(T.statCount[0]); f < at(T.statCount[1]); f += 3) add(f, "count");
        add(at(T.statCount[1]), "land");
        break;
      case "myth": add(at(T.mythStamp) + 3, "stamp"); break;
      case "fact": add(from + T.factTick, "good"); break;
      case "split": add(at(T.splitDivider[0]), "split"); add(at(T.splitArrow), "good"); break;
      case "slider": add(at(0.12), "split"); add(at(0.5), "row"); break;
      case "versus": add(from + T.vsBadge, "vs"); (b.rows ?? []).forEach((_, j, a) => add(at(T.rowAt(j, a.length)), "row")); break;
      case "chat": (b.messages ?? []).forEach((m, j, a) => {
        const k = T.msgAt(j, a.length);
        if (m.who === "a") for (let f = at(k - T.typing); f < at(k) - 2; f += 4) add(f, "typing");
        add(at(k), "msg");
      }); break;
      case "time":
        (b.time ?? "").split("").forEach((c, j) => { if (c !== ":") add(from + j * 3 + 4, "tick"); });
        if (b.night && !wasNight) add(from, "night");
        break;
      case "quiz": for (let f = at(T.quizTimer[0]); f < at(T.quizTimer[1]); f += fps) add(f, "tick"); break;
      case "result": add(at(T.resultNeedle[0]), "sparkle"); add(at(T.resultPill), "result"); break;
      case "art": add(at(0.05), "sparkle"); break;
      case "cta": add(at(T.ctaPhone), "phone"); break;
    }
    wasNight = !!b.night;
  });
  return (key ? sparse(out) : out).sort((a, b) => a.f - b.f);
}

/** sound weight in the modern look: a cut or a landing beats a beat's own event, which beats a small accent */
const RANK: Partial<Record<Role, number>> = {
  intro: 3, cut: 3, paper: 3, zoom: 3, whip: 3, mask: 3, num: 3, land: 3, vs: 3, stamp: 3, result: 3, good: 3, bad: 3,
  split: 2, msg: 2, row: 2, phone: 2, night: 2, hi: 1, marker: 1, sparkle: 1, sticker: 1,
};
/** roles that come as a run (counter, typing, timer): never thinned */
const RUN: Role[] = ["count", "typing", "tick"];

/** fewer, clearer sounds (research 2026-12-15: a few sound moments read as designed, one on every event as a
 *  template pack): of two different sounds less than 0.4 s apart only the weightier one plays, and hits land
 *  one frame before their picture */
function sparse(cues: Cue[]): Cue[] {
  const kept: Cue[] = [];
  const rank = (c: Cue) => RANK[c.role] ?? 2;
  for (const c of [...cues].sort((a, b) => rank(b) - rank(a) || a.f - b.f)) {
    if (!RUN.includes(c.role) && kept.some((k) => !RUN.includes(k.role) && k.role !== c.role && Math.abs(k.f - c.f) < 12 && rank(k) >= rank(c))) continue;
    kept.push(["num", "land", "vs", "stamp"].includes(c.role) ? { ...c, f: Math.max(0, c.f - 1) } : c);
  }
  return kept;
}

/* ------------------------------------------------------------------ sound */

export const SfxTrack: React.FC<{ cues: Cue[]; tpl: string; volume: number }> = ({ cues, tpl, volume }) => (
  <>
    {cues.map((c, i) => (
      <Sequence key={i} from={c.f} layout="none" name={`sfx ${c.role}`}>
        <Audio src={staticFile(`sfx/viral/${tpl}/${c.role}.wav`)} volume={Math.min(1, c.vol * volume)} />
      </Sequence>
    ))}
  </>
);

/* ------------------------------------------------------------------ camera: shake + zoom pulse */

export const Camera: React.FC<{ cues: Cue[]; children: React.ReactNode }> = ({ cues, children }) => {
  const f = useCurrentFrame();
  let x = 0, y = 0, r = 0, s = 1;
  for (const c of cues) {
    const d = f - c.f;
    if (d < 0 || d > 16) continue;
    if (c.fx.includes("nudge")) { const a = 7 * Math.exp(-d / 3); x += a * Math.sin(d * 2.6); y += a * 0.5 * Math.cos(d * 3.1); }
    if (c.fx.includes("shake")) {
      const a = 26 * Math.exp(-d / 3.5) * Math.min(1, c.vol + 0.2);
      x += a * Math.sin(d * 2.9 + c.f);
      y += a * 0.7 * Math.cos(d * 3.7 + c.f);
      r += a * 0.03 * Math.sin(d * 2.1);
    }
    if (c.fx.includes("pulse")) s += 0.022 * Math.exp(-d / 3);
  }
  return <AbsoluteFill style={{ transform: `translate(${x}px, ${y}px) rotate(${r}deg) scale(${s})` }}>{children}</AbsoluteFill>;
};

/* ------------------------------------------------------------------ overlays */

const Ring: React.FC<{ d: number; color: string }> = ({ d, color }) => {
  const { width, height } = useVideoConfig();
  const R = Math.max(width, height) * 0.75 * (1 - Math.exp(-d / 6));
  return <div style={{ position: "absolute", left: width / 2 - R, top: height / 2 - R, width: R * 2, height: R * 2, borderRadius: "50%", border: `${Math.max(2, 26 - d * 1.4)}px solid ${color}`, opacity: Math.max(0, 0.8 - d / 18), boxShadow: `0 0 40px ${color}` }} />;
};

const Burst: React.FC<{ d: number; seed: string; colors: string[] }> = ({ d, seed, colors }) => {
  const { width, height } = useVideoConfig();
  return (
    <>
      {Array.from({ length: 22 }, (_, i) => {
        const a = (i / 22) * Math.PI * 2 + random(`${seed}a${i}`) * 0.4;
        const v = 24 + random(`${seed}v${i}`) * 26;
        const px = width / 2 + Math.cos(a) * v * d * (1 - d / 60);
        const py = height / 2 + Math.sin(a) * v * d * (1 - d / 60) + 0.6 * d * d;
        const sz = 10 + random(`${seed}s${i}`) * 16;
        return <div key={i} style={{ position: "absolute", left: px - sz / 2, top: py - sz / 2, width: sz, height: sz, borderRadius: i % 3 ? "50%" : 3, background: colors[i % colors.length], opacity: Math.max(0, 1 - d / 24), boxShadow: `0 0 12px ${colors[i % colors.length]}` }} />;
      })}
    </>
  );
};

const Confetti: React.FC<{ d: number; seed: string; colors: string[] }> = ({ d, seed, colors }) => {
  const { width } = useVideoConfig();
  return (
    <>
      {Array.from({ length: 90 }, (_, i) => {
        const x0 = random(`${seed}x${i}`) * width;
        const vy = 14 + random(`${seed}y${i}`) * 18;
        const sway = Math.sin(d / 5 + i) * 40;
        const py = -40 + vy * d + (random(`${seed}o${i}`) - 0.5) * 200;
        return <div key={i} style={{ position: "absolute", left: x0 + sway, top: py, width: 30, height: 16, borderRadius: 3, background: colors[i % colors.length], transform: `rotate(${d * (8 + i % 7) + i * 30}deg) scaleX(${Math.cos(d / 3 + i)})`, opacity: d > 50 ? Math.max(0, 1 - (d - 50) / 10) : 1 }} />;
      })}
    </>
  );
};

const Streak: React.FC<{ d: number; color: string }> = ({ d, color }) => {
  const { width, height } = useVideoConfig();
  const p = d / 14;
  if (p > 1) return null;
  return <div style={{ position: "absolute", left: -width * 0.6 + p * width * 2.2, top: -height * 0.2, width: width * 0.25, height: height * 1.4, transform: "rotate(18deg)", background: `linear-gradient(90deg, transparent, ${color}66, #ffffff99, ${color}66, transparent)`, filter: "blur(6px)", mixBlendMode: "screen" }} />;
};

export const FxOverlay: React.FC<{ cues: Cue[]; st: Style }> = ({ cues, st }) => {
  const f = useCurrentFrame();
  const colors = [st.accent, st.accent2, "#ffffff", st.good];
  const live = cues.filter((c) => f >= c.f && f - c.f < 70 && c.fx.length);
  return (
    <AbsoluteFill style={{ pointerEvents: "none", overflow: "hidden" }}>
      {live.map((c, i) => {
        const d = f - c.f, k = `${c.f}${c.role}${i}`;
        return (
          <React.Fragment key={k}>
            {c.fx.includes("ring") && d < 20 ? <Ring d={d} color={st.accent} /> : null}
            {c.fx.includes("bloom") && d < 14 ? <Bloom d={d} color={st.accent} /> : null}
            {c.fx.includes("burst") && d < 26 ? <Burst d={d} seed={k} colors={colors} /> : null}
            {c.fx.includes("confetti") ? <Confetti d={d} seed={k} colors={["#fde047", "#22d3ee", "#f472b6", "#ffffff", "#22c55e"]} /> : null}
            {c.fx.includes("streak") ? <Streak d={d} color={st.accent} /> : null}
            {c.fx.includes("flash") && d < 7 ? <AbsoluteFill style={{ background: "#ffffff", opacity: 0.35 * (1 - d / 7) }} /> : null}
            {c.fx.includes("redflash") && d < 12 ? <AbsoluteFill style={{ boxShadow: `inset 0 0 ${220 - d * 8}px ${st.id === "hazard" ? "#ff1f1f" : st.bad}`, background: "rgba(255,30,30,0.10)", opacity: 1 - d / 12 }} /> : null}
          </React.Fragment>
        );
      })}
    </AbsoluteFill>
  );
};
