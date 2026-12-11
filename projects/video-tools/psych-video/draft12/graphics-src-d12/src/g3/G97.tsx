// Draft 9.6 graphics (5 Dec 2026 overnight): ay's notes on 9.5b (5 Dec 08:12, ledger T238-T265) and the Tier A cuts
// (ay 10:09). Words: src/data/vo_p9.json (scratch voice, strict clock). Each graphic names the reference frame that was open.
import React from "react";
import { AbsoluteFill, Easing, Img, interpolate, staticFile, useCurrentFrame } from "remotion";
import { JX, OSW, INTER, Face } from "./jx";
import { Concrete, Subs, clamp } from "./lk";
import { voClock9, BoxTitle } from "./P9";

const eo = (f: number, a: number, n: number) => interpolate(f, [a, a + n], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
const io = (f: number, a: number, n: number) => interpolate(f, [a, a + n], [0, 1], { ...clamp, easing: Easing.inOut(Easing.cubic) });
const pop = (f: number, a: number) => interpolate(f, [a, a + 6, a + 11], [0.6, 1.08, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
const safe = (c: ReturnType<typeof voClock9>) => (i: number, t: string, n = 1) => { try { return c.wa(i, t, n); } catch { return 99999; } };
const GENG = "#A88B55", BLG = "#3FA9DF", CHECK = "#3BD16F";

/** a plain title with a thin rule under it (the g01 board's title, not our boxed one: ay T250 wants varied titles) */
const RuleTitle: React.FC<{ t: string; o: number; y?: number; size?: number }> = ({ t, o, y = 30, size = 66 }) => (
  <div style={{ position: "absolute", left: 0, width: 1920, top: y, textAlign: "center", opacity: o }}>
    <div style={{ display: "inline-block", fontFamily: OSW, fontWeight: 400, fontSize: size, letterSpacing: 2, color: JX.ink, lineHeight: 1.1, paddingBottom: 10, borderBottom: "2px solid rgba(255,255,255,0.55)" }}>{t}</div>
  </div>
);
const Check: React.FC<{ o: number; s?: number }> = ({ o, s = 46 }) => (
  <div style={{ width: s, height: s, borderRadius: s / 2, background: CHECK, display: "inline-flex", alignItems: "center", justifyContent: "center", opacity: o, transform: `scale(${0.7 + 0.3 * o})` }}>
    <svg width={s * 0.6} height={s * 0.6} viewBox="0 0 24 24"><path d="M4 12.5 L10 18 L20 6" fill="none" stroke="#FFFFFF" strokeWidth={3.6} strokeLinecap="round" strokeLinejoin="round" /></svg>
  </div>
);

/* ===== [LN1 / 2c] Chovy's laning vs knight's: a two-player stat board, then the same board for the Worlds 2026 final.
 * REF (open while building): Jxmy "The Greatest MVP Race of Our Time" (GPH4nK5sQ-8 g01, 2:22-2:29,
 * video-research/jxmy-graphs/videos/GPH4nK5sQ-8/graphs/g01_.../frames/f_02m29.00s.jpg) and g05 (4:25, the second board wipes
 * in over the first): a team-colour strip at each edge, the two players as big cut-outs, names small at the top, a plain
 * title with a thin rule, rows of big white numbers with the label in the middle, the rank in small italics, a green check
 * beside the better value. Ours: Gen.G gold and BLG blue strips; the row being said is lit, the rest dim one step.
 * Data: models-v3/c26_laning_mids.txt (Oracle's Elixir at 15 min, 25 major-league mids with 150+ games, 2023-26; farm
 * denied = how far below his own season normal the enemy mid's CS at 15 was), final = the 4 games of 14 Nov 2026. */
type Row = { lab: string; l: string; lr?: string; r: string; rr?: string; win: "l" | "r" | "both" | "none"; t: number };
const Board: React.FC<{ title: string; sub: string; rows: Row[]; f: number; tIn: number; wipe?: number; foot: string; stamp?: { t: number; text: string } }> = ({ title, sub, rows, f, tIn, wipe = 1, foot, stamp }) => {
  const head = eo(f, tIn, 8);
  return (
    <div style={{ position: "absolute", inset: 0, clipPath: `inset(0 ${100 - 100 * wipe}% 0 0)` }}>
      <AbsoluteFill style={{ background: "#121418" }} />
      <div style={{ position: "absolute", left: 0, top: 0, width: 120, height: 1080, background: GENG }} />
      <div style={{ position: "absolute", right: 0, top: 0, width: 120, height: 1080, background: BLG }} />
      <div style={{ position: "absolute", left: 60, top: 300, width: 640, height: 780 }}>
        <Img src={staticFile("players/chovy.png")} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: "50% 0%" }} /></div>
      <div style={{ position: "absolute", left: 1220, top: 300, width: 640, height: 780 }}>
        <Img src={staticFile("players/knight.png")} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: "50% 0%" }} /></div>
      <div style={{ position: "absolute", left: 120, width: 500, top: 236, textAlign: "center", fontFamily: OSW, fontWeight: 500, fontSize: 40, letterSpacing: 3, color: JX.ink, opacity: head }}>CHOVY</div>
      <div style={{ position: "absolute", left: 1300, width: 500, top: 236, textAlign: "center", fontFamily: OSW, fontWeight: 500, fontSize: 40, letterSpacing: 3, color: JX.ink, opacity: head }}>KNIGHT</div>
      <RuleTitle t={title} o={head} y={26} />
      <div style={{ position: "absolute", left: 0, width: 1920, top: 128, textAlign: "center", fontFamily: INTER, fontWeight: 800, fontSize: 22, letterSpacing: 1, color: JX.mute, opacity: head }}>{sub}</div>
      <div style={{ position: "absolute", left: 640, top: 190, width: 640, height: 760, background: "rgba(18,20,24,0.88)" }} />
      {rows.map((r, i) => {
        const y = 215 + i * 142, on = f >= r.t ? 1 : 0, lit = 0.55 + 0.45 * Math.max(on ? 1 : 0, f < rows[0].t ? 1 : 0);
        const o = eo(f, tIn + 4 + i * 3, 8), hl = eo(f, r.t, 6);
        return (
          <div key={r.lab} style={{ opacity: o * lit }}>
            <div style={{ position: "absolute", left: 650, top: y - 8, width: 620, height: 128, border: `3px solid ${JX.gold}`, boxSizing: "border-box", opacity: hl * (i === rows.findIndex((x, k) => f >= x.t && (k === rows.length - 1 || f < rows[k + 1].t)) ? 1 : 0) }} />
            <div style={{ position: "absolute", left: 640, width: 230, top: y, textAlign: "right", fontFamily: INTER, fontWeight: 900, fontSize: 64, color: JX.ink }}>{r.l}</div>
            {r.lr && <div style={{ position: "absolute", left: 640, width: 230, top: y + 78, textAlign: "right", fontFamily: INTER, fontStyle: "italic", fontWeight: 600, fontSize: 22, color: JX.mute }}>({r.lr})</div>}
            <div style={{ position: "absolute", left: 880, width: 160, top: y + 14, textAlign: "center", fontFamily: OSW, fontWeight: 500, fontSize: 28, lineHeight: 1.05, color: JX.mute }}>{r.lab}</div>
            <div style={{ position: "absolute", left: 1050, width: 230, top: y, textAlign: "left", fontFamily: INTER, fontWeight: 900, fontSize: 64, color: JX.ink }}>{r.r}</div>
            {r.rr && <div style={{ position: "absolute", left: 1050, width: 230, top: y + 78, textAlign: "left", fontFamily: INTER, fontStyle: "italic", fontWeight: 600, fontSize: 22, color: JX.mute }}>({r.rr})</div>}
            {(r.win === "l" || r.win === "both") && <div style={{ position: "absolute", left: 580, top: y + 12 }}><Check o={eo(f, tIn + 10 + i * 3, 6)} /></div>}
            {(r.win === "r" || r.win === "both") && <div style={{ position: "absolute", left: 1290, top: y + 12 }}><Check o={eo(f, tIn + 10 + i * 3, 6)} /></div>}
          </div>);
      })}
      {/* footnote dropped (council F23: fine print unreadable on a phone and the voice says it); kept in the code comment */ void foot}
      {stamp && <div style={{ position: "absolute", left: 460, width: 1000, top: 950, textAlign: "center", padding: "8px 0", whiteSpace: "nowrap", background: JX.gold, color: "#16181C", fontFamily: OSW, fontWeight: 700, fontSize: 44, letterSpacing: 2,
        opacity: eo(f, stamp.t, 6), transform: `rotate(-3deg) scale(${pop(f, stamp.t)})` }}>{stamp.text}</div>}
    </div>
  );
};
const CLN = voClock9(["LN1"]);
export const G97_LN1_DUR = CLN.dur + 15;
export const LaneBoard: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const w = safe(CLN);
  const rows: Row[] = [
    { lab: "CS LEAD AT 15", l: "+8.9", lr: "1ST", r: "+6.2", rr: "2ND", win: "l", t: w(0, "cs") },
    { lab: "XP LEAD AT 15", l: "+269", lr: "1ST", r: "+257", rr: "3RD", win: "l", t: w(0, "xp") },
    { lab: "DEATHS BY 15", l: "0.44", lr: "1ST", r: "0.44", rr: "2ND", win: "both", t: w(0, "dies") },
    { lab: "KILLS BY 15", l: "0.69", lr: "18TH", r: "1.30", rr: "1ST", win: "r", t: w(0, "eighteenth") },
    { lab: "FARM DENIED", l: "1.3", lr: "6TH", r: "3.3", rr: "4TH", win: "r", t: w(0, "denies") },
  ];
  return (
    <AbsoluteFill>
      <Board title="THE LANING PHASE" sub="FIRST 15 MINUTES · 25 TOP MIDS IN THE MAJOR LEAGUES, 2023-26 · RANK IN BRACKETS" rows={rows} f={f} tIn={0}
        foot="FARM DENIED = HOW MANY CS BELOW HIS OWN NORMAL THE ENEMY MID WAS AT 15 · ORACLE'S ELIXIR, 150+ GAMES EACH"
        stamp={{ t: w(0, "out-farming"), text: "OUT-FARMS YOU. GIVES YOU NOTHING." }} />
      <Subs show={sub} ids={["LN1"]} texts={CLN.texts} clock={CLN} />
    </AbsoluteFill>
  );
};
const C2C = voClock9(["2c"]);
export const G97_2C_DUR = C2C.dur + 15;
export const LaneFinal: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const w = safe(C2C);
  const rows: Row[] = [
    { lab: "CS LEAD AT 15", l: "−2.0", r: "+2.0", win: "r", t: w(0, "two") },
    { lab: "XP LEAD AT 15", l: "−272", r: "+272", win: "r", t: w(0, "two") + 8 },
    { lab: "DEATHS BY 15", l: "0.75", r: "0.50", win: "r", t: w(0, "two") + 16 },
    { lab: "KILLS BY 15", l: "0.5", r: "0.5", win: "none", t: w(0, "two") + 24 },
    { lab: "FARM DENIED", l: "−1.1", r: "+6.1", win: "r", t: w(0, "six") },
  ];
  return (
    <AbsoluteFill>
      <Board title="WORLDS 2026 FINAL" sub="THE SAME NUMBERS, THE FOUR GAMES AGAINST KNIGHT" rows={rows} f={f} tIn={0}
        foot="−1.1 FARM DENIED = KNIGHT FARMED 1.1 CS MORE THAN HIS OWN NORMAL · ORACLE'S ELIXIR, 14 NOV 2026"
        stamp={{ t: w(0, "anyone"), text: "PLAYING LIKE ANYONE ELSE" }} />
      <Subs show={sub} ids={["2c"]} texts={C2C.texts} clock={C2C} />
    </AbsoluteFill>
  );
};

