/** Props written by `medialab remotion export` (src/animation/remotion_medkit.py). */
export type MedSceneType = "illustrated" | "grid" | "flowchart" | "comparison" | "timeline" | "stat_chart" | "outro";

export interface MedScene {
  id: string;
  type: MedSceneType;
  /** Absolute seconds on the narration track (resolved by the Python timeline). */
  start: number;
  end: number;
  narration: string;
  /** Visual spec; every cue is already a scene-progress `at` (0..1). Items carry `accent` and `icon_src`. */
  visual: Record<string, any>;
}

export interface MedProps extends Record<string, unknown> {
  /** Path inside public/, e.g. "jobs/<name>/props.json". Loaded by calculateMetadata. */
  propsFile?: string;
  name?: string;
  title?: string;
  theme?: string;
  fps?: number;
  width?: number;
  height?: number;
  durationSec?: number;
  /** Clinic contact end card (PROJECT_RULES 8.7); on unless false. */
  clinic?: boolean;
  clinicTiming?: import("./ClinicCard").ClinicTiming;
  transitionSec?: number;
  audio?: string | null;
  accents?: Record<string, string>;
  scenes?: MedScene[];
}
