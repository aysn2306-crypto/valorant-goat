// End of line 41 into line 42: how much win rate a new champion costs, as a staircase of red bars from a zero line.
// Reference: Jxmy "Luka Doncic Is The Worst Defender In NBA History" (Rlyp8PLqFS0) g07, impact-on-team-defense build
// (video-research/jxmy-graphs/videos/Rlyp8PLqFS0/graphs/g07_diverging-bars_impact-on-team-defense-build/).
// Data: Winrate.gg study, 12 Oct 2026 (psych-video/RESEARCH.md section C): any champion, first game -5; worst
// first-five-games drops Rengar -15.2, Azir -13.0, Qiyana -12.9, Katarina -12.2, Riven -11.4; easiest Seraphine,
// Sona, Amumu about 0. 1 Dec: champion faces beside each name, as the reference has player faces beside its bars
// (champion squares from Leaguepedia, git-ignored). PROVISIONAL: the champion rows are a first-FIVE-games figure while the average row is the
// first game, and line 42 says "fifteen" for Azir and Qiyana (13.0 and 12.9). Flagged in GRAPHICS-LIST.md.
import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { C, F } from "../theme";
import { ScratchSub, Source, pop, prog, wordAt } from "../kit";
import { Circle } from "../ml";

const L41 = "That's about five points worse than your usual.";
const L42 = "On the hardest ones, like Azir and Qiyana, it's more like fifteen points worse.";
const S41 = 7.97, N41 = 28, S42 = 4.18, N42 = 14;
const START = wordAt(S41, N41, 21) - 6; // comp frame 0 = this frame of line 41
const O42 = Math.round(S41 * 30) - START;
export const G4B_DUR = O42 + Math.round(S42 * 30) + 45;

const ZX = 640, PX = 58; // zero line x, pixels per point
const rowsData = [
  { name: "SERAPHINE", v: 0, easy: true },
  { name: "SONA", v: 0, easy: true },
  { name: "AMUMU", v: 0, easy: true },
  { name: "ANY CHAMPION, 1ST GAME", v: -5.0, avg: true },
  { name: "RIVEN", v: -11.4 },
  { name: "KATARINA", v: -12.2 },
  { name: "QIYANA", v: -12.9, lit: 8 },
  { name: "AZIR", v: -13.0, lit: 6 },
  { name: "RENGAR", v: -15.2 },
];