/* ===== [M2] selfish, the fair way (ay T247: a better measure than gold share). The same grouped-bar grammar as 9.5's M2
 * (REF: the 9.5 M2 grouped-bar layout; checked after the build against Jxmy eatF7QHwga4 g06 6:44, video-research/jxmy-graphs/videos/eatF7QHwga4/graphs/g06_vbar-compare_all-in-one-metrics/frames/f_06m44.25s.jpg: three groups of bars, one name per group. Gap: Jxmy puts the group name above and the value in the bar head): groups on x, WON solid gold,
 * EXPECTED outlined. New measure: Chovy's share of Gen.G's CS in the first 15 minutes (before the result can shape it),
 * whole games as the outcome. Data: DRAFT92-DATA section 5 (d92_5_selfish_vs_win.csv): thirds of 208 games, won 76.9% /
 * 77.4% / 68.8% vs Elo 72.6% / 71.8% / 69.6%; gold lead at 15 +1,252 / +994 / +294; with Elo and the 15-min state held,
 * no difference (CS share at 15: −0.6 points per step, −3.6 to +2.4). */
const CM = voClock9(["M2"]);
export const G97_M2_DUR = CM.dur + 15;
export const SelfishCS: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const w = safe(CM);
  const tG = Math.min(w(0, "split"), 20), tLess = w(0, "less"), tAhead = w(0, "ahead"), tAcc = w(0, "account"), tDiff = w(0, "difference");
  const Z = 820, S = 3.0, B = 120;
  const groups = [
    { n: "LEAST SELFISH", x: 330, won: 160, exp: 151, gold: "+1,252" },
    { n: "MIDDLE", x: 830, won: 161, exp: 149, gold: "+994" },
    { n: "MOST SELFISH", x: 1330, won: 143, exp: 145, gold: "+294" },
  ];
  return (
    <AbsoluteFill>
      <Concrete />
      <div style={{ position: "absolute", left: 120, top: 36, opacity: eo(f, 0, 8) }}>
        <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 72, color: JX.ink, lineHeight: 1 }}>DOES SELFISH CHOVY HELP GEN.G?</div>
        <div style={{ marginTop: 12, fontFamily: INTER, fontWeight: 800, fontSize: 26, color: JX.gold }}>624 GEN.G GAMES SINCE 2022 · SPLIT BY CHOVY'S SHARE OF THE TEAM'S CS IN THE FIRST 15 MIN</div>
      </div>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: eo(f, tG, 10) }}>
        {[0, 50, 100, 150].map((v) => (<g key={v}><line x1={250} x2={1740} y1={Z - v * S} y2={Z - v * S} stroke={v === 0 ? "#BFC3C9" : "rgba(255,255,255,0.1)"} strokeWidth={v === 0 ? 3 : 2} />
          <text x={230} y={Z - v * S + 9} textAnchor="end" fontFamily={INTER} fontWeight={700} fontSize={26} fill={JX.mute}>{v}</text></g>))}
        <text x={230} y={Z - 160 * S - 26} textAnchor="end" fontFamily={INTER} fontWeight={800} fontSize={22} fill={JX.mute}>WINS / 208</text>
      </svg>
      {groups.map((g, i) => {
        const a = io(f, tG + 10 + i * 6, 16), b = io(f, tG + 16 + i * 6, 16), less = i === 2 ? eo(f, tLess, 8) : 0;
        return (
          <div key={g.n} style={{ opacity: eo(f, tG + i * 5, 8) }}>
            <div style={{ position: "absolute", left: g.x, top: Z - g.won * S * a, width: B, height: g.won * S * a, background: JX.gold }} />
            <div style={{ position: "absolute", left: g.x - 30, width: B + 60, top: Z - g.won * S - 66, textAlign: "center", fontFamily: INTER, fontWeight: 900, fontSize: 50, color: JX.gold, opacity: a }}>{g.won}</div>
            <div style={{ position: "absolute", left: g.x + B + 16, top: Z - g.exp * S * b, width: B, height: g.exp * S * b, border: "5px solid #E6E8EA", boxSizing: "border-box" }} />
            <div style={{ position: "absolute", left: g.x + B - 14, width: B + 60, top: Z - g.exp * S - 66, textAlign: "center", fontFamily: INTER, fontWeight: 900, fontSize: 50, color: JX.ink, opacity: b }}>{g.exp}</div>
            <div style={{ position: "absolute", left: g.x - 20, width: B + 40, top: Z + 12, textAlign: "center", fontFamily: INTER, fontWeight: 800, fontSize: 20, color: JX.gold, opacity: a }}>WON</div>
            <div style={{ position: "absolute", left: g.x + B - 4, width: B + 40, top: Z + 12, textAlign: "center", fontFamily: INTER, fontWeight: 800, fontSize: 20, color: JX.ink, opacity: b }}>EXPECTED</div>
            <div style={{ position: "absolute", left: g.x - 100, width: 2 * B + 216, top: Z + 52, textAlign: "center", fontFamily: OSW, fontWeight: 700, fontSize: 40, color: i === 2 ? JX.ink : JX.mute }}>{g.n}</div>
            <div style={{ position: "absolute", left: g.x - 100, width: 2 * B + 216, top: Z + 104, textAlign: "center", fontFamily: INTER, fontWeight: 800, fontSize: 24, color: i === 2 ? JX.gold : JX.mute, opacity: eo(f, tAhead, 8) }}>GOLD LEAD AT 15: {g.gold}</div>
            {i === 2 && <div style={{ position: "absolute", left: g.x - 30, width: 2 * B + 120, top: Z - g.exp * S - 112, textAlign: "center", fontFamily: OSW, fontWeight: 700, fontSize: 34, color: JX.ink, opacity: less }}>A BIT LESS…</div>}
          </div>);
      })}
      <div style={{ position: "absolute", left: 1180, width: 640, top: 1000, textAlign: "center", fontFamily: INTER, fontWeight: 800, fontSize: 22, color: JX.mute, opacity: eo(f, tAcc, 8) }}>EXPECTED = FROM GEN.G'S STRENGTH (ELO)</div>
      <div style={{ position: "absolute", left: 460, width: 1000, top: 168, textAlign: "center", padding: "10px 0", border: `4px solid ${JX.ink}`, background: "#1B1D21", fontFamily: OSW, fontWeight: 700, fontSize: 42, letterSpacing: 2, color: JX.ink, opacity: eo(f, tDiff, 8) }}>SAME GAME STATE AT 15: NO CLEAR DIFFERENCE</div>
      <Subs show={sub} ids={["M2"]} texts={CM.texts} clock={CM} />
    </AbsoluteFill>
  );
};

