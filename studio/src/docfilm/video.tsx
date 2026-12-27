/**
 * What the long film (DocFilm) and the Short (DocShort) share: the props written by src/films/docfilm.py, the wait for
 * typefaces and map shapes, the backdrop, every scene on its layer with the cut into and out of it, captions and sound.
 * One shot = one spoken sentence = one scene. A shot's `kind` is a full-frame scene (scenes/, SCENES.md) or an object of
 * the catalogue (CATALOG.md), which stands under the shot's title.
 */
import { Audio } from "@remotion/media";
import React, { useEffect, useLayoutEffect, useMemo, useState } from "react";
import { AbsoluteFill, Easing, Sequence, random, spring, staticFile, useCurrentFrame, useDelayRender, useRemotionEnvironment, useVideoConfig } from "remotion";
import { LottieAsset } from "../shared/FxKit";
import { OBJECTS } from "./catalogue";
import { CutOverlay, CutPlan, SceneLayer, cutFrom, keeps, planCut } from "./cuts";
import { DocProps, EraBackdrop, GoldDefs, Shot, ShotClock, StandCtx, Standing, clamp, glowFilter } from "./kit";
import { SceneryCtx, makeScenery } from "./scenery";
import { SCENES } from "./scenes";
import { FootageTrack } from "./scenes/footage";
import { Cue, useHead } from "./scenes/head";
import { useBeat, useBox } from "./scenes/ui";
import { ScriptCtx } from "./script";
import { SoundTrack, StyleMusic, soundMoments } from "./sound";
import { facesReady } from "./looks";
import { look, pal, setDocStyle } from "./theme";

type Word = { w: string; s: number; e: number };
export type Chunk = { start: number; end: number; words: Word[] };
export type VideoShot = Shot & {
  /** what is being said, in pages of two or three words (a Short) */
  captions?: Chunk[];
  /** a catalogue object in a Short: its size (1.1) and place */
  zoom?: number; dx?: number; dy?: number;
  /** sounds of a catalogue object's shot; the scenes have their own */
  sfx?: Cue[];
};
export type VideoProps = Omit<DocProps, "shots"> & {
  shots?: VideoShot[];
  /** "style" = the style's own track, or a file in studio/public; null = none (the pipeline mixed its score into `audio`) */
  music?: string | null;
  /** the scenes' sounds */
  sfx?: boolean;
  /** a Short cut from a film: the style whose title face its titles are set in (the film's) */
  letters?: string | null;
};

/** Reads the props file of a job and the shapes its maps need. */
export async function loadVideo<T extends VideoProps>(props: T): Promise<T> {
  let data = props;
  const json = async (file: string) => {
    const res = await fetch(staticFile(file));
    if (!res.ok) throw new Error(`studio/public/${file} not found (${res.status})`);
    return res.json();
  };
  if (props.propsFile && !props.shots) data = { ...props, ...(await json(props.propsFile)) };
  const names = [...new Set((data.shots ?? []).filter((s) => s.kind === "map" && !s.p?.geoData).map((s) => String(s.p?.geo)))];
  if (!names.length) return data;
  const geo = Object.fromEntries(await Promise.all(names.map(async (n) => [n, await json(`geo/${n}.json`)])));
  return { ...data, shots: data.shots!.map((s) => (s.kind === "map" && !s.p?.geoData ? { ...s, p: { ...s.p, geoData: geo[String(s.p?.geo)] } } : s)) };
}

/** Text is measured to be fitted: nothing is drawn before the style's typefaces are there. */
export const FontGate: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const { delayRender, continueRender, cancelRender } = useDelayRender();
  const [ready, setReady] = useState(false);
  const [handle] = useState(() => delayRender("typefaces of the style"));
  useEffect(() => {
    const L = look();
    void [L.fonts.head, L.headFont(0), L.headFont(1), L.titleFont(0), L.titleFont(1), L.skin.num()];
    Promise.all([facesReady(), document.fonts.ready]).then(() => { setReady(true); continueRender(handle); }).catch(cancelRender);
  }, [cancelRender, continueRender, handle]);
  return ready ? <>{children}</> : null;
};

