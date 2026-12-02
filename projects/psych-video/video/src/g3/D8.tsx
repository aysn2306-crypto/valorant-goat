// Draft 7 graphics (2 Dec 2026). Timing: src/data/vo_d7.json (psych-video/draft-v7 lines-draft7.json + vo/timing.csv).
// Data: psych-video/analysis/models-v2 (REPORT-2.md). Every graphic names the Jxmy frame folder it copies.
import React from "react";
import { AbsoluteFill, Easing, Img, Loop, OffthreadVideo, interpolate, staticFile, useCurrentFrame } from "remotion";
import { QuoteOverFootage } from "./D7";
import { JX, OSW, INTER } from "./jx";
import { Subs, clamp, voClock7, voClock8 } from "./lk";
import CBALL from "../data/comeback_mids.json";
import SPIRAL from "../data/spiral_mids.json";

const SANS = "Liberation Sans, Arial, Helvetica, sans-serif";
const OSWF = "Oswald";
const GOLD = "#E2AE3A", TAN = "#D7A77A", BAR = "#D9D9D6", MUTE = "#9BA3AE";
/** The Jxmy title box (jx.tsx JTitle), laid out in flow so it can be centred */
const CTitle: React.FC<{ title: string; sub?: string; size?: number }> = ({ title, sub, size = 62 }) => (
  <div style={{ background: JX.box, padding: "10px 40px 14px", textAlign: "center", boxShadow: "0 0 0 1px rgba(0,0,0,0.3)" }}>
    <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: size, letterSpacing: 3, color: JX.dark, lineHeight: 1.05, whiteSpace: "nowrap" }}>{title}</div>
    {sub && <div style={{ display: "inline-block", marginTop: 8, background: JX.dark, color: JX.ink, fontFamily: INTER, fontWeight: 800, fontSize: 17, letterSpacing: 1, padding: "6px 22px", borderRadius: 30, whiteSpace: "nowrap" }}>{sub}</div>}
  </div>
);
const Centre: React.FC<{ top: number; o?: number; children: React.ReactNode }> = ({ top, o = 1, children }) => (
  <div style={{ position: "absolute", left: 0, width: 1920, top, display: "flex", justifyContent: "center", opacity: o }}>{children}</div>
);
const eo = (f: number, a: number, n: number) => interpolate(f, [a, a + n], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
const io = (f: number, a: number, n: number) => interpolate(f, [a, a + n], [0, 1], { ...clamp, easing: Easing.inOut(Easing.cubic) });

/* ================================== [8n] comebacks when behind, then lane claw-back ==================================
 * Ref: Jxmy "Luka Doncic Is The Worst Defender In NBA History" (Rlyp8PLqFS0) g02 hbar-ranking all-players-worst-to-best-
 * camera-climb, 0:34-1:35 (video-research/jxmy-graphs/videos/Rlyp8PLqFS0/graphs/g02_.../strip_p01-p06):
 * [F 0:35.00] grey title box with a dark pill subtitle on black; [F 0:36.00-0:37.75] the camera climbs, the title drops out
 * of the bottom while the bottom (worst) end of a tall bar list comes down from the top; [F 0:38-1:22] the climb goes on up
 * the list, light grey bars, the named players' bars in tan; [F 1:22-1:30] the leader's bar in gold at the very top;
 * [F 1:30-1:33] pull back to the whole list. Data: models-v2 n6_graph_comeback_rate_key_mids.csv (behind_any, 27 mids),
 * n1b_lane_spiral_mids.csv (all_spiral_vs_other_mids, the 23 with numbers). */
const nm = (s: string) => s.replace(/\s*\(.*\)$/, "");
const C8N = voClock7(["8n"]);
export const L8N_DUR = C8N.dur + 24;
export const ComebackRate: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = C8N;
  const rows = (CBALL as { p: string; w: number; ex: number }[]).slice().sort((a, b) => b.w - a.w || a.p.localeCompare(b.p));
  const N = rows.length, PY = 58, TOPY = 0, W0 = 640, SC = 2000; // bar px per 1.0 win rate
  const listH = N * PY;
  // camera: title card, then climb from the worst row up to the top three
  const climbA = wa(0, "behind"), climbB = wa(0, "forty") - 4;
  const enter = io(f, climbA - 24, 24), climb = io(f, climbA, climbB - climbA);
  const viewTop = 200; // screen y of the list's top once the climb ends
  const startY = 1080 + 40 - listH; // list bottom just above the frame bottom at the start of the climb
  const listY = interpolate(climb, [0, 1], [startY, viewTop]) + (1 - enter) * -listH;
  const titleY = interpolate(enter, [0, 1], [430, 430 + 900]);
  const lit = (p: string) => (p === "Chovy" && f >= wa(0, "forty") ? GOLD : (p === "Faker" && f >= wa(0, "faker")) || (p === "Caps" && f >= wa(0, "caps")) ? TAN : BAR);
  const tick = eo(f, wa(0, "model"), 10);
  // [8n] "claws": cut to the lane claw-back list (same grammar, whole list in view)
  const sw = f >= wa(0, "claws") - 2;
  if (sw) return <ClawBack f={f - (wa(0, "claws") - 2)} sub={sub} />;
  return (
    <AbsoluteFill style={{ background: "#050505" }}>
      <Centre top={titleY}><CTitle title="MID LANERS RANKED BY COMEBACKS" sub="WIN RATE WHEN BEHIND AT 15 MINUTES" /></Centre>
      {enter > 0 && (
        <div style={{ position: "absolute", left: 0, top: listY, width: 1920, height: listH }}>
          <div style={{ position: "absolute", left: W0 - 2, top: TOPY - 6, width: 2, height: listH + 6, background: "#BFBFBF" }} />
          {rows.map((r, i) => {
            const y = TOPY + i * PY, c = lit(r.p), on = c !== BAR;
            return (
              <React.Fragment key={r.p}>
                <div style={{ position: "absolute", left: W0 - 340, width: 316, top: y + 6, textAlign: "right", fontFamily: SANS, fontWeight: on ? 700 : 400, fontSize: 32, color: on ? c : "#CFCFCF" }}>{r.p}</div>
                <div style={{ position: "absolute", left: W0, top: y + 8, width: r.w * SC, height: PY - 16, background: c, borderRadius: "0 4px 4px 0" }} />
                <div style={{ position: "absolute", left: W0 + Math.max(r.w, r.ex * tick) * SC + 14, top: y + 4, fontFamily: SANS, fontSize: 32, fontWeight: on ? 700 : 400, color: on ? c : "#CFCFCF" }}>{Math.round(r.w * 100)}%</div>
                <div style={{ position: "absolute", left: W0 + r.ex * SC - 2, top: y + 1, width: 4, height: PY - 2, background: "#5E8FD6", opacity: tick }} />
              </React.Fragment>
            );
          })}
        </div>
      )}
      {enter > 0.99 && (
        <Centre top={50} o={eo(f, climbB - 10, 12)}><CTitle title="WIN RATE WHEN BEHIND AT 15" size={52} /></Centre>
      )}
      <div style={{ position: "absolute", right: 110, top: 150, fontFamily: SANS, fontStyle: "italic", fontSize: 26, color: "#5E8FD6", opacity: tick }}>| WHAT OUR MODEL EXPECTS</div>
      <Subs show={sub} ids={["8n"]} texts={C8N.texts} clock={C8N} />
    </AbsoluteFill>
  );
};