/* ===== [LRF3] what flips a big game, every team first, then Los Ratones (ay T263). Same pill columns as 9.5's LRF3.
 * REF (open while building): Jxmy "Wins Contributed By MVP Candidates" (eatF7QHwga4 g08, 8:41), draft-v9/ref-rebuild-9.5/
 * refs/LRF3_ref_*.jpg: tall pill columns, the icon in a circle at the top, the big number under it, a thin left axis.
 * Phase 2 (on "Los Ratones are different") the columns re-grow to Los Ratones' counts as a share, accent moves to pick-off.
 * Data: models-v3/c27_big_game_flips.json (354 Worlds + MSI knockout games 2021-26, 100 comebacks from under 30%, 92 with a
 * flip: teamfight 24, pick-off 19, Baron 17, dragon 17, other 15) and c24 (Los Ratones: pick-off 11, dragon 8 (7 + elder 1),
 * teamfight 6, Baron 5, other 6; 36 flips of 37 comebacks). Shown as % of flips so the two sets compare. */
const C3 = voClock9(["LRF3"]);
export const G97_LRF3_DUR = C3.dur + 15;
const Swords: React.FC<{ s: number }> = ({ s }) => (
  <svg width={s} height={s} viewBox="0 0 24 24"><path d="M4 4 L14 14 M14 14 L12 16 M14 14 L16 12 M20 4 L10 14 M10 14 L12 16 M10 14 L8 12 M15 17 L19 21 M9 17 L5 21" fill="none" stroke="#E6E8EA" strokeWidth={2.2} strokeLinecap="round" /></svg>
);
const ic = (n: string) => staticFile(`icons-lol/${n}.png`);
const C3F = voClock9(["LRF3n", "W2"]);
export const G97_LRF3F_DUR = C3F.dur + 30;
export const FlipKindsBig: React.FC<{ sub?: boolean; nolec?: boolean; fin?: boolean }> = ({ sub = true, nolec = false, fin = false }) => {
  // 9.9 (ay V18/V20): Los Ratones outside the LEC (c24 rows not LEC: 31 flips; pick-off 10, dragon 7 + elder 1, teamfight 6, Baron 3, other 4)
  const LR = nolec ? [6 / 31, 10 / 31, 3 / 31, 8 / 31, 4 / 31] : [6 / 36, 11 / 36, 5 / 36, 8 / 36, 6 / 36];
  const f = useCurrentFrame();
  const C = fin ? C3F : C3;
  const w = safe(C);
  const tLos = w(0, "los"), tPick2 = w(0, "pick-off", 2);
  // final cut (ay W2): ay's Baron line after the breakdown; the Baron column lights, the rest dims
  const tW2 = fin ? w(1, "so") : 99999, tBar = fin ? w(1, "baron") : 99999;
  const ph = io(f, tLos, 20);
  const kinds = [
    { lab: "A TEAMFIGHT", big: 24 / 92, lr: LR[0], t: w(0, "teamfight"), icon: <div style={{ display: "flex" }}><Swords s={40} /><Swords s={40} /></div> },
    { lab: "A SINGLE PICK-OFF", big: 19 / 92, lr: LR[1], t: w(0, "pick-off"), icon: <Swords s={64} /> },
    { lab: "A BARON", big: 17 / 92, lr: LR[2], t: w(0, "baron"), icon: <Img src={ic("Baron_NashorSquare")} style={{ width: "100%", height: "100%", objectFit: "cover" }} /> },
    { lab: "A DRAGON FIGHT", big: 17 / 92, lr: LR[3], t: w(0, "dragon"), icon: <Img src={ic("Infernal_DrakeSquare")} style={{ width: "100%", height: "100%", objectFit: "cover" }} /> },
    { lab: "SOMETHING ELSE", big: 15 / 92, lr: LR[4], t: w(0, "dragon") + 8, icon: <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", width: "100%", height: "100%" }}>{["VoidgrubSquare", "Rift_HeraldSquare", "Tower_Structure", "Inhib_count_blue"].map((n) => <Img key={n} src={ic(n)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />)}</div> }, // 9.7 (ay N37): a mix of icons (grubs, herald, towers, inhibitors), not Atakhan
  ];
  const Y0 = 880, YS = 1500, BW = 170, X0 = 420, STEP = 260;
  const hiAt = (g: number) => g >= tBar - 4 ? 2 : g >= tPick2 - 4 ? 1 : g >= tLos ? -1 : 0;
  const hiIdx = hiAt(f);
  // 9.9 sweep (penguin pace: 12 s held still in 9.9): before "Los Ratones" the light walks the columns as they are named,
  // teamfight, then pick-off, then Baron and dragon together; the rest sit dimmed
  const tT = w(0, "teamfight"), tP = w(0, "pick-off"), tB = w(0, "baron");
  const walkAt = (i: number, g: number) => g >= tLos ? i === hiAt(g) : g >= tB ? i === 2 || i === 3 : g >= tP ? i === 1 : g >= tT ? i === 0 : true;
  const walk = (i: number) => walkAt(i, f);
  const dimAt = (i: number, g: number) => (g >= tT && g < tLos + 10 && !walkAt(i, g) ? 0.45 : g >= tBar - 4 && i !== 2 ? 0.45 : 1);
  // final polish (overnight 7 Dec, pop-in rule 6 Dec): in the final cut the light and the dimming ease over 6 frames
  // (MachineLoLing M7 9:19.5-9:19.75: the lit bar comes up over about a quarter second), not in one frame
  const ease6 = (fn: (g: number) => number) => fin ? [0, 1, 2, 3, 4, 5].reduce((a, k) => a + fn(f - k), 0) / 6 : fn(f);
  const dimW = (i: number) => ease6((g) => dimAt(i, g));
  const hiAmt = (i: number) => ease6((g) => (g < tLos ? g >= tT && walkAt(i, g) : i === hiAt(g)) ? 1 : 0);
  return (
    <AbsoluteFill>
      <Concrete />
      <div style={{ position: "absolute", left: 0, width: 1920, top: 34, textAlign: "center", opacity: eo(f, 0, 8) }}>
        <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 70, color: JX.ink, lineHeight: 1 }}>WHAT FLIPS A BIG GAME?</div>
        <div style={{ position: "relative", height: 44, marginTop: 14 }}>
          {/* 9.7 (ay N34/N37): short labels only; the Los Ratones logo sits small in the label, never on the chart */}
          <div style={{ position: "absolute", inset: 0, fontFamily: OSW, fontWeight: 700, fontSize: 40, letterSpacing: 2, color: JX.mute, opacity: 1 - ph }}>EVERY TEAM</div>
          <div style={{ position: "absolute", inset: 0, display: "flex", justifyContent: "center", alignItems: "center", gap: 14, fontFamily: OSW, fontWeight: 700, fontSize: 40, letterSpacing: 2, color: JX.gold, opacity: ph }}>
            <Img src={staticFile("logos/Los_Ratones.png")} style={{ width: 44, height: 44, objectFit: "contain", filter: "invert(1)" }} />LOS RATONES</div>
        </div>
      </div>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: eo(f, 6, 8) }}>
        <line x1={X0 - 90} x2={X0 - 90} y1={Y0} y2={Y0 - 0.35 * YS} stroke="rgba(255,255,255,0.3)" strokeWidth={2} />
        {[0, 10, 20, 30].map((v) => <text key={v} x={X0 - 106} y={Y0 - (v / 100) * YS + 7} textAnchor="end" fontFamily={INTER} fontWeight={700} fontSize={20} fill={JX.mute}>{v}%</text>)}
        <text x={X0 - 160} y={Y0 - 0.17 * YS} textAnchor="middle" fontFamily={INTER} fontWeight={800} fontSize={20} fill={JX.mute} transform={`rotate(-90 ${X0 - 160} ${Y0 - 0.17 * YS})`}>SHARE OF FLIPS</text>
      </svg>
      {kinds.map((k, i) => {
        const x = X0 + i * STEP, grow = io(f, Math.min(k.t, 10 + i * 4), 16), v = k.big + (k.lr - k.big) * ph;
        const hTop = Math.max(BW, v * YS), h = hTop * grow, hi = f < tLos ? f >= tT && walk(i) : i === hiIdx;
        return (<div key={k.lab} style={{ opacity: dimW(i) }}>
          <div style={{ position: "absolute", left: x, top: Y0 - h, width: BW, height: h, borderRadius: `${BW / 2}px ${BW / 2}px 0 0`, background: fin ? "#6E747B" : hi ? JX.gold : "#6E747B" }} />
          {fin && <div style={{ position: "absolute", left: x, top: Y0 - h, width: BW, height: h, borderRadius: `${BW / 2}px ${BW / 2}px 0 0`, background: JX.gold, opacity: hiAmt(i) }} />}
          <div style={{ position: "absolute", left: x + (BW - 118) / 2, top: Y0 - h + 26, width: 118, height: 118, borderRadius: 59, overflow: "hidden", background: "#15171B", border: `4px solid ${hi ? "#FFF3D0" : "#BFC3C9"}`, display: "flex", alignItems: "center", justifyContent: "center", opacity: grow }}>{k.icon}</div>
          {/* 9.8 (ay P19): a column too short for icon + number (Los Ratones' 14% Baron) shows its number on top instead;
              the two places cross-fade while the columns re-grow, so nothing slides over the icon */}
          {(() => { const s = Math.min(1, Math.max(0, (hTop - 206) / 24)), o = eo(f, Math.min(k.t, 10 + i * 4) + 8, 6);
            return [[Y0 - h + 156, s, hi ? "#1B1D21" : JX.ink], [Y0 - h - 72, 1 - s, hi ? JX.gold : JX.ink]].map(([top, so, col], j) =>
              <div key={j} style={{ position: "absolute", left: x, width: BW, top: top as number, textAlign: "center", opacity: o * (so as number) }}>
                <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 60, lineHeight: 1, color: col as string }}>{Math.round(v * 100)}%</div></div>); })()}
          <div style={{ position: "absolute", left: x - 45, width: BW + 90, top: Y0 + 18, textAlign: "center", fontFamily: INTER, fontWeight: 800, fontSize: 24, color: hi ? JX.gold : JX.ink, opacity: eo(f, 10 + i * 4, 6) }}>{k.lab}</div>
        </div>);
      })}
      <Subs show={sub} ids={fin ? ["LRF3n", "W2"] : ["LRF3"]} texts={C.texts} clock={C} />
    </AbsoluteFill>
  );
};

