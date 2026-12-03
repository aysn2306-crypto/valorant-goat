// Line 18: the model's clutch measure as a ranked list; knight lights at 9th, the camera runs down to Chovy at 94th,
// and holds there. (A pull-out to all 123 rows was tried and dropped: at that size no row can be read.)
// Reference: Jxmy "This MVP Race Makes No Sense" (eatF7QHwga4) g02, ranked-list spotlight with greyed rows
// (video-research/jxmy-graphs/videos/eatF7QHwga4/graphs/g02_ranked-list-spotlight_ppg-seasons-list-scroll/).
// Data: lol-second-goat/research/data/clutch_v15_3_per10.csv (League model v15.3, 123 players with 40+ big series).
// Faker (7th) is on the list but never lit (coordinator note: Faker not highlighted).
import React from "react";
import { AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame } from "remotion";
import { C, F } from "../theme";
import { ScratchSub, Source, clamp, ease, prog, wordAt } from "../kit";
import rows from "../data/clutch.json";

type Row = { rank: number; name: string; role: string; series: number; v: number; photo: string | null };
const R = rows as Row[];
const LINE = "By our model's clutch measure, which compares how often a player wins big series to what you'd expect from their team, knight is ninth out of 123 players. Chovy is ninety fourth.";
const SEC = 9.05, N = 32;
export const G2_DUR = 305;
const RH = 104; // row pitch
const X0 = 600; // list left edge

const roleBg: Record<string, string> = { Top: "#5B3A2E", Jungle: "#2F4A33", Mid: "#2D3E63", Bot: "#5E2B36", Support: "#4B3B66" };

const RowView: React.FC<{ r: Row; lit: number; grey: number }> = ({ r, lit, grey }) => {
  const col = (a: string, b: string) => (lit > 0.5 ? a : b);
  return (
    <div style={{ position: "absolute", left: X0, top: (r.rank - 1) * RH, height: RH - 8, width: 760, display: "flex", alignItems: "center",
      filter: `grayscale(${grey * (1 - lit)}) brightness(${1 - 0.55 * grey * (1 - lit)})`, transform: `scale(${1 + 0.04 * lit})`, transformOrigin: "left center" }}>
      <div style={{ position: "absolute", right: "100%", marginRight: 22, fontFamily: F.cond, fontSize: 40, color: lit > 0.5 ? C.ink : "#8A8F96", width: 90, textAlign: "right" }}>{r.rank}</div>
      <div style={{ display: "flex", alignItems: "center", height: "100%", width: "100%", background: "rgba(8,8,10,0.92)", boxShadow: lit > 0.5 ? `inset 0 0 0 3px ${C.jxGold}` : undefined }}>
        <div style={{ width: 124, height: "100%", background: roleBg[r.role] || "#333", overflow: "hidden", position: "relative", flexShrink: 0 }}>
          {r.photo ? (
            <Img src={staticFile(r.photo)} style={{ position: "absolute", left: 0, bottom: 0, width: "100%", height: "112%", objectFit: "cover", objectPosition: "top" }} />
          ) : (
            <div style={{ position: "absolute", inset: 0, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: F.cond, fontSize: 44, color: "rgba(255,255,255,0.55)" }}>{r.name.slice(0, 2).toUpperCase()}</div>
          )}
        </div>
        <div style={{ width: 250, paddingLeft: 18, fontFamily: F.cond, fontSize: 46, lineHeight: 0.95, color: C.ink, whiteSpace: "nowrap", overflow: "hidden" }}>
          {r.name.toUpperCase()}
          <div style={{ fontFamily: F.cond, fontSize: 24, color: "#9AA0A8", marginTop: 2 }}>{r.role.toUpperCase()}</div>
        </div>
        <div style={{ width: 200, textAlign: "center" }}>
          <div style={{ fontFamily: F.cond, fontSize: 17, color: "#C9CCD1", letterSpacing: 0.5 }}>PER 10 BIG SERIES</div>
          <div style={{ fontFamily: F.cond, fontSize: 60, lineHeight: 0.95, color: col(C.jxGold, C.jxGold) }}>{(r.v > 0 ? "+" : r.v < 0 ? "−" : "") + Math.abs(r.v).toFixed(2)}</div>
        </div>
        <div style={{ width: 170, textAlign: "center" }}>
          <div style={{ fontFamily: F.cond, fontSize: 17, color: "#C9CCD1", letterSpacing: 0.5 }}>BIG SERIES</div>
          <div style={{ fontFamily: F.cond, fontSize: 60, lineHeight: 0.95, color: C.ink }}>{r.series}</div>
        </div>
      </div>
    </div>
  );
};

