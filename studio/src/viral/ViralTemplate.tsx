/**
 * ViralVideo (reel 1080x1920 or film 1920x1080, render 4K with --scale 2) and ViralCover (both orientations)
 * from one ViralSpec. The look comes from styleOf(spec.style); beats come from spec.beats.
 */
import { Audio } from "@remotion/media";
import React from "react";
import { AbsoluteFill, CalculateMetadataFunction, interpolate, Sequence, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { GoldDefs } from "../docfilm/kit";
import { ScriptCtx } from "../docfilm/script";
import { setDocStyle } from "../docfilm/theme";
import { BeatView } from "./beats";
import { ArtPanel, Backdrop, BrandPill, Hi, Sparkles, VCtx, clamp, extrude, fit, pop } from "./parts";
import { fontOf, keynoteOf, styleOf, type Style } from "./styles";
import type { ViralSpec } from "./types";
import { layout } from "./timing";
import { Camera, FxOverlay, SfxTrack, cuesFor, sfxPack } from "./fx";
import { CAPTION_FIT, Captions } from "./captions";
import { Leak, PAPER_HALF, PaperSweep, cutOf, enterStyle, vxOf, type CutKind } from "./vfx";
export { beatSec } from "./timing";

export const viralCalculateMetadata: CalculateMetadataFunction<ViralSpec> = async ({ props }) => {
  let spec = props;
  if (props.propsFile) {
    const res = await fetch(staticFile(props.propsFile));
    spec = { ...props, ...(await res.json()) };
  }
  const fps = spec.fps ?? 30;
  const total = layout(spec, fps).reduce((a, x) => a + x.dur, 0);
  return { props: spec, fps, durationInFrames: Math.max(1, total) };
};

/** enter cut of a beat (the template's own), short fade out at its end. `calm` (spec `fx: false`) keeps the cut but
 *  drops what jolts the eye: no shake, no colour shift, no white flash. */
const BeatFrame: React.FC<{ st: Style; dur: number; first: boolean; last: boolean; calm: boolean; kind?: CutKind; children: React.ReactNode }> = ({ st, dur, first, last, calm, kind, children }) => {
  const f = useCurrentFrame();
  const { fps, width } = useVideoConfig();
  const t = first ? 99 : f;
  const e = clamp(t / 10);
  // with the modern cuts the old beat only dims (the next one enters over it at once): a fade to black between
  // beats left 5-8 nearly empty frames that read as a freeze
  const out = last ? 1 : interpolate(f, [dur - 4, dur], [1, kind ? 0.35 : 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  let style: React.CSSProperties = {};
  let flash = 0;
  switch (st.cut) {
    case "whip": style = { transform: `translateX(${(1 - e) * width * 0.7}px)`, filter: e < 1 ? `blur(${(1 - e) * 24}px)` : undefined }; break;
    case "fade": style = { opacity: e }; break;
    case "slideUp": style = { transform: `translateY(${(1 - e) * 160}px)`, opacity: e }; break;
    case "dissolve": style = { opacity: clamp(t / 14), filter: t < 14 ? `blur(${(1 - t / 14) * 14}px)` : undefined }; break;
    case "slam": style = { transform: `scale(${interpolate(clamp(t / 6), [0, 1], [1.5, 1])}) rotate(${interpolate(clamp(t / 6), [0, 1], [-4, 0])}deg)`, opacity: clamp(t / 3) }; break;
    case "flash": style = { transform: `scale(${1.08 - 0.08 * e})` }; flash = calm ? 0 : 1 - clamp(t / 7); break;
    case "bounce": { const s = pop(t, 0, fps, 9); style = { transform: `scale(${0.6 + 0.4 * s})`, opacity: clamp(t / 4) }; break; }
  }
  if (kind) style = enterStyle(kind, t, width);
  return (
    <AbsoluteFill style={{ opacity: out }}>
      <AbsoluteFill style={style}>{children}</AbsoluteFill>
      {flash > 0 ? <AbsoluteFill style={{ background: "#ffffff", opacity: 0.35 * flash }} /> : null}
    </AbsoluteFill>
  );
};

/** the clean Apple look over the template (default), or the template's own older look (spec `look: "classic"`) */
const lookOf = (spec: ViralSpec): { base: Style; st: Style } => {
  const base = styleOf(spec.style ?? spec.template);
  return { base, st: spec.look !== "classic" ? keynoteOf(base, spec.accent, spec.accent2) : base };
};

export const ViralVideo: React.FC<ViralSpec> = (spec) => {
  setDocStyle("golden"); // DocFilm objects used as beat art keep their golden palette
  const { base, st } = lookOf(spec);
  const font = fontOf(st.id);
  const frame = useCurrentFrame();
  const { fps, width, height, durationInFrames } = useVideoConfig();
  const V = height > width;
  const beats = layout(spec, fps);
  const vx = React.useMemo(() => vxOf(spec), [spec]);
  const cues = React.useMemo(() => cuesFor(spec, base, fps, vx), [spec, base, fps, vx]);
  // with a voice the effects sit lower under it
  const sfxVol = spec.sfxVolume ?? (spec.audio ? 0.55 : 1);
  // music sits low under a voice, a bit higher in a silent cut; it fades in and out with the video
  const musicVol = spec.musicVolume ?? (spec.audio ? 0.12 : 0.3);
  const calm = spec.fx === false;
  const capt = !!spec.captions?.length;
  const fx = !calm || vx.punch;
  const moving = vx.moves || vx.paper;
  // sky template: day/night mix follows the beats, with a 15-frame blend at each cut
  const cur = beats.findIndex((x) => frame >= x.from && frame < x.from + x.dur);
  const nightOf = (i: number) => (beats[i]?.b.night ? 1 : 0);
  const night = cur <= 0 ? nightOf(Math.max(0, cur)) : interpolate(frame - beats[cur].from, [0, 15], [nightOf(cur - 1), nightOf(cur)], { extrapolateRight: "clamp" });
  return (
    <ScriptCtx.Provider value={spec.script ?? "cyrillic"}>
    <AbsoluteFill style={{ fontFamily: font, overflow: "hidden" }}>
      <GoldDefs />
      <VCtx.Provider value={{ st, font, V, dur: 1, still: false, night, vx }}>
        <Backdrop st={st} night={night} />
        <Sparkles st={st} />
        <Camera cues={fx ? cues : []}>
          <AbsoluteFill style={capt ? { transform: `scale(${CAPTION_FIT.scale})`, transformOrigin: `50% ${V ? CAPTION_FIT.originY.V : CAPTION_FIT.originY.H}px` } : undefined}>
          {beats.map(({ b, from, dur }, i) => (
            <Sequence key={i} from={from} durationInFrames={dur} name={`${i + 1} ${b.type}`}>
              <VCtx.Provider value={{ st, font, V, dur, still: false, night, vx, open: i === 0 && vx.words, clinic: spec.clinic }}>
                <BeatFrame st={st} dur={dur} first={i === 0} last={i === beats.length - 1} calm={calm} kind={moving ? cutOf(i, vx) : undefined}>
                  <BeatView b={b} />
                </BeatFrame>
              </VCtx.Provider>
            </Sequence>
          ))}
          </AbsoluteFill>
        </Camera>
        {fx ? <FxOverlay cues={cues} st={st} /> : null}
        {spec.brand && !beats[cur]?.b.type.match(/split/) ? <BrandPill text={spec.brand} /> : null}
        {moving ? beats.map(({ from }, i) => cutOf(i, vx) === "paper" ? (
          <Sequence key={`p${i}`} from={from - PAPER_HALF} durationInFrames={PAPER_HALF * 2 + 1} name={`paper ${i + 1}`}>
            <PaperSweep seed={`${spec.title}${i}`} c1={st.accent} c2={st.accent2} />
          </Sequence>
        ) : null) : null}
        {/* only on the clinic call: the owner disliked the coloured wash over the opening (2026-12-16) */}
        {vx.light ? (
          <Sequence from={beats[beats.length - 1].from} durationInFrames={70} name="light leak cta"><Leak dur={70} seed={11} accent={st.accent2} o={0.3} /></Sequence>
        ) : null}
      </VCtx.Provider>
      {capt ? <Captions chunks={spec.captions!} st={st} font={font} /> : null}
      {spec.safeZones ? <SafeZones /> : null}
      {spec.audio ? <Audio src={staticFile(spec.audio)} /> : null}
      {spec.sfx !== false ? <SfxTrack cues={cues} tpl={sfxPack(base, vx)} volume={sfxVol} /> : null}
      {spec.music ? <Audio src={staticFile(spec.music)} loop
        volume={(f) => musicVol * interpolate(f, [0, 15, durationInFrames - 45, durationInFrames - 1], [0, 1, 1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })} /> : null}
    </AbsoluteFill>
    </ScriptCtx.Provider>
  );
};

/** QC overlay (spec `safeZones: true`, never in a published render): red where the apps draw their buttons,
 *  captions and header on a 1080x1920 reel (one box for Instagram, Shorts and TikTok: x 120-960, y 270-1250),
 *  the yellow line is the lowest a card may reach; on a reel cover the band that survives Instagram's 3:4 grid */
const SafeZones: React.FC<{ cover?: boolean }> = ({ cover }) => {
  const { width, height } = useVideoConfig();
  if (height <= width) return null;
  const k = width / 1080;
  const [x0, x1, y0, y1] = cover ? [0, 1080, 240, 1680] : [120, 960, 270, 1250];
  const red = "rgba(255,40,40,0.28)";
  return (
    <AbsoluteFill style={{ pointerEvents: "none", zIndex: 50 }}>
      <div style={{ position: "absolute", left: 0, right: 0, top: 0, height: y0 * k, background: red }} />
      <div style={{ position: "absolute", left: 0, right: 0, top: y1 * k, bottom: 0, background: red }} />
      <div style={{ position: "absolute", left: 0, width: x0 * k, top: y0 * k, height: (y1 - y0) * k, background: red }} />
      <div style={{ position: "absolute", left: x1 * k, right: 0, top: y0 * k, height: (y1 - y0) * k, background: red }} />
      {cover ? null : <div style={{ position: "absolute", left: 0, right: 0, top: 1450 * k, height: 4 * k, background: "#ffd60a" }} />}
    </AbsoluteFill>
  );
};

/* ------------------------------------------------------------------ cover */

/** the template's signature mark on the cover */
const Mark: React.FC<{ st: Style; mark?: string; size: number }> = ({ st, mark, size }) => {
  const m = mark ?? "?";
  const big: React.CSSProperties = { fontSize: size, fontWeight: 900, lineHeight: 0.85 };
  switch (st.id) {
    case "keynote":
      return <div style={{ ...big, fontSize: size * Math.min(1, 2.6 / Math.max(1, m.length)), fontWeight: 800, letterSpacing: "-0.04em", filter: `drop-shadow(0 0 40px ${st.accent}88)`, backgroundImage: `linear-gradient(180deg, ${st.accent2}, ${st.accent})`, WebkitBackgroundClip: "text", backgroundClip: "text", color: "transparent" }}>{m}</div>;
    case "neon":
      return <div style={{ ...big, color: "transparent", WebkitTextStroke: `${size * 0.03}px ${st.accent}`, backgroundImage: `linear-gradient(180deg, ${st.accent2}, ${st.accent})`, WebkitBackgroundClip: "text", backgroundClip: "text", filter: `drop-shadow(0 0 40px ${st.accent2})` }}>{m}</div>;
    case "paper":
      return <div style={{ border: `${size * 0.05}px solid ${st.bad}`, color: st.bad, padding: `0 ${size * 0.15}px`, borderRadius: size * 0.1, fontSize: size * 0.42, fontWeight: 800, transform: "rotate(-12deg)", background: st.dark ? "rgba(8,6,14,0.85)" : "rgba(255,255,255,0.85)", letterSpacing: 4, boxShadow: st.dark ? `0 0 40px ${st.bad}` : undefined, textShadow: st.dark ? `0 0 20px ${st.bad}` : undefined }}>{m}</div>;
    case "messenger":
      return (
        <div style={{ padding: `${size * 0.08}px ${size * 0.2}px`, borderRadius: size * 0.2, borderBottomLeftRadius: size * 0.04, background: st.accent, color: "#fff", fontSize: size * 0.4, fontWeight: 800, letterSpacing: size * 0.05, boxShadow: "0 20px 40px -10px rgba(0,0,0,0.35)" }}>{m}</div>
      );
    case "dusk":
      return <div style={{ padding: `${size * 0.05}px ${size * 0.16}px`, borderRadius: size * 0.14, background: "rgba(10,12,40,0.85)", color: "#ffffff", fontSize: size * 0.42, fontWeight: 800, fontVariantNumeric: "tabular-nums", boxShadow: `0 0 50px ${st.accent2}` }}>{m}</div>;
    case "hazard":
      return (
        <svg width={size * 0.8} height={size * 0.8} viewBox="-50 -50 100 100" style={{ filter: "drop-shadow(0 10px 0 rgba(0,0,0,0.5))" }}>
          <g stroke={st.accent2} strokeWidth={20} strokeLinecap="round"><path d="M -34 -34 L 34 34" /><path d="M 34 -34 L -34 34" /></g>
        </svg>
      );
    case "arena":
      return <div style={{ width: size * 0.75, height: size * 0.75, borderRadius: "50%", background: st.accent, color: st.accentInk, display: "flex", alignItems: "center", justifyContent: "center", fontSize: size * 0.38, fontWeight: 900, fontStyle: "italic", transform: "rotate(-8deg)", boxShadow: `0 0 60px ${st.accent}` }}>{m}</div>;
    case "confetti":
      return (
        <div style={{ display: "flex", flexDirection: "column", gap: size * 0.05, background: "#ffffff", borderRadius: size * 0.1, padding: size * 0.08, transform: "rotate(6deg)", boxShadow: "0 30px 60px -20px rgba(0,0,0,0.5)" }}>
          {[1, 1, 0].map((on, i) => (
            <div key={i} style={{ display: "flex", alignItems: "center", gap: size * 0.05 }}>
              <div style={{ width: size * 0.16, height: size * 0.16, borderRadius: size * 0.04, background: on ? st.good : "#e5e7eb", color: "#fff", display: "flex", alignItems: "center", justifyContent: "center", fontSize: size * 0.12, fontWeight: 900 }}>{on ? "✓" : ""}</div>
              <div style={{ width: size * 0.4, height: size * 0.05, borderRadius: size * 0.03, background: "#e5e7eb" }} />
            </div>
          ))}
        </div>
      );
    default:
      return <div style={{ ...big, color: st.accent, WebkitTextStroke: `${size * 0.02}px #000`, transform: "rotate(12deg)", filter: `drop-shadow(0 0 40px ${st.accent}aa)` }}>{m}</div>;
  }
};

export const ViralCover: React.FC<ViralSpec> = (spec) => {
  setDocStyle("golden");
  const { st } = lookOf(spec);
  const font = fontOf(st.id);
  const { width, height } = useVideoConfig();
  const V = height > width;
  const c = spec.cover;
  const acc = c.accent ?? c.lines.length - 1;
  const size = fit(c.lines.reduce((a, l) => (l.length > a.length ? l : a), ""), V ? 940 : 960, V ? 160 : 150, 1, st, true);
  const ink = st.ink;
  // the brand pill already names the topic at the top: a kicker saying the same is not repeated
  const kicker = c.kicker && c.kicker.toUpperCase() !== (spec.brand ?? "").toUpperCase() ? c.kicker : null;
  const text = (
    <div style={{ display: "flex", flexDirection: "column", alignItems: V ? "center" : "flex-start", gap: 26 }}>
      {kicker ? (
        <div style={{ padding: "10px 28px", borderRadius: 999, background: st.accent, color: st.accentInk, fontSize: V ? 40 : 36, fontWeight: st.weight, letterSpacing: 2, textTransform: "uppercase" }}>{kicker}</div>
      ) : null}
      <div style={{ fontSize: size, fontWeight: st.weight, fontStyle: st.italic ? "italic" : undefined, lineHeight: 1.02, textTransform: "uppercase", color: ink, textAlign: V ? "center" : "left",
        textShadow: st.clean ? undefined : extrude(st.edge, size, 9), letterSpacing: st.clean ? "-0.03em" : undefined, whiteSpace: "nowrap" }}>
        {c.lines.map((l, i) => (
          <div key={i}>{i === acc ? <Hi k={1} size={size}>{l}</Hi> : l}</div>
        ))}
      </div>
    </div>
  );
  const artW = V ? 940 : 760, artH = V ? 760 : 820;
  return (
    <ScriptCtx.Provider value={spec.script ?? "cyrillic"}>
    <AbsoluteFill style={{ fontFamily: font, overflow: "hidden" }}>
      <GoldDefs />
      <VCtx.Provider value={{ st, font, V, dur: 100, still: true, night: st.id === "dusk" ? 1 : 0, vx: vxOf(spec) }}>
        <Backdrop st={st} night={st.id === "dusk" ? 0.15 : 0} />
        <Sparkles st={st} />
        <AbsoluteFill style={{ display: "flex", flexDirection: V ? "column" : "row", alignItems: "center", justifyContent: "center", gap: V ? 60 : 70, padding: V ? "250px 60px 300px" : "60px 90px" }}>
          {text}
          {c.art ? (
            <div style={{ position: "relative" }}>
              <ArtPanel art={c.art} w={artW} h={artH} radius={V ? 60 : 70} />
              {c.badge ? (
                <div style={{ position: "absolute", left: "50%", bottom: -34, transform: "translateX(-50%)", padding: "12px 34px", borderRadius: 16, background: st.panel === "#ffffff" ? st.accent : "#0b0b0d", border: `4px solid ${st.accent}`, color: st.panel === "#ffffff" ? st.accentInk : st.accent, fontSize: 44, fontWeight: st.weight, whiteSpace: "nowrap" }}>{c.badge}</div>
              ) : null}
              <div style={{ position: "absolute", ...(V ? { right: -30, bottom: -90 } : { left: -150, bottom: -50 }) }}>
                <Mark st={st} mark={c.mark} size={V ? 260 : 340} />
              </div>
            </div>
          ) : (
            <Mark st={st} mark={c.mark} size={V ? 400 : 480} />
          )}
        </AbsoluteFill>
        {spec.brand ? <BrandPill text={spec.brand} /> : null}
      </VCtx.Provider>
      {spec.safeZones ? <SafeZones cover /> : null}
    </AbsoluteFill>
    </ScriptCtx.Provider>
  );
};
