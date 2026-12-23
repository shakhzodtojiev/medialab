/**
 * MedExplainer: renders any exported medialab storyboard (studio/public/jobs/<name>/props.json).
 * Scene timing is absolute (seconds on the narration track) so picture and voice stay locked;
 * consecutive scenes slide-push over `transitionSec`, exactly like the Python renderer.
 */
import { Audio } from "@remotion/media";
import React from "react";
import { AbsoluteFill, CalculateMetadataFunction, Easing, interpolate, Sequence, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { LightLeakOverlay } from "../shared/FxKit";
import { TEMPLATES } from "./scenes/templates";
import type { MedProps, MedScene } from "./types";
import { Backdrop, SceneClock } from "./ui/kit";
import { CLINIC, CLINIC_LATIN } from "./brand";
import { ClinicEndCard, loadClinicTiming, withClinicSec } from "./ClinicCard";

export const medCalculateMetadata: CalculateMetadataFunction<MedProps> = async ({ props }) => {
  let data: MedProps = props;
  if (props.propsFile && !props.scenes) {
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

/**
 * Transitions follow the content (motion-design: one personality, varied by meaning). Picked by the
 * INCOMING scene type, overridable with `visual.transition`:
 *   push  slide 28% + crossfade   (narrative continues: illustrated, flowchart, timeline)
 *   rise  lift 6% + fade, previous recedes (a new set of facts: grid, stat_chart)
 *   split opens from the centre line      (comparison: two sides)
 *   iris  circle opens from the centre    (outro: the summary)
 * split/iris draw their own Backdrop under the clip and the outgoing scene holds still, so every pixel
 * changes once, monotonically (no flash for the flicker QA).
 */
export type TransitionKind = "push" | "rise" | "split" | "iris";
const BY_TYPE: Record<string, TransitionKind> = { grid: "rise", stat_chart: "rise", comparison: "split", outro: "iris" };
export const transitionFor = (sc?: MedScene): TransitionKind =>
  (sc?.visual?.transition as TransitionKind) ?? BY_TYPE[sc?.type ?? ""] ?? "push";
const COVERS = (k: TransitionKind) => k === "split" || k === "iris";

const ENTER = Easing.bezier(0.2, 0, 0, 1);
const clamp01 = (v: number) => Math.max(0, Math.min(1, v));
const EXIT = Easing.bezier(0.3, 0, 1, 1);

const SceneFrame: React.FC<{
  durFrames: number; trans: number; from: number; enter: TransitionKind | null; exit: TransitionKind | null; children: React.ReactNode;
}> = ({ durFrames, trans, from, enter, exit, children }) => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const clampOpt = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
  const inK = enter ? interpolate(frame, [0, trans], [0, 1], { ...clampOpt, easing: ENTER }) : 1;
  const outK = exit ? interpolate(frame, [durFrames, durFrames + trans], [0, 1], { ...clampOpt, easing: EXIT }) : 0;

  // Dip crossfade for push/rise: the outgoing scene is gone by 55% of the transition and the incoming
  // one starts at 30%, so two headings never sit on top of each other at full strength.
  const inLin = enter ? clamp01(frame / trans) : 1;
  const outLin = exit ? clamp01((frame - durFrames) / trans) : 0;
  const inFade = clamp01((inLin - 0.3) / 0.7);
  const outFade = 1 - clamp01(outLin / 0.55);
  let x = 0;
  let y = 0;
  let opacity = 1;
  let scale = 1;
  let clipPath: string | undefined;
  if (enter === "push") {
    x += (1 - inK) * width * 0.28;
    opacity *= inFade;
  } else if (enter === "rise") {
    y += (1 - inK) * height * 0.06;
    opacity *= inFade;
  } else if (enter === "split") {
    clipPath = `inset(0 ${50 * (1 - inK)}% 0 ${50 * (1 - inK)}%)`;
  } else if (enter === "iris") {
    clipPath = `circle(${Math.hypot(width, height) * 0.5 * inK}px at 50% 50%)`;
  }
  if (exit === "push") {
    x -= outK * width * 0.28;
    opacity *= outFade;
  } else if (exit === "rise") {
    scale *= 1 - 0.03 * outK;
    opacity *= outFade;
  } // split/iris: hold still, the incoming scene covers it

  // Slow documentary push-in (1 -> 1.025 over the scene): ambient layer, keeps narrated scenes alive.
  const push = 1 + 0.025 * Math.min(1, frame / durFrames);
  return (
    <AbsoluteFill style={{ translate: `${x}px ${y}px`, opacity, scale: String(scale), clipPath }}>
      {enter && COVERS(enter) ? <Backdrop offset={from} /> : null}
      <AbsoluteFill style={{ scale: String(push) }}>{children}</AbsoluteFill>
    </AbsoluteFill>
  );
};

const SceneView: React.FC<{ scene: MedScene }> = ({ scene }) => {
  const Template = TEMPLATES[scene.type];
  if (!Template) throw new Error(`MedKit: no template for scene type '${scene.type}' (scene ${scene.id})`);
  return <Template v={scene.visual} id={scene.id} />;
};

export const MedExplainer: React.FC<MedProps> = ({ scenes = [], audio, transitionSec = 0.35, durationSec = 10, clinic, clinicTiming, script = "cyrillic" }) => {
  const { fps } = useVideoConfig();
  const trans = Math.round(transitionSec * fps);
  return (
    <AbsoluteFill>
      <Backdrop />
      {scenes.map((sc, i) => {
        const from = Math.round(sc.start * fps);
        const durFrames = Math.max(1, Math.round(sc.end * fps) - from);
        const last = i === scenes.length - 1;
        return (
          <Sequence key={sc.id} name={`${i + 1}. ${sc.id} (${sc.type})`} from={from} durationInFrames={durFrames + (last ? 0 : trans)}>
            <SceneClock.Provider value={{ durFrames }}>
              <SceneFrame
                durFrames={durFrames}
                trans={trans}
                from={from}
                enter={i === 0 ? null : transitionFor(sc)}
                exit={last ? null : transitionFor(scenes[i + 1])}
              >
                <SceneView scene={sc} />
              </SceneFrame>
            </SceneClock.Provider>
          </Sequence>
        );
      })}
      {scenes.slice(1).map((sc, i) => (
        <Sequence key={`leak-${sc.id}`} name={`light leak → ${sc.id}`} from={Math.round(sc.start * fps) - Math.round(trans * 0.6)} durationInFrames={Math.round(fps * 0.9)}>
          <AbsoluteFill style={{ opacity: 0.22, mixBlendMode: "screen" }}>
            <LightLeakOverlay seed={i + 1} hueShift={(i * 37) % 360} />
          </AbsoluteFill>
        </Sequence>
      ))}
      <ClinicEndCard filmSec={durationSec} clinic={clinic} timing={clinicTiming} theme="light" data={script === "latin" ? CLINIC_LATIN : CLINIC} />
      {audio ? <Audio src={staticFile(audio)} /> : null}
    </AbsoluteFill>
  );
};
