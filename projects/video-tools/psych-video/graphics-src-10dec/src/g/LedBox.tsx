// Line 54: "come back 6.5 percent of the time" as a scoreboard-style box over DRX vs EDG game 5.
// Reference: Jxmy "The Odds Of This Happening Are 1 In 12,728,144" (l38FEWdJnhg) g03, "POINTS ON THIS PLAY" counter
// box over footage (video-research/jxmy-graphs/videos/l38FEWdJnhg/graphs/g03_big-number_points-on-this-play-counter-over-footage/).
// Data: psych-video/data/bo5_series_2014_2026.csv: 789 series went 2-0, the trailing team won 51 (6.46%).
// [CHECK] against Liquipedia still owed; DRX vs EDG 2022 (a reverse sweep) is missing from the file, so 6.5% may move a hair.
import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { C, F } from "../theme";
import { Footage, PlaceholderTag, ScratchSub, clamp, prog, wordAt } from "../kit";

const LINE = "Teams that go down oh and two come back 6.5 percent of the time, which is exactly what DRX did against EDG, winning the next three. But this next one is even weirder.";
const SEC = 9.32, N = 30;
export const G7_DUR = Math.round(SEC * 30);

export const LedBox: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const tDown = wordAt(SEC, N, 4);
  const tBack = wordAt(SEC, N, 8);
  const tBut = wordAt(SEC, N, 23);
  const o = prog(f, tDown, tDown + 6) * (1 - prog(f, tBut, tBut + 8));
  const v = interpolate(f, [tBack, tBack + 18], [0, 6.5], clamp);
  return (
    <AbsoluteFill>
      <Footage src="footage/drx-deft-desk.jpg" still darken={0.2} dur={G7_DUR} zoom={[1.02, 1.12]} />
      <div style={{ position: "absolute", right: 150, top: 560, width: 520, height: 300, background: "rgba(12,12,12,0.86)", border: "3px solid rgba(255,255,255,0.75)",
        borderRadius: 6, opacity: o, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center" }}>
        <div style={{ fontFamily: F.led, fontWeight: 700, fontSize: 34, letterSpacing: 2, color: C.ledLabel }}>DOWN 0-2, CAME BACK</div>
        <div style={{ fontFamily: F.led, fontWeight: 800, fontSize: 150, lineHeight: 1.05, color: C.led, textShadow: "0 0 14px rgba(255,59,47,0.45)", fontVariantNumeric: "tabular-nums" }}>{v.toFixed(1)}%</div>
        <div style={{ fontFamily: F.led, fontWeight: 600, fontSize: 22, letterSpacing: 1.5, color: "rgba(245,166,35,0.75)" }}>51 OF 789 SERIES</div>
      </div>
      <PlaceholderTag text="DRX: The Rise frame of Deft (real shot: DRX vs EDG game 5, 2022)" show={sub} />
      <ScratchSub text={`[54] ${LINE}`} show={sub} sec={SEC} />
    </AbsoluteFill>
  );
};
