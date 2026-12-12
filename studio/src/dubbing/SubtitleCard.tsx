/**
 * SubtitleCard: one subtitle plate on a transparent canvas, rendered as PNG and laid over the
 * dubbed video by ffmpeg at its time (src/remotion/subtitles.py). An empty `lines` gives the blank
 * base plate that hides the original subtitles. Size and look come from the job's layout.
 */
import { measureText } from "@remotion/layout-utils";
import React from "react";
import { AbsoluteFill, CalculateMetadataFunction } from "remotion";
import { FONT, useFontReady } from "./fonts";

export type SubtitleCardProps = {
  lines: string[];
  width?: number;
  height?: number;
  border?: number;
  radius?: number;
  innerRadius?: number;
  baseFont?: number;
  borderColor?: string;
  bgColor?: string;
  textColor?: string;
};

export const subtitleCardMetadata: CalculateMetadataFunction<SubtitleCardProps> = ({ props }) => ({
  width: Math.round(props.width ?? 818),
  height: Math.round(props.height ?? 220),
});

export const SubtitleCard: React.FC<SubtitleCardProps> = ({
  lines,
  width = 818,
  height = 220,
  border = 16,
  radius = 12,
  innerRadius = 8,
  baseFont = 46,
  borderColor = "rgb(210,203,206)",
  bgColor = "rgb(33,25,26)",
  textColor = "#ffffff",
}) => {
  const ready = useFontReady();
  const avail = width - 2 * border - 36;
  let size = lines.length <= 1 ? baseFont : Math.max(24, Math.round(baseFont * 0.85));
  const min = Math.max(18, Math.round(baseFont * 0.55));
  if (ready) {
    const widest = (px: number) => Math.max(0, ...lines.map((l) => measureText({ text: l, fontFamily: FONT, fontWeight: 700, fontSize: px }).width));
    while (size > min && widest(size) > avail) size -= 2;
  }
  return (
    <AbsoluteFill style={{ backgroundColor: "transparent" }}>
      <div style={{ position: "absolute", inset: 0, borderRadius: radius, background: borderColor }} />
      <div
        style={{
          position: "absolute",
          inset: border,
          borderRadius: innerRadius,
          background: bgColor,
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          justifyContent: "center",
          gap: lines.length <= 2 ? 16 : 10,
        }}
      >
        {lines.map((l, i) => (
          <div key={i} style={{ fontFamily: FONT, fontWeight: 700, fontSize: size, lineHeight: 1.05, color: textColor, whiteSpace: "nowrap" }}>
            {l}
          </div>
        ))}
      </div>
    </AbsoluteFill>
  );
};