const BURN = Easing.bezier(0.45, 0, 0.25, 1);
/** Era of a shot at its progress k: archive 0, modern 1, burn 0 -> 1 between 12 % and 55 % of the shot. */
const eraOf = (s: Shot, k: number) => (s.era === "archive" ? 0 : s.era === "burn" ? BURN(clamp((k - 0.12) / 0.43)) : 1);

/** The era at a frame of the video; it changes together with the cut (behind the cover when something covers the frame). */
export function makeEraAt(shots: Shot[], fps: number, plans: CutPlan[]) {
  const at = shots.map((s) => Math.round(s.start * fps));
  const span = plans.map((p, i) => (p.kind === "over" ? [at[i] - 1, 1] : [at[i], Math.max(8, p.frames)])); // an "over" cut hides the change: it is done at once
  return (gf: number) => {
    let i = shots.length - 1;
    while (i > 0 && gf < span[i][0]) i--;
    const s = shots[i];
    if (!s) return 1;
    const t = gf / fps;
    const cur = eraOf(s, (t - s.start) / Math.max(1e-6, s.end - s.start));
    if (i === 0) return cur;
    const prev = eraOf(shots[i - 1], 1);
    const into = clamp((gf - span[i][0]) / span[i][1]);
    return prev === cur || into >= 1 ? cur : prev + (cur - prev) * Easing.inOut(Easing.cubic)(into);
  };
}

type EraAt = (gf: number) => number;
/** The style's page behind everything. */
const Backdrop: React.FC<{ eraAt: EraAt; sceneryAt: ReturnType<typeof makeScenery>; bare: boolean }> = ({ eraAt, sceneryAt, bare }) => {
  const frame = useCurrentFrame();
  return <SceneryCtx.Provider value={sceneryAt(frame)}><EraBackdrop m={eraAt(frame)} bare={bare} /></SceneryCtx.Provider>;
};
const Overlay: React.FC<{ plan: CutPlan; i: number; from: number; eraAt: EraAt }> = ({ plan, i, from, eraAt }) => {
  const frame = useCurrentFrame();
  return <CutOverlay plan={plan} m={eraAt(from + frame)} was={eraAt(from - 1)} i={i} />;
};

/** The camera never quite stands still: a slow push in, and for a catalogue object a slight drift as well. */
const Camera: React.FC<{ at?: number; len: number; push: number; seed?: string; children: React.ReactNode }> = ({ at = 0, len, push, seed, children }) => {
  const frame = useCurrentFrame();
  const k = clamp((frame + at) / len);
  const dx = seed ? (random(`cx${seed}`) - 0.5) * 36 * (k - 0.5) : 0, dy = seed ? (random(`cy${seed}`) - 0.5) * 20 * (k - 0.5) : 0;
  return <AbsoluteFill style={{ scale: String(1 + push * k), translate: `${dx.toFixed(2)}px ${dy.toFixed(2)}px` }}>{children}</AbsoluteFill>;
};

/** These catalogue objects carry their own title. */
export const OWN_TITLE = new Set(["chapter", "titleTimeline", "laserWrite", "calendar", "clinicCall"]);
/** Consecutive shots of the same catalogue object, or with the same standing drawing (`keep`): one camera over the run, the
 *  object stays while its content changes. */
type Run = { at: number; len: number; seed: string; shots: Shot[] };
function makeRuns(shots: Shot[], fps: number): Run[] {
  const out: Run[] = [];
  for (let i = 0; i < shots.length; ) {
    let j = i;
    while (j + 1 < shots.length && (keeps(shots, j + 1) || (!SCENES[shots[i].kind] && shots[j + 1].kind === shots[i].kind))) j++;
    const a = Math.round(shots[i].start * fps), b = Math.round(shots[j].end * fps);
    for (let n = i; n <= j; n++) out[n] = { at: Math.round(shots[n].start * fps) - a, len: Math.max(1, b - a), seed: String(shots[i].id), shots: shots.slice(i, j + 1) };
    i = j + 1;
  }
  return out;
}
/** What a shot's drawing has to know of its neighbours when it stands across the cut. */
const standing = (shots: Shot[], runs: Run[], i: number): Standing => ({ stood: SCENES[shots[i].kind] ? runs[i].at : 0, run: runs[i].shots, before: keeps(shots, i) ? shots[i - 1] : undefined, after: keeps(shots, i + 1) ? shots[i + 1] : undefined });

