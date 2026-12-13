// The timeline format (written by plan.py, read by Picture.tsx, Sound.tsx, scene_render.mjs and the checkers
// voice_gaps.py, footage_freeze.py, music_map.py). Frames at 30 fps; times inside a visual are seconds.
export type Sub = { t0: number; t1: number; text: string };
export type Bar = { label: string; value: number; note?: string };
export type Point = { label: string; x: number; y: number };
export type Visual =
  | { type: "video"; src: string; start?: number; rate?: number; dim?: number }
  | { type: "graphic"; src: string; start?: number; rate?: number }
  | { type: "image"; src: string; dim?: number }
  | { type: "bars"; title: string; sub?: string; bars: Bar[]; hi?: number; unit?: string; at?: number; step?: number }
  | { type: "number"; text: string; sub?: string; at?: number; bg?: Visual }
  | { type: "chapter"; text: string; bg?: Visual }
  | { type: "words"; lines: Sub[]; size?: number; bg?: Visual }
  | { type: "outro"; lines: string[] }
  | { type: "scatter"; title: string; sub?: string; points: Point[]; hi?: number[]; xLabel?: string; yLabel?: string; xUnit?: string; yUnit?: string; at?: number; step?: number };
export type ClipAudio = { src: string; start: number; vol: number; tail?: number; aDur?: number };
export type Seg = {
  from: number; dur: number; kind: "talk" | "graphic" | "clip" | "card"; id: string;
  vo?: string; voDur?: number; visual: Visual; subs?: Sub[]; tag?: { name: string; detail: string; top?: number };
  clipAudio?: ClipAudio; fadeIn?: number; fadeOut?: number; hold?: boolean;
};
export type Bed = { from: number; dur: number; src: string; vol: number; start?: number; fadeIn?: number; fadeOut?: number };
export type Timeline = { fps: number; total: number; segs: Seg[]; music: Bed[]; ducks?: [number, number][]; swells?: [number, number][]; duckLevel?: number };
