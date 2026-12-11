// One still per DocFilm shot at shot progress K, single bundle (run from studio/; driven by src/animation/docfilm.py).
// env: PROPS=jobs/<public>/props.json  OUT=<dir>  K=0.5  ONLY=id,id
const path = require("path");
const { bundle } = require("@remotion/bundler");
const { selectComposition, renderStill } = require("@remotion/renderer");
const studio = path.resolve(__dirname, "..");
const propsFile = process.env.PROPS;
const props = require(path.join(studio, "public", propsFile));
const K = Number(process.env.K || 0.72);
const only = process.env.ONLY ? process.env.ONLY.split(",") : null;
const out = process.env.OUT;
(async () => {
  const serveUrl = await bundle({ entryPoint: path.join(studio, "src/index.ts"), publicDir: path.join(studio, "public") });
  const inputProps = { propsFile };
  const composition = await selectComposition({ serveUrl, id: "DocFilm", inputProps, timeoutInMilliseconds: 90000 });
  let i = 0;
  for (const s of props.shots) {
    i += 1;
    if (only && !only.includes(String(s.id))) continue;
    const frame = Math.round((s.start + (s.end - s.start) * K) * props.fps);
    const name = `s${String(i).padStart(3, "0")}_${s.id}.png`; // film order, then id
    await renderStill({ serveUrl, composition, inputProps, frame, output: path.join(out, name), scale: 0.5, timeoutInMilliseconds: 90000 });
    process.stdout.write(`${s.id} `);
  }
  console.log("done");
})().catch((e) => { console.error(e); process.exit(1); });