const ClawBack: React.FC<{ f: number; sub: boolean }> = ({ f, sub }) => {
  const rows = (SPIRAL as { p: string; v: number }[]).slice().sort((a, b) => b.v - a.v);
  const PY = 34, Y0 = 200, Z = 960, SC = 2.2;
  return (
    <AbsoluteFill style={{ background: "#050505" }}>
      <Centre top={40}><CTitle title="LANE GOLD WON BACK WHEN BEHIND" sub="FROM 10 TO 15 MINUTES, COMPARED WITH OTHER MIDS" size={52} /></Centre>
      <div style={{ position: "absolute", left: Z - 1, top: Y0 - 6, width: 2, height: rows.length * PY + 6, background: "#BFBFBF" }} />
      {rows.map((r, i) => {
        const t = eo(f, 4 + i * 1.2, 14), y = Y0 + i * PY, on = r.p === "Chovy", c = on ? GOLD : BAR, w = Math.abs(r.v) * SC * t;
        const pos = r.v >= 0;
        return (
          <React.Fragment key={r.p}>
            <div style={{ position: "absolute", left: pos ? Z : Z - w, top: y + 5, width: w, height: PY - 10, background: c, borderRadius: pos ? "0 4px 4px 0" : "4px 0 0 4px" }} />
            <div style={{ position: "absolute", ...(pos ? { right: 1920 - Z + 14 } : { left: Z + 14 }), top: y + 3, fontFamily: SANS, fontSize: 22, fontWeight: on ? 700 : 400, color: on ? GOLD : "#CFCFCF", opacity: t, whiteSpace: "nowrap" }}>{r.p}</div>
            <div style={{ position: "absolute", ...(pos ? { left: Z + w + 12 } : { right: 1920 - (Z - w) + 12 }), top: y + 3, fontFamily: SANS, fontSize: 22, fontWeight: on ? 700 : 400, color: on ? GOLD : "#9A9A9A", opacity: t, whiteSpace: "nowrap" }}>{pos ? "+" : "−"}{Math.abs(r.v)}</div>
          </React.Fragment>
        );
      })}
      <Subs show={sub} ids={["8n"]} texts={C8N.texts} clock={C8N} />
    </AbsoluteFill>
  );
};

/* ================================== [8gh] who holds up in big games, then Chovy's drop split ==================================
 * Beat 1 ref: Jxmy "Luka Doncic Is The Worst Defender In NBA History" (Rlyp8PLqFS0) g07 diverging-bars impact-on-team-defense-
 * build, 7:41-8:00 (video-research/jxmy-graphs/videos/Rlyp8PLqFS0/graphs/g07_.../strip_p01-p02): [F 7:42.50] dark grey
 * ground with faint dotted grid lines and a grey title box with a pill subtitle; [F 7:42.75-7:46.25] one zero axis, the good
 * bars (green) come in one row at a time from the top, each shorter than the last, a small round face at the bar's end;
 * [F 7:46.25-7:49.00] then the bad bars (red) on the other side, each longer than the last, so the rows make a staircase.
 * About 0.25 to 0.5 s per row [F]. Data: models-v2 n2b_who_lane_gold.csv, players with 200+ big games, the top six and
 * bottom six by the shrunk number (Elyoya, Hans Sama and Razork have no labelled face, so they get none).
 * Beat 2 ref: Jxmy "This MVP Race Makes No Sense" (eatF7QHwga4) g08 vbar-compare wins-contributed, 8:30-8:40: tall pill
 * bars with the Jxmy fade, the number in the bar head, who it is at the bar's base. Here the bars hang down from zero
 * (they are drops). Data: n2c_chovy_faker_team_vs_personal.csv, Chovy 2022-2026: -104 = team -87 + own -18. */
