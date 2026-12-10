// Lines 30-31: Galily's home-team win rates, 65% normally, 55% when only the home side faces elimination,
// 74% when only the visitors do. One row per case, each icon then its number, like the reference.
// Reference: Jxmy "This Is The Only Way To Settle This Debate" (XMaPrXzclaQ) g08, lifeline % stack beside footage
// (video-research/jxmy-graphs/videos/XMaPrXzclaQ/graphs/g08_callout-cards_millionaire-lifeline-percent-stack/).
// Data: Galily et al. 2018, Frontiers in Psychology, 1,930 NBA playoff games (psych-video/RESEARCH.md table).
// Directional words: "drops" counts 65 down to 55 with a down arrow; "go up" counts 65 up to 74 with an up arrow.
import React from "react";
import { AbsoluteFill, OffthreadVideo, interpolate, staticFile, useCurrentFrame } from "remotion";
import { C, F } from "../theme";
import { PlaceholderTag, ScratchSub, Source, clamp, pop, prog, wordAt } from "../kit";

const L30 = "A home team that normally wins about sixty five percent of the time drops to around fifty five when the game is do or die for them, but not for the other team.";
const L31 = "Flip it, so only the other team is facing elimination, and the home side's chances go up to about seventy four percent.";
const S30 = 9.32, N30 = 33, S31 = 6.35, N31 = 22;
const O31 = Math.round(S30 * 30);
export const G3_DUR = O31 + Math.round(S31 * 30) + 36;

const BLUE = "#3D8BFF";

const Icon: React.FC<{ kind: "home" | "homeOut" | "awayOut"; c: string }> = ({ kind, c }) => (
  <svg width={92} height={92} viewBox="0 0 92 92">
    <circle cx={46} cy={46} r={41} fill="rgba(10,14,30,0.9)" stroke={c} strokeWidth={4} />
    {/* a house = the home team */}
    <path d="M26 48 L46 30 L66 48 L66 64 L26 64 Z" fill="none" stroke={kind === "awayOut" ? "rgba(255,255,255,0.45)" : "#fff"} strokeWidth={4} strokeLinejoin="round" />
    {kind !== "home" && (
      // the side facing elimination gets a red X
      <g transform={kind === "homeOut" ? "translate(0,0)" : "translate(18,-14)"} stroke={C.coral} strokeWidth={5} strokeLinecap="round">
        {kind === "homeOut" ? (<><line x1={39} y1={46} x2={53} y2={60} /><line x1={53} y1={46} x2={39} y2={60} /></>) :
          (<><line x1={46} y1={30} x2={58} y2={42} /><line x1={58} y1={30} x2={46} y2={42} /></>)}
      </g>
    )}
    {kind === "awayOut" && <text x={20} y={30} fontFamily="Bebas Neue" fontSize={18} fill="#fff">AWAY</text>}
  </svg>
);

const Arrow: React.FC<{ up: boolean; c: string; o: number }> = ({ up, c, o }) => (
  <svg width={46} height={56} viewBox="0 0 46 56" style={{ opacity: o, transform: `translateY(${(1 - o) * (up ? 14 : -14)}px)` }}>
    <path d={up ? "M23 4 L42 28 L30 28 L30 52 L16 52 L16 28 L4 28 Z" : "M23 52 L42 28 L30 28 L30 4 L16 4 L16 28 L4 28 Z"} fill={c} />
  </svg>
);

