/**
 * The full-frame scenes: every kind works in all 12 styles, in the wide film and in the tall Short (SCENES.md).
 * A scene fills the frame itself, title included; the objects of the catalogue (../catalogue.ts) stand on a stage under a headline.
 */
import { CHART_OBJECTS } from "./charts";
import { FOOTAGE_OBJECTS } from "./footage";
import type { SceneDef } from "./head";
import { SHOW_OBJECTS } from "./show";
import { TALK_OBJECTS } from "./talk";

export const SCENES: Record<string, SceneDef> = { ...TALK_OBJECTS, ...CHART_OBJECTS, ...SHOW_OBJECTS, ...FOOTAGE_OBJECTS };