const WH = [
  { p: "Inspired", v: 100, img: "inspired.png" }, { p: "Faker", v: 79, img: "faker.png" }, { p: "Zeus", v: 76, img: "zeus.png" },
  { p: "Oner", v: 74, img: "oner.png" }, { p: "Gumayusi", v: 69, img: "gumayusi.png" }, { p: "Elyoya", v: 51 },
  { p: "Viper", v: -65, img: "viper.png" }, { p: "Peanut", v: -71, img: "peanut.png" }, { p: "Hans Sama", v: -76 },
  { p: "Razork", v: -80 }, { p: "Jankos", v: -87, img: "jankos.png" }, { p: "Perkz", v: -88, img: "perkz.png" },
];
const C8GH = voClock7(["8gh"]);
export const L8GH_D7 = C8GH.dur + 24;
const GREEN = "#3E9B57", RED = "#B83A45";
type Clk = ReturnType<typeof voClock7>;
// draft 8 ([8gh] council F2): the voice names Perkz and Jankos, and the Chovy split is cued on "whole team" and "him"
export const WhoHolds: React.FC<{ sub?: boolean; C?: Clk; bad?: string[]; cues?: { team: [string, number]; own: [string, number] } }> = ({ sub = true, C = C8GH, bad = ["Perkz", "Peanut"], cues = { team: ["whole", 1], own: ["own", 2] } }) => {
  const f = useCurrentFrame();
  const { wa } = C;
  const split = wa(0, "chovy") - 4;
  const head = eo(f, 0, 10);
  const r0 = wa(0, "compared"), Z = 960, PY = 60, Y0 = 250, SC = 4.2;
  // Faker on "Faker", then Inspired and Oner join him on "few stars" (also clearly above zero), then Perkz and Peanut
  const hiF = f >= wa(0, "faker"), hiS = f >= wa(0, "few"), hiP = f >= wa(0, "perkz");
  const focus = (p: string) => (!hiF ? 1 : hiP ? (bad.includes(p) ? 1 : 0.35) : p === "Faker" || (hiS && (p === "Inspired" || p === "Oner")) ? 1 : 0.35);
  if (f >= split) return <ChovySplit f={f - split} sub={sub} C={C} cues={cues} />;
  return (
    <AbsoluteFill style={{ background: "#1B1D1C" }}>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        {[-100, -50, 50, 100].map((v) => <line key={v} x1={Z + v * SC} x2={Z + v * SC} y1={Y0 - 20} y2={Y0 + WH.length * PY + 10} stroke="#5A5D5B" strokeWidth={1.5} strokeDasharray="2 8" />)}
        <line x1={Z} x2={Z} y1={Y0 - 30} y2={Y0 + WH.length * PY + 20} stroke="#9A9D9B" strokeWidth={2} />
        {[-100, -50, 0, 50, 100].map((v) => <text key={v} x={Z + v * SC} y={Y0 - 38} textAnchor="middle" fontFamily={SANS} fontSize={18} fill="#9A9D9B">{v > 0 ? `+${v}` : v}</text>)}
      </svg>
      <Centre top={40} o={head}><CTitle title="BIG GAMES VS THEIR NORMAL GAMES" sub="LANE GOLD AT 15 MINUTES" size={52} /></Centre>
      {WH.map((r, i) => {
        const t = eo(f, r0 + i * 9, 12), y = Y0 + i * PY, w = Math.abs(r.v) * SC * t, pos = r.v > 0, col = pos ? GREEN : RED;
        if (t <= 0) return null;
        const fx = pos ? Z + w : Z - w;
        return (
          <div key={r.p} style={{ position: "absolute", inset: 0, opacity: focus(r.p) }}>
            <div style={{ position: "absolute", left: pos ? Z + 1 : Z - w - 1, top: y + 10, width: w, height: PY - 20, background: col }} />
            <div style={{ position: "absolute", ...(pos ? { right: 1920 - Z + 16 } : { left: Z + 16 }), top: y + 13, fontFamily: SANS, fontSize: 26, color: "#E8E8E6", whiteSpace: "nowrap", opacity: t }}>{r.p}</div>
            {r.img && <div style={{ position: "absolute", left: fx - 24, top: y + 6, width: 48, height: 48, borderRadius: "50%", overflow: "hidden", background: "#2A2D2C", border: `3px solid ${col}`, boxSizing: "border-box", opacity: t }}>
              <Img src={staticFile(`players/${r.img}`)} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: "50% 20%" }} />
            </div>}
            <div style={{ position: "absolute", ...(pos ? { left: fx + (r.img ? 34 : 12) } : { right: 1920 - fx + (r.img ? 34 : 12) }), top: y + 13, fontFamily: SANS, fontWeight: 700, fontSize: 26, color: col === GREEN ? "#7FD196" : "#E57A84", opacity: t }}>{pos ? "+" : "−"}{Math.abs(Math.round(r.v * t))}</div>
          </div>
        );
      })}
      <Subs show={sub} ids={["8gh"]} texts={C.texts} clock={C} />
    </AbsoluteFill>
  );
};

const C8GH8 = voClock8(["8gh"]);
export const L8GH_D8 = C8GH8.dur + 24;
export const WhoHolds8: React.FC<{ sub?: boolean }> = ({ sub = true }) => <WhoHolds sub={sub} C={C8GH8} bad={["Perkz", "Jankos"]} cues={{ team: ["whole", 2], own: ["him", 1] }} />;

