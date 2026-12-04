import React from "react";
import {
  AbsoluteFill,
  Audio,
  Easing,
  OffthreadVideo,
  Sequence,
  interpolate,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { Backdrop, BrandEditorialFrame, CollagePinboardFrame } from "../components/Backdrop";
import { KineticCaptions } from "../components/KineticCaptions";
import { VideoCornerBadge, VideoOverlayHud } from "../components/VideoOverlayHud";
import { ConceptScene } from "../scenes/ConceptScene";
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
import { getCardSurface, resolveTheme } from "../themes";
import { TimelineData, TimelineScene } from "../types";

const SLIDE_FRAMES = 12;

const renderSceneComponent = (scene: TimelineScene, themeName?: string) => {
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
    case "concept":
      return <ConceptScene scene={scene} themeName={themeName} />;
    case "broll":
      return <TitleOrbitalScene scene={scene} themeName={themeName} />;
    case "outro":
    default:
      return <OutroScene scene={scene} themeName={themeName} />;
  }
};

const SceneRouter: React.FC<{
  scene: TimelineScene;
  isFirst: boolean;
  isLast: boolean;
  themeName?: string;
}> = ({ scene, isFirst, isLast, themeName }) => {
  const frame = useCurrentFrame();
  const dur = Math.max(20, scene.durationFrames);
  const style = resolveTheme(themeName).transitionStyle || "slide";

  let opacity = 1;
  let transform = "translate3d(0%, 0, 0)";
  let filter: string | undefined;

  if (style === "fade" || style === "fade_blur") {
    const inOpacity = isFirst
      ? 1
      : interpolate(frame, [0, SLIDE_FRAMES], [0, 1], {
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
          easing: Easing.out(Easing.cubic),
        });
    const outOpacity = isLast
      ? 1
      : interpolate(frame, [dur, dur + SLIDE_FRAMES], [1, 0], {
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
          easing: Easing.in(Easing.cubic),
        });
    opacity = frame >= dur ? outOpacity : inOpacity;

    if (style === "fade_blur") {
      const inBlur = isFirst
        ? 0
        : interpolate(frame, [0, SLIDE_FRAMES], [7, 0], {
            extrapolateLeft: "clamp",
            extrapolateRight: "clamp",
          });
      const outBlur = isLast
        ? 0
        : interpolate(frame, [dur, dur + SLIDE_FRAMES], [0, 7], {
            extrapolateLeft: "clamp",
            extrapolateRight: "clamp",
          });
      const blurPx = frame >= dur ? outBlur : inBlur;
      const inScale = isFirst
        ? 1
        : interpolate(frame, [0, SLIDE_FRAMES], [1.03, 1], {
            extrapolateLeft: "clamp",
            extrapolateRight: "clamp",
          });
      const outScale = isLast
        ? 1
        : interpolate(frame, [dur, dur + SLIDE_FRAMES], [1, 0.98], {
            extrapolateLeft: "clamp",
            extrapolateRight: "clamp",
          });
      const sc = frame >= dur ? outScale : inScale;
      transform = `scale(${sc.toFixed(4)})`;
      if (blurPx > 0.2) {
        filter = `blur(${blurPx.toFixed(1)}px)`;
      }
    }
  } else if (style === "zoom_punch") {
    const punchFrames = 9;
    const inOpacity = isFirst
      ? 1
      : interpolate(frame, [0, punchFrames], [0, 1], {
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
        });
    const outOpacity = isLast
      ? 1
      : interpolate(frame, [dur, dur + punchFrames], [1, 0], {
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
        });
    const inScale = isFirst
      ? 1
      : interpolate(frame, [0, punchFrames], [1.12, 1], {
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
          easing: Easing.out(Easing.cubic),
        });
    const outScale = isLast
      ? 1
      : interpolate(frame, [dur, dur + punchFrames], [1, 0.92], {
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
          easing: Easing.in(Easing.cubic),
        });
    opacity = frame >= dur ? outOpacity : inOpacity;
    transform = `scale(${(frame >= dur ? outScale : inScale).toFixed(4)})`;
  } else if (style === "cut") {
    opacity = !isLast && frame >= dur ? 0 : 1;
    const sc = isFirst
      ? 1
      : interpolate(frame, [0, 4], [1.015, 1], {
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
        });
    transform = `scale(${sc.toFixed(4)})`;
  } else {
    // "slide" or high-velocity "whip"
    const tFrames = style === "whip" ? 8 : SLIDE_FRAMES;
    const ease = style === "whip" ? Easing.out(Easing.exp) : Easing.inOut(Easing.cubic);
    const slideInPct = isFirst
      ? 0
      : interpolate(frame, [0, tFrames], [100, 0], {
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
          easing: ease,
        });
    const slideOutPct = isLast
      ? 0
      : interpolate(frame, [dur, dur + tFrames], [0, -100], {
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
          easing: ease,
        });
    const translateXPct = frame >= dur ? slideOutPct : slideInPct;
    transform = `translate3d(${translateXPct}%, 0, 0)`;
    if (style === "whip" && Math.abs(translateXPct) > 8 && Math.abs(translateXPct) < 92) {
      filter = "blur(2.5px)";
    }
  }

  return (
    <AbsoluteFill
      style={{
        opacity,
        transform,
        filter,
      }}
    >
      {renderSceneComponent(scene, themeName)}
    </AbsoluteFill>
  );
};

