// Line 16: "push the wave first or walk straight to the dragon?" over a frozen frame of the final, then who did what.
// Reference: MachineLoLing "The math behind who should pick first" (j7tOMY-HAsk) 17:18-17:36, two choice boxes side by
// side, each a dark panel with a coloured title and an arrow pointing outward, numbered lines added one at a time
// (video-research/chart-refs-2026-11-18/01-machinelol-recent-pick-first-draft/sheet-18.jpg).
// The boxes start neutral (no answer shown before the line gives it); they take their colours on "still makes the fight".
import React from "react";
import { AbsoluteFill, OffthreadVideo, Img, staticFile, useCurrentFrame } from "remotion";
import { C, F } from "../theme";
import { PlaceholderTag, ScratchSub, prog, wordAt } from "../kit";

const LINE = "So what would you do here, push the wave first or walk straight to the dragon? Chovy walks, and knight, on the other side of the map, takes one more wave and still makes the fight.";
const SEC = 10.13, N = 36;
export const L16_DUR = Math.round(SEC * 30) + 30;

const Box: React.FC<{ title: string; arrowLeft: boolean; o: number; lines: { text: string; o: number }[]; tint: number; good: boolean }> = ({ title, arrowLeft, o, lines, tint, good }) => {
  const col = tint > 0.5 ? (good ? C.mlGreen : C.mlRed) : C.mlCyan;
  const bg = good ? "rgba(61,185,138," : "rgba(224,80,110,";
  return (
    <div style={{ width: 600, minHeight: 190, borderRadius: 6, padding: "26px 30px", boxSizing: "border-box", opacity: o, transform: `translateY(${(1 - o) * 14}px)`,
      background: `linear-gradient(160deg, ${bg}${0.32 * tint}) 0%, rgba(21,27,29,0.92) 75%), rgba(21,27,29,0.92)` }}>
      <div style={{ fontFamily: F.body, fontWeight: 700, fontSize: 40, color: col, textAlign: arrowLeft ? "left" : "right" }}>{arrowLeft ? `← ${title}` : `${title} →`}</div>
      {lines.map((l, i) => (
        <div key={i} style={{ display: "flex", gap: 16, marginTop: 20, fontFamily: F.body, fontSize: 32, color: C.mlText, opacity: l.o, justifyContent: arrowLeft ? "flex-start" : "flex-end" }}>
          <span style={{ color: col, fontWeight: 600 }}>{i + 1}</span><span>{l.text}</span>
        </div>
      ))}
    </div>
  );
};

export const PushOrWalk: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const w = (n: number) => wordAt(SEC, N, n);
  const tPlay = w(34);
  const tint = prog(f, w(33), w(33) + 10);
  const pause = 1 - prog(f, tPlay, tPlay + 8);
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      {f < tPlay ? (
        <Img src={staticFile("footage/l16-freeze.jpg")} style={{ position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover" }} />
      ) : (
        <OffthreadVideo src={staticFile("footage/07_close_win_final_g2_blg_vs_geng_end.mp4")} startFrom={30} muted style={{ position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover" }} />
      )}
      <AbsoluteFill style={{ background: `rgba(8,10,11,${0.25 + 0.4 * pause})` }} />
      {/* pause mark, top left, while the frame is held */}
      <div style={{ position: "absolute", left: 56, top: 50, display: "flex", gap: 10, opacity: pause * prog(f, 0, 6) }}>
        <div style={{ width: 14, height: 48, background: C.mlText }} /><div style={{ width: 14, height: 48, background: C.mlText }} />
      </div>
      <div style={{ position: "absolute", left: 0, right: 0, top: 540, display: "flex", justifyContent: "center", alignItems: "flex-start", gap: 60 }}>
        <Box title="Push the wave" arrowLeft o={prog(f, w(7), w(7) + 8)} tint={tint} good lines={[{ text: "knight", o: prog(f, w(28), w(28) + 8) }, { text: "still made the fight", o: prog(f, w(33), w(33) + 8) }]} />
        <Box title="Walk to dragon" arrowLeft={false} o={prog(f, w(12), w(12) + 8)} tint={tint} good={false} lines={[{ text: "Chovy", o: prog(f, w(17), w(17) + 8) }]} />
      </div>
      <PlaceholderTag text="a game from our League clips (real shot: Worlds 2026 final game 1, the Hextech drake, frozen at the decision)" show={sub} bottom />
      <ScratchSub text={`[16] ${LINE}`} show={sub} sec={SEC} />
    </AbsoluteFill>
  );
};
