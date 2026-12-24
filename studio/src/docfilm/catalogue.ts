/** Every object kind of the catalogue (CATALOG.md): 1600 x 700 drawings that work in every style. */
import type React from "react";
import { LIFE_OBJECTS } from "./life";
import { CLINIC_OBJECTS } from "./clinic";
import { CARE_OBJECTS } from "./care";
import { STORY_OBJECTS } from "./story";
import { STONE_OBJECTS } from "./stone";
import { KIDNEY_OBJECTS } from "./kidney";
import { KIDNEY_PEOPLE_OBJECTS } from "./kidney_people";
import { KIDNEY_MORE_OBJECTS } from "./kidney_more";
import { OBJECTS as BASE_OBJECTS } from "./objects";

export const OBJECTS: Record<string, React.FC<{ p: Record<string, any> }>> = {
  ...BASE_OBJECTS, ...LIFE_OBJECTS, ...CLINIC_OBJECTS, ...CARE_OBJECTS, ...STORY_OBJECTS, ...STONE_OBJECTS, ...KIDNEY_OBJECTS, ...KIDNEY_PEOPLE_OBJECTS, ...KIDNEY_MORE_OBJECTS,
};
