// Jxmy-style kit for the psych video (ay 1 Dec 21:55: "his looks so much cooler": a colour per series, round badges where
// he has faces, rounded bars with a gradient, a second font, logos). Measured from Jxmy "This MVP Race Makes No Sense"
// (eatF7QHwga4) g07 (expectation vs performance) and g08 (wins contributed):
//  - title: light grey box, heavy condensed dark caps, a dark pill subtitle inside the box;
//  - bars: pill tops (radius = half the width), the series colour at the top fading to near-black at the base, the big
//    number in white heavy condensed inside the top, a tiny label under it, the logo above the number;
//  - lines: coloured by how the series did (green = better than expected, amber/orange = worse), muted, no glow;
//    a round badge with a coloured ring at each end;
//  - side panel: a slightly lighter dark column with cards (badge, tiny label, big numbers, coloured difference);
//  - small "+" marks in the four corners.
import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";

export const OSW = "Oswald", INTER = "Inter";
export const JX = {
  ink: "#F2F2EE", mute: "#A7ADB5", dark: "#16181C", box: "#D9DAD6",
  gold: "#E2AE3A", blue: "#3F7FD9", red: "#D9443F", purple: "#8A63D2", grey: "#8E97A3",
  good: "#3BD16F", bad: "#E07B2E", meh: "#B7A23A",
};

/** ay's rule (9.6, fix list A10, 10 Dec): no explanation line under a graph title; the voice explains */
export const NOSUB = true;
export const JTitle: React.FC<{ title: string; sub?: string; o: number; x?: number; y?: number }> = ({ title, sub, o, x = 260, y = 40 }) => (
  <div style={{ position: "absolute", left: x, top: y, opacity: o, transform: `translateY(${(1 - o) * -10}px)`, background: JX.box, padding: "10px 40px 14px", textAlign: "center", boxShadow: "0 0 0 1px rgba(0,0,0,0.3)" }}>
    <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 62, letterSpacing: 3, color: JX.dark, lineHeight: 1.05, whiteSpace: "nowrap" }}>{title}</div>
    {sub && !NOSUB && <div style={{ display: "inline-block", marginTop: 8, background: JX.dark, color: JX.ink, fontFamily: INTER, fontWeight: 800, fontSize: 17, letterSpacing: 1, padding: "6px 22px", borderRadius: 30, whiteSpace: "nowrap" }}>{sub}</div>}
  </div>
);

/** Round badge: coloured ring, dark face, short glyph (stands in for Jxmy's player faces) */
export const Badge: React.FC<{ x: number; y: number; r?: number; col: string; text: string; s?: number; size?: number }> = ({ x, y, r = 44, col, text, s = 1, size }) => (
  <div style={{ position: "absolute", left: x - r, top: y - r, width: r * 2, height: r * 2, borderRadius: "50%", transform: `scale(${s})`,
    background: `radial-gradient(circle at 50% 35%, ${col} 0%, ${col}cc 45%, #0d0e10 120%)`, border: `5px solid ${JX.ink}`, boxSizing: "border-box",
    display: "flex", alignItems: "center", justifyContent: "center", fontFamily: OSW, fontWeight: 700, fontSize: size ?? r * 0.72, color: JX.ink, letterSpacing: 1 }}>{text}</div>
);

/** Pill bar with the Jxmy gradient; h grows from the base */
export const PillBar: React.FC<{ x: number; base: number; w: number; h: number; col: string }> = ({ x, base, w, h, col }) => (
  h <= 0 ? null : <div style={{ position: "absolute", left: x, top: base - h, width: w, height: h, borderRadius: `${w / 2}px ${w / 2}px 0 0`,
    background: `linear-gradient(180deg, ${col} 0%, ${col}d0 35%, ${col}40 80%, ${col}10 100%)` }} />
);

export const SidePanel: React.FC<{ x: number; y: number; w: number; h: number; o?: number }> = ({ x, y, w, h, o = 1 }) => (
  <div style={{ position: "absolute", left: x, top: y, width: w, height: h, opacity: o, background: "linear-gradient(180deg, rgba(255,255,255,0.07), rgba(255,255,255,0.03))", border: "1px solid rgba(255,255,255,0.06)" }} />
);

export const Corners: React.FC = () => (
  <AbsoluteFill>
    {[[30, 30], [1890, 30], [30, 1050], [1890, 1050]].map(([x, y], i) => (
      <div key={i} style={{ position: "absolute", left: x - 12, top: y - 12, width: 24, height: 24 }}>
        <div style={{ position: "absolute", left: 11, top: 0, width: 2, height: 24, background: "rgba(255,255,255,0.45)" }} />
        <div style={{ position: "absolute", top: 11, left: 0, height: 2, width: 24, background: "rgba(255,255,255,0.45)" }} />
      </div>))}
  </AbsoluteFill>
);

export const Tiny: React.FC<{ children: React.ReactNode; col?: string; size?: number; style?: React.CSSProperties }> = ({ children, col = JX.ink, size = 18, style }) => (
  <div style={{ fontFamily: INTER, fontWeight: 800, fontSize: size, letterSpacing: 0.8, color: col, textTransform: "uppercase", lineHeight: 1.15, ...style }}>{children}</div>
);

/** Round photo badge (Jxmy's face circles): photo from public/players, coloured ring */
export const Face: React.FC<{ x: number; y: number; r?: number; col: string; src: string; s?: number; dim?: number }> = ({ x, y, r = 50, col, src, s = 1, dim = 1 }) => (
  <div style={{ position: "absolute", left: x - r, top: y - r, width: r * 2, height: r * 2, borderRadius: "50%", overflow: "hidden", transform: `scale(${s})`,
    background: `radial-gradient(circle at 50% 30%, ${col}, #0d0e10 110%)`, border: `5px solid ${col}`, boxSizing: "border-box", opacity: dim }}>
    <Img src={staticFile(`players/${src}`)} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: "50% 20%" }} />
  </div>
);
