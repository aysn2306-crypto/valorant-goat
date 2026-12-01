import React from "react";
import { AbsoluteFill, Easing, Img, OffthreadVideo, interpolate, spring, staticFile, useCurrentFrame } from "remotion";
import { C, F } from "./theme";

export const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
export const ease = Easing.bezier(0.22, 1, 0.36, 1);
export const prog = (f: number, a: number, b: number) => interpolate(f, [a, b], [0, 1], { ...clamp, easing: ease });
export const pop = (f: number, at: number) => spring({ frame: f - at, fps: 30, config: { damping: 14, stiffness: 160, mass: 0.6 } });

/**
 * Scratch timing. No voice is recorded yet, so every cue is placed on the word it belongs to at
 * ay's measured pace (the baseline's line length from psych-video/baseline/timeline.csv, spread evenly
 * over the words). When ay records, each cue moves to the real word time and nothing else changes.
 */
export const wordAt = (lineSec: number, nWords: number, word: number, offsetSec = 0) =>
  Math.round(((word - 1) / nWords) * lineSec * 30 - offsetSec * 30);

/** Base ground with a soft vignette and faint grain (style sheet). */
export const Ground: React.FC<{ tint?: string }> = ({ tint }) => (
  <AbsoluteFill style={{ background: C.bg }}>
    {tint && <AbsoluteFill style={{ background: tint }} />}
    <AbsoluteFill style={{ background: "radial-gradient(ellipse at center, rgba(0,0,0,0) 45%, rgba(0,0,0,0.55) 100%)" }} />
  </AbsoluteFill>
);

/**
 * Placeholder footage. PLACEHOLDER: the real shot for each line is in editing/SHOT-LIST.md; these are official
 * clips already in lol-second-goat/footage (or a DRX: The Rise frame) so the graphic can be judged over picture.
 */
export const Footage: React.FC<{ src: string; from?: number; rate?: number; darken?: number; blur?: number; still?: boolean; zoom?: [number, number]; dur?: number }> = ({
  src, from = 0, rate = 1, darken = 0.45, blur = 0, still = false, zoom = [1.04, 1.1], dur = 300,
}) => {
  const f = useCurrentFrame();
  const z = interpolate(f, [0, dur], zoom, clamp);
  return (
    <AbsoluteFill style={{ overflow: "hidden", background: "#000" }}>
      <AbsoluteFill style={{ transform: `scale(${z})`, filter: blur ? `blur(${blur}px)` : undefined }}>
        {still ? (
          <Img src={staticFile(src)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
        ) : (
          <OffthreadVideo src={staticFile(src)} startFrom={Math.round(from * 30)} playbackRate={rate} muted style={{ width: "100%", height: "100%", objectFit: "cover" }} />
        )}
      </AbsoluteFill>
      <AbsoluteFill style={{ background: `rgba(8,9,11,${darken})` }} />
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at center, rgba(0,0,0,0) 50%, rgba(0,0,0,0.5) 100%)" }} />
    </AbsoluteFill>
  );
};

/** Small tag top-left saying the footage is a stand-in. Off for the side-by-side stills. */
export const PlaceholderTag: React.FC<{ text: string; show: boolean; bottom?: boolean }> = ({ text, show, bottom = false }) =>
  show ? (
    <div style={{ position: "absolute", left: 28, ...(bottom ? { bottom: 170 } : { top: 22 }), fontFamily: F.body, fontSize: 20, fontWeight: 600, color: "rgba(255,255,255,0.55)",
      background: "rgba(0,0,0,0.45)", padding: "4px 10px", borderRadius: 6, letterSpacing: 1 }}>PLACEHOLDER FOOTAGE: {text}</div>
  ) : null;

/**
 * Scratch subtitle in the draft's caption style (draft-v1/tools/build.py png_sub, doubled for 1080p: Inter SemiBold 48,
 * white on a rounded black box, one phrase at a time, centred 68 px from the bottom). Each phrase shows from its first
 * word's scratch time. sec = the line's length (default: words / 3.7); lead = the comp frame of the line's first word.
 * Off for the side-by-side stills.
 */
export const ScratchSub: React.FC<{ text: string; show: boolean; from?: number; to?: number; sec?: number; lead?: number }> = ({ text, show, from = 0, to = 99999, sec, lead }) => {
  const f = useCurrentFrame();
  if (!show || f < from || f > to) return null;
  const words = text.replace(/^\[[^\]]+\]\s*/, "").split(/\s+/);
  const L = sec ?? words.length / 3.7;
  const start = lead ?? from;
  // phrases of up to ~46 characters, broken after punctuation where possible
  const chunks: { w0: number; text: string }[] = [];
  let cur: string[] = [], w0 = 0;
  words.forEach((w, i) => {
    const next = [...cur, w].join(" ");
    if (cur.length && next.length > 46) { chunks.push({ w0, text: cur.join(" ") }); cur = []; w0 = i; }
    cur.push(w);
    if (/[.?!,]$/.test(w) && cur.join(" ").length > 24 && i < words.length - 1) { chunks.push({ w0, text: cur.join(" ") }); cur = []; w0 = i + 1; }
  });
  if (cur.length) chunks.push({ w0, text: cur.join(" ") });
  const at = (k: number) => start + Math.round((chunks[k].w0 / words.length) * L * 30);
  let k = 0;
  while (k + 1 < chunks.length && f >= at(k + 1)) k++;
  return (
    <div style={{ position: "absolute", left: 0, right: 0, bottom: 68, textAlign: "center" }}>
      <span style={{ fontFamily: F.body, fontWeight: 600, fontSize: 48, lineHeight: "62px", color: "#fff", background: "rgba(0,0,0,0.59)", padding: "14px 28px 12px", borderRadius: 16 }}>{chunks[k].text}</span>
    </div>
  );
};

/** Tiny source line, bottom right (League video convention). */
export const Source: React.FC<{ text: string; opacity?: number; left?: boolean; bottom?: number; top?: number }> = ({ text, opacity = 1, left = false, bottom = 168, top }) => (
  <div style={{ position: "absolute", ...(left ? { left: 48 } : { right: 48 }), ...(top !== undefined ? { top } : { bottom }), fontFamily: F.body, fontSize: 18, color: "rgba(237,239,242,0.42)", opacity }}>{text}</div>
);

export const num = (v: number, d = 0) => v.toLocaleString("en-US", { minimumFractionDigits: d, maximumFractionDigits: d });
