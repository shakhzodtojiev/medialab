// One still per shot at each share K of it, from one bundle (run from studio/; driven by src/films/docfilm.py).
// env: COMP=DocFilm|DocShort  PROPS=jobs/<public>/props.json  OUT=<dir>  K=0.5,0.9  ONLY=id,id
// -> OUT/k<K>_<number in the video>_<id>.png
const path = require("path");
const { bundle } = require("@remotion/bundler");
const { selectComposition, renderStill, openBrowser } = require("@remotion/renderer");
const studio = path.resolve(__dirname, "..");
const { COMP: id, PROPS: propsFile, OUT: out } = process.env;
const props = require(path.join(studio, "public", propsFile));
const ks = process.env.K.split(",");
const only = process.env.ONLY ? process.env.ONLY.split(",") : null;
const timeoutInMilliseconds = 90000;
(async () => {
  const serveUrl = await bundle({ entryPoint: path.join(studio, "src/index.ts"), publicDir: path.join(studio, "public") });
  const inputProps = { propsFile };
  const puppeteerInstance = await openBrowser("chrome", { chromiumOptions: { gl: "angle" } });
  const composition = await selectComposition({ serveUrl, id, inputProps, puppeteerInstance, timeoutInMilliseconds });
  for (const k of ks) {
    for (const [i, s] of props.shots.entries()) {
      if (only && !only.includes(String(s.id))) continue;
      const frame = Math.min(composition.durationInFrames - 1, Math.round((s.start + (s.end - s.start) * Number(k)) * props.fps));
      const output = path.join(out, `k${k}_${String(i + 1).padStart(3, "0")}_${s.id}.png`);
      await renderStill({ serveUrl, composition, inputProps, frame, output, scale: 0.5, puppeteerInstance, timeoutInMilliseconds });
    }
    process.stdout.write(`${k} `);
  }
  await puppeteerInstance.close({ silent: true });
  console.log("done");
})().catch((e) => { console.error(e); process.exit(1); });