/** One meaningful Lottie of studio/public/lottie beside a catalogue object. */
const Badge: React.FC<{ file: string; left?: boolean }> = ({ file, left }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s = spring({ frame: frame - 8, fps, config: { damping: 12, stiffness: 140 } });
  return (
    <div style={{ position: "absolute", ...(left ? { left: 40 } : { right: 40 }), top: 0, width: 190, height: 190, scale: String(clamp(s)), opacity: clamp(s * 1.5) }}>
      <LottieAsset file={file} style={{ width: 190, height: 190 }} />
    </div>
  );
};

/** A catalogue object (drawn on 1600 x 700) under the shot's title. */
const ObjectScene: React.FC<{ s: VideoShot; run: Run; enter: CutPlan; exit: CutPlan }> = ({ s, run, enter, exit }) => {
  const B = useBox();
  const { frame, dur, m } = useBeat();
  const own = OWN_TITLE.has(s.kind);
  const H = useHead(own ? undefined : s.title, undefined, { lines: 2, max: B.v ? 88 : 80, gap: 30, plate: true });
  const Obj = OBJECTS[s.kind];
  if (!Obj) throw new Error(`no scene and no object '${s.kind}' (shot ${s.id}). Kinds: studio/src/docfilm/SCENES.md, CATALOG.md`);
  const top = own ? (B.v ? 420 : 190) : H.y;
  const room = B.foot - top;
  const z = B.v ? s.zoom ?? 1.1 : Math.min(1, room / 700);
  // when the object stays for the next shot, only the words change: the old title is gone before the new one comes
  const words = exit.kind === "hold" ? 1 - clamp((frame - dur + 6) / 6) : 1;
  return (
    <>
      <div style={{ opacity: enter.kind === "hold" ? words * clamp(frame / 5) : words }}>{H.el}</div>
      <Camera at={run.at} len={run.len} push={0.022} seed={run.seed}>
        <div style={{ position: "absolute", left: B.W / 2 - (800 + (s.dx ?? 0)) * z, top: top + Math.max(0, (room - 700 * z) / 2) + (s.dy ?? 0), width: 1600, height: 700, scale: String(z), transformOrigin: "0 0", filter: glowFilter(m) }}>
          <Obj p={s.p ?? {}} />
          {s.lottie ? <Badge file={s.lottie} left={s.lottiePos === "left"} /> : null}
        </div>
      </Camera>
    </>
  );
};

const Scene: React.FC<{ s: VideoShot; run: Run; enter: CutPlan; exit: CutPlan }> = ({ s, run, enter, exit }) => {
  const D = SCENES[s.kind];
  if (!D) return <ObjectScene s={s} run={run} enter={enter} exit={exit} />;
  return <Camera at={run.at} len={run.len} push={0.012}><D.C p={s.p ?? {}} title={s.title} /></Camera>;
};

/** Captions of a Short: the page being spoken, its current word lit. */
const Captions: React.FC<{ pages: Chunk[]; start: number }> = ({ pages, start }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = start + frame / fps;
  const i = pages.findIndex((c, j) => t >= c.start - 0.04 && t < (pages[j + 1]?.start ?? c.end + 0.35) - 0.04);
  if (i < 0) return null;
  const c = pages[i];
  const S = look().skin.caption;
  const pop = spring({ frame: Math.round((t - c.start) * fps) + 1, fps, config: { damping: 15, stiffness: 220 } });
  const chars = c.words.reduce((n, w) => n + w.w.length + 1, 0);
  return (
    <div style={{ position: "absolute", top: 1345, left: 60, right: 60, height: 160, display: "flex", alignItems: "center", justifyContent: "center" }}>
      <div style={{ padding: "13px 34px", borderRadius: S.radius, background: S.bg, border: S.border, boxShadow: "0 10px 26px rgba(0,0,0,0.26)", scale: String(0.94 + 0.06 * clamp(pop)), opacity: clamp(pop * 1.6), fontFamily: look().fonts.head, fontWeight: 800, fontSize: Math.min(68, 1350 / Math.max(1, chars)), lineHeight: 1.16, textAlign: "center", whiteSpace: "nowrap", color: S.ink, textTransform: S.upper ? "uppercase" : undefined }}>
        {c.words.map((w, k) => (
          <span key={k} style={{ display: "inline-block", margin: "0 9px", color: t >= w.s && t < (c.words[k + 1]?.s ?? c.end + 0.35) ? S.hi : undefined }}>{w.w}</span>
        ))}
      </div>
    </div>
  );
};

