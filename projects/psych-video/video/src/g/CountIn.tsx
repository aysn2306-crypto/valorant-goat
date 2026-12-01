// Line 41: the Winrate.gg study as numbers that count in one by one on their words: 95M ranked games, then 45.8%.
// Reference: Jxmy "Are NBA Players Today Actually Better Than Players Of The Past?" (WyYOm44eQyI) g02, 25 / 5 / 5 count-in
// (video-research/jxmy-graphs/videos/WyYOm44eQyI/graphs/g02_big-number_25-5-5-count-in/).
// Data: Winrate.gg study, 12 Oct 2026, 95 million ranked games (psych-video/RESEARCH.md, section C). Source page not
// opened by this thread: the numbers are as logged by the research thread.
// The diverging bars (line 42) take over on "That's about five points worse", so the -5 is said there.
import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { F } from "../theme";
import { ScratchSub, Source, clamp, prog, wordAt } from "../kit";

const LINE = "Winrate.gg looked at 95 million ranked games, and you win 45.8 percent of your first game on a new champion. That's about five points worse than your usual.";
const SEC = 7.97, N = 28;
export const G4A_DUR = wordAt(SEC, N, 21) + 6; // hands over to the bars on "That's"

const CREAM = "#ECE7D6";

export const CountIn: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const t95 = wordAt(SEC, N, 4);
  const t45 = wordAt(SEC, N, 11);
  const a = prog(f, t95, t95 + 6);
  const b = prog(f, t45, t45 + 6);
  const v95 = Math.round(interpolate(f, [t95, t95 + 14], [0, 95], clamp));
  const v45 = interpolate(f, [t45, t45 + 16], [0, 45.8], clamp);
  const Cell: React.FC<{ o: number; big: string; small: string }> = ({ o, big, small }) => (
    <div style={{ textAlign: "center", opacity: o, margin: "0 70px" }}>
      <div style={{ fontFamily: F.oswald, fontWeight: 500, fontSize: 170, lineHeight: 1, color: CREAM, fontVariantNumeric: "tabular-nums" }}>{big}</div>
      <div style={{ fontFamily: F.oswald, fontWeight: 500, fontSize: 24, letterSpacing: 1.5, color: CREAM, opacity: 0.9, marginTop: 4 }}>{small}</div>
    </div>
  );
  return (
    <AbsoluteFill style={{ background: "radial-gradient(ellipse at center, #232523 0%, #1B1D1C 60%, #141514 100%)" }}>
      <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", flexDirection: "row" }}>
        <Cell o={a} big={`${v95}M`} small="RANKED GAMES" />
        <Cell o={b} big={`${v45.toFixed(1)}%`} small="WIN RATE, 1ST GAME ON A NEW CHAMPION" />
      </AbsoluteFill>
      <Source text="Winrate.gg study, 12 Oct 2026 · 95 million ranked games, 6.3 million first games" opacity={a} />
      <ScratchSub text={`[41] ${LINE}`} show={sub} sec={SEC} />
    </AbsoluteFill>
  );
};
