// Lines 6-7: every Gen.G player at the rest of Worlds 2026 against the final, then the same table for BLG.
// Restyled 1 Dec 22:40 to the Jxmy kit (jx.tsx): Oswald type, Jxmy title box, colours by meaning.
// Reference: Jxmy "We Are Witnessing The Worst Pro Sports Team Of All-Time" (4lbvnNVGd-I) g12, 13:10-13:30, "Running out
// of gas": a title and a one-line definition over a stat table, one row per team with a small icon, the row that matters
// in the accent (video-research/jxmy-graphs/videos/4lbvnNVGd-I/graphs/g12_stat-table_running-out-of-gas/).
// Ours: one row per player, each stat as rest of Worlds → final. The rest-of-Worlds values land first, each player's final
// value lands when ay names him. Colours: red = clearly worse (KDA under 80% of before, or 1+ more death a game), teal =
// better, grey = about the same. Damage share stays neutral except the narrated row.
// Data: psych-video/data/worlds2026_genG_blg_players.csv (Leaguepedia; final = games from 14 Nov 2026): Gen.G 11 games
// before the final, BLG 15; 4 games in the final. KDA = (kills + assists) / deaths over the games.
import React from "react";
import { AbsoluteFill, Img, staticFile, useCurrentFrame } from "remotion";
import { BEBAS, Concrete, DARK, GREY, INK, MUTE, RED, Subs, TEAL, TitleTag, k, voClock } from "./lk";
import { JX, OSW } from "./jx";
import D from "../data/worlds26_teams.json";

const IDS = ["6", "7"];
const CK = voClock(IDS);
const T = CK.texts;
export const L06_07_DUR = CK.dur + 30;
export const L06_07_STARTS = CK.starts;

type S = { g: number; kda: number; dpg: number; ds: number };
type Row = { role: string; name: string; rest: S; fin: S };
const PHOTO: Record<string, string> = { Kiin: "kiin", Canyon: "canyon", Chovy: "chovy", Ruler: "ruler", Bin: "bin", Xun: "xun", Knight: "knight", Viper: "viper", ON: "on" };
const ROLE: Record<string, string> = { Top: "TOP", Jungle: "JUNGLE", Mid: "MID", Bot: "BOT", Support: "SUPPORT" };

const Y0 = 330, RH = 104;
const G = [{ x: 620, k: "kda", h: "KDA" }, { x: 1030, k: "dpg", h: "DEATHS PER GAME" }, { x: 1440, k: "ds", h: "DAMAGE SHARE" }] as const;
const GW = 360;

const tone = (key: string, a: number, b: number) =>
  key === "kda" ? (b < a * 0.8 ? RED : b > a * 1.2 ? JX.good : GREY) : key === "dpg" ? (b - a >= 1 ? RED : a - b >= 1 ? JX.good : GREY) : INK;