/** The chapter's name in the corner of a film, for as long as the chapter lasts; scenes that fill the frame go without. */
const QUIET_KINDS = new Set(["open", "part", "outro", "chapter", "titleTimeline", "footage"]);
const ChapterLabels: React.FC<{ shots: Shot[]; chapters: { id: string; label: string }[]; eraAt: EraAt }> = ({ shots, chapters, eraAt }) => {
  const { fps } = useVideoConfig();
  const spans = useMemo(() => {
    const out: { label: string; a: number; b: number }[] = [];
    for (const s of shots) {
      const label = chapters.find((c) => c.id === s.chapter)?.label;
      if (!label || QUIET_KINDS.has(s.kind) || s.kind.startsWith("clinic")) continue;
      const a = Math.round(s.start * fps), b = Math.round(s.end * fps), p = out[out.length - 1];
      if (p && p.label === label && Math.abs(p.b - a) < 2) p.b = b;
      else out.push({ label, a, b });
    }
    return out;
  }, [shots, chapters, fps]);
  return <>{spans.map((q) => <Sequence key={q.a} name={`chapter ${q.label}`} from={q.a} durationInFrames={q.b - q.a}><ChapterLabel text={q.label} from={q.a} len={q.b - q.a} eraAt={eraAt} /></Sequence>)}</>;
};
const ChapterLabel: React.FC<{ text: string; from: number; len: number; eraAt: EraAt }> = ({ text, from, len, eraAt }) => {
  const frame = useCurrentFrame();
  const L = look();
  const P = pal(eraAt(from + frame));
  const e = Easing.out(Easing.cubic)(clamp((frame - 6) / 14));
  const flat = L.name === "editorial" || L.name === "atlas" || L.name === "hazard";
  return (
    <div style={{ position: "absolute", left: 120, top: 52, display: "flex", alignItems: "center", gap: 16, opacity: e * clamp((len - frame) / 8), translate: `${((1 - e) * -24).toFixed(1)}px 0`, fontFamily: L.fonts.head, fontWeight: 700, fontSize: 32, lineHeight: "44px", color: P.muted, letterSpacing: L.skin.upper ? "0.06em" : 0, textTransform: L.skin.upper ? "uppercase" : undefined, whiteSpace: "nowrap" }}>
      <div style={{ width: 16, height: 16, borderRadius: flat ? 2 : 8, background: P.accent }} />
      {text}
    </div>
  );
};

const TICKS = 4;
/**
 * A filmed picture is drawn on its canvas a moment after the page. In a heavy 4K render the screenshot could come before the
 * browser had shown it: the picture before it, or none (19 of 10 929 frames, 2026-12-25). So a frame is given away only when
 * nothing else is awaited and the browser has drawn the page this many times since.
 */
const Shown: React.FC = () => {
  const frame = useCurrentFrame();
  const { isRendering } = useRemotionEnvironment();
  const { delayRender, continueRender } = useDelayRender();
  useLayoutEffect(() => {
    if (!isRendering) return;
    const handle = delayRender("the finished frame to be on the screen");
    let ticks = 0, next = 0;
    const tick = () => {
      ticks = window.remotion_delayRenderHandles.length > 1 ? 0 : ticks + 1;
      if (ticks >= TICKS) continueRender(handle);
      else next = requestAnimationFrame(tick);
    };
    next = requestAnimationFrame(tick);
    return () => { cancelAnimationFrame(next); continueRender(handle); };
  }, [frame, isRendering, delayRender, continueRender]);
  return null;
};