const ChovySplit: React.FC<{ f: number; sub: boolean; C: Clk; cues: { team: [string, number]; own: [string, number] } }> = ({ f, sub, C, cues }) => {
  const { wa } = C, off = wa(0, "chovy") - 4;
  const at = (w: string, n = 1) => wa(0, w, n) - off;
  const B = [
    { t: "CHOVY AT GEN.G", v: -104, col: GOLD, at: 4, img: "chovy.png" },
    { t: "GEN.G AS A TEAM", v: -87, col: "#9DA3AA", at: at(...cues.team), logo: "logos/GenG.png" },
    { t: "HIS OWN PART", v: -18, col: GOLD, at: at(...cues.own) },
  ];
  const Z = 330, SC = 5.2, BW = 150;
  return (
    <AbsoluteFill style={{ background: "#1B1D1C" }}>
      <Centre top={40}><CTitle title="CHOVY'S DROP IN BIG GAMES" sub="LANE GOLD AT 15 MINUTES, 2022 TO 2026" size={52} /></Centre>
      <div style={{ position: "absolute", left: 420, width: 1080, top: Z - 1, height: 3, background: "#9A9D9B" }} />
      {B.map((b, i) => {
        const t = eo(f, b.at, 18), x = 560 + i * 330, h = Math.abs(b.v) * SC * t;
        if (t <= 0) return null;
        return (
          <React.Fragment key={b.t}>
            <div style={{ position: "absolute", left: x, top: Z + 2, width: BW, height: h, borderRadius: `0 0 ${BW / 2}px ${BW / 2}px`,
              background: `linear-gradient(0deg, ${b.col} 0%, ${b.col}d0 35%, ${b.col}40 80%, ${b.col}10 100%)` }} />
            <div style={{ position: "absolute", left: x - 40, width: BW + 80, textAlign: "center", top: Z + h - 66, fontFamily: OSWF, fontWeight: 700, fontSize: 48, color: "#16181C", opacity: h > 120 ? t : 0 }}>{Math.round(b.v * t)}</div>
            {h <= 120 && <div style={{ position: "absolute", left: x - 40, width: BW + 80, textAlign: "center", top: Z + h + 10, fontFamily: OSWF, fontWeight: 700, fontSize: 48, color: b.col, opacity: t }}>{Math.round(b.v * t)}</div>}
            <div style={{ position: "absolute", left: x - 70, width: BW + 140, textAlign: "center", top: Z - 150, opacity: t }}>
              {b.img && <div style={{ margin: "0 auto", width: 86, height: 86, borderRadius: "50%", overflow: "hidden", border: `4px solid ${b.col}`, boxSizing: "border-box" }}>
                <Img src={staticFile(`players/${b.img}`)} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: "50% 20%" }} /></div>}
              {b.logo && <Img src={staticFile(b.logo)} style={{ display: "block", margin: "0 auto", width: 86, height: 86, objectFit: "contain" }} />}
              {!b.img && !b.logo && <div style={{ height: 86 }} />}
              <div style={{ marginTop: 10, fontFamily: SANS, fontWeight: 700, fontSize: 24, color: "#E8E8E6", whiteSpace: "nowrap" }}>{b.t}</div>
            </div>
          </React.Fragment>
        );
      })}
      <div style={{ position: "absolute", left: 560 + 330 - 95, top: Z - 110, fontFamily: OSWF, fontSize: 64, color: "#9A9D9B", opacity: eo(f, at(...cues.team), 10) }}>=</div>
      <div style={{ position: "absolute", left: 560 + 660 - 95, top: Z - 110, fontFamily: OSWF, fontSize: 64, color: "#9A9D9B", opacity: eo(f, at(...cues.own), 10) }}>+</div>
      <Subs show={sub} ids={["8gh"]} texts={C.texts} clock={C} />
    </AbsoluteFill>
  );
};

/* ================================== [46b] Simpson's paradox: looks like vs same player ==================================
 * Ref: Jxmy "This MVP Race Makes No Sense" (eatF7QHwga4) g06 vbar-compare all-in-one-metrics, 6:31-6:42 (video-research/
 * jxmy-graphs/videos/eatF7QHwga4/graphs/g06_.../strip_p01): [F 6:31.75] grey title box top centre on a dark ground, groups
 * split by faint dotted vertical lines, a header over each group; [F 6:32.00-6:33.75] the groups fill one after another,
 * tall pill bars with the Jxmy fade side by side in each group, a few frames apart, the value in the bar head. Here bars
 * can go below zero, so a zero line runs across. Data: models-v2 n4_graph_comfort_vs_new_looks_vs_fair.csv (late picks,
 * first-time minus comfort, win %): normal -2.5 / +0.9, important -3.7 / +4.9. */
const C46B = voClock7(["46b"]);
export const L46B_DUR = C46B.dur + 24;
export const SimpsonBars: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = C46B;
  const head = eo(f, 0, 10), aLooks = 6, aSame = wa(0, "himself"), aHi = wa(0, "five");
  const Z = 640, SC = 52, BW = 150;
  const LOOK = "#7D848C", SAME = "#E6E4DE";
  const G = [
    { t: "NORMAL GAMES", cx: 660, b: [{ v: -2.5, s: 0 }, { v: 0.9, s: 1 }] },
    { t: "IMPORTANT GAMES", cx: 1260, b: [{ v: -3.7, s: 0 }, { v: 4.9, s: 1 }] },
  ];
  return (
    <AbsoluteFill style={{ background: "#141617" }}>
      <Centre top={36} o={head}><CTitle title="FIRST-TIME PICKS VS COMFORT PICKS" sub="LATE IN THE DRAFT, HOW MUCH MORE OFTEN THEY WIN" size={52} /></Centre>
      <div style={{ position: "absolute", left: 960 - 1, top: 230, width: 2, height: 760, backgroundImage: "linear-gradient(#4A4E52 50%, transparent 50%)", backgroundSize: "2px 12px", opacity: head }} />
      <div style={{ position: "absolute", left: 330, width: 1260, top: Z - 1, height: 2, background: "#8E949A", opacity: head }} />
      <div style={{ position: "absolute", left: 300, top: Z - 14, fontFamily: SANS, fontSize: 20, color: "#8E949A", opacity: head, textAlign: "right", width: 0, direction: "rtl" }}>0</div>
      {G.map((g, gi) => (
        <React.Fragment key={g.t}>
          <div style={{ position: "absolute", left: g.cx - 300, width: 600, top: 236, textAlign: "center", fontFamily: OSWF, fontWeight: 700, fontSize: 44, letterSpacing: 2, color: gi === 1 && f >= aHi ? GOLD : "#E6E4DE", opacity: head }}>{g.t}</div>
          {g.b.map((b, bi) => {
            const start = (b.s ? aSame : aLooks) + gi * 6;
            const t = eo(f, start, 16), h = Math.abs(b.v) * SC * t, up = b.v > 0;
            if (t <= 0) return null;
            const col = gi === 1 && b.s === 1 && f >= aHi ? GOLD : b.s ? SAME : LOOK;
            const x = g.cx - BW - 15 + bi * (BW + 30), r = BW / 2;
            const grad = `linear-gradient(${up ? "180deg" : "0deg"}, ${col} 0%, ${col}d0 35%, ${col}55 80%, ${col}18 100%)`;
            return (
              <React.Fragment key={bi}>
                <div style={{ position: "absolute", left: x, top: up ? Z - h : Z + 1, width: BW, height: h, borderRadius: up ? `${r}px ${r}px 0 0` : `0 0 ${r}px ${r}px`, background: grad }} />
                <div style={{ position: "absolute", left: x - 30, width: BW + 60, textAlign: "center", top: up ? Z - h - 64 : Z + h + 8, fontFamily: OSWF, fontWeight: 700, fontSize: 48, color: col, opacity: t }}>{b.v > 0 ? "+" : "−"}{Math.abs(b.v * t).toFixed(1)}%</div>
              </React.Fragment>
            );
          })}
        </React.Fragment>
      ))}
      <div style={{ position: "absolute", left: 330, top: 960, display: "flex", gap: 60, fontFamily: SANS, fontSize: 26, color: "#C9CDD2", opacity: head }}>
        <span><span style={{ display: "inline-block", width: 22, height: 22, borderRadius: 11, background: LOOK, marginRight: 12, verticalAlign: -3 }} />DIFFERENT PLAYERS (HOW IT LOOKS)</span>
        <span style={{ opacity: eo(f, aSame, 10) }}><span style={{ display: "inline-block", width: 22, height: 22, borderRadius: 11, background: SAME, marginRight: 12, verticalAlign: -3 }} />EACH PRO VS HIMSELF, SAME MONTH</span>
      </div>
      <Subs show={sub} ids={["46b"]} texts={C46B.texts} clock={C46B} />
    </AbsoluteFill>
  );
};

