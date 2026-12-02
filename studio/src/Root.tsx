import React from "react";
import { Composition, Still } from "remotion";
import { ViralExplainer } from "./compositions/ViralExplainer";
import { ViralThumbnail } from "./compositions/ViralThumbnail";
import timelineRaw from "./data/timeline.json";
import { TimelineData } from "./types";

const timeline = timelineRaw as TimelineData;

export const RemotionRoot: React.FC = () => {
  const fps = timeline.fps || 30;
  const totalFrames = Math.max(30, timeline.totalFrames || 150);

  return (
    <>
      <Composition
        id="ViralExplainer16x9"
        component={ViralExplainer}
        durationInFrames={totalFrames}
        fps={fps}
        width={1920}
        height={1080}
        defaultProps={{
          timeline,
          showCaptions: false,
        }}
      />
      <Composition
        id="ViralShorts9x16"
        component={ViralExplainer}
        durationInFrames={totalFrames}
        fps={fps}
        width={1080}
        height={1920}
        defaultProps={{
          timeline,
          showCaptions: false,
        }}
      />
      <Still
        id="ViralThumbnail4K"
        component={ViralThumbnail}
        width={3840}
        height={2160}
        defaultProps={{
          timeline,
        }}
      />
    </>
  );
};
