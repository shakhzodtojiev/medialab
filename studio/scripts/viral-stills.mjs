// Contact stills of viral Shorts before voicing: the reel cover plus one frame near the end of every beat.
// Usage (from studio/, after `uv run python -m src.films.viral_voice preview <name>`):
//   node scripts/viral-stills.mjs [--safe] <out-dir> <name> [<name> ...]
// Reads the built spec public/jobs/viral_<name>/spec.json (every beat's `dur`, the captions, the project's script).
import { bundle } from "@remotion/bundler";
import { renderStill, selectComposition, openBrowser } from "@remotion/renderer";
import fs from "node:fs";
import path from "node:path";

const args = process.argv.slice(2);
// --safe tints the areas the apps cover (QC: key text and the phone number must stay clear)
const safe = args.includes("--safe");
const [out, ...names] = args.filter((a) => a !== "--safe");
if (!out || !names.length) throw new Error("usage: node scripts/viral-stills.mjs [--safe] <out-dir> <name> ...");
fs.mkdirSync(out, { recursive: true });

const specs = names.map((name) => {
  const file = `public/jobs/viral_${name}/spec.json`;
  if (!fs.existsSync(file)) throw new Error(`no ${file}: run \`uv run python -m src.films.viral_voice preview ${name}\` first`);
  return [name, { ...JSON.parse(fs.readFileSync(file, "utf8")), ...(safe ? { safeZones: true } : {}) }];
});
const serveUrl = await bundle({ entryPoint: path.resolve("src/index.ts") });
const browser = await openBrowser("chrome");
for (const [name, spec] of specs) {
  const cover = await selectComposition({ serveUrl, id: "neon-reelcover", inputProps: spec, puppeteerInstance: browser });
  await renderStill({ composition: cover, serveUrl, inputProps: spec, output: `${out}/${name}_00_cover.png`, puppeteerInstance: browser, scale: 0.5 });
  const reel = await selectComposition({ serveUrl, id: "neon-reel", inputProps: spec, puppeteerInstance: browser });
  const fps = reel.fps;
  let at = 0;
  for (const [i, b] of spec.beats.entries()) {
    const len = Math.round(b.dur * fps);
    const frame = Math.min(reel.durationInFrames - 1, at + Math.round(len * 0.8));
    await renderStill({ composition: reel, serveUrl, inputProps: spec, frame, output: `${out}/${name}_${String(i + 1).padStart(2, "0")}_${b.type}.png`, puppeteerInstance: browser, scale: 0.5 });
    at += len;
  }
  console.log("done", name, `${(reel.durationInFrames / fps).toFixed(1)} s`);
}
await browser.close({ silent: true });