/* ================================== [47] first timer's lane vs his own normal (ay draft 6 note 31: simpler, no faces) ==================================
 * Ref: Jxmy "The Greatest MVP Race of Our Time" (GPH4nK5sQ-8) g06 dot-plot crafted-epm-plus-minus, 4:51-5:19
 * (video-research/jxmy-graphs/videos/GPH4nK5sQ-8/graphs/g06_dot-plot_crafted-epm-plus-minus-swarm/, style sheet
 * dot-plot_p1 frame 04m58.00): heavy white caps title centred at the top, faint horizontal grid lines, two round markers
 * almost level with each other, each with its value beside it; the closeness is the point. Colours by ay's note: first
 * time orange, his normal (comfort) blue. Data: models-v2 REPORT-2 N4 "Lane, within player": all picks, within player-year,
 * first time -29 gold at 15 vs his own normal (range -52 to -7; the range stays off screen). */
const C47 = voClock7(["47"]);
export const L47_D7 = C47.dur + 24;
export const LaneDots: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = C47;
  const head = eo(f, 0, 10), aFirst = wa(0, "first"), aNorm = wa(0, "normal"), aGap = wa(0, "basically");
  const ORANGE = "#E8833A", BLUE = "#4C8DDB";
  const Y = (v: number) => 560 - v * 2.4, CX = 960;
  const grid = [-150, -100, -50, 0, 50, 100];
  const dot = (v: number, col: string, a: number, lab: string, dx: number) => {
    const t = eo(f, a, 12);
    return t <= 0 ? null : (
      <React.Fragment>
        <div style={{ position: "absolute", left: CX + dx - 26, top: Y(v * t) - 26, width: 52, height: 52, borderRadius: 26, background: col, border: "4px solid #F2F2EE", boxSizing: "border-box", transform: `scale(${0.6 + 0.4 * t})` }} />
        <div style={{ position: "absolute", left: CX + dx + (dx > 0 ? 46 : -446), width: 400, textAlign: dx > 0 ? "left" : "right", top: Y(v * t) - 22, fontFamily: SANS, fontWeight: 700, fontSize: 34, color: "#F2F2EE", opacity: t, whiteSpace: "nowrap" }}>
          {lab} <span style={{ color: col }}>{v === 0 ? "0" : `${v > 0 ? "+" : "−"}${Math.abs(v)}`}</span>
        </div>
      </React.Fragment>
    );
  };
  const g = eo(f, aGap, 12);
  return (
    <AbsoluteFill style={{ background: "#1C1B19" }}>
      <div style={{ position: "absolute", left: 0, width: 1920, top: 70, textAlign: "center", fontFamily: OSWF, fontWeight: 700, fontSize: 76, letterSpacing: 1, color: "#F2F2EE", opacity: head }}>FIRST-TIME PICKS IN LANE</div>
      <div style={{ position: "absolute", left: 0, width: 1920, top: 178, textAlign: "center", fontFamily: SANS, fontSize: 26, color: "#A9A79F", opacity: head }}>GOLD AT 15 MINUTES, COMPARED WITH THE SAME PLAYER'S NORMAL</div>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: head }}>
        {grid.map((v) => (
          <React.Fragment key={v}>
            <line x1={560} x2={1360} y1={Y(v)} y2={Y(v)} stroke={v === 0 ? "#6C6A64" : "#3A3934"} strokeWidth={v === 0 ? 2 : 1.5} />
            <text x={540} y={Y(v) + 7} textAnchor="end" fontFamily={SANS} fontSize={20} fill="#8E8C85">{v > 0 ? `+${v}` : v}</text>
          </React.Fragment>
        ))}
      </svg>
      {dot(-29, ORANGE, aFirst, "FIRST TIME", -70)}
      {dot(0, BLUE, aNorm, "HIS NORMAL", 70)}
      {g > 0 && (
        <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: g }}>
          <line x1={CX} x2={CX} y1={Y(0) + 4} y2={Y(-29) - 4} stroke="#F2F2EE" strokeWidth={3} />
          <line x1={CX - 14} x2={CX + 14} y1={Y(0)} y2={Y(0)} stroke="#F2F2EE" strokeWidth={3} />
          <line x1={CX - 14} x2={CX + 14} y1={Y(-29)} y2={Y(-29)} stroke="#F2F2EE" strokeWidth={3} />
        </svg>
      )}
      <div style={{ position: "absolute", left: CX - 200, width: 400, textAlign: "center", top: Y(-29) + 60, fontFamily: OSWF, fontWeight: 700, fontSize: 44, color: "#F2F2EE", opacity: g }}>ABOUT 30 GOLD</div>
      <Subs show={sub} ids={["47"]} texts={C47.texts} clock={C47} />
    </AbsoluteFill>
  );
};