export const PercentStack: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const t65 = wordAt(S30, N30, 7); // "about sixty five"
  const tDrop = wordAt(S30, N30, 14); // "drops"
  const t55 = wordAt(S30, N30, 17);
  const tFlip = O31 + wordAt(S31, N31, 4); // "only the other team"
  const tUp = O31 + wordAt(S31, N31, 16); // "go up"
  const rows = [
    { kind: "home" as const, label: "NORMAL GAME", iconAt: t65 - 8, numAt: t65, from: 65, to: 65, at: t65, col: BLUE },
    { kind: "homeOut" as const, label: "ONLY HOME TEAM FACING ELIMINATION", iconAt: tDrop - 10, numAt: tDrop, from: 65, to: 55, at: tDrop + 4, col: C.coral, up: false, arrowAt: t55 },
    { kind: "awayOut" as const, label: "ONLY VISITORS FACING ELIMINATION", iconAt: tFlip, numAt: tUp - 6, from: 65, to: 74, at: tUp, col: C.jxGold, up: true, arrowAt: tUp + 4 },
  ];
  const panel = prog(f, 0, 12);
  return (
    <AbsoluteFill style={{ background: "radial-gradient(ellipse at 40% 50%, #23211A 0%, #121210 60%, #0B0B0A 100%)" }}>
      {/* footage panel on the right, framed like the reference's show screen */}
      <div style={{ position: "absolute", left: 820, top: 190, width: 1010, height: 568, borderRadius: 26, overflow: "hidden", opacity: panel,
        boxShadow: `0 0 0 4px #5AA9FF, 0 0 26px rgba(90,169,255,0.5)` }}>
        <OffthreadVideo src={staticFile("footage/05_broll_stage_trophy_pregame4.mp4")} startFrom={60} playbackRate={0.7} muted style={{ width: "100%", height: "100%", objectFit: "cover" }} />
        <div style={{ position: "absolute", inset: 0, background: "rgba(0,0,0,0.12)" }} />
      </div>
      <div style={{ position: "absolute", left: 110, top: 196, fontFamily: F.serif, fontVariantNumeric: "lining-nums", fontWeight: 700, fontSize: 32, letterSpacing: 1, color: "#E9E4D2", opacity: panel, borderBottom: "2px solid rgba(233,228,210,0.5)", paddingBottom: 4 }}>HOME TEAM WIN %</div>
      {rows.map((r, i) => {
        const io = pop(f, r.iconAt);
        const no = prog(f, r.numAt, r.numAt + 6);
        const v = Math.round(interpolate(f, [r.at, r.at + 24], [r.from, r.to], clamp));
        const ao = r.arrowAt ? prog(f, r.arrowAt, r.arrowAt + 8) : 0;
        return (
          <div key={i} style={{ position: "absolute", left: 100, top: 262 + i * 168, display: "flex", alignItems: "center" }}>
            <div style={{ transform: `scale(${Math.min(io, 1.2)})`, opacity: Math.min(1, io) }}><Icon kind={r.kind} c={r.col} /></div>
            <div style={{ width: 34, height: 2, background: r.col, opacity: no * 0.7, marginLeft: 6, alignSelf: "flex-start", marginTop: 46 }} />
            <div style={{ marginLeft: 10, opacity: no }}>
              <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
                <span style={{ fontFamily: F.serif, fontWeight: 800, fontSize: 104, lineHeight: 1, color: r.col, fontVariantNumeric: "lining-nums tabular-nums" }}>{v}%</span>
                {r.up !== undefined && <Arrow up={r.up} c={r.col} o={ao} />}
              </div>
              <div style={{ fontFamily: F.oswald, fontWeight: 500, fontSize: 21, letterSpacing: 1.2, color: "#CFC9B8", marginTop: 2 }}>{r.label}</div>
            </div>
          </div>
        );
      })}
      <Source text="Galily et al. 2018, Frontiers in Psychology · 1,930 NBA playoff games" opacity={panel} />
      <PlaceholderTag text="stage b-roll (real shot: T1 before the 2022 final, or NBA playoff footage if licensed)" show={sub} />
      <ScratchSub text={`[30] ${L30}`} show={sub} to={O31 - 1} sec={S30} />
      <ScratchSub text={`[31] ${L31}`} show={sub} from={O31} sec={S31} />
    </AbsoluteFill>
  );
};