/**
 * The whole picture and its sound. `replace` lets a composition draw a shot itself (the clinic card of a Short);
 * `top` is drawn over everything (logo, end card).
 */
export const Video: React.FC<{ props: VideoProps; replace?: (s: VideoShot) => React.ReactNode | null; under?: React.ReactNode; top?: React.ReactNode }> = ({ props, replace, under, top }) => {
  const { shots = [], chapters = [], timeline = [], audio, music, sfx, script = "cyrillic", style, letters } = props;
  const { fps, width, height } = useVideoConfig();
  const v = height > width;
  setDocStyle(style, v ? { letters } : undefined);
  const { plans, eraAt, sceneryAt, runs, stands, hits } = useMemo(() => {
    const plans = shots.map((_, i) => planCut(shots, i, fps, v)), runs = makeRuns(shots, fps);
    const cues = (s: Shot) => SCENES[s.kind]?.cues?.(s.p ?? {}) ?? (s as VideoShot).sfx ?? [];
    return { plans, eraAt: makeEraAt(shots, fps, plans), sceneryAt: makeScenery(shots, fps, plans), runs, stands: shots.map((_, i) => standing(shots, runs, i)), hits: sfx ? soundMoments(shots, cues, plans, fps) : [] };
  }, [shots, fps, v, sfx]);
  const none = plans[0];
  const real = v && shots.some((s) => s.p?.full) && shots.every((s) => s.p?.full || s.kind.startsWith("clinic")); // a Short of real pictures only
  return (
    <ScriptCtx.Provider value={script}>
      <Shown />
      <FontGate>
        <AbsoluteFill style={{ background: look().archive.bg1 }}>
          <GoldDefs />
          <Backdrop eraAt={eraAt} sceneryAt={sceneryAt} bare={real} />
          <FootageTrack shots={shots} plans={plans} />
          {under}
          {v ? null : <ChapterLabels shots={shots} chapters={chapters} eraAt={eraAt} />}
          {shots.map((s, i) => {
            const from = Math.round(s.start * fps);
            const durFrames = Math.max(1, Math.round(s.end * fps) - from);
            const enter = plans[i], exit = plans[i + 1] ?? none;
            const own = replace?.(s);
            return (
              <Sequence key={s.id} name={`${s.id}. ${s.kind}`} from={from} durationInFrames={durFrames + (["mix", "clip", "hold"].includes(exit.kind) ? exit.frames : 0)}>
                <ShotClock.Provider value={{ durFrames, from, eraAt, timeline }}>
                  <StandCtx.Provider value={stands[i]}>
                    <SceneLayer durFrames={durFrames} enter={enter} exit={exit} stays={!!stands[i].after}>{own ?? <Scene s={s} run={runs[i]} enter={enter} exit={exit} />}</SceneLayer>
                  </StandCtx.Provider>
                </ShotClock.Provider>
              </Sequence>
            );
          })}
          {plans.map((p, i) => (p.kind === "clip" || p.kind === "over" ? (
            <Sequence key={i} name={`cut ${p.cut}`} from={cutFrom(p, Math.round(shots[i].start * fps))} durationInFrames={p.frames}>
              <Overlay plan={p} i={i} from={cutFrom(p, Math.round(shots[i].start * fps))} eraAt={eraAt} />
            </Sequence>
          ) : null))}
          {shots.map((s) => (s.captions?.length ? (
            <Sequence key={s.id} name={`captions ${s.id}`} from={Math.round(s.start * fps)} durationInFrames={Math.max(1, Math.round((s.end - s.start) * fps))}><Captions pages={s.captions} start={s.start} /></Sequence>
          ) : null))}
          {top}
          {audio ? <Audio src={staticFile(audio)} /> : null}
          {music ? <StyleMusic shots={shots} voiced={!!audio} file={music === "style" ? undefined : music} /> : null}
          <SoundTrack hits={hits} />
        </AbsoluteFill>
      </FontGate>
    </ScriptCtx.Provider>
  );
};
