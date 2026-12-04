import React from "react";
import { CalculateMetadataFunction, Composition, Still } from "remotion";
import { ViralExplainer } from "./compositions/ViralExplainer";
import { ViralThumbnail } from "./compositions/ViralThumbnail";
import timelineRaw from "./data/timeline.json";
import { TimelineData } from "./types";

const timeline = timelineRaw as TimelineData;

type ExplainerProps = {
  timeline: TimelineData;
  showCaptions?: boolean;
};

type ThumbnailProps = {
  timeline?: TimelineData;
};

const calculateTimelineMetadata: CalculateMetadataFunction<ExplainerProps> = ({
  props,
}) => {
  const activeTimeline = props?.timeline || timeline;
  return {
    durationInFrames: Math.max(30, activeTimeline.totalFrames || 150),
    fps: activeTimeline.fps || 30,
  };
};

export const RemotionRoot: React.FC = () => {
  const fps = timeline.fps || 30;
  const totalFrames = Math.max(30, timeline.totalFrames || 150);

  return (
    <>
      <Composition<any, ExplainerProps>
        id="ViralExplainer16x9"
        component={ViralExplainer}
        durationInFrames={totalFrames}
        fps={fps}
        width={1920}
        height={1080}
        calculateMetadata={calculateTimelineMetadata}
        defaultProps={{
          timeline,
          showCaptions: false,
        }}
      />
      <Composition<any, ExplainerProps>
        id="ViralShorts9x16"
        component={ViralExplainer}
        durationInFrames={totalFrames}
        fps={fps}
        width={1080}
        height={1920}
        calculateMetadata={calculateTimelineMetadata}
        defaultProps={{
          timeline,
          showCaptions: false,
        }}
      />
      <Composition<any, ExplainerProps>
        id="InstagramFeed4x5"
        component={ViralExplainer}
        durationInFrames={totalFrames}
        fps={fps}
        width={1080}
        height={1350}
        calculateMetadata={calculateTimelineMetadata}
        defaultProps={{
          timeline,
          showCaptions: false,
        }}
      />
      <Composition<any, ExplainerProps>
        id="InstagramSquare1x1"
        component={ViralExplainer}
        durationInFrames={totalFrames}
        fps={fps}
        width={1080}
        height={1080}
        calculateMetadata={calculateTimelineMetadata}
        defaultProps={{
          timeline,
          showCaptions: false,
        }}
      />
      <Still<any, ThumbnailProps>
        id="ViralThumbnail4K"
        component={ViralThumbnail}
        width={3840}
        height={2160}
        defaultProps={{
          timeline,
        }}
      />
      <Still<any, ThumbnailProps>
        id="ViralThumbnail9x16"
        component={ViralThumbnail}
        width={1080}
        height={1920}
        defaultProps={{
          timeline,
        }}
      />
      <Still<any, ThumbnailProps>
        id="ViralThumbnail4x5"
        component={ViralThumbnail}
        width={1080}
        height={1350}
        defaultProps={{
          timeline,
        }}
      />
      <Still<any, ThumbnailProps>
        id="ViralThumbnail1x1"
        component={ViralThumbnail}
        width={1080}
        height={1080}
        defaultProps={{
          timeline,
        }}
      />
    </>
  );
};
