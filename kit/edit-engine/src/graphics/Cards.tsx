import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame } from "remotion";
import { THEME, clamp } from "../theme";
import type { Sub } from "../types";

/** chapter title: the words wipe in from the left, two lines at most (break them by hand with \n) */
export const Chapter: React.FC<{ text: string }> = ({ text }) => {
  const f = useCurrentFrame();
  const a = interpolate(f, [4, 16], [0, 1], { ...clamp, easing: Easing.bezier(0.16, 1, 0.3, 1) });
  const size = Math.min(180, Math.round(1500 / (0.56 * Math.max(...text.split("\n").map((l) => l.length), 1))));
  return (
    <AbsoluteFill style={{ alignItems: "center", justifyContent: "center" }}>
      <div style={{ fontFamily: THEME.display, fontSize: size, letterSpacing: 4, color: THEME.ink, textAlign: "center", whiteSpace: "pre-line",
        lineHeight: 1, clipPath: `inset(0 ${100 - 100 * a}% 0 0)` }}>{text}</div>
    </AbsoluteFill>
  );
};

/** one big number typed in, with a line under it */
export const BigNumber: React.FC<{ text: string; sub?: string; at: number }> = ({ text, sub, at }) => {
  const f = useCurrentFrame();
  const n = Math.round(interpolate(f, [at, at + 12], [0, text.length], clamp));
  const so = interpolate(f, [at + 18, at + 26], [0, 1], clamp);
  return (
    <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", gap: 18 }}>
      <div style={{ fontFamily: THEME.display, fontSize: 260, color: THEME.accent, lineHeight: 1 }}>{text.slice(0, n) || " "}</div>
      {sub ? <div style={{ fontFamily: THEME.body, fontWeight: 600, fontSize: 40, color: THEME.ink, opacity: so }}>{sub}</div> : null}
    </AbsoluteFill>
  );
};

/** quote lines in the middle of the frame, each shown only while it is said */
export const Words: React.FC<{ lines: Sub[]; size?: number }> = ({ lines, size = 64 }) => {
  const t = useCurrentFrame() / 30;
  const l = lines.find((x) => t >= x.t0 && t < x.t1);
  if (!l) return null;
  const o = interpolate(t, [l.t0, l.t0 + 0.15], [0, 1], clamp);
  return (
    <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", padding: "0 220px" }}>
      <div style={{ fontFamily: THEME.body, fontWeight: 600, fontSize: size, lineHeight: 1.3, color: THEME.ink, textAlign: "center", opacity: o }}>{l.text}</div>
    </AbsoluteFill>
  );
};

/** end card */
export const Outro: React.FC<{ lines: string[] }> = ({ lines }) => (
  <AbsoluteFill style={{ background: THEME.ground, alignItems: "center", justifyContent: "center", gap: 28 }}>
    {lines.map((l, i) => (
      <div key={i} style={{ fontFamily: i ? THEME.body : THEME.display, fontSize: i ? 30 : 110, letterSpacing: i ? 0 : 3, color: i ? THEME.muted : THEME.ink }}>{l}</div>
    ))}
  </AbsoluteFill>
);