/* ================================== [48b] high-spread vs blind-safe champions, early vs late ==================================
 * Ref: Jxmy "NBA Myths We All Believed Were True" (E-F0qcmdWRA) g03 hbar-ranking odds-table-bars-camera-climb, 4:25-4:37
 * (video-research/jxmy-graphs/videos/E-F0qcmdWRA/graphs/g03_.../strip_p01-p02): plain black, a narrow table down the left
 * (a small label, the number, then a thin white bar from one baseline), the question it answers written top right in
 * plain white lowercase sans, and the camera moving down the table so new rows come up from the bottom [F 4:31-4:36].
 * Our rows can go below zero, so the bars run either way from one baseline. Data: models-v2 n4_graph_spread_early_vs_late.csv
 * (lane gold at 15 vs the lane model): high spread early -47, late -11; low spread (blind-safe) early +5, late -35. */
const C48B = voClock7(["48b"]);
export const L48B_D7 = C48B.dur + 24;
export const SpreadTable: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = C48B;
  const head = eo(f, 0, 10);
  const R = [
    { g: "HIGH SPREAD", t: "PICKED EARLY", v: -47, at: wa(0, "backs") },
    { g: "HIGH SPREAD", t: "PICKED LATE", v: -11, at: wa(0, "late") },
    { g: "BLIND-SAFE", t: "PICKED EARLY", v: 5, at: wa(0, "safe") },
    { g: "BLIND-SAFE", t: "PICKED LATE", v: -35, at: wa(0, "early") },
  ];
  const PY = 150, Z = 760, SC = 5;
  // camera: the table starts low and moves up as the blind-safe rows come in (rows rise from the bottom, as in the ref)
  const cam = io(f, R[2].at - 14, 20);
  const top0 = 440 - cam * 260;
  const q2 = f >= R[2].at - 6;
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <div style={{ position: "absolute", left: 1130, top: 150, width: 640, fontFamily: SANS, fontSize: 40, lineHeight: 1.3, color: "#F2F2EE", opacity: head }}>
        {q2 ? "champions that are safe to blind pick, picked early vs late" : "champions that are only good in the right matchup, picked early vs late"}
        <div style={{ marginTop: 24, fontSize: 24, color: "#9A9A9A" }}>lane gold at 15 minutes, vs what the lane usually gives</div>
      </div>
      <div style={{ position: "absolute", left: 0, top: top0, width: 1100, height: 900 }}>
        <div style={{ position: "absolute", left: Z - 1, top: -20, width: 2, height: R.length * PY + 40 - 20, background: "#BDBDBD", opacity: eo(f, R[0].at - 6, 8) }} />
        {R.map((r, i) => {
          const t = eo(f, r.at, 14), y = i * PY + (i >= 2 ? 40 : 0), w = Math.abs(r.v) * SC * t, pos = r.v >= 0;
          if (t <= 0) return null;
          const lit = (i === 1 && f >= R[1].at) || (i === 2 && f >= R[2].at);
          return (
            <div key={i} style={{ position: "absolute", left: 0, top: y, width: 1100, opacity: t }}>
              {(i === 0 || i === 2) && <div style={{ position: "absolute", left: 140, top: -46, fontFamily: OSWF, fontWeight: 700, fontSize: 34, letterSpacing: 2, color: "#F2F2EE" }}>{r.g}</div>}
              <div style={{ position: "absolute", left: 140, top: 10, fontFamily: SANS, fontSize: 30, color: "#BDBDBD" }}>{r.t}</div>
              <div style={{ position: "absolute", left: pos ? Z : Z - w, top: 8, width: w, height: 40, background: lit ? GOLD : "#F2F2EE" }} />
              <div style={{ position: "absolute", ...(pos ? { left: Z + w + 14 } : { right: 1100 - (Z - w) + 14 }), top: 10, fontFamily: SANS, fontWeight: 700, fontSize: 30, color: lit ? GOLD : "#F2F2EE" }}>{pos ? "+" : "−"}{Math.abs(Math.round(r.v * t))}</div>
            </div>
          );
        })}
      </div>
      <Subs show={sub} ids={["48b"]} texts={C48B.texts} clock={C48B} />
    </AbsoluteFill>
  );
};

/* ================================== [11] [22] [29] study citations (no saved page for these papers) ==================================
 * Ref: the same source-page grammar as L08m/L10 (D7 PageHighlight), Jxmy "NBA Myths We All Believed Were True" (E-F0qcmdWRA)
 * x02 web-article highlight, 0:44-0:52: a white page on screen, the camera pushes in on one line while a green marker
 * sweeps across it left to right, a soft grey vignette at the edges [F 0:47.00]. We have no page for these papers, so the
 * sheet is a plain citation (journal, year, title, authors) in our own layout, not a copy of the journal's page. The marked
 * line is a verbatim sentence from the paper's abstract or text where we have one (Beilock, Jordet: script/SOURCES-DRAFT6.md
 * rows 11, 29); for Beres we only have the abstract summary, so that line has no quote marks. */
