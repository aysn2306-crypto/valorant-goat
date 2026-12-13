import React from "react";
import { Audio, Sequence, staticFile } from "remotion";
import { s2f } from "./theme";
import type { Bed, Seg, Timeline } from "./types";
import T from "./timeline.json";

// The soundtrack: voice-over, the clips' own sound, music beds. scene_render.mjs renders it once for the whole timeline
// (never in pieces: AAC joins drift) and keys it on this file, so editing the mix never re-renders a picture.
//  - beds fade in/out over their own fadeIn/fadeOut frames (default 15)
//  - ducks [from, dur]: talking clips with music under them; the bed dips to duckLevel (default 0.35, about -9 dB) with 0.5 s ramps
//  - gameplay clips have no bed at all (the planner leaves them out of the music runs)
//  - swells [from, dur]: a held graph with no voice; the bed lifts x1.8 (about +5 dB) with 8-frame ramps
const TL = T as unknown as Timeline;
const DL = TL.duckLevel ?? 0.35;
const DUCKS = TL.ducks ?? [];
const duck = (F: number) => {
  let g = 1;
  for (const [a, d] of DUCKS) {
    const r = 15;
    const x = F < a - r || F > a + d + r ? 1 : F < a ? 1 - (1 - DL) * (F - (a - r)) / r : F > a + d ? DL + (1 - DL) * (F - (a + d)) / r : DL;
    g = Math.min(g, x);
  }
  return g;
};
const SW = (TL.swells ?? []).reduce((acc: [number, number][], [a, d]) => {
  const l = acc[acc.length - 1];
  if (l && l[0] + l[1] === a) l[1] += d; else acc.push([a, d]);
  return acc;
}, []);
const swell = (F: number) => {
  let g = 1;
  for (const [a, d] of SW) {
    const r = 8;
    const x = F < a || F > a + d ? 1 : F < a + r ? 1 + 0.8 * (F - a) / r : F > a + d - r ? 1 + 0.8 * (a + d - F) / r : 1.8;
    g = Math.max(g, x);
  }
  return g;
};
const lin = (x: number) => Math.max(0, Math.min(1, x));

export const Sound: React.FC = () => {
  const segs = TL.segs as Seg[];
  return (
    <>
      {segs.filter((s) => s.clipAudio).map((s, i) => {
        const c = s.clipAudio!;
        return (
          <Sequence key={"c" + i} from={s.from} durationInFrames={s.dur}>
            <Audio src={staticFile(c.src)} startFrom={s2f(c.start)} volume={(fr) => c.vol
              * (s.fadeIn ? lin(fr / s.fadeIn) : 1) * (s.fadeOut ? lin((s.dur - fr) / s.fadeOut) : 1)
              * (c.tail ? lin((s.dur - fr) / c.tail) : 1) * (c.aDur ? lin((c.aDur - fr) / (c.tail || 4)) : 1)} />
          </Sequence>
        );
      })}
      {segs.filter((s) => s.vo).map((s, i) => (
        <Sequence key={"v" + i} from={s.from} durationInFrames={s.voDur ?? s.dur}><Audio src={staticFile(s.vo!)} /></Sequence>
      ))}
      {(TL.music as Bed[]).map((m, i) => (
        <Sequence key={"m" + i} from={m.from} durationInFrames={m.dur}>
          <Audio src={staticFile(m.src)} startFrom={s2f(m.start ?? 0)}
            volume={(fr) => m.vol * Math.max(0, Math.min(1, fr / (m.fadeIn ?? 15), (m.dur - fr) / (m.fadeOut ?? 15))) * duck(m.from + fr) * swell(m.from + fr)} />
        </Sequence>
      ))}
    </>
  );
};