export const Diverging: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const tAvg = wordAt(S41, N41, 23) - START; // "five points worse"
  const tHard = O42 + wordAt(S42, N42, 3); // "hardest"
  const frame = prog(f, 0, 10);
  const Y0 = 300, RH = 64;
  return (
    <AbsoluteFill style={{ background: "#1A1B1A" }}>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at center, rgba(0,0,0,0) 50%, rgba(0,0,0,0.5) 100%)" }} />
      {/* title box, as in the reference */}
      <div style={{ position: "absolute", left: 0, right: 0, top: 70, display: "flex", justifyContent: "center", opacity: frame }}>
        <div style={{ background: "#F1EFE8", padding: "10px 34px 8px", textAlign: "center" }}>
          <div style={{ fontFamily: F.barlow, fontWeight: 700, fontSize: 44, letterSpacing: 3, color: "#151515", lineHeight: 1 }}>NEW CHAMPION, LOWER WIN RATE</div>
          <div style={{ fontFamily: F.body, fontWeight: 700, fontSize: 16, letterSpacing: 1, color: "#151515", background: "#151515", marginTop: 6, padding: "2px 10px" }}>
            <span style={{ color: "#F1EFE8" }}>POINTS BELOW YOUR USUAL WIN RATE · CHAMPIONS: FIRST 5 GAMES</span>
          </div>
        </div>
      </div>
      {/* top axis with ticks every 5 points, and the zero line */}
      <div style={{ position: "absolute", left: ZX - 2, top: Y0 - 50, width: 3, height: rowsData.length * RH + 60, background: "#8C8F8C", opacity: frame }} />
      {[0, -5, -10, -15].map((t) => (
        <div key={t} style={{ position: "absolute", left: ZX + -t * PX - 30, top: Y0 - 82, width: 60, textAlign: "center", fontFamily: F.barlow, fontSize: 24, color: "#A7AAA6", opacity: frame }}>
          {t === 0 ? "0" : `−${-t}`}
          <div style={{ width: 2, height: 10, background: "#6E716E", margin: "4px auto 0" }} />
        </div>
      ))}
      <div style={{ position: "absolute", left: ZX + 16 * PX + 10, top: Y0 - 76, fontFamily: F.barlow, fontSize: 20, color: "#A7AAA6", opacity: frame }}>POINTS</div>
      {[...Array(31)].map((_, i) => (
        <div key={i} style={{ position: "absolute", left: ZX + i * PX * 0.5 + 0.5, top: Y0 - 34, width: 2, height: 2, background: "#555", opacity: frame }} />
      ))}
      {rowsData.map((r, i) => {
        const at = r.easy ? 8 + i * 4 : r.avg ? tAvg : tHard + (i - 4) * 4;
        const g = prog(f, at, at + 16);
        const lit = r.lit ? prog(f, O42 + wordAt(S42, N42, r.lit), O42 + wordAt(S42, N42, r.lit) + 6) : 0;
        const y = Y0 + i * RH;
        const w = Math.abs(r.v) * PX * g;
        const barCol = r.avg ? "#7C807C" : C.red;
        return (
          <div key={r.name} style={{ position: "absolute", left: 0, top: y, height: RH - 14, width: 1920, opacity: prog(f, at - 2, at + 4) }}>
            {/* name sits left of the zero line, like the reference's labels beside each bar */}
            {!r.avg && (
              <div style={{ position: "absolute", left: ZX - 68, top: -2 }}>
                <Circle slug={r.name[0] + r.name.slice(1).toLowerCase()} size={54} ring={lit > 0.5 ? "#fff" : "#4A4D4A"} ringW={lit > 0.5 ? 3 : 2} />
              </div>
            )}
            <div style={{ position: "absolute", right: 1920 - ZX + (r.avg ? 18 : 84), top: 4, fontFamily: F.barlow, fontWeight: 700, fontSize: r.avg ? 30 : 34, letterSpacing: 1.5,
              color: lit > 0.5 ? "#fff" : r.avg ? "#C9CCC8" : "#D9DBD7", whiteSpace: "nowrap" }}>{r.name}</div>
            {r.easy ? (
              <div style={{ position: "absolute", left: ZX - 9, top: 15, width: 18, height: 18, borderRadius: 9, background: "#5FA86F", transform: `scale(${pop(f, at)})` }} />
            ) : (
              <div style={{ position: "absolute", left: ZX + 1, top: 0, height: RH - 14, width: w, background: barCol,
                boxShadow: lit > 0.5 ? "inset 0 0 0 3px #fff" : undefined }} />
            )}
            <div style={{ position: "absolute", left: ZX + (r.easy ? 22 : w + 14), top: 4, fontFamily: F.barlow, fontWeight: 700, fontSize: lit > 0.5 ? 40 : 34,
              color: r.easy ? "#8FCF9C" : "#F1EFE8", opacity: g, whiteSpace: "nowrap" }}>{r.easy ? "≈ 0" : `−${Math.abs(r.v).toFixed(1)}`}</div>
          </div>
        );
      })}
      <Source text="Winrate.gg study, 12 Oct 2026 · 95 million ranked games" opacity={frame} />
      <ScratchSub text={`[41] ${L41}`} show={sub} to={O42 - 1} sec={S41} lead={-START} />
      <ScratchSub text={`[42] ${L42}`} show={sub} from={O42} sec={S42} />
    </AbsoluteFill>
  );
};
