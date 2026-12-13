import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame } from "remotion";
import { THEME, clamp, s2f } from "../theme";
import type { Point } from "../types";

// A drawn graphic: a scatter (for example price against performance, the style stats-graph-build picks for gear).
// Hollow rings appear one after another; the narrated points (hi) fill in the accent colour and carry a label, the
// rest stay one neutral step. Faint axes with their names at the ends. Pure function of the frame, like Bars.
// It is also the worked example of a type a video adds: the draft checkers treat it as a drawn graphic with no
// change, because every "graphic" or "card" segment and every non-file visual type counts.
export const Scatter: React.FC<{
  title: string; sub?: string; points: Point[]; hi?: number[]; xLabel?: string; yLabel?: string;
  xUnit?: string; yUnit?: string; at?: number; step?: number;
}> = ({ title, sub, points, hi = [], xLabel = "", yLabel = "", xUnit = "", yUnit = "", at = 0.3, step = 0.12 }) => {
  const f = useCurrentFrame();
  const L = 260, R = 1700, T = 300, B = 900;
  const xs = points.map((p) => p.x), ys = points.map((p) => p.y);
  const x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys);
  const px = (x: number) => L + ((x - x0) / Math.max(x1 - x0, 1e-9)) * (R - L);
  const py = (y: number) => B - ((y - y0) / Math.max(y1 - y0, 1e-9)) * (B - T);
  const tO = interpolate(f, [0, 8], [0, 1], clamp);
  const axis = interpolate(f, [4, 16], [0, 1], { ...clamp, easing: Easing.bezier(0.16, 1, 0.3, 1) });
  return (
    <AbsoluteFill style={{ background: THEME.ground }}>
      <div style={{ position: "absolute", left: 160, top: 90, opacity: tO }}>
        <div style={{ fontFamily: THEME.display, fontSize: 84, letterSpacing: 2, color: THEME.ink, lineHeight: 1 }}>{title}</div>
        {sub ? <div style={{ fontFamily: THEME.body, fontSize: 30, color: THEME.muted, marginTop: 14 }}>{sub}</div> : null}
      </div>
      <div style={{ position: "absolute", left: L - 40, top: B + 20, width: (R - L + 80) * axis, height: 3, background: "#3A3E45" }} />
      <div style={{ position: "absolute", left: L - 40, top: B + 20 - (B - T + 60) * axis, width: 3, height: (B - T + 60) * axis, background: "#3A3E45" }} />
      <div style={{ position: "absolute", left: R - 400, top: B + 40, width: 440, textAlign: "right", fontFamily: THEME.body, fontSize: 28, color: THEME.muted, opacity: axis }}>{xLabel}</div>
      <div style={{ position: "absolute", left: L - 30, top: T - 44, fontFamily: THEME.body, fontSize: 28, color: THEME.muted, opacity: axis }}>{yLabel}</div>
      {points.map((p, i) => {
        const a = s2f(at + i * step);
        const g = interpolate(f, [a, a + 10], [0, 1], { ...clamp, easing: Easing.bezier(0.16, 1, 0.3, 1) });
        const on = hi.includes(i);
        const fill = on ? interpolate(f, [a + 8, a + 16], [0, 1], clamp) : 0;
        const r = (on ? 26 : 20) * g;
        return (
          <React.Fragment key={i}>
            <div style={{ position: "absolute", left: px(p.x) - r, top: py(p.y) - r, width: 2 * r, height: 2 * r, borderRadius: "50%",
              border: `5px solid ${on ? THEME.accent : "#5A5F68"}`, background: on ? `rgba(63,208,181,${fill})` : "transparent", boxSizing: "border-box" }} />
            {on ? (
              <div style={{ position: "absolute", left: px(p.x) + 38, top: py(p.y) - 46, opacity: fill }}>
                <div style={{ fontFamily: THEME.display, fontSize: 46, color: THEME.accent, lineHeight: 1 }}>{p.label}</div>
                <div style={{ fontFamily: THEME.body, fontSize: 26, color: THEME.ink }}>{xUnit}{p.x} / {p.y}{yUnit}</div>
              </div>
            ) : null}
          </React.Fragment>
        );
      })}
    </AbsoluteFill>
  );
};