const VideoSceneLayer: React.FC<{
  scene: TimelineScene;
  themeName?: string;
}> = ({ scene, themeName }) => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const isVertical = height > width;
  const mode = scene.videoMode || "hud";

  if (mode === "clean") {
    const cornerBadge = scene.visual?.badge ? String(scene.visual.badge) : "";
    return <VideoCornerBadge badge={cornerBadge} themeName={themeName} />;
  }

  if (mode === "hud") {
    return <VideoOverlayHud scene={scene} themeName={themeName} />;
  }

  if (mode === "split") {
    const enter = interpolate(frame, [0, 10], [0, 1], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
      easing: Easing.out(Easing.cubic),
    });
    return (
      <div
        style={{
          position: "absolute",
          left: isVertical ? 0 : "42%",
          right: 0,
          top: isVertical ? "40%" : 0,
          bottom: 0,
          opacity: enter,
          transform: `translate3d(${isVertical ? 0 : (1 - enter) * 40}px, ${isVertical ? (1 - enter) * 40 : 0}px, 0)`,
          overflow: "hidden",
        }}
      >
        {renderSceneComponent(scene, themeName)}
      </div>
    );
  }

  // mode === "cutaway": full-screen motion graphic scene over opaque Backdrop
  const fadeIn = interpolate(frame, [0, 8], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  return (
    <AbsoluteFill style={{ opacity: fadeIn }}>
      {renderSceneComponent(scene, themeName)}
    </AbsoluteFill>
  );
};

const BRollLayer: React.FC<{
  scene: TimelineScene;
  themeName?: string;
}> = ({ scene, themeName }) => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const isVertical = height > width;
  const theme = resolveTheme(themeName);
  const src = scene.brollVideo;
  if (!src) return null;

  const mode = scene.brollMode || String(scene.visual?.broll_mode || "fullscreen");
  const label = String(scene.brollLabel || scene.visual?.broll_label || scene.visual?.badge || "");
  const fade = interpolate(frame, [0, 8], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

  if (mode === "pip") {
    const pipW = isVertical ? Math.round(width * 0.44) : Math.round(width * 0.30);
    const pipH = isVertical ? Math.round(height * 0.24) : Math.round(height * 0.30);
    return (
      <div
        style={{
          position: "absolute",
          top: isVertical ? 104 : 46,
          right: isVertical ? 36 : 48,
          width: pipW,
          height: pipH,
          borderRadius: Math.max(14, theme.cardRadius),
          overflow: "hidden",
          ...getCardSurface(theme, theme.accentPrimary),
          zIndex: 35,
          opacity: fade,
          transform: `scale(${0.92 + fade * 0.08})`,
        }}
      >
        <OffthreadVideo
          src={staticFile(src)}
          muted
          style={{
            width: "100%",
            height: "100%",
            objectFit: "cover",
            transform: `scale(${(1 + Math.min(1, frame / Math.max(1, scene.durationFrames)) * 0.05).toFixed(4)})`,
          }}
        />
        {label && (
          <div
            style={{
              position: "absolute",
              left: 12,
              bottom: 10,
              padding: "4px 10px",
              borderRadius: 6,
              backgroundColor: "rgba(9, 9, 11, 0.82)",
              color: "#fafafa",
              fontSize: 12,
              fontWeight: 800,
              letterSpacing: "0.08em",
              textTransform: "uppercase",
            }}
          >
            {label}
          </div>
        )}
      </div>
    );
  }

  const isSplit = mode === "split";
  return (
    <div
      style={{
        position: "absolute",
        left: isSplit && !isVertical ? "50%" : 0,
        right: 0,
        top: 0,
        bottom: isSplit && isVertical ? "52%" : 0,
        zIndex: 34,
        opacity: fade,
        overflow: "hidden",
      }}
    >
      <OffthreadVideo
        src={staticFile(src)}
        muted
        style={{
          width: "100%",
          height: "100%",
          objectFit: "cover",
          transform: `scale(${(1 + Math.min(1, frame / Math.max(1, scene.durationFrames)) * 0.055).toFixed(4)})`,
        }}
      />
      <div
        style={{
          position: "absolute",
          inset: 0,
          background: "linear-gradient(180deg, rgba(0,0,0,0.06) 0%, rgba(0,0,0,0.52) 100%)",
          pointerEvents: "none",
        }}
      />
      {(label || scene.visual?.title) && (
        <div
          style={{
            position: "absolute",
            left: isVertical ? 36 : 56,
            right: isVertical ? 36 : 56,
            bottom: isVertical ? 175 : 54,
            display: "flex",
            flexDirection: "column",
            alignItems: "flex-start",
            gap: 8,
          }}
        >
          {label && (
            <span
              style={{
                padding: "5px 14px",
                borderRadius: 4,
                backgroundColor: theme.accentPrimary,
                color: "#ffffff",
                fontSize: 13,
                fontWeight: 900,
                letterSpacing: "0.1em",
                textTransform: "uppercase",
              }}
            >
              {label}
            </span>
          )}
          {scene.visual?.title && (
            <div
              style={{
                fontFamily: theme.headingFont,
                fontSize: isVertical ? 34 : 42,
                fontWeight: 900,
                color: "#ffffff",
                textShadow: "0 4px 18px rgba(0,0,0,0.75)",
                lineHeight: 1.1,
              }}
            >
              {String(scene.visual.title)}
            </div>
          )}
        </div>
      )}
    </div>
  );
};

