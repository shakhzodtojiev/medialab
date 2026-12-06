/**
 * FxShowcase: a 4-second 9:16 demo of the motion toolkit (also a smoke test that every
 * installed package renders): Lottie, light-leak transition, hand-drawn annotations,
 * self-drawing path, glowing shape, motion-blur trail, noise drift, Cyrillic Google font.
 */
import { glow } from "@remotion/effects/glow";
import { loadFont } from "@remotion/google-fonts/Montserrat";
import { Trail } from "@remotion/motion-blur";
import { Star } from "@remotion/shapes";
import { linearTiming, TransitionSeries } from "@remotion/transitions";
import { fade } from "@remotion/transitions/fade";
import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { DrawPath, HandHighlight, HandUnderline, LightLeakOverlay, LottieAsset, NoiseDrift } from "../components/FxKit";

const { fontFamily } = loadFont("normal", { weights: ["700", "900"], subsets: ["cyrillic", "cyrillic-ext", "latin"] });

const bg: React.CSSProperties = { background: "radial-gradient(circle at 50% 35%, #1b2a4a 0%, #0a0f1d 70%)", fontFamily };

const SceneHeart: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pop = spring({ frame, fps, config: { damping: 12 } });
  return (
    <AbsoluteFill style={{ ...bg, alignItems: "center", justifyContent: "center", gap: 40 }}>
      <NoiseDrift seed="heart">
        <div style={{ width: 520, height: 520, transform: `scale(${pop})` }}>
          <LottieAsset file="heartbeat.json" />
        </div>
      </NoiseDrift>
      <div style={{ color: "white", fontSize: 92, fontWeight: 900, textAlign: "center", lineHeight: 1.15 }}>
        <HandUnderline progress={interpolate(frame, [15, 40], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })} color="#ff4d6d" strokeWidth={6}>
          Юрак
        </HandUnderline>{" "}
        саломатлиги
      </div>
    </AbsoluteFill>
  );
};

const SceneStar: React.FC = () => {
  const frame = useCurrentFrame();
  const x = interpolate(frame, [0, 40], [-300, 0], { extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ ...bg, alignItems: "center", justifyContent: "center", gap: 60 }}>
      <Trail layers={6} lagInFrames={0.6} trailOpacity={0.5}>
        <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", transform: `translate(${x}px, -320px)` }}>
          <Star points={5} innerRadius={70} outerRadius={150} fill="#ffd166" effects={[glow({ radius: 30, intensity: 1.4, color: "#ffd166" })]} />
        </AbsoluteFill>
      </Trail>
      <div style={{ marginTop: 380, color: "white", fontSize: 80, fontWeight: 700, textAlign: "center" }}>
        <HandHighlight progress={interpolate(frame, [20, 45], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })} color="#3a86ff">
          5 та маслаҳат
        </HandHighlight>
      </div>
      <DrawPath d="M 60 90 C 260 10, 560 170, 840 60" width={900} height={180} startFrame={30} durationInFrames={30} stroke="#06d6a0" strokeWidth={10} />
    </AbsoluteFill>
  );
};

export const FxShowcase: React.FC = () => (
  <TransitionSeries>
    <TransitionSeries.Sequence durationInFrames={70}>
      <SceneHeart />
    </TransitionSeries.Sequence>
    <TransitionSeries.Overlay durationInFrames={24}>
      <LightLeakOverlay seed={3} />
    </TransitionSeries.Overlay>
    <TransitionSeries.Sequence durationInFrames={70}>
      <SceneStar />
    </TransitionSeries.Sequence>
    <TransitionSeries.Transition presentation={fade()} timing={linearTiming({ durationInFrames: 10 })} />
    <TransitionSeries.Sequence durationInFrames={20}>
      <AbsoluteFill style={bg} />
    </TransitionSeries.Sequence>
  </TransitionSeries>
);
