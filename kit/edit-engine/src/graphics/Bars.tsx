import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame } from "remotion";
import { THEME, clamp, s2f } from "../theme";
import type { Bar } from "../types";

// A drawn graphic: horizontal bars that grow one after another, the narrated bar (hi) in the accent colour, the rest
// one neutral step. Pure function of the frame (no CSS animation, no Math.random), so any frame renders the same
// alone or in a run, which is what the scene cache needs.
export const Bars: React.FC<{ title: string; sub?: string; bars: Bar[]; hi?: number; unit?: string; at?: number; step?: number }> = ({
  title, sub, bars, hi, unit = "", at = 0.2, step = 0.35,
}) => {
  const f = useCurrentFrame();
  const max = Math.max(...bars.map((b) => b.value), 1);
  const tO = interpolate(f, [0, 8], [0, 1], clamp);
  return (
    <AbsoluteFill style={{ background: THEME.ground }}>
      <div style={{ position: "absolute", left: 160, top: 110, opacity: tO }}>
        <div style={{ fontFamily: THEME.display, fontSize: 84, letterSpacing: 2, color: THEME.ink, lineHeight: 1 }}>{title}</div>
        {sub ? <div style={{ fontFamily: THEME.body, fontSize: 30, color: THEME.muted, marginTop: 14 }}>{sub}</div> : null}
      </div>
      {bars.map((b, i) => {
        const a = s2f(at + i * step);
        const g = interpolate(f, [a, a + 18], [0, 1], { ...clamp, easing: Easing.bezier(0.16, 1, 0.3, 1) });
        const col = i === hi ? THEME.accent : "#5A5F68";
        const w = 1100 * (b.value / max) * g;
        return (
          <div key={i} style={{ position: "absolute", left: 160, top: 330 + i * 130, height: 100, display: "flex", alignItems: "center" }}>
            <div style={{ width: 300, fontFamily: THEME.display, fontSize: 52, letterSpacing: 1, color: i === hi ? THEME.accent : THEME.ink }}>{b.label}</div>
            <div style={{ width: w, height: 64, background: col }} />
            <div style={{ marginLeft: 22, fontFamily: THEME.display, fontSize: 58, color: i === hi ? THEME.accent : THEME.ink, opacity: g }}>
              {(b.value * g).toFixed(Number.isInteger(b.value) ? 0 : 1)}{unit}
            </div>
            {b.note ? <div style={{ marginLeft: 28, fontFamily: THEME.body, fontSize: 26, color: THEME.muted, opacity: g }}>{b.note}</div> : null}
          </div>
        );
      })}
    </AbsoluteFill>
  );
};
