/**
 * DocReel: a Short / Instagram reel (1080 x 1920) cut from a DocFilm. Same objects, backdrop, voice and
 * score as the film; props from src/films/docfilm.py `reel` (studio/public/jobs/<job>/reel_<name>_props.json).
 * Vertical layout inside Instagram's safe area (top ~200 px and bottom ~420 px are covered by the app's UI):
 *   y 210-270 clinic pill, clinic projects only (no logo coin: Instagram shows the profile picture) | y 300-550 headline
 *   (≤ 2 lines) | y 620-1390 the object, zoom 1.1 | y 1345-1505 captions.
 * Captions: the project's script, 2-3 words, the spoken word lights up gold (reels are mostly watched without sound).
 * A clinicCall line becomes the vertical clinic card (logo, name, phone, address from medkit/brand.ts).
 */
import { Audio } from "@remotion/media";
import React, { useContext } from "react";
import { AbsoluteFill, CalculateMetadataFunction, Img, Sequence, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { CLINIC, CLINIC_LATIN } from "../medkit/brand";
import { ScriptCtx, useLogo, useTx } from "./script";
import { OBJECTS, ShotFrame, makeEraAt } from "./DocFilm";
import { DocProps, EraBackdrop, GoldDefs, Shot, ShotClock, clamp, glowFilter, useShot } from "./kit";
import { F, look, setDocStyle } from "./theme";

type Word = { w: string; s: number; e: number };
type Chunk = { start: number; end: number; words: Word[] };
type ReelShot = Shot & { captions?: Chunk[]; zoom?: number; dx?: number; dy?: number };
type Props = Omit<DocProps, "shots"> & { shots?: ReelShot[]; endPill?: string };

export const reelCalculateMetadata: CalculateMetadataFunction<Props> = async ({ props }) => {
  let data: Props = props;
  if (props.propsFile && !props.shots) {
    const res = await fetch(staticFile(props.propsFile));
    data = { ...props, ...(await res.json()) };
  }
  const fps = data.fps ?? 25;
  return { props: data, fps, width: 1080, height: 1920, durationInFrames: Math.max(1, Math.ceil((data.durationSec ?? 10) * fps)) };
};

const W = 1080;
const STAGE_TOP = 620;
const NO_HEADLINE = new Set(["chapter", "titleTimeline", "laserWrite", "calendar"]);

/** The spoken word / key word in the style's gradient (golden: gold). */
const gradText = (): React.CSSProperties => ({
  color: "transparent",
  backgroundImage: look().textGrad,
  WebkitBackgroundClip: "text",
  backgroundClip: "text",
});

/** Headline for the vertical frame: up to two lines, words rise one after another. */
const ReelHeadline: React.FC<{ text: string }> = ({ text }) => {
  const { frame, fps, m, P } = useShot();
  const words = text.split(" ");
  const size = text.length > 30 ? 64 : text.length > 18 ? 74 : 84;
  const L = look();
  const gold = L.name === "golden" ? (m < 0.5 ? "#ffc94a" : "#b97c00") : P.accent;
  const fs = L.headline === "marker" ? Math.round(size * 1.25) : L.headline === "press" ? Math.round(size * 0.9) : size;
  return (
    <div style={{ position: "absolute", top: 300, left: 60, right: 60, height: 250, display: "flex", alignItems: "center", justifyContent: "center", filter: glowFilter(m) }}>
      <div style={{ textAlign: "center", fontFamily: L.titleFont(m), fontWeight: L.titleWeight(m), fontSize: fs, lineHeight: 1.1 }}>
        {words.map((w, i) => {
          const s = spring({ frame: frame - 2 - i * 2, fps, config: { damping: 16, stiffness: 170 } });
          return (
            <span key={i} style={{ display: "inline-block", margin: "0 12px", opacity: clamp(s), translate: `0 ${(1 - clamp(s)) * 24}px`, color: i === words.length - 1 ? gold : P.ink }}>
              {w}
            </span>
          );
        })}
      </div>
    </div>
  );
};

/** Captions: the chunk being spoken, its current word in gold; dark plate keeps them readable on ivory and black. */
const Captions: React.FC<{ chunks: Chunk[]; shotStart: number }> = ({ chunks, shotStart }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = shotStart + frame / fps;
  const i = chunks.findIndex((c, j) => t >= c.start - 0.04 && t < (chunks[j + 1]?.start ?? c.end + 0.35) - 0.04);
  if (i < 0) return null;
  const c = chunks[i];
  const pop = spring({ frame: Math.round((t - c.start) * fps) + 1, fps, config: { damping: 14, stiffness: 220 } });
  return (
    <div style={{ position: "absolute", top: 1345, left: 60, right: 60, height: 160, display: "flex", alignItems: "center", justifyContent: "center" }}>
      <div
        style={{
          padding: "14px 30px", borderRadius: 22, background: "rgba(10,8,5,0.72)", border: `2px solid ${look().name === "golden" ? "rgba(255,201,74,0.55)" : look().archive.accent + "8c"}`,
          boxShadow: "0 10px 30px rgba(0,0,0,0.45)", scale: String(0.92 + 0.08 * clamp(pop)), opacity: clamp(pop * 1.4),
          fontFamily: F.head, fontWeight: 900, fontSize: 66, lineHeight: 1.12, textAlign: "center", color: "#ffffff",
        }}
      >
        {c.words.map((w, k) => (
          <span key={k} style={{ display: "inline-block", margin: "0 10px", ...(t >= w.s && t < (c.words[k + 1]?.s ?? c.end + 0.35) ? gradText() : {}) }}>
            {w.w}
          </span>
        ))}
      </div>
    </div>
  );
};

/** Clinic pill, centred at the top of the safe area. */
const ClinicPill: React.FC = () => {
  const tx = useTx();
  return (
  <div style={{ position: "absolute", top: 210, left: 0, right: 0, display: "flex", justifyContent: "center" }}>
    <div style={{ padding: "10px 24px", borderRadius: 999, border: `2px solid ${look().archive.accent}`, background: look().name === "golden" ? "rgba(10,8,5,0.45)" : "rgba(10,8,5,0.8)", boxShadow: `0 0 18px ${look().archive.glow}59`, fontFamily: F.head, fontWeight: 900, fontSize: 30, letterSpacing: 2, color: look().archive.accent }}>
    {tx("ЯНГИ ЗАМОН · НАВОИЙ")}
    </div>
  </div>
  );
};

/** Vertical clinic card for the closing clinic* line. */
const ReelEnd: React.FC<{ pill?: string }> = ({ pill }) => {
  const tx = useTx();
  const clinic = useContext(ScriptCtx) === "latin" ? CLINIC_LATIN : CLINIC;
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pop = (d: number) => clamp(spring({ frame: frame - d, fps, config: { damping: 14, stiffness: 150 } }));
  const float = Math.sin(frame / fps * 1.3) * 6;
  const L = look();
  const acc = L.name === "notebook" ? L.modern.accent : L.archive.accent; // notebook ends on a light page
  return (
    <AbsoluteFill style={{ alignItems: "center", paddingTop: 300, background: L.endBg }}>
      <div style={{ width: 330, height: 330, borderRadius: "50%", overflow: "hidden", border: `8px solid ${L.name === "golden" ? "#ffc94a" : L.ring}`, boxShadow: `0 0 60px ${L.name === "golden" ? "rgba(255,190,60,0.55)" : "rgba(0,0,0,0.25)"}`, background: "#fff", scale: String(0.6 + 0.4 * pop(0)), opacity: pop(0), translate: `0 ${float}px` }}>
        <Img src={staticFile(useLogo())} style={{ width: "100%", height: "100%" }} />
      </div>
      <div style={{ marginTop: 46, fontFamily: F.head, fontWeight: 900, fontSize: 92, lineHeight: 1, color: L.endInk, opacity: pop(6), translate: `0 ${(1 - pop(6)) * 30}px` }}>{tx("ЯНГИ ЗАМОН")}</div>
      <div style={{ marginTop: 14, fontFamily: F.head, fontWeight: 800, fontSize: 40, letterSpacing: 3, ...(L.name === "notebook" ? { color: acc } : gradText()), opacity: pop(9) }}>{tx("УРОЛОГИЯ ТИББИЁТ МАРКАЗИ")}</div>
      {pill ? (
        <div style={{ marginTop: 44, padding: "12px 30px", borderRadius: 999, border: `3px solid ${acc}`, fontFamily: F.head, fontWeight: 900, fontSize: 36, color: acc, opacity: pop(14), textAlign: "center", maxWidth: 940 }}>
          {tx(pill)}
        </div>
      ) : null}
      <div style={{ marginTop: 40, display: "flex", alignItems: "center", gap: 20, padding: "22px 44px", borderRadius: 24, background: L.chip, boxShadow: L.name === "golden" ? "0 0 44px rgba(255,190,60,0.6)" : "0 14px 30px rgba(0,0,0,0.25)", fontFamily: F.head, fontWeight: 900, fontSize: 76, color: L.chipInk, scale: String(0.85 + 0.15 * pop(18)), opacity: pop(18) }}>
        <svg width={44} height={70} viewBox="0 0 40 62">
          <rect x={3} y={3} width={34} height={56} rx={7} fill="none" stroke={L.chipInk} strokeWidth={5} />
          <circle cx={20} cy={50} r={3.5} fill={L.chipInk} />
        </svg>
        {clinic.phone}
      </div>
      <div style={{ marginTop: 34, fontFamily: F.head, fontWeight: 700, fontSize: 34, lineHeight: 1.35, color: L.name === "golden" ? "#f3ead8" : L.endInk, textAlign: "center", opacity: pop(24) }}>
        {clinic.address.map((l) => (
          <div key={l}>{l}</div>
        ))}
      </div>
    </AbsoluteFill>
  );
};

export const DocReel: React.FC<Props & { endPill?: string }> = ({ shots = [], timeline = [], audio, clinic, endPill, script = "cyrillic", style }) => {
  setDocStyle(style);
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const trans = Math.round(0.3 * fps);
  const linger = Math.round(0.6 * fps); // a run's outgoing object fades out under the next one while that one draws in
  const eraAt = React.useMemo(() => makeEraAt(shots, fps, trans), [shots, fps, trans]);
  const m = eraAt(frame);
  const endAt = shots.find((s) => s.kind === "clinicCall")?.start ?? 1e9;
  // A run = consecutive shots of the same object (the laser monitor stages, the size ruler, the myth cards): one camera
  // over the run and no dip to the backdrop between them, so the object stays put while its content changes.
  const runs = React.useMemo(() => {
    const out: { at: number; len: number; seed: string }[] = [];
    for (let i = 0; i < shots.length; ) {
      let j = i;
      while (j + 1 < shots.length && shots[j + 1].kind === shots[i].kind && shots[i].kind !== "clinicCall") j++;
      const a = Math.round(shots[i].start * fps), b = Math.round(shots[j].end * fps);
      for (let n = i; n <= j; n++) out[n] = { at: Math.round(shots[n].start * fps) - a, len: Math.max(1, b - a), seed: String(shots[i].id) };
      i = j + 1;
    }
    return out;
  }, [shots, fps]);
  return (
    <ScriptCtx.Provider value={script}>
    <AbsoluteFill style={{ background: "#060403" }}>
      <GoldDefs />
      <EraBackdrop m={m} />
      {shots.map((s, i) => {
        const from = Math.round(s.start * fps);
        const durFrames = Math.max(1, Math.round(s.end * fps) - from);
        const last = i === shots.length - 1;
        const clinic = s.kind === "clinicCall";
        const Obj = OBJECTS[s.kind];
        if (!Obj && !clinic) throw new Error(`DocReel: no object '${s.kind}' (shot ${s.id})`);
        const zoom = s.zoom ?? (s.kind === "travel" ? 0.78 : 1.1);
        const hold = !last && !clinic && shots[i + 1].kind === s.kind ? linger : 0; // the next shot shows the same object
        return (
          <Sequence key={s.id} name={`${s.id}. ${s.kind}`} from={from} durationInFrames={durFrames + (last ? 0 : trans) + hold}>
            <ShotClock.Provider value={{ durFrames, from, eraAt, timeline }}>
              {clinic ? (
                <ShotFrame durFrames={durFrames} trans={trans} first={i === 0} last={last} seed={String(s.id)}>
                  <ReelEnd pill={endPill} />
                </ShotFrame>
              ) : (
                <>
                  {/* the headline always cross-fades (two different texts never sit on top of each other) */}
                  {s.title && !NO_HEADLINE.has(s.kind) ? (
                    <ShotFrame durFrames={durFrames} trans={trans} first={i === 0} last={last} seed={String(s.id)}>
                      <ReelHeadline text={s.title} />
                    </ShotFrame>
                  ) : null}
                  <ShotFrame durFrames={durFrames} trans={trans} first={i === 0} last={last} seed={String(s.id)} cam={runs[i]}
                    holdOut={hold} softIn={i > 0 && shots[i - 1].kind === s.kind}>
                    <div style={{ position: "absolute", left: W / 2 - (800 + (s.dx ?? 0)) * zoom, top: (NO_HEADLINE.has(s.kind) ? STAGE_TOP - 200 : STAGE_TOP) + (s.dy ?? 0), width: 1600, height: 700, scale: String(zoom), transformOrigin: "0 0", filter: glowFilter(m) }}>
                      <Obj p={s.p ?? {}} />
                    </div>
                  </ShotFrame>
                </>
              )}
              {s.captions?.length ? <Captions chunks={s.captions} shotStart={s.start} /> : null}
            </ShotClock.Provider>
          </Sequence>
        );
      })}
      {clinic !== false ? (
        <Sequence from={0} durationInFrames={Math.max(1, Math.round(endAt * fps))}>
          <ClinicPill />
        </Sequence>
      ) : null}
      {audio ? <Audio src={staticFile(audio)} /> : null}
    </AbsoluteFill>
    </ScriptCtx.Provider>
  );
};