export const ViralExplainer: React.FC<{
  timeline: TimelineData;
  showCaptions?: boolean;
}> = ({ timeline, showCaptions = false }) => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const isVertical = height > width;
  const hasBgVideo = Boolean(timeline.backgroundVideo);

  const activeScene =
    timeline.scenes.find(
      (s) => frame >= s.startFrame && frame < s.startFrame + s.durationFrames
    ) || timeline.scenes[timeline.scenes.length - 1];
  const theme = resolveTheme(timeline.theme);
  const activeMode = activeScene?.videoMode || "hud";

  // Smoothly frame background video for split-screen vs full-screen modes
  const splitTarget = hasBgVideo && activeMode === "split" ? 1 : 0;
  const videoPadX = splitTarget * (isVertical ? 48 : 44);
  const videoPadY = splitTarget * (isVertical ? 46 : 120);
  const videoWidth = splitTarget ? (isVertical ? width - videoPadX * 2 : width * 0.40) : width;
  const videoHeight = splitTarget ? (isVertical ? height * 0.36 : height - videoPadY * 2) : height;
  const videoRadius = splitTarget ? theme.cardRadius : 0;

  return (
    <AbsoluteFill
      style={{
        overflow: "hidden",
        fontFamily: theme.bodyFont,
      }}
    >
      {/* Base Backdrop: visible during standalone motion, split-screen, and cutaway scenes */}
      <Backdrop totalFrames={timeline.totalFrames} themeName={timeline.theme} />

      {hasBgVideo && timeline.backgroundVideo && (
        <div
          style={{
            position: "absolute",
            left: videoPadX,
            top: videoPadY,
            width: videoWidth,
            height: videoHeight,
            borderRadius: videoRadius,
            overflow: "hidden",
            ...(splitTarget ? getCardSurface(theme, theme.accentPrimary) : {}),
            opacity: activeMode === "cutaway" ? 0 : 1,
            zIndex: 10,
          }}
        >
          <OffthreadVideo
            src={staticFile(timeline.backgroundVideo)}
            muted
            style={{
              width: "100%",
              height: "100%",
              objectFit: "cover",
              transform: `scale(${(1 + Math.min(1, frame / Math.max(1, timeline.totalFrames)) * 0.035).toFixed(4)})`,
            }}
          />
          {activeMode === "hud" && (
            <div
              style={{
                position: "absolute",
                inset: 0,
                background:
                  "linear-gradient(180deg, rgba(0,0,0,0.12) 0%, rgba(0,0,0,0.02) 45%, rgba(0,0,0,0.48) 100%)",
                pointerEvents: "none",
              }}
            />
          )}
        </div>
      )}

      {timeline.audioFile && <Audio src={staticFile(timeline.audioFile)} />}

      <AbsoluteFill style={{ zIndex: 25 }}>
        {timeline.scenes.map((scene, idx) => {
          if (hasBgVideo) {
            return (
              <Sequence
                key={scene.id}
                from={scene.startFrame}
                durationInFrames={scene.durationFrames}
              >
                <VideoSceneLayer scene={scene} themeName={timeline.theme} />
                {scene.brollVideo && <BRollLayer scene={scene} themeName={timeline.theme} />}
              </Sequence>
            );
          }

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
              {scene.brollVideo && <BRollLayer scene={scene} themeName={timeline.theme} />}
            </Sequence>
          );
        })}
      </AbsoluteFill>

      {hasBgVideo && theme.backdropPattern === "weave" && <BrandEditorialFrame />}
      {hasBgVideo && theme.backdropPattern === "pinboard" && <CollagePinboardFrame />}

      {showCaptions && (
        <KineticCaptions
          words={activeScene ? activeScene.words : timeline.words}
          chunkSize={isVertical ? 3 : 6}
          themeName={timeline.theme}
        />
      )}
    </AbsoluteFill>
  );
};
