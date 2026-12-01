// Line 53: a burst of one-second game 5 cuts with "1,364" slammed over them.
// Reference: Jxmy "The Greatest MVP Race of Our Time" (GPH4nK5sQ-8) g08, seed-year number slam over footage
// (video-research/jxmy-graphs/videos/GPH4nK5sQ-8/graphs/g08_big-number_seed-year-number-slam/).
// Data: psych-video/data/bo5_series_2014_2026.csv (1,364 best-of-fives, Oracle's Elixir, major leagues + internationals).
// [CHECK] still owed against Liquipedia (DRX vs EDG 2022 is missing from the file, the DRX-T1 final shows 4 games).
import React from "react";
import { AbsoluteFill, OffthreadVideo, Sequence, interpolate, staticFile, useCurrentFrame } from "remotion";
import { F } from "../theme";
import { PlaceholderTag, ScratchSub, clamp, wordAt } from "../kit";

const LINE = "But I wanted to know if momentum actually shows up in the results, so I went through 1,364 best of fives from 2014 until now.";
const SEC = 7.16, N = 24;
export const G6_DUR = Math.round(SEC * 30) + 30;

// Placeholder burst: three real game 5s already in lol-second-goat/footage (Worlds 2024 final, Worlds 2025 final,
// LCK 2024 Summer final), cut at different moments. The real burst is 8 game 5s from different years (SHOT-LIST 107-114).
const CUTS = [
  ["45_worlds2024_final_g5_t1_vs_blg", 0.5], ["46_worlds2025_final_g5_t1_vs_kt", 0.3], ["47_lck2024s_final_g5_hle_vs_geng", 0.5],
  ["45_worlds2024_final_g5_t1_vs_blg", 4.2], ["46_worlds2025_final_g5_t1_vs_kt", 3.6], ["47_lck2024s_final_g5_hle_vs_geng", 3.8],
  ["45_worlds2024_final_g5_t1_vs_blg", 2.4], ["46_worlds2025_final_g5_t1_vs_kt", 5.4], ["47_lck2024s_final_g5_hle_vs_geng", 1.8],
] as const;

export const NumberSlam: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const tNum = wordAt(SEC, N, 19);
  const tYear = wordAt(SEC, N, 22);
  const s = interpolate(f, [tNum, tNum + 4], [1.35, 1], clamp);
  const o = f >= tNum ? 1 : 0;
  const len = Math.ceil(G6_DUR / CUTS.length);
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      {CUTS.map(([src, from], i) => (
        <Sequence key={i} from={i * len} durationInFrames={len}>
          <AbsoluteFill style={{ transform: "scale(1.06)" }}>
            <OffthreadVideo src={staticFile(`footage/${src}.mp4`)} startFrom={Math.round(from * 30)} muted style={{ width: "100%", height: "100%", objectFit: "cover" }} />
          </AbsoluteFill>
        </Sequence>
      ))}
      <AbsoluteFill style={{ background: `rgba(0,0,0,${0.18 + 0.22 * o})` }} />
      <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", opacity: o }}>
        <div style={{ transform: `scale(${s})`, textAlign: "center", lineHeight: 0.86 }}>
          <div style={{ fontFamily: F.heavy, fontSize: 330, color: "#FFFFFF", letterSpacing: -6, textShadow: "0 6px 30px rgba(0,0,0,0.35)" }}>1,364</div>
          <div style={{ fontFamily: F.heavy, fontSize: 92, color: "#FFFFFF", letterSpacing: -1, marginTop: 10 }}>best-of-fives</div>
          <div style={{ fontFamily: F.heavy, fontSize: 92, color: "#FFFFFF", letterSpacing: -1, marginTop: 6, opacity: f >= tYear ? 1 : 0 }}>2014-2026</div>
        </div>
      </AbsoluteFill>
      <PlaceholderTag text="3 real game 5s on repeat (real burst: 8 game 5s from different years)" show={sub} />
      <ScratchSub text={`[53] ${LINE}`} show={sub} sec={SEC} />
    </AbsoluteFill>
  );
};
