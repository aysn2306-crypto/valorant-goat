// Draft 8.1 [P3c] (2 Dec): a good Worlds one year only tells you a little about the next.
// Ref: Jxmy "I Added A 4 Point Line To The NBA" (XyihDTdpF8w) g11 scatter 4pt-attempts-vs-pct, 10:31-10:55
// (video-research/jxmy-graphs/videos/XyihDTdpF8w/graphs/g11_.../strip_p01.jpg, 0.5 s tiles; the frames folder is empty,
// so the tile 10:35 was enlarged). Measured [F]: dark ground; hollow blue ring dots, thin; a handful of gold rings with
// small two-line labels; axis names in small white caps with arrows; the title in white caps along the bottom.
// The shot list also named NKrTSqZXOI8 g02 (a typed one-line text explainer); the editor's brief asked for this scatter, so
// g11 is the grammar and the title types on like g02's heading.
// Data: analysis/models-v2/n3_peak_all_team_years.csv (n3_peaking.py): "peak" = a team's Worlds result vs Elo minus its
// domestic result vs Elo, wins per 100 games. Every back-to-back pair of Worlds 2014-2026: 78 pairs, r 0.15, fitted
// slope 0.16 (n3_peaking.json clear_test; CLAIMS-CHECK P3c). An older run (models-v2 REPORT) had r 0.32 over 47 pairs; the
// line says "a little" either way and r is not on screen.
import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { INTER, JX, OSW } from "./jx";
import { Subs, clamp, k, voClock8 } from "./lk";

const PAIRS: [string, number, number, number][] = [["100 Thieves", 2021, -3.4, -12.5],
  ["Bilibili Gaming", 2023, -6.4, -7.6],
  ["Bilibili Gaming", 2024, -7.6, -19.9],
  ["Bilibili Gaming", 2025, -19.9, 15.3],
  ["Cloud9", 2014, -11.0, 15.4],
  ["Cloud9", 2015, 15.4, -17.1],
  ["Cloud9", 2016, -17.1, 14.8],
  ["Cloud9", 2017, 14.8, 6.7],
  ["Cloud9", 2018, 6.7, -9.8],
  ["Cloud9", 2021, 1.1, -15.4],
  ["Cloud9", 2022, -15.4, -21.7],
  ["Counter Logic Gaming", 2015, -20.9, 7.9],
  ["DAMWON Gaming", 2019, -0.9, 3.0],
  ["DWG KIA", 2021, -5.7, 9.3],
  ["Dplus Kia", 2023, -20.7, -19.7],
  ["EDward Gaming", 2014, -21.5, -5.9],
  ["EDward Gaming", 2015, -5.9, -23.0],
  ["EDward Gaming", 2016, -23.0, -24.5],
  ["EDward Gaming", 2017, -24.5, -4.3],
  ["EDward Gaming", 2021, 1.3, -0.2],
  ["Fnatic", 2014, -8.2, -20.2],
  ["Fnatic", 2017, -17.7, 3.6],
  ["Fnatic", 2018, 3.6, -2.9],
  ["Fnatic", 2019, -2.9, 19.0],
  ["Fnatic", 2020, 19.0, -20.6],
  ["Fnatic", 2021, -20.6, 1.8],
  ["Fnatic", 2022, 1.8, 14.3],
  ["Fnatic", 2023, 14.3, -14.7],
  ["Fnatic", 2024, -14.7, -23.1],
  ["G2 Esports", 2016, -39.2, -9.1],
  ["G2 Esports", 2017, -9.1, 3.9],
  ["G2 Esports", 2018, 3.9, -8.0],
  ["G2 Esports", 2019, -8.0, 8.8],
  ["G2 Esports", 2022, -21.6, -4.1],
  ["G2 Esports", 2023, -4.1, -9.3],
  ["G2 Esports", 2024, -9.3, 3.5],
  ["G2 Esports", 2025, 3.5, -34.0],
  ["Gen.G", 2020, -18.2, 9.4],
  ["Gen.G", 2021, 9.4, -24.4],
  ["Gen.G", 2022, -24.4, -12.0],
  ["Gen.G", 2023, -12.0, -21.0],
  ["Gen.G", 2024, -21.0, -14.0],
  ["Gen.G", 2025, -14.0, -4.1],
  ["H2k-Gaming", 2015, -9.1, 22.8],
  ["Hanwha Life Esports", 2024, -20.8, -9.0],
  ["Hanwha Life Esports", 2025, -9.0, -16.5],
  ["Invictus Gaming", 2018, 5.4, 14.6],
  ["JD Gaming", 2022, -2.5, -4.9],
  ["LNG Esports", 2023, -12.7, 11.4],
  ["MAD Lions", 2020, -23.0, -19.1],
  ["MAD Lions", 2021, -19.1, -1.7],
  ["MAD Lions", 2022, -1.7, -8.3],
  ["Movistar KOI", 2025, -4.1, -6.8],
  ["Rogue (European Team)", 2020, -25.6, 6.6],
  ["Rogue (European Team)", 2021, 6.6, -1.6],
  ["Royal Never Give Up", 2016, -3.0, 9.9],
  ["Royal Never Give Up", 2017, 9.9, -10.7],
  ["Royal Never Give Up", 2018, -10.7, -5.6],
  ["Royal Never Give Up", 2021, -3.5, -0.5],
  ["T1", 2015, 6.0, 15.1],
  ["T1", 2016, 15.1, -10.4],
  ["Gen.G", 2016, 3.5, 20.0],
  ["Gen.G", 2017, 20.0, -33.6],
  ["T1", 2021, 16.6, 6.1],
  ["T1", 2022, 6.1, 35.8],
  ["T1", 2023, 35.8, 37.0],
  ["T1", 2024, 37.0, 2.2],
  ["T1", 2025, 2.2, 2.1],
  ["TSM", 2014, -0.6, -10.4],
  ["TSM", 2015, -10.4, -26.8],
  ["TSM", 2016, -26.8, -16.8],
  ["Team Liquid", 2018, -20.9, -8.8],
  ["Team Liquid", 2019, -8.8, 9.7],
  ["Team Liquid", 2020, 9.7, 11.6],
  ["Team Liquid", 2023, -32.1, -16.4],
  ["Top Esports", 2024, -13.0, -5.8],
  ["Top Esports", 2025, -5.8, 9.6],
  ["Weibo Gaming", 2023, -6.0, 8.6]];

