// Line 43: pros' first stage game on a champion (50.5%) against their usual (51.0%), over a darkened stage shot.
// Reference: Jxmy "We Are Witnessing The Worst Pro Sports Team Of All-Time" (4lbvnNVGd-I) g06, record counter
// (italic labels, a record and a win percentage side by side;
// video-research/jxmy-graphs/videos/4lbvnNVGd-I/graphs/g06_record-counter_as-scaled-to-82-games/).
// Data: psych-video/data/pro_first_time_champion.csv, row "1st game on stage": 10,858 games, 50.50% win rate,
// the same players' usual 50.96% (players with 100+ pro games, after their first 50).
import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { F } from "../theme";
import { Footage, PlaceholderTag, ScratchSub, Source, clamp, prog, wordAt } from "../kit";

const LINE = "So do pros have the same problem? I checked, and this surprised me, because their first stage game on a champion wins about as often as they usually do.";
const SEC = 8.24, N = 29;
export const G5_DUR = Math.round(SEC * 30) + 40;
const INK = "#EDE9DF";

export const RecordCounter: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const tPros = wordAt(SEC, N, 3);
  const tFirst = wordAt(SEC, N, 16);
  const tUsual = wordAt(SEC, N, 28);
  const head = prog(f, tPros, tPros + 10);
  const a = prog(f, tFirst, tFirst + 8);
  const b = prog(f, tUsual, tUsual + 8);
  const va = interpolate(f, [tFirst, tFirst + 20], [0, 50.5], clamp);
  const vb = interpolate(f, [tUsual, tUsual + 20], [0, 51.0], clamp);
  const It: React.FC<{ s: number; c?: string; children: React.ReactNode; w?: number }> = ({ s, c = INK, children, w = 600 }) => (
    <span style={{ fontFamily: F.italic, fontSize: s, color: c, lineHeight: 1, fontWeight: 600, letterSpacing: s > 60 ? 0 : 0.5, fontVariantNumeric: "tabular-nums" }}>{children}</span>
  );
  return (
    <AbsoluteFill>
      <Footage src="footage/10_broll_blg_on_stage_crowd.mp4" from={1} rate={0.6} darken={0.62} blur={3} dur={G5_DUR} />
      <div style={{ position: "absolute", left: 470, top: 300, opacity: head }}>
        <It s={52}>PROS ON STAGE</It>
        <div style={{ marginTop: 8 }}><It s={34} c="#C9C4B8">10,858 FIRST GAMES ON A CHAMPION</It></div>
      </div>
      <div style={{ position: "absolute", left: 470, top: 470, display: "flex", gap: 150 }}>
        <div style={{ opacity: a, textAlign: "center" }}>
          <div style={{ marginBottom: 14 }}><It s={34}>FIRST STAGE GAME</It></div>
          <It s={150}>{va.toFixed(1)}%</It>
          <div style={{ marginTop: 14 }}><It s={30} c="#C9C4B8">WIN RATE</It></div>
        </div>
        <div style={{ opacity: b, textAlign: "center" }}>
          <div style={{ marginBottom: 14 }}><It s={34}>THEIR USUAL</It></div>
          <It s={150}>{vb.toFixed(1)}%</It>
          <div style={{ marginTop: 14 }}><It s={30} c="#C9C4B8">WIN RATE</It></div>
        </div>
      </div>
      <Source text="Data: Leaguepedia pro games · players with 100+ games, after their first 50" opacity={head} />
      <PlaceholderTag text="BLG on stage (real shot: a stage draft screen)" show={sub} />
      <ScratchSub text={`[43] ${LINE}`} show={sub} sec={SEC} />
    </AbsoluteFill>
  );
};
