// Line 2: Chovy's CS per minute, 9.7 usual counting down to 7.7 in the final, over darkened footage of Chovy.
// Reference: Jxmy "NBA Myths We All Believed Were True" (E-F0qcmdWRA) g09, lottery odds counting down over footage
// (video-research/jxmy-graphs/videos/E-F0qcmdWRA/graphs/g09_big-number_lottery-odds-percent-over-photo/).
// Data: psych-video/data/worlds2026_final_mids.csv (G1-G4 7.31, 7.66, 6.96, 8.96, mean 7.72);
// usual 9.7 = career CS/min 2018-2026, psych-video/data/chovy_by_year_leaguepedia.csv and FACTS-LOG (gol.gg 9.7).
import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { C, F } from "../theme";
import { Footage, PlaceholderTag, ScratchSub, Source, clamp, prog, wordAt } from "../kit";

const LINE = "That's Chovy, probably the best laner in the world, who usually farms close to ten CS a minute. In the biggest series of the year, he averaged seven point seven.";
const SEC = 8.51, N = 30;
export const G1_DUR = 300;

export const BigNumber: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const tTen = wordAt(SEC, N, 13); // "close to ten"
  const tAvg = wordAt(SEC, N, 27); // "averaged"
  const appear = prog(f, tTen, tTen + 8);
  // Count down in 0.1 steps, like the reference's ticking percent (one step every frame or two).
  const raw = interpolate(f, [tAvg, tAvg + 26], [97, 77], clamp);
  const v = Math.round(raw) / 10;
  const landed = f >= tAvg + 26;
  const usual = prog(f, tAvg + 32, tAvg + 44);
  const caption = f < tAvg ? "CHOVY'S USUAL CS PER MINUTE" : "CS PER MINUTE IN THE WORLDS 2026 FINAL";
  return (
    <AbsoluteFill>
      <Footage src="footage/28_chovy_back_gen_screens.mp4" from={1.7} rate={0.45} darken={0.42} dur={G1_DUR} />
      <AbsoluteFill style={{ alignItems: "center", justifyContent: "flex-start", paddingTop: 560, opacity: appear }}>
        <div style={{ position: "relative", display: "flex", alignItems: "baseline" }}>
          <div style={{ fontFamily: F.serif, fontWeight: 800, fontSize: 210, lineHeight: 1, color: C.jxGold, fontVariantNumeric: "lining-nums tabular-nums",
            textShadow: "0 0 18px rgba(0,0,0,0.6)", transform: `scale(${landed ? 1 : 1})` }}>{v.toFixed(1)}</div>
          <div style={{ position: "absolute", right: "100%", marginRight: 46, bottom: 26, opacity: usual, textAlign: "right", whiteSpace: "nowrap" }}>
            <div style={{ fontFamily: F.serif, fontVariantNumeric: "lining-nums tabular-nums", fontWeight: 700, fontSize: 92, lineHeight: 1, color: "rgba(242,194,48,0.38)" }}>9.7</div>
            <div style={{ fontFamily: F.serif, fontVariantNumeric: "lining-nums tabular-nums", fontWeight: 700, fontSize: 22, letterSpacing: 1, color: "rgba(242,194,48,0.45)", marginTop: 6 }}>HIS USUAL</div>
          </div>
        </div>
        <div style={{ fontFamily: F.serif, fontVariantNumeric: "lining-nums tabular-nums", fontWeight: 700, fontSize: 30, letterSpacing: 1.5, color: C.jxGold, marginTop: 6 }}>{caption}</div>
      </AbsoluteFill>
      <Source text="Data: Leaguepedia game stats, Worlds 2026 final (4 games) · career 2018-2026" opacity={appear} />
      <PlaceholderTag text="Chovy walk-on (real shot: Chovy last-hitting in the final, games 2-4)" show={sub} />
      <ScratchSub text={`[2] ${LINE}`} show={sub} sec={SEC} />
    </AbsoluteFill>
  );
};
