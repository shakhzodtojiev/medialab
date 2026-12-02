import React from "react";
import {
  AbsoluteFill,
  Audio,
  Easing,
  Sequence,
  interpolate,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { Backdrop } from "../components/Backdrop";
import { KineticCaptions } from "../components/KineticCaptions";
import {
  CodeDemoScene,
  GenericGridScene,
  StatChartScene,
  TitleOrbitalScene,
} from "../scenes/ProScenes";
import {
  EtymologyScene,
  HookScene,
  ModernAppsScene,
  NumeralClashScene,
  OutroScene,
  RouteMapScene,
  TuringBinaryScene,
} from "../scenes/ViralScenes";
import { TimelineData, TimelineScene } from "../types";

const SLIDE_FRAMES = 12;

const SceneRouter: React.FC<{
  scene: TimelineScene;
  isFirst: boolean;
  isLast: boolean;
  themeName?: string;
}> = ({ scene, isFirst, isLast, themeName }) => {
  const frame = useCurrentFrame();
  const dur = Math.max(20, scene.durationFrames);

  // Non-overlapping 2D slide-push transition: outgoing leaves 0% -> -100% while incoming enters +100% -> 0%
  const slideInPct = isFirst
    ? 0
    : interpolate(frame, [0, SLIDE_FRAMES], [100, 0], {
        extrapolateLeft: "clamp",
        extrapolateRight: "clamp",
        easing: Easing.inOut(Easing.cubic),
      });

  const slideOutPct = isLast
    ? 0
    : interpolate(frame, [dur, dur + SLIDE_FRAMES], [0, -100], {
        extrapolateLeft: "clamp",
        extrapolateRight: "clamp",
        easing: Easing.inOut(Easing.cubic),
      });

  const translateXPct = frame >= dur ? slideOutPct : slideInPct;

  const renderInner = () => {
    switch (scene.sceneType) {
      case "hook":
        return <HookScene scene={scene} themeName={themeName} />;
      case "title":
        return scene.visual?.cards ? (
          <HookScene scene={scene} themeName={themeName} />
        ) : (
          <TitleOrbitalScene scene={scene} themeName={themeName} />
        );
      case "etymology":
        return <EtymologyScene scene={scene} themeName={themeName} />;
      case "numeral_clash":
      case "comparison":
        return <NumeralClashScene scene={scene} themeName={themeName} />;
      case "route_map":
      case "timeline":
        return <RouteMapScene scene={scene} themeName={themeName} />;
      case "turing_binary":
      case "flowchart":
        return <TuringBinaryScene scene={scene} themeName={themeName} />;
      case "modern_apps":
        return <ModernAppsScene scene={scene} themeName={themeName} />;
      case "grid":
        return <GenericGridScene scene={scene} themeName={themeName} />;
      case "stat_chart":
        return <StatChartScene scene={scene} themeName={themeName} />;
      case "code_demo":
        return <CodeDemoScene scene={scene} themeName={themeName} />;
      case "outro":
      default:
        return <OutroScene scene={scene} themeName={themeName} />;
    }
  };

  return (
    <AbsoluteFill
      style={{
        opacity: 1,
        transform: `translate3d(${translateXPct}%, 0, 0)`,
      }}
    >
      {renderInner()}
    </AbsoluteFill>
  );
};

export const ViralExplainer: React.FC<{
  timeline: TimelineData;
  showCaptions?: boolean;
}> = ({ timeline, showCaptions = false }) => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const isVertical = height > width;

  const activeScene =
    timeline.scenes.find(
      (s) => frame >= s.startFrame && frame < s.startFrame + s.durationFrames
    ) || timeline.scenes[timeline.scenes.length - 1];

  return (
    <AbsoluteFill
      style={{
        overflow: "hidden",
        fontFamily:
          'system-ui, -apple-system, BlinkMacSystemFont, "Helvetica Neue", Arial, sans-serif',
      }}
    >
      <Backdrop totalFrames={timeline.totalFrames} themeName={timeline.theme} />

      {timeline.audioFile && <Audio src={staticFile(timeline.audioFile)} />}

      {timeline.scenes.map((scene, idx) => {
        const isFirst = idx === 0;
        const isLast = idx === timeline.scenes.length - 1;
        // Extend outgoing duration by SLIDE_FRAMES so outgoing and incoming slide cleanly without a gap
        const seqDuration = isLast ? scene.durationFrames : scene.durationFrames + SLIDE_FRAMES;
        return (
          <Sequence
            key={scene.id}
            from={scene.startFrame}
            durationInFrames={seqDuration}
          >
            <SceneRouter scene={scene} isFirst={isFirst} isLast={isLast} themeName={timeline.theme} />
          </Sequence>
        );
      })}

      {showCaptions && (
        <KineticCaptions
          words={activeScene ? activeScene.words : timeline.words}
          chunkSize={isVertical ? 3 : 6}
        />
      )}
    </AbsoluteFill>
  );
};
