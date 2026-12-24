/**
 * DocFilm: the long YouTube video (1920 x 1080). One shot per spoken sentence; shots.json -> src/films/docfilm.py ->
 * studio/public/jobs/<name>/props.json. Timing is in seconds, so the picture re-times itself when the narration is voiced.
 * No subtitles and no sources on screen (sources go into the video's description). The clinic's films carry its logo and
 * end with its card.
 */
import React from "react";
import type { CalculateMetadataFunction } from "remotion";
import { ClinicEndCard, ClinicTiming, loadClinicTiming, withClinicSec } from "../medkit/ClinicCard";
import { CLINIC, CLINIC_LATIN } from "../medkit/brand";
import { BrandLogo } from "./BrandLogo";
import { Video, VideoProps, loadVideo } from "./video";

type Props = VideoProps & { clinicTiming?: ClinicTiming };

export const filmMetadata: CalculateMetadataFunction<Props> = async ({ props }) => {
  let data = await loadVideo(props);
  if (data.clinic !== false && !data.clinicTiming) data = { ...data, clinicTiming: await loadClinicTiming() };
  const fps = data.fps ?? 25;
  return {
    props: data, fps, width: data.width ?? 1920, height: data.height ?? 1080,
    durationInFrames: Math.max(1, Math.ceil(withClinicSec(data.durationSec ?? 10, data.clinic, data.clinicTiming) * fps)),
  };
};

export const DocFilm: React.FC<Props> = (props) => {
  const { shots = [], durationSec = 10, clinic, clinicTiming, logo, script } = props;
  const hide: [number, number][] = [...shots.filter((s) => s.kind.startsWith("clinic")).map((s): [number, number] => [s.start - 0.3, s.end]), [durationSec - 0.2, 1e9]];
  return (
    <Video
      props={props}
      top={
        <>
          {logo ? <BrandLogo file={logo} hide={hide} /> : null}
          <ClinicEndCard filmSec={durationSec} clinic={clinic} timing={clinicTiming} theme="premium" data={script === "latin" ? CLINIC_LATIN : CLINIC} />
        </>
      }
    />
  );
};
