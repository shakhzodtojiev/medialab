/**
 * Every picture of the project is a composition here (Remotion only):
 *   DocFilm, DocCover          a long YouTube video and its cover, 1920x1080    (src/docfilm: SCENES.md, CATALOG.md)
 *   DocShort, DocShortCover    a Short and its cover, 1080x1920: the same scenes in the same 12 styles (studio/styles.json)
 *   MedKit                     explainer films, clinic end card, thumbnails, icon library    (src/medkit)
 *   Dubbing                    cover of a dubbed video, subtitle plates                       (src/dubbing)
 * Render 4K with --scale 2.
 */
import React from "react";
import { Composition, Folder, Still } from "remotion";
import { DocCover, coverMetadata } from "./docfilm/Cover";
import { DocFilm, filmMetadata } from "./docfilm/DocFilm";
import { DocShort, shortMetadata } from "./docfilm/DocShort";
import { DubCover, dubCoverMetadata, type DubCoverProps } from "./dubbing/DubCover";
import { DubLabel, dubLabelMetadata, type DubLabelProps } from "./dubbing/DubLabel";
import { SubtitleCard, subtitleCardMetadata, type SubtitleCardProps } from "./dubbing/SubtitleCard";
import { ClinicCard, clinicCalculateMetadata, type ClinicCardProps } from "./medkit/ClinicCard";
import { IconSheet } from "./medkit/IconSheet";
import { MedExplainer, medCalculateMetadata } from "./medkit/MedExplainer";
import { MedThumbnail, type ThumbProps } from "./medkit/Thumbnail";
import type { MedProps } from "./medkit/types";

export const RemotionRoot: React.FC = () => (
  <>
    <Folder name="DocFilm">
      <Composition<any, any> id="DocFilm" component={DocFilm} durationInFrames={250} fps={30} width={1920} height={1080} defaultProps={{}} calculateMetadata={filmMetadata} />
      <Composition<any, any> id="DocShort" component={DocShort} durationInFrames={250} fps={30} width={1080} height={1920} defaultProps={{}} calculateMetadata={shortMetadata} />
      <Composition<any, any> id="DocCover" component={DocCover} durationInFrames={100} fps={30} width={1920} height={1080} defaultProps={{}} calculateMetadata={coverMetadata} />
      <Composition<any, any> id="DocShortCover" component={DocCover} durationInFrames={100} fps={30} width={1080} height={1920} defaultProps={{}} calculateMetadata={coverMetadata} />
    </Folder>
    <Folder name="MedKit">
      <Composition<any, MedProps> id="MedExplainer" component={MedExplainer} durationInFrames={250} fps={25} width={1920} height={1080} defaultProps={{}} calculateMetadata={medCalculateMetadata} />
      <Composition<any, ClinicCardProps> id="ClinicCard" component={ClinicCard} durationInFrames={200} fps={25} width={1920} height={1080} defaultProps={{ theme: "light" }} calculateMetadata={clinicCalculateMetadata} />
      <Still id="MedIcons" component={IconSheet} width={1920} height={1080} defaultProps={{ accent: "#2563eb" }} />
      <Composition<any, ThumbProps> id="MedThumbnail" component={MedThumbnail} durationInFrames={60} fps={25} width={1920} height={1080} defaultProps={{ variant: "question" }} />
    </Folder>
    <Folder name="Dubbing">
      <Still<any, DubCoverProps> id="DubCover" component={DubCover} width={1920} height={1080} defaultProps={{ platform: "youtube", lines: ["ПРОСТАТА", "ЛАЗЕР БИЛАН", "ДАВОЛАШ"] }} calculateMetadata={dubCoverMetadata} />
      <Composition<any, DubLabelProps> id="DubLabel" component={DubLabel} durationInFrames={30} fps={24} width={1920} height={1080} defaultProps={{ kind: "name", box: [194, 790, 832, 180], title: "Ism Familiya", sub: "Lavozimi, ish joyi", motion: [[821, 180]], frames: 30 }} calculateMetadata={dubLabelMetadata} />
      <Still<any, SubtitleCardProps> id="SubtitleCard" component={SubtitleCard} width={818} height={220} defaultProps={{ lines: ["Ассалому алайкум,", "бугун ўзбек тилида"] }} calculateMetadata={subtitleCardMetadata} />
    </Folder>
  </>
);
