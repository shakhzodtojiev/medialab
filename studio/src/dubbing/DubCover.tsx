/**
 * DubCover: the cover of a dubbed video, in the video's own orientation.
 * A real frame of the video + three headline plates (orange / white / orange).
 *   youtube 1920x1080 · instagram 1080x1080 · reels 1080x1920 · feed 1080x1350
 * Props come from src/remotion/covers.py; `background` is a staged file under public/.
 */
import { fitText } from "@remotion/layout-utils";
import React from "react";
import { AbsoluteFill, CalculateMetadataFunction, Img, staticFile } from "remotion";
import { FONT, useFontReady } from "./fonts";

export type CoverPlatform = "youtube" | "instagram" | "reels" | "feed";

export type DubCoverProps = {
  background?: string;
  lines: [string, string, string] | string[];
  /** Largest font size per line, in px of the old 1280 / 1080 wide design (optional). */
  sizes?: number[];
  platform?: CoverPlatform;
};

const SIZE: Record<CoverPlatform, [number, number]> = {
  youtube: [1920, 1080],
  instagram: [1080, 1080],
  reels: [1080, 1920],
  feed: [1080, 1350],
};

const ORANGE = "#ff8c01";
const WHITE = "#ffffff";
const BLACK = "#0c0c0c";

export const dubCoverMetadata: CalculateMetadataFunction<DubCoverProps> = ({ props }) => {
  const [width, height] = SIZE[props.platform ?? "youtube"] ?? SIZE.youtube;
  return { width, height };
};

const Plate: React.FC<{ text: string; bg: string; ink: string; max: number; within: number; ready: boolean; box?: { x: number; y: number; w: number; h: number }; pad: number }> = ({
  text, bg, ink, max, within, ready, box, pad,
}) => {
  const fit = ready ? fitText({ text, withinWidth: within, fontFamily: FONT, fontWeight: 900 }).fontSize : max;
  const size = Math.max(24, Math.min(max, fit));
  const style: React.CSSProperties = {
    background: bg,
    color: ink,
    fontFamily: FONT,
    fontWeight: 900,
    fontSize: size,
    lineHeight: 1,
    whiteSpace: "nowrap",
    display: "flex",
    alignItems: "center",
  };
  if (box) {
    return <div style={{ ...style, position: "absolute", left: box.x, top: box.y, width: box.w, height: box.h, paddingLeft: pad }}>{text}</div>;
  }
  return <div style={{ ...style, alignSelf: "flex-start", padding: `${pad * 0.66}px ${pad}px` }}>{text}</div>;
};

export const DubCover: React.FC<DubCoverProps> = ({ background, lines, sizes, platform = "youtube" }) => {
  const ready = useFontReady();
  const [W, H] = SIZE[platform] ?? SIZE.youtube;
  const [t1, t2, t3] = [lines[0] ?? "", lines[1] ?? "", lines[2] ?? ""];
  const src = background ? staticFile(background) : null;

  if (platform === "youtube") {
    const k = W / 1280; // the plates keep the original 1280x720 geometry
    const s = sizes ?? [92, 68, 76];
    const b = (x1: number, y1: number, x2: number, y2: number) => ({ x: x1 * k, y: y1 * k, w: (x2 - x1) * k, h: (y2 - y1) * k });
    return (
      <AbsoluteFill style={{ background: "#111" }}>
        {src ? <Img src={src} style={{ width: "100%", height: "100%", objectFit: "cover" }} /> : null}
        <Plate text={t1} bg={ORANGE} ink={WHITE} max={s[0] * k} within={584 * k} ready={ready} box={b(44, 30, 676, 144)} pad={24 * k} />
        <Plate text={t2} bg={WHITE} ink={BLACK} max={s[1] * k} within={778 * k} ready={ready} box={b(42, 148, 864, 245)} pad={22 * k} />
        <Plate text={t3} bg={ORANGE} ink={WHITE} max={s[2] * k} within={586 * k} ready={ready} box={b(44, 246, 678, 344)} pad={24 * k} />
      </AbsoluteFill>
    );
  }

  const square = platform === "instagram";
  const s = sizes ?? (square ? [68, 54, 60] : [70, 56, 62]);
  const top = platform === "reels" ? 280 : square ? 70 : 110;
  const within = W - 148;
  return (
    <AbsoluteFill style={{ background: "#111", overflow: "hidden" }}>
      {src && square ? <Img src={src} style={{ width: "100%", height: "100%", objectFit: "cover" }} /> : null}
      {src && !square ? (
        <>
          <Img src={src} style={{ position: "absolute", inset: -60, width: W + 120, height: H + 120, objectFit: "cover", filter: "blur(25px)" }} />
          <Img src={src} style={{ position: "absolute", left: 0, top: "50%", width: "100%", translate: "0 -50%" }} />
        </>
      ) : null}
      <div style={{ position: "absolute", left: 50, top, display: "flex", flexDirection: "column", gap: 10 }}>
        <Plate text={t1} bg={ORANGE} ink={WHITE} max={s[0]} within={within} ready={ready} pad={24} />
        <Plate text={t2} bg={WHITE} ink={BLACK} max={s[1]} within={within} ready={ready} pad={24} />
        <Plate text={t3} bg={ORANGE} ink={WHITE} max={s[2]} within={within} ready={ready} pad={24} />
      </div>
    </AbsoluteFill>
  );
};