export const ClutchList: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const tKnight = wordAt(SEC, N, 22);
  const tChovy = wordAt(SEC, N, 29);
  const tOut = 99999; // no pull-out (see header)
  // Rows slide up in colour at the start (no empty screen), as in the reference's opening frames.
  const build = (r: Row) => prog(f, 4 + r.rank * 3, 18 + r.rank * 3);
  const grey = prog(f, tKnight - 4, tKnight + 8);
  const litK = prog(f, tKnight, tKnight + 8);
  const litC = prog(f, tChovy + 18, tChovy + 26);
  // Camera: y of the row in the centre of the screen.
  const centreOf = (rank: number) => (rank - 1) * RH + RH / 2;
  const y1 = interpolate(f, [0, tKnight - 10, tKnight + 6], [centreOf(3.2), centreOf(4.4), centreOf(9)], { ...clamp, easing: ease });
  const run = prog(f, tChovy - 4, tChovy + 20);
  let camY = y1 + (centreOf(94) - centreOf(9)) * run;
  // Zoom out to the whole list.
  const out = prog(f, tOut, tOut + 34);
  const full = R.length * RH;
  const scale = interpolate(out, [0, 1], [1, 1000 / full]);
  camY = interpolate(out, [0, 1], [camY, full / 2]);
  const blur = run > 0.05 && run < 0.95 ? 6 * Math.sin(run * Math.PI) : 0;
  return (
    <AbsoluteFill style={{ background: "radial-gradient(ellipse at 30% 40%, #2A0F12 0%, #150B0D 45%, #0B0B0D 100%)" }}>
      <AbsoluteFill style={{ transform: `translateY(${540}px) scale(${scale}) translateY(${-camY}px)`, transformOrigin: "50% 0", filter: blur ? `blur(${blur}px)` : undefined }}>
        <div style={{ position: "absolute", left: X0 - 6, top: -150, width: 780, fontFamily: F.cond, fontSize: 64, color: C.ink, lineHeight: 0.95 }}>
          MOST CLUTCH IN BIG SERIES
          <div style={{ fontSize: 28, color: "#AEB3BA", marginTop: 6 }}>SERIES WON ABOVE EXPECTED, PER 10 BIG SERIES · 40+ BIG SERIES</div>
        </div>
        {R.map((r) => {
          const lit = r.name === "Knight" ? litK : r.name === "Chovy" ? litC : 0;
          const b = build(r);
          return (
            <div key={r.rank} style={{ opacity: r.rank > 14 ? 1 : b, transform: `translateY(${(1 - (r.rank > 14 ? 1 : b)) * 30}px)` }}>
              <RowView r={r} lit={lit} grey={grey} />
            </div>
          );
        })}
      </AbsoluteFill>
      <Source text="Our League model v15.3 · 123 players with 40+ big series (playoffs, finals, MSI, Worlds)" opacity={1 - out * 0.3} left />
      <ScratchSub text={`[18] ${LINE}`} show={sub} sec={SEC} />
    </AbsoluteFill>
  );
};

// Draft 9 line C1 (ay 06:40): "...at the top were players like Bin and Faker." Same list, held on the top rows;
// Bin (1st) lights on "Bin", Faker (7th) on "Faker". No source line (council 9: no source codes on screen).
const C1_TEXT = "In my last video, I ranked how clutch every pro is, and at the top were players like Bin and Faker. They win more big series than their teams should, so what do they actually do differently?";
const C1_SEC = 10.581, C1_N = C1_TEXT.split(/\s+/).length;
// C1w (council 9 §6.4, ay OK 09:43) plays on the same list: "this clutch score doesn't carry over from one year to the next".
const C1W_SEC = 6.763, C1W_T0 = Math.round((C1_SEC + 0.25) * 30);
export const C1_DUR = C1W_T0 + Math.round(C1W_SEC * 30) + 15;
export const ClutchListC1: React.FC<{ sub?: boolean }> = () => {
  const f = useCurrentFrame();
  const tBin = wordAt(C1_SEC, C1_N, 19), tFaker = wordAt(C1_SEC, C1_N, 21);
  const build = (r: Row) => prog(f, 2 + r.rank * 3, 14 + r.rank * 3);
  const grey = prog(f, tBin - 4, tBin + 8);
  const litB = prog(f, tBin, tBin + 8), litF = prog(f, tFaker, tFaker + 8);
  const centreOf = (rank: number) => (rank - 1) * RH + RH / 2;
  const camY = interpolate(f, [0, tBin], [centreOf(3.2), centreOf(4.2)], { ...clamp, easing: ease });
  return (
    <AbsoluteFill style={{ background: "radial-gradient(ellipse at 30% 40%, #2A0F12 0%, #150B0D 45%, #0B0B0D 100%)" }}>
      <AbsoluteFill style={{ transform: `translateY(${540}px) translateY(${-camY}px)`, transformOrigin: "50% 0" }}>
        <div style={{ position: "absolute", left: X0 - 6, top: -150, width: 780, fontFamily: F.cond, fontSize: 64, color: C.ink, lineHeight: 0.95 }}>
          MOST CLUTCH IN BIG SERIES
          <div style={{ fontSize: 28, color: "#AEB3BA", marginTop: 6 }}>SERIES WON ABOVE EXPECTED, PER 10 BIG SERIES · 40+ BIG SERIES</div>
        </div>
        {R.filter((r) => r.rank <= 16).map((r) => {
          const lit = r.name === "Bin" ? litB : r.name === "Faker" ? litF : 0;
          const b = build(r);
          return (
            <div key={r.rank} style={{ opacity: b, transform: `translateY(${(1 - b) * 30}px)` }}>
              <RowView r={r} lit={lit} grey={grey} />
            </div>
          );
        })}
      </AbsoluteFill>
      <div style={{ position: "absolute", left: 1400, top: 360, width: 440, opacity: prog(f, C1W_T0 + 10, C1W_T0 + 22), fontFamily: F.cond, color: C.ink }}>
        <div style={{ fontSize: 30, color: "#AEB3BA" }}>ONE YEAR'S SCORE VS THE NEXT</div>
        <div style={{ fontSize: 120, lineHeight: 1, color: C.jxGold }}>NO LINK</div>
        <div style={{ fontSize: 30, color: "#AEB3BA", marginTop: 8 }}>IT SHOWS WHAT THEY DID, NOT A SUPERPOWER</div>
      </div>
    </AbsoluteFill>
  );
};
