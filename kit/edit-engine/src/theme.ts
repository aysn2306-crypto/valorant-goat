// Look of the edit: change these per video (any change here re-renders every scene: it is a new look).
// Fonts: system fallbacks so a render never waits on the network. To use a Google font, load it with
// @remotion/google-fonts in this file and put its name first.
export const THEME = {
  ground: "#0F1012",
  ink: "#F2F2EE",
  muted: "#9BA3AE",
  accent: "#3FD0B5", // the one data accent: the narrated bar, line or number
  down: "#E8625A",
  display: "'Bebas Neue', 'DejaVu Sans Condensed', 'Arial Narrow', sans-serif",
  body: "Inter, 'DejaVu Sans', Arial, sans-serif",
};
export const FPS = 30;
export const s2f = (s: number) => Math.round(s * FPS);
export const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
