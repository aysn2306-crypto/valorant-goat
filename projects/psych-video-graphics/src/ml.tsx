// Graphics v2 kit: the MachineLoLing look (dark slate ground, champion icons, mono stat tags, gold champ-select rules).
// Champion squares come from Leaguepedia (psych-video/assets/champions/, git-ignored in public/champions/).
import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import { C, F } from "./theme";

export const champ = (slug: string) => staticFile(`champions/${slug}.png`);

export const MLGround: React.FC<{ children?: React.ReactNode }> = ({ children }) => (
  <AbsoluteFill style={{ background: C.mlBg }}>
    <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 45%, rgba(40,52,56,0.35) 0%, rgba(0,0,0,0) 65%)" }} />
    {children}
  </AbsoluteFill>
);

/** Square champion icon, as in MachineLoLing's icon rows. grey 0..1 fades it to grey and dark. */
export const Icon: React.FC<{ slug: string; size: number; grey?: number; ring?: string; style?: React.CSSProperties }> = ({ slug, size, grey = 0, ring, style }) => (
  <div style={{ width: size, height: size, borderRadius: Math.max(3, size * 0.06), overflow: "hidden", position: "relative", flexShrink: 0,
    boxShadow: ring ? `0 0 0 ${Math.max(2, size * 0.04)}px ${ring}` : "0 0 0 1px rgba(255,255,255,0.10)", ...style }}>
    <Img src={champ(slug)} style={{ width: "100%", height: "100%", objectFit: "cover", transform: "scale(1.08)",
      filter: grey ? `grayscale(${grey}) brightness(${1 - 0.6 * grey})` : undefined }} />
  </div>
);

/** Round portrait, as in the champ-select rebuilds. */
export const Circle: React.FC<{ slug?: string | null; size: number; ring?: string; ringW?: number; o?: number; grey?: number; q?: boolean }> = ({ slug, size, ring = "#3A4448", ringW = 2, o = 1, grey = 0, q = false }) => (
  <div style={{ width: size, height: size, borderRadius: "50%", position: "relative", flexShrink: 0, background: "#11171A", boxShadow: `0 0 0 ${ringW}px ${ring}`, overflow: "hidden" }}>
    {slug && <Img src={champ(slug)} style={{ position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover", transform: "scale(1.12)", opacity: o,
      filter: grey ? `grayscale(${grey}) brightness(${1 - 0.6 * grey})` : undefined }} />}
    {q && <div style={{ position: "absolute", inset: 0, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: F.body, fontWeight: 600, fontSize: size * 0.5, color: C.mlText }}>?</div>}
  </div>
);

/** Small mono value tag (the "−3.8" / "1.4" tags under MachineLoLing's icons). */
export const Tag: React.FC<{ text: string; bg: string; color?: string; size?: number; style?: React.CSSProperties }> = ({ text, bg, color = "#0D1112", size = 22, style }) => (
  <span style={{ fontFamily: F.mono, fontWeight: 600, fontSize: size, lineHeight: 1, padding: `${size * 0.22}px ${size * 0.35}px`, background: bg, color, borderRadius: 3, whiteSpace: "nowrap", ...style }}>{text}</span>
);
