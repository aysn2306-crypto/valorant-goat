// Voice lines m54-m55: momentum against Elo. 0-2 down teams come back 7.7% of the time against 7.8% expected (models-v2, 2 Dec); teams that
// blew a 2-0 lead win game 5 50.0% of the time against 48.6% expected. Both lines are nearly flat.
// Rebuilt 1 Dec 22:45 in the Jxmy kit as poll-style bars (Jxmy eatF7QHwga4 g13 "Twitter MVP poll": rounded horizontal
// bars, the percentage at the end) so it no longer repeats the slope chart used for lines 45-46.
// Reference: Jxmy "The MVP Race Makes No Sense" (eatF7QHwga4) g07, 7:20-7:40, "Expectation vs performance": a slope chart
// from the expected value (left axis) to the actual (right axis), with cards on the right reading expected → actual
// (difference) (video-research/jxmy-graphs/videos/eatF7QHwga4/graphs/g07_line-chart_expectation-vs-performance/).
// Data: analysis/lastpick/momentum_results.json (momentum.py, 1 Dec 20:45): 1,312 best-of-fives, major leagues, Worlds and
// MSI, 2014-2026, Elo as in the last-pick study. 0-2 comebacks: 742 series, 7.7% actual vs 6.9% expected (difference
// -1.0 to +2.7). 2-0 then 2-2: 114 series, the team that blew it wins game 5 50.0% vs 48.6% (-8.1 to +10.7).
import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { Concrete, Subs, TitleTag, clamp, easeOut, k, voClock } from "./lk";
import { Badge, JX, OSW, Tiny } from "./jx";

const IDS = ["m54", "m55"];
const CK = voClock(IDS);
const T = CK.texts;
export const M54_55_DUR = CK.dur + 30;

const S = [
  { q: "0-2 DOWN: HOW OFTEN THEY COME BACK AND WIN", n: "742 SERIES", ex: 7.8, ac: 7.7, glyph: "0-2", col: JX.ink },
  { q: "2-0 UP, PEGGED BACK TO 2-2: HOW OFTEN THEY WIN GAME 5", n: "114 SERIES", ex: 48.6, ac: 50.0, glyph: "2-2", col: JX.good },
];
const BX = 520, LW = 270, BWMAX = 960, VMAX = 60, BH = 74;

export const Momentum: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = CK;
  const head = k(f, 0, 10);
  const cue = [
    { q: wa(0, "seven") - 20, ex: wa(0, "expect"), ac: wa(0, "seven") },
    { q: wa(1, "two"), ex: wa(1, "half") - 16, ac: wa(1, "half") },
  ];
  return (
    <AbsoluteFill>
      <Concrete />
      <TitleTag title="DOES MOMENTUM CHANGE WHO WINS?" sub="BEST-OF-FIVES 2014-2026: WHAT ELO EXPECTED VS WHAT HAPPENED" o={head} x={500} />
      {S.map((s, i) => {
        const top = 230 + i * 340;
        const qo = k(f, Math.min(cue[i].q, cue[i].ex) - 6, 10);
        const bars = [
          { label: "ELO EXPECTED", v: s.ex, at: cue[i].ex, col: JX.grey },
          { label: "ACTUALLY HAPPENED", v: s.ac, at: cue[i].ac, col: s.col },
        ];
        return (
          <div key={i} style={{ opacity: qo }}>
            <Badge x={300} y={top + 120} r={70} col={s.col} text={s.glyph} size={44} />
            <div style={{ position: "absolute", left: BX, top }}>
              <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 40, color: JX.ink, lineHeight: 1.1 }}>{s.q}</div>
              <Tiny col={JX.mute} size={16}>{s.n}</Tiny>
            </div>
            {bars.map((b, j) => {
              const g = interpolate(f, [b.at, b.at + 18], [0, 1], { ...clamp, easing: easeOut });
              const w = Math.max(BH, (b.v / VMAX) * BWMAX * g);
              const y = top + 80 + j * (BH + 14);
              return (
                <React.Fragment key={j}>
                  <div style={{ position: "absolute", left: BX + LW, top: y, width: BWMAX, height: BH, borderRadius: BH / 2, background: "rgba(255,255,255,0.05)" }} />
                  <div style={{ position: "absolute", left: BX + LW, top: y, width: w, height: BH, borderRadius: BH / 2, opacity: k(f, b.at, 6), background: `linear-gradient(90deg, ${b.col}40, ${b.col})` }} />
                  <div style={{ position: "absolute", left: BX, width: LW - 24, top: y, height: BH, display: "flex", alignItems: "center", justifyContent: "flex-end", opacity: k(f, b.at, 6) }}>
                    <Tiny size={19} col={j ? JX.ink : JX.mute}>{b.label}</Tiny>
                  </div>
                  <div style={{ position: "absolute", left: BX + LW + w + 18, top: y, height: BH, display: "flex", alignItems: "center", fontFamily: OSW, fontWeight: 700, fontSize: 56, color: j ? JX.ink : JX.mute, opacity: k(f, b.at + 10, 6) }}>{b.v.toFixed(1)}%</div>
                </React.Fragment>
              );
            })}
          </div>
        );
      })}
      <Subs show={sub} ids={IDS} texts={T} clock={CK} />
    </AbsoluteFill>
  );
};
