// CI smoke render: from the templates (templates/<youtube|shorts>/<style>/<style>.json), at quarter size, the cover of
// every style in both formats and every kind of scene at least once per format, so a style or a scene that no longer
// renders (a broken import, a crash, a missing asset) shows up before it reaches a real video.
// Usage (from studio/): node scripts/ci-smoke.mjs <out-dir>
import { bundle } from "@remotion/bundler";
import { openBrowser, renderStill, selectComposition } from "@remotion/renderer";
import fs from "node:fs";
import path from "node:path";

const out = path.resolve(process.argv[2] ?? "out/ci-smoke");
fs.mkdirSync(out, { recursive: true });
const { styles } = JSON.parse(fs.readFileSync("styles.json", "utf8"));
const FORMATS = { youtube: ["DocFilm", "DocCover"], shorts: ["DocShort", "DocShortCover"] };
const SEC = 4; // every scene; the real timing comes from the voice

/** What src/films/docfilm.py writes for a video, without its sound (the packs are not in the repository). */
function propsOf(spec) {
  const shots = spec.shots.map((s, i) => ({ ...s, start: i * SEC, end: (i + 1) * SEC, speech: [0.08, 0.85], captions: [] }));
  return { ...spec, shots, durationSec: shots.length * SEC, script: "latin", clinic: false, logo: null, music: null, sfx: false, audio: null };
}

const serveUrl = await bundle({ entryPoint: path.resolve("src/index.ts") });
const browser = await openBrowser("chrome");
const failed = [];
let count = 0;

async function still(id, file, inputProps, sec) {
  try {
    const composition = await selectComposition({ serveUrl, id, inputProps, puppeteerInstance: browser });
    const frame = Math.min(composition.durationInFrames - 1, Math.round(sec * composition.fps));
    await renderStill({ composition, serveUrl, inputProps, frame, scale: 0.25, output: path.join(out, file), puppeteerInstance: browser });
    count += 1;
    console.log("ok  ", file);
  } catch (err) {
    failed.push(file);
    console.error("FAIL", file, "\n", err?.message ?? err);
  }
}

for (const [kind, [video, cover]] of Object.entries(FORMATS)) {
  const seen = new Set();
  for (const { name } of styles) {
    const spec = JSON.parse(fs.readFileSync(path.resolve(`../templates/${kind}/${name}/${name}.json`), "utf8"));
    const props = propsOf(spec);
    await still(cover, `${kind}_${name}_cover.png`, props, 2.7);
    const fresh = props.shots.filter((s) => !seen.has(s.kind) && seen.add(s.kind));
    for (const s of fresh.length ? fresh : [props.shots[1]]) await still(video, `${kind}_${name}_${s.kind}.png`, props, s.start + SEC * 0.7);
  }
}

await browser.close({ silent: true });
if (failed.length) {
  console.error(`\n${failed.length} picture(s) failed to render: ${failed.join(", ")}`);
  process.exit(1);
}
console.log(`\nAll ${styles.length} styles render in both formats (${count} stills): ${out}`);
