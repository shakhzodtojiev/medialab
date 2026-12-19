// CI smoke render: one cover and one reel frame of every style in studio/styles.json, at quarter size.
// It catches a style that no longer renders (a broken import, a crash in a beat, a missing asset)
// before it reaches a real film. Usage (from studio/): node scripts/ci-smoke.mjs <out-dir>
import { bundle } from "@remotion/bundler";
import { renderStill, selectComposition, openBrowser } from "@remotion/renderer";
import fs from "node:fs";
import path from "node:path";

const out = path.resolve(process.argv[2] ?? "out/ci-smoke");
fs.mkdirSync(out, { recursive: true });
const { styles } = JSON.parse(fs.readFileSync("styles.json", "utf8"));

// The DocFilm styles (golden, lumen, notebook, atlas, editorial) have no built-in sample: use the cover of a worked
// example film, drawn in each style.
const example = JSON.parse(
  fs.readFileSync(path.resolve("../projects/Простата аденомасини лазер билан даволаш — ХОЛЕП ва МИЛЕП/shots.json"), "utf8"),
);
const goldenProps = { name: example.name, title: example.title, cover: example.cover, fps: example.fps };

const serveUrl = await bundle({ entryPoint: path.resolve("src/index.ts") });
const browser = await openBrowser("chrome");
const failed = [];

async function still(id, file, { frame, inputProps } = {}) {
  try {
    const composition = await selectComposition({ serveUrl, id, inputProps, puppeteerInstance: browser });
    const at = frame === "middle" ? Math.floor(composition.durationInFrames / 2) : 0;
    await renderStill({
      composition, serveUrl, inputProps, frame: at, scale: 0.25,
      output: path.join(out, file), puppeteerInstance: browser,
    });
    console.log("ok  ", id, at ? `frame ${at}` : "");
  } catch (err) {
    failed.push(id);
    console.error("FAIL", id, "\n", err?.message ?? err);
  }
}

for (const style of styles) {
  const c = style.compositions;
  if (style.system === "docfilm") {
    await still(c.cover, `${style.name}_cover.png`, { inputProps: { ...goldenProps, style: style.name } });
    continue;
  }
  await still(c.cover, `${style.name}_cover.png`);
  await still(c.reel, `${style.name}_reel.png`, { frame: "middle" });
}

await browser.close({ silent: true });
if (failed.length) {
  console.error(`\n${failed.length} composition(s) failed to render: ${failed.join(", ")}`);
  process.exit(1);
}
console.log(`\nAll ${styles.length} styles render. Stills: ${out}`);
