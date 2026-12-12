// Render many stills with one bundle and one browser (used by src/remotion/bridge.py `stills()`).
// Usage (from studio/): node scripts/render-stills.mjs <jobs.json>
//   jobs.json = [{ "composition": "SubtitleCard", "props": {...}, "output": "/abs/card_0.png",
//                  "frame": 0, "scale": 1, "imageFormat": "png" | "jpeg" }, ...]
import { bundle } from "@remotion/bundler";
import { openBrowser, renderStill, selectComposition } from "@remotion/renderer";
import { readFileSync } from "node:fs";
import path from "node:path";

const jobs = JSON.parse(readFileSync(process.argv[2], "utf8"));
const serveUrl = await bundle({ entryPoint: path.resolve("src/index.ts") });
const browser = await openBrowser("chrome", { chromiumOptions: { gl: "angle" } });
try {
  for (const j of jobs) {
    const inputProps = j.props ?? {};
    const composition = await selectComposition({ serveUrl, id: j.composition, inputProps, puppeteerInstance: browser });
    await renderStill({
      composition,
      serveUrl,
      inputProps,
      output: j.output,
      frame: j.frame ?? 0,
      scale: j.scale ?? 1,
      imageFormat: j.imageFormat ?? "png",
      ...(j.imageFormat === "jpeg" ? { jpegQuality: j.jpegQuality ?? 92 } : {}),
      puppeteerInstance: browser,
      timeoutInMilliseconds: 60000,
    });
    console.log(`still ${j.composition} -> ${j.output}`);
  }
} finally {
  await browser.close({ silent: true });
}
