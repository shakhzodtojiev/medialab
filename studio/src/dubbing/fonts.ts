/** Fonts for dubbing covers and subtitle cards (Latin + Cyrillic incl. ў қ ғ ҳ), loaded once. */
import { loadFont } from "@remotion/google-fonts/Montserrat";
import { useEffect, useState } from "react";
import { continueRender, delayRender } from "remotion";

const montserrat = loadFont("normal", { weights: ["700", "900"], subsets: ["latin", "latin-ext", "cyrillic", "cyrillic-ext"] });

export const FONT = montserrat.fontFamily;

/** True once the font is ready, so text can be measured with the real glyph widths. */
export const useFontReady = (): boolean => {
  const [ready, setReady] = useState(false);
  const [handle] = useState(() => delayRender("dubbing font"));
  useEffect(() => {
    montserrat.waitUntilDone().then(() => {
      setReady(true);
      continueRender(handle);
    });
  }, [handle]);
  return ready;
};
