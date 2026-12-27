// One Remotion bundle for a script's stills, gone again when the script ends, fails or is stopped. `bundle()` by itself
// leaves its copy of public/ (up to 1 GB) in the system's temporary folder for ever; 200 of them once filled the disk.
const fs = require("fs");
const os = require("os");
const path = require("path");
const { bundle } = require("@remotion/bundler");

const studio = path.resolve(__dirname, "..");

exports.tempBundle = async () => {
  const outDir = fs.mkdtempSync(path.join(os.tmpdir(), "remotion-webpack-bundle-"));
  process.on("exit", () => fs.rmSync(outDir, { recursive: true, force: true }));
  for (const signal of ["SIGINT", "SIGTERM"]) process.on(signal, () => process.exit(1));
  return bundle({ entryPoint: path.join(studio, "src/index.ts"), publicDir: path.join(studio, "public"), outDir });
};