/* ===== [D2n] surprise picks: only the 2-month rule on screen (ay T258: "talk about how the 2 months of no pick has the
 * biggest edge. Don't show the other months"), then a real big-game example (ay asked; Zeus's Mundo does not qualify:
 * Mundo had been played inside 2 months).
 * REF (open while building): Jxmy "Top Offensive Teams" (NKrTSqZXOI8 g04, 4:47), draft-v9/ref-rebuild-9.5/refs/D2n_ref_*.jpg
 * (the yellow column that matters, dashed grid, rotated italic axis name), and for the example card Jxmy callout cards
 * (jxmy-graphs/style-sheets/callout-cards_p1.jpg: a photo tile with two short lines beside it).
 * Data: d92_9_surprise_same_league.json old_rule_any_league_60_with_team_fix, big games +6.4 (309 games); Viper's Vel'Koz,
 * MSI 2026 bracket round 1 BLG vs T1 game 3 (BLG won; Vel'Koz's last major-league pick about 3 years before, Oracle's Elixir);
 * the same series' game 5 had Xun's Kindred (147 days), BLG won 3-2. */
const CD = voClock9(["D2n"]);
export const G97_D2N_DUR = CD.dur + 15;
export const SurpriseTwo: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const w = safe(CD);
  const tDef = w(0, "counted"), tSix = w(0, "six"), tDec = w(0, "decent"), tN = w(0, "three"), tV = w(0, "viper's"), tWon = w(0, "won", 2);
  const Y0 = 860, YS = 60, X0 = 760, BW = 260;
  const ex = io(f, tV - 4, 16);
  const h = 6.4 * YS * io(f, tSix, 14);
  return (
    <AbsoluteFill>
      <Concrete />
      <BoxTitle t="SURPRISE PICKS IN BIG GAMES" sub="WINS ABOVE ELO PER 100 GAMES · 2017-2026" o={eo(f, 0, 8)} cx={960} y={30} />
      <div style={{ position: "absolute", left: 160, top: 190, width: 1600, textAlign: "center", opacity: eo(f, tDef, 8), fontFamily: OSW, fontWeight: 700, fontSize: 40, color: JX.ink }}>
        SURPRISE = <span style={{ color: JX.gold }}>NO MAJOR LEAGUE</span> HAD PLAYED THAT CHAMPION IN THE LAST <span style={{ color: JX.gold }}>2 MONTHS</span></div>
      <div style={{ position: "absolute", inset: 0, transform: `translateX(${-360 * ex}px)` }}>
        <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
          <g opacity={eo(f, Math.min(tDef, 20), 8)}>
            {[0, 2, 4, 6, 8].map((v) => <text key={v} x={X0 - 70} y={Y0 - v * YS + 7} textAnchor="end" fontFamily={INTER} fontWeight={700} fontSize={22} fill={JX.mute}>{v ? `+${v}` : 0}</text>)}
            {[2, 4, 6, 8].map((v) => <line key={v} x1={X0 - 50} x2={X0 + BW + 120} y1={Y0 - v * YS} y2={Y0 - v * YS} stroke="rgba(255,255,255,0.22)" strokeWidth={2} strokeDasharray="8 8" />)}
            <line x1={X0 - 50} x2={X0 + BW + 120} y1={Y0} y2={Y0} stroke="#BFC3C9" strokeWidth={2} />
            <text x={X0 - 140} y={Y0 - 4 * YS} textAnchor="middle" fontFamily={INTER} fontStyle="italic" fontWeight={800} fontSize={26} fill={JX.ink} transform={`rotate(-90 ${X0 - 140} ${Y0 - 4 * YS})`}>WINS ABOVE ELO / 100</text>
            <text x={X0 + BW / 2} y={Y0 + 44} textAnchor="middle" fontFamily={INTER} fontWeight={800} fontSize={28} fill={JX.gold}>NOT PLAYED IN 2 MONTHS</text>
            <text x={X0 + BW / 2} y={Y0 + 82} textAnchor="middle" fontFamily={INTER} fontWeight={700} fontSize={22} fill={JX.mute} opacity={eo(f, tN, 8)}>309 GAMES</text>
          </g>
          <rect x={X0} y={Y0 - h} width={BW} height={h} fill="#F2D23A" opacity={eo(f, tSix, 6)} />
          <text x={X0 + BW / 2} y={Y0 - h - 20} textAnchor="middle" fontFamily={INTER} fontWeight={900} fontSize={64} fill="#F2D23A" opacity={eo(f, tSix + 6, 6)}>+6.4</text>
        </svg>
        <div style={{ position: "absolute", left: X0 + BW + 40, top: Y0 - 6.4 * YS - 40, width: 360, transform: "rotate(-8deg)", transformOrigin: "0 100%", fontFamily: INTER, fontWeight: 800, fontSize: 30, color: JX.ink, opacity: eo(f, tDec, 8) }}>A DECENT EDGE</div>
      </div>
      {/* the example card */}
      <div style={{ position: "absolute", left: 1060, top: 330, width: 760, height: 470, background: "#1B1D21", border: "3px solid rgba(255,255,255,0.25)", opacity: ex, transform: `translateX(${(1 - ex) * 200}px)` }}>
        <div style={{ position: "absolute", left: 30, top: 30, width: 200, height: 200, border: `5px solid ${JX.gold}`, boxSizing: "border-box", overflow: "hidden" }}>
          <Img src={ic("VelKozSquare")} style={{ width: "100%", height: "100%", objectFit: "cover" }} /></div>
        <div style={{ position: "absolute", left: 260, top: 34, fontFamily: OSW, fontWeight: 700, fontSize: 64, color: JX.ink, lineHeight: 1 }}>VIPER'S VEL'KOZ</div>
        <div style={{ position: "absolute", left: 260, top: 118, fontFamily: INTER, fontWeight: 800, fontSize: 26, color: JX.mute }}>MSI 2026 · BLG vs T1 · GAME 3</div>
        <div style={{ position: "absolute", left: 260, top: 166, fontFamily: INTER, fontWeight: 800, fontSize: 26, color: JX.gold }}>NOT PLAYED IN A MAJOR LEAGUE FOR ~3 YEARS</div>
        <div style={{ position: "absolute", left: 30, top: 270, width: 700, display: "flex", alignItems: "center", gap: 20, opacity: eo(f, tWon, 8) }}>
          <Face x={70} y={70} r={60} col={BLG} src="viper.png" />
          <div style={{ position: "absolute", left: 160, top: 20, fontFamily: OSW, fontWeight: 700, fontSize: 76, color: CHECK }}>BLG WON</div></div>
      </div>
      <Subs show={sub} ids={["D2n"]} texts={CD.texts} clock={CD} />
    </AbsoluteFill>
  );
};

