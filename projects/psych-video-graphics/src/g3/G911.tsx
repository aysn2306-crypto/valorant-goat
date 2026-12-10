import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame } from "remotion";
import { JX, INTER, Face } from "./jx";
import { Subs, clamp, BEBAS } from "./lk";
import { voClock9, BoxTitle } from "./P9";
import { JxGround } from "./G99";

const eo = (f: number, a: number, n: number) => interpolate(f, [a, a + n], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
const io = (f: number, a: number, n: number) => interpolate(f, [a, a + n], [0, 1], { ...clamp, easing: Easing.inOut(Easing.cubic) });
const safe = (c: ReturnType<typeof voClock9>) => (i: number, t: string, n = 1) => { try { return c.wa(i, t, n); } catch { return 99999; } };
const WHITE = "#F2F2EE", GREYT = "#9AA1AB";

/* ===== [LP1] lane pressure = damage (ay 8 Dec Y11: knight's "no pressure" clip must lead into pressure stats, not farm).
 * REF: Jxmy eatF7QHwga4 g06 "ALL-IN-ONE METRICS" 6:32-6:36 (video-research/jxmy-graphs/videos/eatF7QHwga4/graphs/
 * g06_vbar-compare_all-in-one-metrics/frames/f_06m36.00s.jpg): light box title + dark pill sub, groups of tall pills rounded
 * on top fading toward the base, a face circle at each pill's top with the value under it, a thin baseline per group,
 * vertical axis on the left of each group, groups grow one after another (about 0.75 s apart).
 * Ours: 4 groups = games 1-4 of the Worlds 2026 final, each Chovy (gold) + knight (blue), damage to champions at 14:00.
 * Data: models-v3/c34-lane-pressure (Riot per-minute damageStats, all 76 Worlds 2026 games): Chovy 6,482 / 4,513 / 3,694 /
 * 2,596; knight 2,473 / 2,862 / 5,028 / 5,058. Game 1 = 80th percentile of 152 Worlds mid games, game 4 = 11th. */
const CL = voClock9(["LP1b"]);  // 9 Dec: "which is" added
export const G911_LP1_DUR = CL.dur + 15;
const DATA = [[6482, 2473], [4513, 2862], [3694, 5028], [2596, 5058]];
export const LaneDamage: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const w = safe(CL);
  const head = eo(f, 0, 8);
  const tDr = w(0, "dropped"), tG1 = w(0, "half"), tG4 = w(0, "hundred"), tKn = w(0, "nearly");  // unique words: "six and a half thousand in game one", "two thousand six hundred in game four", "knight did nearly twice"
  const g0 = Math.min(tDr, tG1), gap = (tG4 - g0) / 3, starts = [g0, g0 + gap, g0 + 2 * gap, tG4];  // the fall starts on "dropped"
  const BY = 900, TOP = 300, MAXV = 7000, H = (v: number) => (v / MAXV) * (BY - TOP), PW = 132;
  const GX = [330, 750, 1170, 1590];
  return (
    <AbsoluteFill>
      <JxGround />
      <BoxTitle t="DAMAGE ON CHAMPIONS BY 14 MIN" sub="WORLDS 2026 FINAL" o={head} cx={960} y={28} />
      {/* key, as the ref's player name heads */}
      <div style={{ position: "absolute", right: 110, top: 205, display: "flex", gap: 36, opacity: head }}>
        {[["CHOVY", JX.gold], ["KNIGHT", JX.blue]].map(([t, c]) => (
          <span key={t} style={{ display: "inline-flex", alignItems: "center", gap: 12, fontFamily: BEBAS, fontSize: 40, color: WHITE }}><span style={{ width: 26, height: 26, borderRadius: 13, background: c }} />{t}</span>
        ))}
      </div>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        <line x1={150} x2={150} y1={TOP - 20} y2={BY} stroke={WHITE} strokeWidth={2} strokeOpacity={0.5} opacity={head} />
        {[0, 2000, 4000, 6000].map((v) => <text key={v} x={130} y={BY - H(v) + 10} textAnchor="end" fontFamily={BEBAS} fontSize={30} fill={WHITE} fillOpacity={0.7} opacity={head}>{v / 1000}K</text>)}
        {GX.map((x, g) => <line key={g} x1={x - 170} x2={x + 170} y1={BY} y2={BY} stroke={WHITE} strokeWidth={3} opacity={eo(f, starts[g], 8)} />)}
      </svg>
      {GX.map((x, g) => {
        const grow = [io(f, starts[g], 18), io(f, starts[g] + 6, 18)];
        const dimC = g === 3 ? 1 : 1 - 0.45 * eo(f, tKn, 10);  // on "knight": games 1-3 step back, game 4 stays lit
        return (
          <React.Fragment key={g}>
            <div style={{ position: "absolute", left: x - 200, width: 400, top: BY + 24, textAlign: "center", fontFamily: BEBAS, fontSize: 50, letterSpacing: 2, color: g === 3 ? WHITE : GREYT, opacity: eo(f, starts[g], 8) }}>GAME {g + 1}</div>
            {[0, 1].map((p) => {
              const v = DATA[g][p], h = H(v) * grow[p], col = p === 0 ? JX.gold : JX.blue, px = x + (p === 0 ? -PW - 8 : 8);
              const lit = p === 1 && g === 3 ? 1 : dimC;
              return (
                <React.Fragment key={p}>
                  <div style={{ position: "absolute", left: px, top: BY - h, width: PW, height: h, borderRadius: `${PW / 2}px ${PW / 2}px 0 0`, background: `linear-gradient(180deg, ${col} 0%, ${col}cc 45%, ${col}22 100%)`, opacity: (grow[p] > 0 ? 1 : 0) * lit }} />
                  {h > PW && <Face x={px + PW / 2} y={BY - h + PW / 2 - 4} r={PW / 2 - 8} col={col} src={p === 0 ? "chovy.png" : "knight.png"} dim={lit * Math.min(1, (h - PW) / 40)} />}
                  <div style={{ position: "absolute", left: px - 40, width: PW + 80, top: BY - h + PW - 2, textAlign: "center", fontFamily: INTER, fontWeight: 800, fontSize: 36, color: WHITE, opacity: eo(f, starts[g] + 18 + p * 6, 8) * lit }}>{(v / 1000).toFixed(1)}K</div>
                </React.Fragment>
              );
            })}
          </React.Fragment>
        );
      })}
      <Subs show={sub} ids={["LP1b"]} texts={CL.texts} clock={CL} />
    </AbsoluteFill>
  );
};