type Cite = { journal: string; title: string; authors: string; key: string; quoted: boolean };
const CITES: Record<string, Cite> = {
  "11": { journal: "Journal of Experimental Psychology: Applied, 2002", title: "When paying attention becomes counterproductive: impact of divided versus skill-focused attention on novice and experienced performance of sensorimotor skills",
    authors: "Sian L. Beilock, Thomas H. Carr, Clare MacMahon, Janet L. Starkes", key: "When using their dominant right foot, experts again performed better in the dual-task condition", quoted: true },
  "22": { journal: "Proceedings of the ACM on Human-Computer Interaction (CHI PLAY), 2021", title: "Under Pressure: Exploring Choke and Clutch in Competitive Video Games",
    authors: "Nicole A. Beres, Madison Klarkowski, Regan L. Mandryk", key: "Choking was linked to reinvestment, obsessive passion and public self-consciousness", quoted: false },
  "29": { journal: "Journal of Sport & Exercise Psychology, 2008", title: "Avoidance motivation and choking under pressure in soccer penalty shootouts",
    authors: "Geir Jordet, Esther Hartman", key: "36 penalty shootouts and 359 kicks from 291 players", quoted: true },
};
const SERIF = "Liberation Serif, Georgia, Times New Roman, serif";
const CitationPage: React.FC<{ id: string; markAt: number; sub: boolean }> = ({ id, markAt, sub }) => {
  const f = useCurrentFrame();
  const C = voClock7([id]);
  const c = CITES[id];
  // camera: whole sheet, then a push in on the key line as the marker sweeps [F E-F0qcmdWRA x02 0:46-0:48]
  const push = io(f, markAt - 10, 24);
  const s = 1 + 0.32 * push, cy = 540 + 150 * push;
  const sweep = interpolate(f, [markAt, markAt + 22], [0, 100], clamp);
  return (
    <AbsoluteFill style={{ background: "#CFCFCB", overflow: "hidden" }}>
      <div style={{ position: "absolute", inset: 0, transformOrigin: "0 0", transform: `translate(${960 - 960 * s}px, ${540 - cy * s}px) scale(${s})` }}>
        <div style={{ position: "absolute", left: 360, top: 70, width: 1200, height: 1100, background: "#FFFFFF", boxShadow: "0 0 0 1px #BDBDB8" }}>
          <div style={{ position: "absolute", left: 90, right: 90, top: 80, fontFamily: SANS, fontSize: 24, color: "#6B6B66", letterSpacing: 0.5 }}>{c.journal}</div>
          <div style={{ position: "absolute", left: 90, right: 90, top: 140, fontFamily: SERIF, fontWeight: 700, fontSize: 50, lineHeight: 1.18, color: "#151515" }}>{c.title}</div>
          <div style={{ position: "absolute", left: 90, right: 90, top: 470, fontFamily: SERIF, fontStyle: "italic", fontSize: 30, color: "#33332F" }}>{c.authors}</div>
          <div style={{ position: "absolute", left: 90, right: 90, top: 545, height: 2, background: "#D5D5D0" }} />
          <div style={{ position: "absolute", left: 90, right: 90, top: 600, fontFamily: SERIF, fontSize: 40, lineHeight: 1.45, color: "#1E1E1C" }}>
            <span style={{ backgroundImage: `linear-gradient(90deg, ${"#5FE07E"} ${sweep}%, transparent ${sweep}%)`, boxDecorationBreak: "clone", WebkitBoxDecorationBreak: "clone", padding: "2px 4px", mixBlendMode: "multiply" }}>
              {c.quoted ? `“${c.key}”` : c.key}
            </span>
          </div>
        </div>
      </div>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 75% 70% at 50% 50%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.45) 100%)" }} />
      <Subs show={sub} ids={[id]} texts={C.texts} clock={C} />
    </AbsoluteFill>
  );
};
const C11 = voClock7(["11"]), C22 = voClock7(["22"]), C29 = voClock7(["29"]);
export const L11_D7 = C11.dur + 15, L22_D7 = C22.dur + 15, L29_D7 = C29.dur + 15;
export const CiteBeilock: React.FC<{ sub?: boolean }> = ({ sub = true }) => <CitationPage id="11" markAt={C11.wa(0, "good")} sub={sub} />;
export const CiteBeres: React.FC<{ sub?: boolean }> = ({ sub = true }) => <CitationPage id="22" markAt={C22.wa(0, "turn")} sub={sub} />;
export const CiteJordet: React.FC<{ sub?: boolean }> = ({ sub = true }) => <CitationPage id="29" markAt={C29.wa(0, "split")} sub={sub} />;

/* ================================== [15] knight callback, his own words over his stream (ay draft 7 n4) ==================================
 * Ref: Jxmy "The NBA Needs To Fix This Problem" (3hZ6Su5PVnI) x02 quote-subtitles-over-footage, 3:01-3:11 (D7
 * QuoteOverFootage): the speaker's footage full frame, one quoted phrase at a time in heavy wide white type a little below
 * the middle, hard cuts, each held while it is said. Footage: K1 (ppqWeJPdT78, knight's stream, third-party upload),
 * 81.5-92.5 s from the cloud proxy (psych-video/footage/proxy/K1, 960x540; the 1080p original is on ay's PC). His phone
 * stream is pushed in 2.2x so the uploader's burned-in subtitles sit below the frame; the sides stay black as in the stream. Words: the uploader's English, transcripts/knight-teach-chovy.md [82] and [91]. */
