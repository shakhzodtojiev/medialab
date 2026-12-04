export interface WordTiming {
  word: string;
  start: number;
  end: number;
}

export type VideoOverlayMode = "clean" | "hud" | "split" | "cutaway";
export type BRollMode = "fullscreen" | "pip" | "split";

export interface TimelineScene {
  id: string;
  sceneType: string;
  narration: string;
  startSec: number;
  endSec: number;
  startFrame: number;
  durationFrames: number;
  videoMode?: VideoOverlayMode;
  brollVideo?: string;
  brollMode?: BRollMode;
  brollLabel?: string;
  visual: Record<string, any>;
  words: WordTiming[];
}

export interface SFXCueData {
  kind: string;
  timeSec: number;
  frame: number;
  gain: number;
  pan: number;
}

export interface TimelineData {
  name: string;
  title: string;
  fps: number;
  totalDurationSec: number;
  totalFrames: number;
  audioFile: string;
  backgroundVideo?: string;
  theme: string;
  scenes: TimelineScene[];
  words: WordTiming[];
  sfxCues?: SFXCueData[];
}