/* ===== [C4s] the study behind "just having fun" (ay T262). Paper card in the same grammar as LAB-29's Jordet card
 * (REF, open while building: Jxmy E-F0qcmdWRA x03 1:27, video-research/sources-quotes/refs/jxmy-E-F0-x03-1m27.0-paper-title.jpg + x02 0:46.5 landed-highlight.jpg: a citation page, then a push in on the key line while a marker sweeps it), then three task
 * tiles with CALM / EXCITED. Source: Brooks, A. W. (2014). Get excited: Reappraising pre-performance anxiety as excitement.
 * Journal of Experimental Psychology: General, 143(3), 1144-1158 (Harvard Business School). Tasks: karaoke, public speaking,
 * maths; saying "I am excited" beat "I am calm" / "I am anxious" / nothing. */
const CS = voClock9(["C4s"]);
export const G97_C4S_DUR = CS.dur + 15;
export const StudyCard: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const w = safe(CS);
  const tH = w(0, "harvard"), tK = w(0, "karaoke"), tSp = w(0, "speech"), tM = w(0, "maths"), tEx = w(0, "excited", 2), tN = w(0, "nerves"), tFun = w(0, "fun");
  const up = io(f, Math.min(tH, 10), 16), out = io(f, tK - 4, 14);
  const sweep = interpolate(f, [tH + 10, tH + 34], [0, 100], clamp);
  const SERIF = "Liberation Serif, Georgia, Times New Roman, serif", SANS = "Liberation Sans, Arial, Helvetica, sans-serif";
  const tasks: [string, number][] = [["KARAOKE", tK], ["A SPEECH", tSp], ["A MATHS TEST", tM]];
  return (
    <AbsoluteFill style={{ background: "#0E1013" }}>
      <div style={{ position: "absolute", left: 360, top: 250, width: 1200, height: 560, background: "#FFFFFF", opacity: up * (1 - out), transform: `translateY(${(1 - up) * 200 - out * 120}px)` }}>
        <div style={{ position: "absolute", left: 90, right: 90, top: 80, fontFamily: SANS, fontSize: 26, color: "#6B6B66" }}>Journal of Experimental Psychology: General, 2014</div>
        <div style={{ position: "absolute", left: 90, right: 90, top: 140, fontFamily: SERIF, fontWeight: 700, fontSize: 60, lineHeight: 1.18, color: "#151515" }}>
          <span style={{ backgroundImage: `linear-gradient(90deg, ${JX.gold} ${sweep}%, transparent ${sweep}%)`, padding: "0 4px" }}>Get excited:</span> reappraising pre-performance anxiety as excitement</div>
        <div style={{ position: "absolute", left: 90, right: 90, top: 400, fontFamily: SERIF, fontStyle: "italic", fontSize: 36, color: "#33332F" }}>Alison Wood Brooks · Harvard Business School</div>
      </div>
      <div style={{ position: "absolute", left: 0, width: 1920, top: 60, textAlign: "center", fontFamily: OSW, fontWeight: 700, fontSize: 64, color: JX.ink, opacity: out }}>"I AM CALM" vs "I AM EXCITED"</div>
      {tasks.map(([lab, t], i) => {
        const x = 200 + i * 540, o = eo(f, t, 8), ex = eo(f, tEx, 10);
        return (
          <div key={lab} style={{ position: "absolute", left: x, top: 220, width: 440, height: 560, border: "3px solid rgba(255,255,255,0.25)", background: "#16181C", opacity: o * out, transform: `scale(${pop(f, t)})` }}>
            <div style={{ position: "absolute", left: 0, width: 440, top: 30, textAlign: "center", fontFamily: OSW, fontWeight: 700, fontSize: 52, color: JX.ink }}>{lab}</div>
            {[["CALM", 0.55, "#6E747B"], ["EXCITED", 1, JX.gold]].map(([n, v, c], k) => (
              <div key={n as string} style={{ position: "absolute", left: 90 + k * 150, bottom: 70, width: 110, height: 320 * (v as number) * (k === 1 ? ex : 1), background: c as string }}>
                <div style={{ position: "absolute", left: -20, width: 150, bottom: -50, textAlign: "center", fontFamily: INTER, fontWeight: 800, fontSize: 22, color: k ? JX.gold : JX.mute }}>{n}</div></div>))}
          </div>);
      })}
      <div style={{ position: "absolute", left: 0, width: 1920, top: 850, textAlign: "center", fontFamily: INTER, fontWeight: 800, fontSize: 24, color: JX.mute, opacity: out * eo(f, tEx, 8) }}>BARS SHOW WHO DID BETTER, NOT SIZE · BROOKS 2014</div>
      <div style={{ position: "absolute", left: 360, width: 1200, top: 900, textAlign: "center", padding: "10px 0", background: JX.gold, color: "#16181C", fontFamily: OSW, fontWeight: 700, fontSize: 46, letterSpacing: 2, opacity: eo(f, tN, 8) }}>
        {f >= tFun ? "BIG GAME = SOMETHING FUN, NOT SOMETHING SCARY" : "NERVES AND EXCITEMENT FEEL THE SAME"}</div>
      <Subs show={sub} ids={["C4s"]} texts={CS.texts} clock={CS} />
    </AbsoluteFill>
  );
};

