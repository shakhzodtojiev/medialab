/**
 * DocFilm: documentary composition, one shot per narrated sentence (studio/public/jobs/<name>/props.json,
 * written by src/films/docfilm.py from any job's shots.json). Shot timing is absolute seconds, so the
 * picture re-times itself when the narration is voiced. Two eras ("archive" = premium black, "modern" = warm ivory) share
 * one gold backdrop (golden; `style` picks another look, theme.ts); every cut is a soft fade.
 * No subtitles and no on-screen sources (sources go into the video description);
 * the clinic end card closes the film.
 */
import { Audio } from "@remotion/media";
import React from "react";
import { AbsoluteFill, CalculateMetadataFunction, Easing, Sequence, random, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { LottieAsset } from "../shared/FxKit";
import { ClinicEndCard, loadClinicTiming, withClinicSec } from "../medkit/ClinicCard";
import { CLINIC, CLINIC_LATIN } from "../medkit/brand";
import { ScriptCtx } from "./script";
import { BrandLogo } from "./BrandLogo";
import type { ClinicTiming } from "../medkit/ClinicCard";
import { ChapterPill, DocProps, EraBackdrop, GoldDefs, Headline, Shot, ShotClock, Stage, clamp } from "./kit";
import { LIFE_OBJECTS } from "./life";
import { CLINIC_OBJECTS } from "./clinic";
import { CARE_OBJECTS } from "./care";
import { STORY_OBJECTS } from "./story";
import { STONE_OBJECTS } from "./stone";
import { KIDNEY_OBJECTS } from "./kidney";
import { KIDNEY_PEOPLE_OBJECTS } from "./kidney_people";
import { KIDNEY_MORE_OBJECTS } from "./kidney_more";
import { OBJECTS as BASE_OBJECTS } from "./objects";
import { look, setDocStyle } from "./theme";

export const OBJECTS = { ...BASE_OBJECTS, ...LIFE_OBJECTS, ...CLINIC_OBJECTS, ...CARE_OBJECTS, ...STORY_OBJECTS, ...STONE_OBJECTS, ...KIDNEY_OBJECTS, ...KIDNEY_PEOPLE_OBJECTS, ...KIDNEY_MORE_OBJECTS };

type Props = DocProps & { clinicTiming?: ClinicTiming };

export const docCalculateMetadata: CalculateMetadataFunction<Props> = async ({ props }) => {
  let data: Props = props;
  if (props.propsFile && !props.shots) {
    const res = await fetch(staticFile(props.propsFile));
    data = { ...props, ...(await res.json()) };
  }
  if (data.clinic !== false && !data.clinicTiming) data = { ...data, clinicTiming: await loadClinicTiming() };
  const fps = data.fps ?? 25;
  return {
    props: data,
    fps,
    width: data.width ?? 1920,
    height: data.height ?? 1080,
    durationInFrames: Math.max(1, Math.ceil(withClinicSec(data.durationSec ?? 10, data.clinic, data.clinicTiming) * fps)),
  };
};

const BURN = Easing.bezier(0.45, 0, 0.25, 1);
/** Era value at shot progress k: archive 0, modern 1, burn 0 -> 1 between 12 % and 55 % of the shot. */
const eraOf = (s: Shot, k: number) => (s.era === "archive" ? 0 : s.era === "modern" ? 1 : BURN(clamp((k - 0.12) / 0.43)));

export function makeEraAt(shots: Shot[], fps: number, trans: number) {
  return (gf: number) => {
    const t = gf / fps;
    let i = shots.findIndex((s) => t >= s.start && t < s.end);
    if (i < 0) i = t < (shots[0]?.start ?? 0) ? 0 : shots.length - 1;
    const s = shots[i];
    if (!s) return 1;
    const k = (t - s.start) / Math.max(1e-6, s.end - s.start);
    const cur = eraOf(s, k);
    if (i > 0 && s.era !== "burn") {
      const prev = eraOf(shots[i - 1], 1);
      const into = (gf - Math.round(s.start * fps)) / trans;
      if (prev !== cur && into < 1) return prev + (cur - prev) * Easing.inOut(Easing.cubic)(clamp(into));
    }
    return cur;
  };
}

/**
 * Every cut is a soft fade (no circle/scan reveals): the outgoing shot dissolves out with a
 * slight defocus, the incoming one settles in from 102 % while it sharpens. Chapter openings fade through a
 * warm gold bloom. Inside a shot the camera keeps a slow push-in and a gentle drift (direction varies per shot).
 */
export const ShotFrame: React.FC<{
  durFrames: number; trans: number; first: boolean; last: boolean; seed: string; children: React.ReactNode;
  /** the same object continues in the next shot: stay fully visible while it fades in on top (no dip to the backdrop),
   *  then linger `holdOut` frames more, fading out under it while its content draws in (no pop of half-drawn content) */
  holdOut?: number;
  /** the same object as the previous shot: fade in on top of it, sharp and at its size (continuity, no blink) */
  softIn?: boolean;
  /** one camera for a run of shots of the same object: this shot starts `at` frames into a run `len` frames long */
  cam?: { at: number; len: number; seed: string };
}> = ({ durFrames, trans, first, last, seed, children, holdOut = 0, softIn = false, cam }) => {
  const frame = useCurrentFrame();
  const inLin = first ? 1 : clamp(frame / trans);
  const outLin = last ? 0 : clamp((frame - durFrames) / trans);
  const EASE = Easing.bezier(0.33, 0, 0.2, 1);
  const inE = softIn ? EASE(inLin) : EASE(clamp((inLin - 0.25) / 0.75));
  const outE = holdOut ? EASE(clamp((frame - durFrames - trans) / holdOut)) : EASE(clamp(outLin / 0.7));
  const opacity = inE * (1 - outE);
  const blur = (softIn ? 0 : 7 * (1 - inE)) + (holdOut ? 0 : 5 * outE);
  const settle = softIn ? 1 : 1.02 - 0.02 * inE;
  const k = cam ? clamp((frame + cam.at) / cam.len) : clamp(frame / durFrames);
  const push = 1 + 0.022 * k;
  const camSeed = cam?.seed ?? seed;
  const dx = (random(`cx${camSeed}`) - 0.5) * 36 * (k - 0.5);
  const dy = (random(`cy${camSeed}`) - 0.5) * 20 * (k - 0.5);
  return (
    <AbsoluteFill style={{ opacity, filter: blur > 0.2 ? `blur(${blur.toFixed(2)}px)` : undefined }}>
      <AbsoluteFill style={{ scale: String(settle * push), translate: `${dx}px ${dy}px` }}>{children}</AbsoluteFill>
    </AbsoluteFill>
  );
};

/** Warm gold bloom that a chapter opening fades through (a fade, never a wipe). */
const GoldBloom: React.FC<{ len: number }> = ({ len }) => {
  const frame = useCurrentFrame();
  const t = clamp(frame / len);
  const o = Math.sin(t * Math.PI) * 0.55;
  const L = look();
  return (
    <AbsoluteFill
      style={{
        opacity: o,
        background: L.bloom,
        mixBlendMode: L.bloomBlend,
      }}
    />
  );
};

/** Lottie badge (studio/public/lottie), one per shot at most, where it carries meaning. */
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

const NO_HEADLINE = new Set(["chapter", "titleTimeline", "laserWrite", "calendar", "clinicCall"]);

export const DocFilm: React.FC<Props> = ({ shots = [], chapters = [], timeline = [], audio, durationSec = 10, clinic, clinicTiming, logo, script = "cyrillic", style }) => {
  setDocStyle(style);
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const trans = Math.round(0.5 * fps);
  const eraAt = React.useMemo(() => makeEraAt(shots, fps, trans), [shots, fps, trans]);
  const label = (id: string) => chapters.find((c) => c.id === id)?.label ?? "";

  const m = eraAt(frame);

  return (
    <ScriptCtx.Provider value={script}>
    <AbsoluteFill>
      <GoldDefs />
      <EraBackdrop m={m} />
      {shots.map((s, i) => {
        const from = Math.round(s.start * fps);
        const durFrames = Math.max(1, Math.round(s.end * fps) - from);
        const last = i === shots.length - 1;
        const Obj = OBJECTS[s.kind];
        if (!Obj) throw new Error(`DocFilm: no object '${s.kind}' (shot ${s.id}). Add it to studio/src/docfilm/objects.tsx`);
        return (
          <Sequence key={s.id} name={`${s.id}. ${s.kind}`} from={from} durationInFrames={durFrames + (last ? 0 : trans)}>
            <ShotClock.Provider value={{ durFrames, from, eraAt, timeline }}>
              <ShotFrame durFrames={durFrames} trans={trans} first={i === 0} last={last} seed={String(s.id)}>
                <ChapterPill label={label(s.chapter)} />
                {s.title && !NO_HEADLINE.has(s.kind) ? <Headline text={s.title} /> : null}
                <Stage top={NO_HEADLINE.has(s.kind) ? 190 : 270}>
                  <Obj p={s.p ?? {}} />
                  {s.lottie ? <Badge file={s.lottie} left={s.lottiePos === "left"} /> : null}
                </Stage>
              </ShotFrame>
            </ShotClock.Provider>
          </Sequence>
        );
      })}
      {shots.map((s, i) =>
        i > 0 && s.kind === "chapter" ? (
          <Sequence key={`bloom${s.id}`} name={`bloom ${s.id}`} from={Math.max(0, Math.round(s.start * fps) - trans)} durationInFrames={trans * 2 + 4}>
            <GoldBloom len={trans * 2 + 4} />
          </Sequence>
        ) : null,
      )}
      {logo ? (
        <BrandLogo
          file={logo}
          hide={[
            ...shots.filter((s) => s.kind.startsWith("clinic")).map((s) => [s.start - 0.3, s.end] as [number, number]),
            [durationSec - 0.2, 1e9],
          ]}
        />
      ) : null}
      <ClinicEndCard filmSec={durationSec} clinic={clinic} timing={clinicTiming} theme="premium" data={script === "latin" ? CLINIC_LATIN : CLINIC} />
      {audio ? <Audio src={staticFile(audio)} /> : null}
    </AbsoluteFill>
    </ScriptCtx.Provider>
  );
};
