/**
 * FxKit: reusable motion effects for Medialab compositions (Remotion 4.0.548).
 * Every animation is driven by useCurrentFrame() so renders are deterministic.
 *
 *  - LottieAsset         ready-made Lottie animations from public/lottie/*.json (LottieFiles etc.)
 *  - LightLeakOverlay    cinematic light leak, typically in a TransitionSeries.Overlay
 *  - DrawPath            SVG path that draws itself (@remotion/paths evolvePath)
 *  - NoiseDrift          organic floating motion (@remotion/noise)
 *  - HandUnderline / HandHighlight / HandCircle   hand-drawn annotations (@remotion/rough-notation)
 */
import { lightLeak } from "@remotion/effects/light-leak";
import { Lottie, type LottieAnimationData } from "@remotion/lottie";
import { noise2D } from "@remotion/noise";
import { evolvePath } from "@remotion/paths";
import React, { useEffect, useState } from "react";
import {
  cancelRender,
  continueRender,
  delayRender,
  interpolate,
  Solid,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";

export { Circle as HandCircle, Highlight as HandHighlight, Underline as HandUnderline } from "@remotion/rough-notation";

export const LottieAsset: React.FC<{
  /** File in studio/public/lottie/, e.g. "pulse.json" */
  file: string;
  loop?: boolean;
  playbackRate?: number;
  style?: React.CSSProperties;
}> = ({ file, loop = true, playbackRate = 1, style }) => {
  const [handle] = useState(() => delayRender(`Loading Lottie ${file}`));
  const [data, setData] = useState<LottieAnimationData | null>(null);

  useEffect(() => {
    fetch(staticFile(`lottie/${file}`))
      .then((r) => r.json())
      .then((json) => {
        setData(json);
        continueRender(handle);
      })
      .catch((err) => cancelRender(err));
  }, [file, handle]);

  if (!data) return null;
  return <Lottie animationData={data} loop={loop} playbackRate={playbackRate} style={style} />;
};

export const LightLeakOverlay: React.FC<{ seed?: number; hueShift?: number }> = ({ seed = 0, hueShift = 0 }) => {
  const frame = useCurrentFrame();
  const { durationInFrames, width, height } = useVideoConfig();
  return (
    <Solid
      width={width}
      height={height}
      effects={[
        lightLeak({
          seed,
          hueShift,
          progress: interpolate(frame, [0, durationInFrames - 1], [0, 1], {
            extrapolateLeft: "clamp",
            extrapolateRight: "clamp",
          }),
        }),
      ]}
    />
  );
};

export const DrawPath: React.FC<{
  d: string;
  width: number;
  height: number;
  startFrame?: number;
  durationInFrames?: number;
  stroke?: string;
  strokeWidth?: number;
}> = ({ d, width, height, startFrame = 0, durationInFrames = 30, stroke = "#fff", strokeWidth = 8 }) => {
  const frame = useCurrentFrame();
  const progress = interpolate(frame, [startFrame, startFrame + durationInFrames], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const { strokeDasharray, strokeDashoffset } = evolvePath(progress, d);
  return (
    <svg width={width} height={height} viewBox={`0 0 ${width} ${height}`}>
      <path
        d={d}
        fill="none"
        stroke={stroke}
        strokeWidth={strokeWidth}
        strokeLinecap="round"
        strokeDasharray={strokeDasharray}
        strokeDashoffset={strokeDashoffset}
      />
    </svg>
  );
};

export const NoiseDrift: React.FC<{
  seed: string | number;
  amplitude?: number;
  speed?: number;
  children: React.ReactNode;
}> = ({ seed, amplitude = 18, speed = 0.01, children }) => {
  const frame = useCurrentFrame();
  const x = noise2D(`${seed}-x`, frame * speed, 0) * amplitude;
  const y = noise2D(`${seed}-y`, 0, frame * speed) * amplitude;
  return <div style={{ transform: `translate(${x}px, ${y}px)` }}>{children}</div>;
};