/* ===== [53w] staying vs switching (ay T260: "what would be similar to staying or holding your stock, and what would be
 * changing it"). Kahneman & Tversky (1982): Paul kept his shares in A and would have made $1,200 by switching; George
 * switched from B to A and would have made $1,200 by staying. Same loss, but 92% said George feels worse.
 * REF (open while building): Jxmy "The Greatest MVP Race of Our Time" (GPH4nK5sQ-8 g13, 11:04-11:18,
 * video-research/jxmy-graphs/videos/GPH4nK5sQ-8/graphs/g13_.../frames): the two sides at the screen edges, a huge
 * two-line word for each in its colour, one thin scale in the middle with a dot per side.
 * Ours: left STAYED (a stock line that holds, then dips), right SWITCHED (an arrow from one stock to another, then the same
 * dip), the same −$1,200 under both, then the middle scale "WHO FEELS WORSE?" with 92% on the switcher. Then the League
 * mapping: STAYED = COMFORT PICK, SWITCHED = SOMETHING NEW. */
const CR = voClock9(["53w"]);
export const G97_53W_DUR = CR.dur + 15;
export const StayOrSwitch: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const w = safe(CR);
  const tInv = w(0, "investors"), tStuck = w(0, "stuck"), tSw = w(0, "switched"), tWorse = w(0, "worse"), tComf = w(0, "comfort", 2), tNew = w(0, "new"), tReg = w(0, "regret");
  const map = eo(f, tComf, 10);
  const Stock: React.FC<{ x: number; t: number; switched: boolean }> = ({ x, t, switched }) => {
    const d = io(f, t, 30);
    const pts = [[0, 120], [60, 100], [120, 112], [180, 80], [240, 96], [300, 150], [360, 210]];
    const k = Math.max(1, Math.round(d * (pts.length - 1)));
    const path = pts.slice(0, k + 1).map(([a, b], i) => `${i ? "L" : "M"} ${x + a} ${420 + b}`).join(" ");
    return (<g>
      <rect x={x - 30} y={380} width={420} height={300} fill="none" stroke="rgba(255,255,255,0.2)" strokeWidth={2} />
      {switched && <g opacity={eo(f, t - 10, 8)}><text x={x} y={370} fontFamily={INTER} fontWeight={800} fontSize={26} fill={JX.mute}>STOCK B</text>
        <path d={`M ${x + 120} 362 L ${x + 220} 362`} stroke={JX.ink} strokeWidth={4} /><path d="M 0 -8 L 14 0 L 0 8 Z" fill={JX.ink} transform={`translate(${x + 220} 362)`} />
        <text x={x + 240} y={370} fontFamily={INTER} fontWeight={800} fontSize={26} fill={JX.ink}>STOCK A</text></g>}
      {!switched && <text x={x} y={370} fontFamily={INTER} fontWeight={800} fontSize={26} fill={JX.mute} opacity={eo(f, t - 10, 8)}>KEPT STOCK A</text>}
      <path d={path} fill="none" stroke={JX.red} strokeWidth={6} strokeLinejoin="round" />
      <text x={x + 180} y={740} textAnchor="middle" fontFamily={INTER} fontWeight={900} fontSize={56} fill={JX.red} opacity={eo(f, t + 30, 8)}>−$1,200</text>
    </g>);
  };
  const regretL = 8, regretR = 92, sc = io(f, tWorse, 16);
  return (
    <AbsoluteFill>
      <Concrete />
      <div style={{ position: "absolute", left: 90, top: 60, fontFamily: OSW, fontWeight: 700, fontSize: 110, lineHeight: 0.95, color: "#BFC3C9", opacity: eo(f, tStuck, 8) }}>
        {map > 0.5 ? <>COMFORT<br />PICK</> : <>STAYED<br />PUT</>}</div>
      <div style={{ position: "absolute", right: 90, top: 60, textAlign: "right", fontFamily: OSW, fontWeight: 700, fontSize: 110, lineHeight: 0.95, color: JX.gold, opacity: eo(f, tSw, 8) }}>
        {map > 0.5 ? <>SOMETHING<br />NEW</> : <>SWITCHED</>}</div>
      <div style={{ position: "absolute", left: 0, width: 1920, top: 300, textAlign: "center", fontFamily: INTER, fontWeight: 800, fontSize: 26, color: JX.mute, opacity: eo(f, Math.min(tInv, 12), 8) }}>KAHNEMAN & TVERSKY, 1982 · TWO INVESTORS, THE SAME LOSS</div>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        <g opacity={eo(f, tStuck - 6, 8)}><Stock x={180} t={tStuck} switched={false} /></g>
        <g opacity={eo(f, tSw - 6, 8)}><Stock x={1380} t={tSw} switched /></g>
        {/* the middle scale */}
        <g opacity={sc}>
          <line x1={960} x2={960} y1={420} y2={880} stroke="#BFC3C9" strokeWidth={3} />
          <text x={960} y={400} textAnchor="middle" fontFamily={OSW} fontWeight={700} fontSize={40} fill={JX.ink}>WHO FEELS WORSE?</text>
          <circle cx={960} cy={880 - (regretL / 100) * 440} r={16} fill="#BFC3C9" />
          <text x={940} y={880 - (regretL / 100) * 440 + 12} textAnchor="end" fontFamily={INTER} fontWeight={900} fontSize={40} fill="#BFC3C9">{regretL}%</text>
          <circle cx={960} cy={880 - (regretR / 100) * 440 * sc} r={20} fill={JX.gold} />
          <text x={986} y={880 - (regretR / 100) * 440 * sc + 16} fontFamily={INTER} fontWeight={900} fontSize={64} fill={JX.gold}>{Math.round(regretR * sc)}%</text>
        </g>
      </svg>
      <div style={{ position: "absolute", left: 460, width: 1000, top: 960, textAlign: "center", fontFamily: OSW, fontWeight: 700, fontSize: 44, color: JX.ink, opacity: eo(f, tReg, 8) }}>
        {f >= tNew ? "A LOSS ON SOMETHING NEW FEELS LIKE YOUR FAULT" : ""}</div>
      <Subs show={sub} ids={["53w"]} texts={CR.texts} clock={CR} />
    </AbsoluteFill>
  );
};

