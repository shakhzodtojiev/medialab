/**
 * DubCover: the cover of a dubbed video, in the video's own orientation.
 * A real frame of the video + three headline plates (orange / white / orange).
 *   youtube 1920x1080 · instagram 1080x1080 · reels 1080x1920 · feed 1080x1350
 * With `words` it is the original's own cover instead: no plates, its words redrawn in Uzbek at their places.
 * Props come from src/remotion/covers.py; `background` is a staged file under public/.
 */
import { fitText, measureText } from "@remotion/layout-utils";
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
  /** The original's words in Uzbek. All measures in its 1280x720. */
  words?: CoverWord[];
  /** Clean frames of the video that hide a word standing on a picture: a circle [x, y, radius] with a white ring, the frame
   *  placed at [x, y, width]. */
  pictures?: { image: string; circle: [number, number, number]; place: [number, number, number]; ring?: number }[];
};

export type CoverWord = {
  text: string;
  /** On a plate: x, y, width, height with the white border; the word fills it. */
  box?: [number, number, number, number];
  plate?: string;
  /** Free: its centre. */
  at?: [number, number];
  size?: number;
  rotate?: number;
  /** Letter spacing in em. */
  track?: number;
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

const Word: React.FC<{ word: CoverWord; ready: boolean }> = ({ word: { text, box, plate = "#111", at = [640, 360], size = 48, rotate = 0, track = 0 }, ready }) => {
  const base: React.CSSProperties = { position: "absolute", fontFamily: FONT, fontWeight: 700, letterSpacing: `${track}em`, lineHeight: 1, whiteSpace: "nowrap", color: WHITE };
  if (!box) {
    return <div style={{ ...base, fontSize: size, left: at[0], top: at[1], translate: "-50% -50%", rotate: `${rotate}deg`, textShadow: "0 0 6px #000, 2px 3px 5px #000, 0 0 14px rgba(0,0,0,.7)" }}>{text}</div>;
  }
  const [x, y, w, h] = box;
  const at100 = ready ? measureText({ text, fontFamily: FONT, fontWeight: 700, fontSize: 100, letterSpacing: `${track}em` }).width - track * 100 : 1000;
  const fits = Math.min((100 * (w - 44)) / at100, (h - 8) * 0.82);
  return (
    <div style={{ position: "absolute", left: x, top: y, width: w, height: h, boxSizing: "border-box", border: `4px solid ${WHITE}`, background: plate, display: "flex", alignItems: "center", justifyContent: "center" }}>
      <div style={{ ...base, position: "static", fontSize: fits, marginRight: `${-track}em` }}>{text}</div>
    </div>
  );
};

export const DubCover: React.FC<DubCoverProps> = ({ background, lines, sizes, platform = "youtube", words = [], pictures = [] }) => {
  const ready = useFontReady();
  const [W, H] = SIZE[platform] ?? SIZE.youtube;
  const [t1, t2, t3] = [lines[0] ?? "", lines[1] ?? "", lines[2] ?? ""];
  const src = background ? staticFile(background) : null;

  if (words.length) {
    return (
      <AbsoluteFill style={{ background: "#111", overflow: "hidden" }}>
        <div style={{ position: "absolute", width: 1280, height: 720, scale: String(W / 1280), transformOrigin: "0 0" }}>
          {src ? <Img src={src} style={{ position: "absolute", width: 1280, height: 720 }} /> : null}
          {pictures.map(({ image, circle: [x, y, r], place: [left, top, width], ring = 14 }) => (
            <div key={image} style={{ position: "absolute", left: x - r, top: y - r, width: 2 * r, height: 2 * r, borderRadius: "50%", background: WHITE }}>
              <div style={{ position: "absolute", inset: ring, borderRadius: "50%", overflow: "hidden" }}>
                <Img src={staticFile(image)} style={{ position: "absolute", left: left - (x - r) - ring, top: top - (y - r) - ring, width, maxWidth: "none" }} />
              </div>
            </div>
          ))}
          {words.map((word) => <Word key={word.text} word={word} ready={ready} />)}
        </div>
      </AbsoluteFill>
    );
  }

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
