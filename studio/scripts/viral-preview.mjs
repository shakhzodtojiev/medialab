// Preview stills of the 10 viral templates (covers + 8 reel + 6 film frames each, half size).
// Usage (from studio/): node scripts/viral-preview.mjs <out-dir> [sunburst,neon,...]
import { bundle } from "@remotion/bundler";
import { renderStill, selectComposition, openBrowser } from "@remotion/renderer";
import path from "node:path";
const out = process.argv[2]; const only = process.argv[3];
const serveUrl = await bundle({ entryPoint: path.resolve("src/index.ts") });
const browser = await openBrowser("chrome");
// unique style names in catalogue order (old ids savol, top3 … are accepted in the filter too)
const ids = ["sunburst","neon","paper","glitch","bokeh","messenger","dusk","hazard","arena","confetti"];
const legacy = ["savol","top3","afsona","raqam","oldinKeyin","chat","kun","xato","versus","test"];
for (const [i, id] of ids.entries()) {
  if (only && !only.split(",").some((w) => w === id || w === legacy[i])) continue;
  for (const kind of ["cover", "reelcover"]) {
    const c = await selectComposition({ serveUrl, id: `${id}-${kind}`, puppeteerInstance: browser });
    await renderStill({ composition: c, serveUrl, output: `${out}/${id}_${kind}.png`, puppeteerInstance: browser, scale: 0.5 });
  }
  for (const [kind, cnt] of [["reel", 8], ["film", 6]]) {
    const c = await selectComposition({ serveUrl, id: `${id}-${kind}`, puppeteerInstance: browser });
    for (let j = 0; j < cnt; j++) {
      const frame = Math.round(((j + 0.6) / cnt) * (c.durationInFrames - 1));
      await renderStill({ composition: c, serveUrl, frame, output: `${out}/${id}_${kind}_${String(j).padStart(2,"0")}.png`, puppeteerInstance: browser, scale: 0.5 });
    }
  }
  console.log("done", id);
}
await browser.close({ silent: true });