/** League's mid-lane icon (two corner brackets + the diagonal lane), drawn in SVG; 9.8 (ay P12: no empty circle for AVERAGE MID) */
const MidIcon: React.FC<{ x: number; y: number; s: number; col: string }> = ({ x, y, s, col }) => (
  <svg width={s} height={s} viewBox="0 0 34 34" style={{ position: "absolute", left: x - s / 2, top: y - s / 2 }}>
    <path d="M2 2 H22 L18 6 H6 V18 L2 22 Z" fill={col} fillOpacity={0.55} />
    <path d="M32 32 H12 L16 28 H28 V16 L32 12 Z" fill={col} fillOpacity={0.55} />
    <path d="M27 2 H32 V7 L7 32 H2 V27 Z" fill={col} />
  </svg>
);

/* ===== [8n] his drop vs his teammates' drop: Chovy, Faker and the average mid only (ay T246: "just him and like 2 other
 * players max", while "show the difference": the average of all 15 mids is the second comparison).
 * REF (open while building): Jxmy eatF7QHwga4 g09 paired bars per player (the player's bar in the accent, the comparison
 * outlined, value at the bar end), the same grammar as 9.5's 8n, three big rows instead of fifteen small ones.
 * Data: d92_3_mids_gap_lost_as_fav_min5.csv (n >= 8): Chovy 0.49 vs 0.30, Faker 0.18 vs 0.15, average of the 15 mids 0.32 vs
 * 0.30; Chovy's gap is the biggest of the 15. */
