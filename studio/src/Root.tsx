/**
 * Every picture of the project is a composition here (Remotion only):
 *   <name>-*        10 viral styles, each by its unique name: <name>-reel 9:16, <name>-film 16:9,
 *                  <name>-cover, <name>-reelcover (src/viral, TEMPLATES.md; all names: studio/styles.json)
 *   DocFilm        style "golden": documentary films, their reel and covers        (src/docfilm, CATALOG.md)
 *   MedKit         explainer films, clinic end card, thumbnails, icon library    (src/medkit)
 *   Dubbing        cover of a dubbed video, subtitle plates                       (src/dubbing)
 * Render 4K with --scale 2.
 */
import React from "react";
import { Composition, Folder, Still } from "remotion";
import { DocCover, coverCalculateMetadata } from "./docfilm/Cover";
import { DocFilm, docCalculateMetadata } from "./docfilm/DocFilm";
import { DocReel, reelCalculateMetadata } from "./docfilm/DocReel";
import { DubCover, dubCoverMetadata, type DubCoverProps } from "./dubbing/DubCover";
import { SubtitleCard, subtitleCardMetadata, type SubtitleCardProps } from "./dubbing/SubtitleCard";
import { ClinicCard, clinicCalculateMetadata, type ClinicCardProps } from "./medkit/ClinicCard";
import { IconSheet } from "./medkit/IconSheet";
import { MedExplainer, medCalculateMetadata } from "./medkit/MedExplainer";
import { MedThumbnail, type ThumbProps } from "./medkit/Thumbnail";
import type { MedProps } from "./medkit/types";
import { ViralCover, ViralVideo, viralCalculateMetadata } from "./viral/ViralTemplate";
import { SAMPLES } from "./viral/samples";
import { STYLES, TEMPLATE_IDS } from "./viral/styles";
import type { ViralSpec } from "./viral/types";

export const RemotionRoot: React.FC = () => (
  <>
    {TEMPLATE_IDS.map((id, i) => {
      const n = String(i + 1).padStart(2, "0");
      const k = STYLES[id].key;
      return (
        <Folder key={id} name={`Viral-${n}-${k}`}>
          <Composition<any, ViralSpec> id={`${k}-reel`} component={ViralVideo} durationInFrames={300} fps={30} width={1080} height={1920} defaultProps={SAMPLES[id]} calculateMetadata={viralCalculateMetadata} />
          <Composition<any, ViralSpec> id={`${k}-film`} component={ViralVideo} durationInFrames={300} fps={30} width={1920} height={1080} defaultProps={SAMPLES[id]} calculateMetadata={viralCalculateMetadata} />
          <Still<any, ViralSpec> id={`${k}-cover`} component={ViralCover} width={1920} height={1080} defaultProps={SAMPLES[id]} />
          <Still<any, ViralSpec> id={`${k}-reelcover`} component={ViralCover} width={1080} height={1920} defaultProps={SAMPLES[id]} />
        </Folder>
      );
    })}
    <Folder name="DocFilm">
      <Composition<any, any> id="DocFilm" component={DocFilm} durationInFrames={250} fps={25} width={1920} height={1080} defaultProps={{}} calculateMetadata={docCalculateMetadata} />
      <Composition<any, any> id="DocReel" component={DocReel} durationInFrames={250} fps={25} width={1080} height={1920} defaultProps={{}} calculateMetadata={reelCalculateMetadata} />
      <Composition<any, any> id="DocCover" component={DocCover} durationInFrames={100} fps={30} width={1920} height={1080} defaultProps={{}} calculateMetadata={coverCalculateMetadata} />
      <Composition<any, any> id="DocReelCover" component={DocCover} durationInFrames={100} fps={30} width={1080} height={1920} defaultProps={{}} calculateMetadata={coverCalculateMetadata} />
    </Folder>
    <Folder name="MedKit">
      <Composition<any, MedProps> id="MedExplainer" component={MedExplainer} durationInFrames={250} fps={25} width={1920} height={1080} defaultProps={{}} calculateMetadata={medCalculateMetadata} />
      <Composition<any, ClinicCardProps> id="ClinicCard" component={ClinicCard} durationInFrames={200} fps={25} width={1920} height={1080} defaultProps={{ theme: "light" }} calculateMetadata={clinicCalculateMetadata} />
      <Still id="MedIcons" component={IconSheet} width={1920} height={1080} defaultProps={{ accent: "#2563eb" }} />
      <Composition<any, ThumbProps> id="MedThumbnail" component={MedThumbnail} durationInFrames={60} fps={25} width={1920} height={1080} defaultProps={{ variant: "savol" }} />
    </Folder>
    <Folder name="Dubbing">
      <Still<any, DubCoverProps> id="DubCover" component={DubCover} width={1920} height={1080} defaultProps={{ platform: "youtube", lines: ["ПРОСТАТА", "ЛАЗЕР БИЛАН", "ДАВОЛАШ"] }} calculateMetadata={dubCoverMetadata} />
      <Still<any, SubtitleCardProps> id="SubtitleCard" component={SubtitleCard} width={818} height={220} defaultProps={{ lines: ["Ассалому алайкум,", "бугун ўзбек тилида"] }} calculateMetadata={subtitleCardMetadata} />
    </Folder>
  </>
);
