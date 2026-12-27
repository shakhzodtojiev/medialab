/** Scenes in three dimensions, rendered by themselves into a clip that a film then shows as `footage` (SCENES.md):
 *  the 12 styles, both formats and the 4K render of the film stay without WebGL.
 *  AdenomaModel is a still for covers, see its file.
 *  npx remotion render src/three/index.ts UreterFlight public/jobs/<job>/flight.mp4 --gl=angle --concurrency=2 --scale=2 */
import React from "react";
import { Composition, Still, registerRoot } from "remotion";
import { AdenomaModel } from "./AdenomaModel";
import { UreterFlight } from "./UreterFlight";

registerRoot(() => React.createElement(React.Fragment, null,
  React.createElement(Composition, { id: "UreterFlight", component: UreterFlight, width: 1280, height: 1080, fps: 30, durationInFrames: 300 }),
  React.createElement(Still, { id: "AdenomaModel", component: AdenomaModel, width: 1800, height: 2400 })));
