// Graphics v3 (draft 3, 1 Dec 2026): the League video's look and animation, as ay asked at 19:52 and 20:09.
// Ground, type and easing copied from lol-second-goat/video/src (branch claude/project-thread-0s8qzs): samples/Climb.tsx
// Concrete, draft/KillsLine.tsx boxed title tag, draft/HeadToHead.tsx, draft/LeadBars.tsx. No push or zoom on anything.
import React from "react";
import { AbsoluteFill, Easing, interpolate } from "remotion";
import { Corners, JTitle } from "./jx";
import { ScratchSub } from "../kit";
import VO from "../data/vo_d6.json";
import VO7 from "../data/vo_d7.json";
import VO8 from "../data/vo_d8.json";

export const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
export const easeOut = Easing.bezier(0.16, 1, 0.3, 1);
export const inOut = Easing.bezier(0.45, 0, 0.55, 1);
export const BEBAS = "Bebas Neue";
export const INK = "#F2F2EE", MUTE = "#9BA3AE", TEAL = "#3FD0B5", GREY = "#8E97A3", RED = "#E5484D", DARK = "#1B1E25";

/** 0 to 1 over n frames from a, eased out (the League graphs' landing curve) */
export const k = (f: number, a: number, n = 10) => interpolate(f, [a, a + n], [0, 1], { ...clamp, easing: easeOut });

export const Concrete: React.FC = () => (
  <AbsoluteFill style={{ background: "#0F1012" }}>
    <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
      <filter id="blot"><feTurbulence type="fractalNoise" baseFrequency="0.004" numOctaves={3} seed={4} />
        <feColorMatrix values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 0.35 -0.08" /></filter>
      <filter id="grain"><feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves={2} seed={9} />
        <feColorMatrix values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 0.09 0" /></filter>
      <rect width={1920} height={1080} filter="url(#blot)" />
      <rect width={1920} height={1080} filter="url(#grain)" />
    </svg>
    <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 50%, rgba(0,0,0,0) 45%, rgba(0,0,0,0.6) 100%)" }} />
    <Corners />
  </AbsoluteFill>
);

/** Title, Jxmy style since 1 Dec 22:15 (ay): grey box, heavy condensed caps, dark pill subtitle inside (jx.tsx JTitle) */
export const TitleTag: React.FC<{ title: string; sub?: string; o: number; x?: number; y?: number }> = ({ title, sub, o, x = 110, y = 40 }) => (
  <JTitle title={title} sub={sub} o={o} x={x} y={y} />
);

/** Source line, bottom left, clear of the caption box */
export const Src: React.FC<{ text: string; o?: number; bottom?: number; top?: number; right?: boolean }> = ({ text, o = 1, bottom = 168, top, right }) => (
  <div style={{ position: "absolute", ...(right ? { right: 110 } : { left: 110 }), ...(top !== undefined ? { top } : { bottom }), fontFamily: BEBAS, fontSize: 26, letterSpacing: 1.5, color: MUTE, opacity: 0.8 * o }}>{text}</div>
);

/**
 * Scratch timing for clips that run over several script lines: each line at ay's pace (3.7 words a second),
 * a short gap between lines. at(i, n) is the frame of word n (1-based) of line i; wa(i, "word") finds a word.
 */
export const lineClock = (texts: string[], gapSec = 0.5, secs?: number[], wts?: (number[] | undefined)[]) => {
  const words = texts.map((t) => t.split(/\s+/).filter(Boolean));
  const sec = secs ?? words.map((w) => w.length / 3.7);
  const starts: number[] = [];
  let t = 0;
  sec.forEach((s) => { starts.push(Math.round(t * 30)); t += s + gapSec; });
  const at = (i: number, n: number) => {
    const w = wts?.[i];
    if (w && w.length === words[i].length) return starts[i] + Math.round(w[n - 1] * 30);
    return starts[i] + Math.round(((n - 1) / words[i].length) * sec[i] * 30);
  };
  const wa = (i: number, token: string, nth = 1) => {
    let c = 0;
    const idx = words[i].findIndex((w) => w.toLowerCase().replace(/[^a-z0-9.,%+-]/g, "").startsWith(token.toLowerCase()) && ++c === nth);
    if (idx < 0) throw new Error(`word "${token}" not in line ${i}`);
    return at(i, idx + 1);
  };
  const end = (i: number) => starts[i] + Math.round(sec[i] * 30);
  return { starts, sec, at, wa, end, dur: end(texts.length - 1) + 30, texts };
};

/**
 * The same clock on the draft's scratch voice (psych-video/draft-v2/vo: lines-draft3.json text, timing.csv length per
 * line), so each clip runs as long as its line does in draft 2. Words are spread evenly over the line until ay records.
 */
const V = VO as Record<string, { text: string; sec: number }>;
export const voClock = (ids: string[], gapSec = 0.25) => lineClock(ids.map((i) => V[i].text), gapSec, ids.map((i) => V[i].sec));
/** Draft 7 voice (psych-video/draft-v7: lines-draft7.json + vo/timing.csv) */
const V7 = VO7 as Record<string, { text: string; sec: number }>;
const V8 = VO8 as Record<string, { text: string; sec: number; w?: number[] }>;
/** Draft 8: SCRIPT-DRAFT8 lines, seconds estimated at 3.4 words/s until the draft 8 voice timing exists (then rebuild vo_d8.json). */
export const voClock8 = (ids: string[], gapSec = 0.25) => lineClock(ids.map((i) => V8[i].text), gapSec, ids.map((i) => V8[i].sec), ids.map((i) => V8[i].w));
export const voClock7 = (ids: string[], gapSec = 0.25) => lineClock(ids.map((i) => V7[i].text), gapSec, ids.map((i) => V7[i].sec));

/** One scratch caption per line, each shown only during its own line */
export const Subs: React.FC<{ show: boolean; ids: string[]; texts: string[]; clock: ReturnType<typeof lineClock> }> = ({ show, ids, texts, clock }) => (
  <>
    {texts.map((t, i) => (
      <ScratchSub key={i} text={`[${ids[i]}] ${t}`} show={show} from={clock.starts[i]} to={i + 1 < texts.length ? clock.starts[i + 1] - 1 : 99999} sec={clock.sec[i]} lead={clock.starts[i]} />
    ))}
  </>
);