const C15 = voClock7(["15"]);
export const L15_D7 = C15.dur + 15;
export const KnightCallback: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const { wa } = C15;
  const S = 2.2, CY = 300;
  const tf = `translate(${960 - 960 * S}px, ${540 - CY * S}px) scale(${S})`;
  const bg = (
    <AbsoluteFill style={{ background: "#000", overflow: "hidden" }}>
      <div style={{ position: "absolute", inset: 0, transformOrigin: "0 0", transform: tf }}>
        <OffthreadVideo src={staticFile("footage/k1_815_925.mp4")} muted style={{ position: "absolute", left: 0, top: 0, width: 1920, height: 1080 }} />
      </div>
    </AbsoluteFill>
  );
  const lines = [
    { text: "his muscle memory forced him to roam", from: wa(0, "muscle") - 2, to: wa(0, "help") - 1 },
    { text: "and help mid", from: wa(0, "help") - 1, to: wa(0, "you") - 1 },
    { text: "You can't do that in pro play", from: wa(0, "you") - 1, to: wa(0, "here") + 8 },
  ];
  return (
    <AbsoluteFill>
      <QuoteOverFootage bg={bg} lines={lines} dim={0.2} />
      <Subs show={sub} ids={["15"]} texts={C15.texts} clock={C15} />
    </AbsoluteFill>
  );
};

/* ================================== [4] the suspects (ay draft 6 note 10: fresh, never the League cards) ==================================
 * Ref: Jxmy "Are NBA Players Getting Too Good At Basketball?" (NKrTSqZXOI8) g02 text-explainer how-to-win-a-game-options,
 * 2:04-2:23 (video-research/jxmy-graphs/videos/NKrTSqZXOI8/graphs/g02_.../strip_p01-p02): a flat light grey paper ground,
 * a small dark heading in caps with a colon, centred near the top [F 2:04]; a second line types on letter by letter under
 * it [F 2:06.25-2:07.00]; the view then pulls back and up [F 2:13.25-2:14.00] and options come in one at a time, each a
 * small "OPTION N" label over a footage box with a dark border and a short caption under it [F 2:14-2:19]. Here six
 * options on the six words of the line, with our own b-roll (public/footage, already in the cut list) and a champion grid. */
const C4 = voClock7(["4"]);
export const L4_D7 = C4.dur + 20;
const MONO = "Liberation Mono, Courier New, monospace";
export const Suspects: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = C4;
  const O = [
    { t: "THE PLAYER HIMSELF", at: wa(0, "himself"), v: "footage/48_chovy_closeup_mvp_film.mp4" },
    { t: "THE PRESSURE OF THE STAGE", at: wa(0, "pressure"), v: "footage/10_broll_blg_on_stage_crowd.mp4" },
    { t: "BEING THE FAVOURITE", at: wa(0, "weight"), v: "footage/28_chovy_back_gen_screens.mp4" },
    { t: "PEAKING AT THE WRONG TIME", at: wa(0, "peaking"), v: "footage/05_broll_stage_trophy_pregame4.mp4" },
    { t: "MOMENTUM", at: wa(0, "momentum"), v: "footage/45_worlds2024_final_g5_t1_vs_blg.mp4" },
    { t: "THE CHAMPION YOU LOCK IN", at: wa(0, "champion"), v: "" },
  ];
  const line = "SIX SUSPECTS.";
  const typed = Math.floor(interpolate(f, [4, 4 + line.length * 1.2], [0, line.length], clamp));
  // camera: close on the heading, then pull back and up as the first option comes in [F 2:13.25-2:14.00, about 0.75 s]
  const pull = io(f, O[0].at - 16, 22);
  const s = 1.7 - 0.7 * pull, cy = 250 + 290 * pull;
  const champs = ["Azir", "Ahri", "Sylas", "Orianna", "Taliyah", "Akali", "Yone", "Corki", "LeBlanc", "Viktor", "Syndra", "Galio", "Ryze", "Zoe", "Cassiopeia", "Aurora", "Hwei", "Smolder"];
  return (
    <AbsoluteFill style={{ background: "#D5D7D3", overflow: "hidden" }}>
      <div style={{ position: "absolute", inset: 0, transformOrigin: "0 0", transform: `translate(${960 - 960 * s}px, ${540 - cy * s}px) scale(${s})` }}>
        <div style={{ position: "absolute", left: 0, width: 1920, top: 150, textAlign: "center", fontFamily: MONO, fontWeight: 700, fontSize: 40, letterSpacing: 2, color: "#2E302E" }}>WHY DO PROS CHOKE:</div>
        <div style={{ position: "absolute", left: 0, width: 1920, top: 215, textAlign: "center", fontFamily: MONO, fontSize: 28, letterSpacing: 1.5, color: "#3E403E" }}>{line.slice(0, typed)}</div>
        {O.map((o, i) => {
          if (f < o.at) return null;
          const col = i % 3, row = Math.floor(i / 3), x = 210 + col * 540, y = 330 + row * 380;
          return (
            <div key={o.t} style={{ position: "absolute", left: x, top: y, width: 420 }}>
              <div style={{ fontFamily: MONO, fontSize: 20, letterSpacing: 1.5, color: "#3E403E", marginBottom: 10 }}>OPTION {i + 1}</div>
              <div style={{ width: 420, height: 236, border: "5px solid #1E201E", boxSizing: "border-box", overflow: "hidden", background: "#1E201E", position: "relative" }}>
                {o.v ? (
                  <Loop durationInFrames={110}>
                    <OffthreadVideo src={staticFile(o.v)} muted style={{ width: "100%", height: "100%", objectFit: "cover" }} />
                  </Loop>
                ) : (
                  <div style={{ display: "grid", gridTemplateColumns: "repeat(6, 1fr)", gap: 4, padding: "8px 6px" }}>
                    {champs.map((c) => <Img key={c} src={staticFile(`champions/${c}.png`)} style={{ width: "100%", aspectRatio: "1", objectFit: "cover" }} />)}
                  </div>
                )}
              </div>
              <div style={{ marginTop: 12, textAlign: "center", fontFamily: MONO, fontWeight: 700, fontSize: 22, letterSpacing: 1, color: "#2E302E" }}>{o.t}</div>
            </div>
          );
        })}
      </div>
      <Subs show={sub} ids={["4"]} texts={C4.texts} clock={C4} />
    </AbsoluteFill>
  );
};