const C8N = voClock9(["8n"]);
export const G97_8N_DUR = C8N.dur + 15;
export const DropThree: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const w = safe(C8N);
  const tFur = w(0, "furthest"), tFk = w(0, "faker"), tAll = w(0, "twenty"), tHint = w(0, "hint");
  const rows: [string, string | null, number, number, number, string][] = [
    ["CHOVY", "chovy.png", 0.49, 0.30, Math.min(tFur, 20), JX.gold],
    ["FAKER", "faker.png", 0.18, 0.15, tFk, "#E6E8EA"],
    ["AVERAGE MID", null, 0.32, 0.30, tFk + 14, "#9AA0A8"],
  ];
  const X0 = 560, S = 1500;
  return (
    <AbsoluteFill>
      <Concrete />
      <BoxTitle t="HIS DROP vs HIS TEAMMATES' DROP" sub="BEST OF FIVES LOST AS THE FAVOURITE · HOW FAR BELOW HIS OWN NORMAL" o={eo(f, 0, 8)} cx={960} y={30} />
      <div style={{ position: "absolute", left: X0, top: 220, display: "flex", gap: 40, fontFamily: INTER, fontWeight: 800, fontSize: 26, color: JX.ink, opacity: eo(f, 4, 8) }}>
        <span style={{ display: "flex", alignItems: "center", gap: 12 }}><span style={{ width: 44, height: 20, background: "#C9CDD2", display: "inline-block" }} />HIS DROP</span>
        <span style={{ display: "flex", alignItems: "center", gap: 12 }}><span style={{ width: 44, height: 20, border: "3px solid #E6E8EA", boxSizing: "border-box", display: "inline-block" }} />TEAMMATES' DROP</span>
      </div>
      {rows.map(([n, img, own, mates, t, col], i) => {
        const y = 320 + i * 200, g = io(f, t, 16), gap = own - mates;
        // 9.9 sweep (penguin pace: 12 s held still here in 9.9): Chovy's row builds on the method words, his own drop on
        // "dropped", his teammates' on "teammates", the gap on "furthest"
        const gO = i === 0 ? io(f, Math.min(w(0, "dropped"), tFur, 12), 16) : g, gM = i === 0 ? io(f, Math.min(w(0, "teammates"), tFur), 16) : g;
        const tGap = i === 0 ? tFur : t + 14;
        return (
          <div key={n} style={{ opacity: eo(f, t, 8) }}>
            {img ? <Face x={X0 - 330} y={y + 60} r={58} col={col} src={img} /> : <MidIcon x={X0 - 330} y={y + 60} s={96} col={col} />}
            <div style={{ position: "absolute", left: X0 - 250, width: 230, top: y + 34, fontFamily: OSW, fontWeight: 700, fontSize: n.length > 6 ? 38 : 48, color: col, lineHeight: 1 }}>{n}</div>
            <div style={{ position: "absolute", left: X0, top: y + 10, width: own * S * gO, height: 48, background: i === 0 ? JX.gold : "#C9CDD2" }} />
            <div style={{ position: "absolute", left: X0, top: y + 66, width: mates * S * gM, height: 44, border: "4px solid #E6E8EA", boxSizing: "border-box" }} />
            <div style={{ position: "absolute", left: X0 + own * S * gO + 16, top: y + 10, fontFamily: INTER, fontWeight: 900, fontSize: 40, color: col, opacity: gO }}>{own.toFixed(2)}</div>
            <div style={{ position: "absolute", left: X0 + mates * S * gM + 16, top: y + 66, fontFamily: INTER, fontWeight: 800, fontSize: 34, color: JX.mute, opacity: gM }}>{mates.toFixed(2)}</div>
            <div style={{ position: "absolute", left: 1520, width: 360, top: y + 36, fontFamily: OSW, fontWeight: 700, fontSize: 40, color: i === 0 ? JX.gold : JX.ink, opacity: eo(f, tGap, 8) }}>{gap < 0.025 ? "ABOUT THE SAME" : `+${gap.toFixed(2)} MORE`}</div>
          </div>);
      })}
      <div style={{ position: "absolute", left: 120, width: 760, top: 920, fontFamily: INTER, fontWeight: 800, fontSize: 24, color: JX.gold, opacity: eo(f, tFur + 10, 8) }}>BIGGEST GAP OF ALL 15 MIDS WITH 8+ OF THESE LOSSES</div>
      {/* 9.7 (ay N21): the "all 21 of his losses" box removed, only best of fives lost as favourite matter */ void tAll}
      <div style={{ position: "absolute", left: 1000, width: 820, top: 960, textAlign: "center", fontFamily: INTER, fontWeight: 800, fontSize: 26, color: JX.mute, opacity: eo(f, tHint, 8) }}>10 SERIES: A HINT, NOT PROOF</div>
      <Subs show={sub} ids={["8n"]} texts={C8N.texts} clock={C8N} />
    </AbsoluteFill>
  );
};
