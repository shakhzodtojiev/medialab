// Contact stills of viral specs before voicing: the reel cover plus one frame in the middle of every beat.
// Usage (from studio/): node scripts/viral-stills.mjs [--safe] <out-dir> public/viral/a.json [public/viral/b.json ...]
// Beat lengths follow src/viral/timing.ts (beatSec): a beat's own `dur`, else the same estimate.
import { bundle } from "@remotion/bundler";
import { renderStill, selectComposition, openBrowser } from "@remotion/renderer";
import fs from "node:fs";
import path from "node:path";

const args = process.argv.slice(2);
// --safe tints the areas the apps cover (QC: key text and the phone number must stay clear)
const safe = args.includes("--safe");
const [out, ...files] = args.filter((a) => a !== "--safe");
if (!out || !files.length) throw new Error("usage: node scripts/viral-stills.mjs <out-dir> <spec.json> ...");
fs.mkdirSync(out, { recursive: true });

const words = (s) => (s ?? "").split(/\s+/).filter(Boolean).length;
const beatSec = (b) => {
  if (b.dur) return b.dur;
  switch (b.type) {
    case "chat": return 1.5 + (b.messages ?? []).reduce((a, m) => a + 1 + words(m.text) * 0.32, 0);
    case "versus": return 3 + (b.rows ?? []).length * 1.8;
    case "slider": return Math.max(7, 1.2 + words(b.say ?? b.text) * 0.36);
    case "split": return 7;
    case "quiz": return 4.5;
    case "result": return 5;
    case "cta": return 4.5;
    case "stat": return 5;
    default: return Math.max(2.8, 1.2 + words(b.say ?? b.text) * 0.36);
  }
};

const serveUrl = await bundle({ entryPoint: path.resolve("src/index.ts") });
const browser = await openBrowser("chrome");
for (const file of files) {
  const spec = { ...JSON.parse(fs.readFileSync(file, "utf8")), ...(safe ? { safeZones: true } : {}) };
  const name = path.basename(file, ".json");
  const cover = await selectComposition({ serveUrl, id: "neon-reelcover", inputProps: spec, puppeteerInstance: browser });
  await renderStill({ composition: cover, serveUrl, inputProps: spec, output: `${out}/${name}_00_cover.png`, puppeteerInstance: browser, scale: 0.5 });
  const reel = await selectComposition({ serveUrl, id: "neon-reel", inputProps: spec, puppeteerInstance: browser });
  const fps = reel.fps;
  let at = 0;
  for (const [i, b] of spec.beats.entries()) {
    const len = Math.round(beatSec(b) * fps);
    const frame = Math.min(reel.durationInFrames - 1, at + Math.round(len * 0.8));
    await renderStill({ composition: reel, serveUrl, inputProps: spec, frame, output: `${out}/${name}_${String(i + 1).padStart(2, "0")}_${b.type}.png`, puppeteerInstance: browser, scale: 0.5 });
    at += len;
  }
  console.log("done", name, `${(reel.durationInFrames / fps).toFixed(1)} s`);
}
await browser.close({ silent: true });
