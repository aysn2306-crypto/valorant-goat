// Draft 7 graphics (2 Dec 2026). Timing: src/data/vo_d7.json (psych-video/draft-v7 lines-draft7.json + vo/timing.csv).
// Data: psych-video/analysis/models-v2 (REPORT-2.md). Every graphic names the Jxmy frame folder it copies.
import React from "react";
import { AbsoluteFill, Easing, Img, interpolate, staticFile, useCurrentFrame } from "remotion";
import { JX, OSW, INTER } from "./jx";
import { Subs, clamp, voClock7 } from "./lk";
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
export const WhoHolds: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = C8GH;
  const split = wa(0, "chovy") - 4;
  const head = eo(f, 0, 10);
  const r0 = wa(0, "compared"), Z = 960, PY = 60, Y0 = 250, SC = 4.2;
  const hiF = f >= wa(0, "faker"), hiP = f >= wa(0, "perkz");
  const focus = (p: string) => (!hiF ? 1 : p === "Faker" && !hiP ? 1 : hiP && (p === "Perkz" || p === "Peanut") ? 1 : 0.35);
  if (f >= split) return <ChovySplit f={f - split} sub={sub} />;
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
      <Subs show={sub} ids={["8gh"]} texts={C8GH.texts} clock={C8GH} />
    </AbsoluteFill>
  );
};

const ChovySplit: React.FC<{ f: number; sub: boolean }> = ({ f, sub }) => {
  const { wa } = C8GH, off = wa(0, "chovy") - 4;
  const at = (w: string, n = 1) => wa(0, w, n) - off;
  const B = [
    { t: "CHOVY AT GEN.G", v: -104, col: GOLD, at: 4, img: "chovy.png" },
    { t: "GEN.G AS A TEAM", v: -87, col: "#9DA3AA", at: at("whole"), logo: "logos/GenG.png" },
    { t: "HIS OWN PART", v: -18, col: GOLD, at: at("own", 2) },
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
      <div style={{ position: "absolute", left: 560 + 330 - 95, top: Z - 110, fontFamily: OSWF, fontSize: 64, color: "#9A9D9B", opacity: eo(f, at("whole"), 10) }}>=</div>
      <div style={{ position: "absolute", left: 560 + 660 - 95, top: Z - 110, fontFamily: OSWF, fontSize: 64, color: "#9A9D9B", opacity: eo(f, at("own", 2), 10) }}>+</div>
      <Subs show={sub} ids={["8gh"]} texts={C8GH.texts} clock={C8GH} />
    </AbsoluteFill>
  );
};