const Board: React.FC<{ rows: Row[]; restAt: number; finAt: number[]; lit: { i: number; at: number } | null; o: number; f: number }> = ({ rows, restAt, finAt, lit, o, f }) => (
  <div style={{ position: "absolute", inset: 0, opacity: o }}>
    {/* group headers */}
    {G.map((g) => (
      <div key={g.k} style={{ position: "absolute", left: g.x, width: GW, top: Y0 - 92, textAlign: "center", opacity: k(f, restAt - 6) }}>
        <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 40, letterSpacing: 2, color: INK, borderBottom: `3px solid rgba(242,242,238,0.6)`, paddingBottom: 2 }}>{g.h}</div>
        <div style={{ display: "flex", justifyContent: "space-between", fontFamily: OSW, fontWeight: 700, fontSize: 26, letterSpacing: 1.5, color: MUTE, padding: "4px 28px 0" }}><span>REST OF WORLDS</span><span>FINAL</span></div>
      </div>
    ))}
    {rows.map((r, i) => {
      const ro = k(f, restAt + i * 4, 8);
      const fo = k(f, finAt[i], 8);
      const hl = lit && lit.i === i ? k(f, lit.at) : 0;
      const y = Y0 + i * RH;
      return (
        <React.Fragment key={r.name}>
          {i % 2 === 0 && <div style={{ position: "absolute", left: 110, right: 110, top: y, height: RH - 8, background: "rgba(242,242,238,0.04)", opacity: ro }} />}
          {hl > 0 && <div style={{ position: "absolute", left: 110, right: 110, top: y, height: RH - 8, border: `4px solid ${JX.good}`, opacity: hl, boxSizing: "border-box" }} />}
          <div style={{ position: "absolute", left: 140, top: y, height: RH - 8, display: "flex", alignItems: "center", gap: 22, opacity: ro }}>
            <div style={{ width: 72, height: 72, borderRadius: "50%", overflow: "hidden", background: "#2E333C", border: `3px solid ${hl > 0.5 ? JX.good : INK}`, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: OSW, fontWeight: 700, fontSize: 34, color: MUTE }}>
              {PHOTO[r.name] ? <Img src={staticFile(`players/${PHOTO[r.name]}.png`)} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: "50% 15%" }} /> : r.name.slice(0, 2).toUpperCase()}
            </div>
            <div>
              <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 58, lineHeight: 0.95, letterSpacing: 1.5, color: hl > 0.5 ? JX.good : INK }}>{r.name.toUpperCase()}</div>
              <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 24, letterSpacing: 2, color: MUTE }}>{ROLE[r.role]}</div>
            </div>
          </div>
          {G.map((g) => {
            const a = r.rest[g.k], b = r.fin[g.k];
            const fmt = (v: number) => (g.k === "ds" ? `${v}%` : v.toFixed(1));
            const col = g.k === "ds" && hl > 0.5 ? JX.good : tone(g.k, a, b);
            return (
              <div key={g.k} style={{ position: "absolute", left: g.x, width: GW, top: y, height: RH - 8, display: "flex", alignItems: "center", justifyContent: "space-between", padding: "0 28px", boxSizing: "border-box" }}>
                <span style={{ fontFamily: OSW, fontWeight: 700, fontSize: 56, color: INK, opacity: ro, minWidth: 90, textAlign: "center" }}>{fmt(a)}</span>
                <span style={{ fontFamily: OSW, fontWeight: 700, fontSize: 40, color: MUTE, opacity: fo }}>→</span>
                <span style={{ fontFamily: OSW, fontWeight: 700, fontSize: 68, color: col, opacity: fo, minWidth: 90, textAlign: "center", transform: `scale(${0.85 + 0.15 * fo})` }}>{fmt(b)}</span>
              </div>
            );
          })}
        </React.Fragment>
      );
    })}
  </div>
);

export const TeamTables: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa, starts } = CK;
  const swap = starts[1];
  const gen = D["Gen.G"] as Row[], blg = D["Bilibili Gaming"] as Row[];
  const genO = 1 - k(f, swap - 8, 8), blgO = k(f, swap, 8);
  // Gen.G rows: Kiin, Canyon, Chovy, Ruler, Duro
  const gFin = [wa(0, "kiin"), wa(0, "canyon"), wa(0, "chovy"), wa(0, "ruler"), wa(0, "chovy") + 8];
  // BLG rows: Bin, Xun, knight, Viper, ON
  const bFin = [wa(1, "bin"), wa(1, "on") + 6, wa(1, "knight"), wa(1, "viper"), wa(1, "on")];
  const isB = f >= swap;
  return (
    <AbsoluteFill>
      <Concrete />
      <TitleTag title={isB ? "BLG: REST OF WORLDS VS THE FINAL" : "GEN.G: REST OF WORLDS VS THE FINAL"}
        sub={isB ? "WORLDS 2026 · 15 GAMES BEFORE THE FINAL, 4 IN IT" : "WORLDS 2026 · 11 GAMES BEFORE THE FINAL, 4 IN IT"} o={k(f, 0, 10) * (isB ? blgO : genO)} />
      {!isB && <Board rows={gen} restAt={wa(0, "every") } finAt={gFin} lit={{ i: 3, at: wa(0, "third") }} o={genO} f={f} />}
      {isB && <Board rows={blg} restAt={swap + 4} finAt={bFin} lit={null} o={blgO} f={f} />}
      <div style={{ position: "absolute", right: 110, top: 66, display: "flex", gap: 28, fontFamily: OSW, fontWeight: 700, fontSize: 30, letterSpacing: 1.5 }}>
        <span style={{ color: RED }}>■ CLEARLY WORSE</span><span style={{ color: GREY }}>■ ABOUT THE SAME</span>
      </div>
      <Subs show={sub} ids={IDS} texts={T} clock={CK} />
    </AbsoluteFill>
  );
};