const CP = voClock8(["P3c"]);
export const LP3C_DUR = CP.dur + 24;
const X0 = 420, X1 = 1500, Y0 = 110, Y1 = 870, LIM = 42;
const px = (v: number) => X0 + ((v + LIM) / (2 * LIM)) * (X1 - X0);
const py = (v: number) => Y1 - ((v + LIM) / (2 * LIM)) * (Y1 - Y0);
const SLOPE = 0.156, ICPT = -2.4;
const BLUE = "#4C9BE8";
export const YearToYear: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = CP;
  const tAcross = wa(0, "across"), tEvery = wa(0, "every"), tYear = wa(0, "year"), tLittle = wa(0, "little"), tNext = wa(0, "next");
  const tTells = wa(0, "tells"), t2026 = wa(0, "2026"), tT1 = wa(0, "t1"), tGen = wa(0, "gen.g"), tLevel = wa(0, "level"), tSo = wa(0, "so"), tPeak = wa(0, "peak");
  const axes = k(f, tAcross - 6, 10);
  const lineK = interpolate(f, [tLittle, tLittle + 16], [0, 1], { ...clamp, easing: (t) => 1 - (1 - t) * (1 - t) });
  const dimK = k(f, t2026, 8) * (1 - k(f, tSo, 10));
  const peakK = k(f, tPeak, 8);
  const order = PAIRS.map((p, i) => ({ p, i })).sort((a, b) => a.p[2] - b.p[2]);
  const rank = new Map(order.map((o, j) => [o.i, j]));
  const isLit = (p: (typeof PAIRS)[number]) => p[1] === 2025 && (p[0] === "T1" || p[0] === "Gen.G");
  const isPeak = (p: (typeof PAIRS)[number]) => p[2] > 5 && p[3] > 5;
  const lx0 = -LIM, lx1 = -LIM + 2 * LIM * lineK;
  const tick = (v: number) => (v > 0 ? `+${v}` : v < 0 ? `−${-v}` : "0");
  return (
    <AbsoluteFill style={{ background: "#14161C" }}>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        <g opacity={axes}>
          {[-40, -20, 20, 40].map((v) => (
            <g key={v}>
              <line x1={px(v)} x2={px(v)} y1={Y0} y2={Y1} stroke="#FFFFFF" strokeOpacity={0.06} strokeWidth={2} />
              <line x1={X0} x2={X1} y1={py(v)} y2={py(v)} stroke="#FFFFFF" strokeOpacity={0.06} strokeWidth={2} />
            </g>
          ))}
          <line x1={px(0)} x2={px(0)} y1={Y0} y2={Y1} stroke="#C9CED6" strokeOpacity={0.55} strokeWidth={3} />
          <line x1={X0} x2={X1} y1={py(0)} y2={py(0)} stroke="#C9CED6" strokeOpacity={0.55} strokeWidth={3} />
        </g>
        {/* the rare peaks: good at one Worlds and the next */}
        <rect x={px(5)} y={Y0} width={X1 - px(5)} height={py(5) - Y0} fill={JX.gold} opacity={0.18 * peakK} />
        {/* what "it predicts the next one" would look like (y = x), faint, then the real fit drops flatter on "little" */}
        <line x1={px(-40)} y1={py(-40)} x2={px(40)} y2={py(40)} stroke="#FFFFFF" strokeWidth={4} strokeDasharray="14 12" opacity={0.45 * k(f, tTells, 8) * (1 - 0.6 * lineK)} />
        {PAIRS.map((p, i) => {
          const o = k(f, tAcross + Math.round((rank.get(i)! / PAIRS.length) * 26), 6);
          if (o <= 0) return null;
          const lit = isLit(p), pk = isPeak(p) && peakK > 0;
          if (lit && f >= (p[0] === "T1" ? tT1 : tGen) && f < tSo) return null; // drawn on top, below
          const col = pk ? JX.gold : BLUE;
          const op = o * (1 - 0.5 * dimK);
          return <circle key={i} cx={px(p[2])} cy={py(p[3])} r={12} fill="none" stroke={col} strokeWidth={5} opacity={op} />;
        })}
        {lineK > 0 && <line x1={px(lx0)} y1={py(SLOPE * lx0 + ICPT)} x2={px(lx1)} y2={py(SLOPE * lx1 + ICPT)} stroke="#FFFFFF" strokeWidth={6} strokeLinecap="round" opacity={1 - 0.5 * dimK} />}
        {/* T1 and Gen.G 2026, lit on their names until "So", on top of the line */}
        {PAIRS.filter(isLit).map((p) => {
          const a = p[0] === "T1" ? tT1 : tGen;
          if (f < a || f >= tSo) return null;
          const g = k(f, a, 6);
          return <circle key={p[0]} cx={px(p[2])} cy={py(p[3])} r={12 + 6 * g} fill="#14161C" stroke={JX.gold} strokeWidth={5 + g} />;
        })}
      </svg>
      {/* tick values */}
      {[-40, -20, 20, 40].map((v) => (
        <React.Fragment key={v}>
          <div style={{ position: "absolute", left: px(v) - 40, width: 80, top: Y1 + 10, textAlign: "center", fontFamily: INTER, fontWeight: 700, fontSize: 30, color: "#B5BCC6", opacity: axes }}>{tick(v)}</div>
          <div style={{ position: "absolute", left: X0 - 100, width: 80, top: py(v) - 19, textAlign: "right", fontFamily: INTER, fontWeight: 700, fontSize: 30, color: "#B5BCC6", opacity: axes }}>{tick(v)}</div>
        </React.Fragment>
      ))}
      {/* axis names, on their words (ref: small white caps with arrows) */}
      <div style={{ position: "absolute", left: X0, width: X1 - X0, top: Y1 + 48, textAlign: "center", fontFamily: OSW, fontWeight: 700, fontSize: 34, letterSpacing: 2, color: JX.ink, opacity: k(f, tYear, 8) }}>ONE YEAR'S WORLDS →</div>
      <div style={{ position: "absolute", left: X0 - 150 - 380, width: 760, top: (Y0 + Y1) / 2 - 22, textAlign: "center", transform: "rotate(-90deg)", fontFamily: OSW, fontWeight: 700, fontSize: 34, letterSpacing: 2, color: JX.ink, opacity: k(f, tNext, 8) }}>THE NEXT ONE →</div>
      <div style={{ position: "absolute", left: X1 + 16, top: py(0) - 22, fontFamily: OSW, fontWeight: 700, fontSize: 34, letterSpacing: 2, color: JX.ink, opacity: k(f, tLevel, 8), whiteSpace: "nowrap" }}>THEIR LEVEL</div>
      <div style={{ position: "absolute", left: px(0) - 200, width: 400, top: Y0 - 46, textAlign: "center", fontFamily: OSW, fontWeight: 700, fontSize: 34, letterSpacing: 2, color: JX.ink, opacity: k(f, tLevel, 8), whiteSpace: "nowrap" }}>THEIR LEVEL</div>
      {/* the unit, as the scale (rule 6) */}
      <div style={{ position: "absolute", left: X1 - 400, width: 400, top: Y1 + 48, textAlign: "right", fontFamily: INTER, fontWeight: 700, fontSize: 24, color: "#B5BCC6", opacity: axes }}>WINS PER 100 GAMES</div>
      <div style={{ position: "absolute", left: X0, width: X1 - X0, top: 978, textAlign: "center", fontFamily: OSW, fontWeight: 700, fontSize: 48, letterSpacing: 3, color: JX.ink, opacity: k(f, tEvery, 8), whiteSpace: "nowrap" }}>EVERY TEAM</div>
      {/* T1 and Gen.G 2026 */}
      {PAIRS.filter(isLit).map((p) => {
        const o = k(f, p[0] === "T1" ? tT1 : tGen, 7) * (1 - k(f, tSo, 8));
        const left = p[0] === "Gen.G";
        return (
          <div key={p[0]} style={{ position: "absolute", left: px(p[2]) + (left ? -236 : 26), top: py(p[3]) - 62, width: 210, textAlign: left ? "right" : "left", opacity: o,
            fontFamily: OSW, fontWeight: 700, fontSize: 34, lineHeight: 1, letterSpacing: 1, color: JX.gold, whiteSpace: "nowrap" }}>{p[0] === "T1" ? "T1" : "GEN.G"} 2026</div>
        );
      })}
      <Subs show={sub} ids={["P3c"]} texts={CP.texts} clock={CP} />
    </AbsoluteFill>
  );
};
