// Draft 8.1 graphs from analysis/models-v3 (overnight 2 to 3 Dec 2026). Lines: draft-v8/SCRIPT-DRAFT8-1.md.
// Timing: src/data/vo_d8.json, estimated at 3.4 words/s until the editing thread locks the lines (then re-clock).
// Every graph names the Jxmy frame folder it copies (video-research/jxmy-graphs/videos/<id>/graphs/<g..>/) and the
// frames opened while building it. Style kit: src/g3/jx.tsx (measured from eatF7QHwga4 g07 and g08).
import React from "react";
import { AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame } from "remotion";
import { Badge, Corners, INTER, JTitle, JX, OSW, PillBar, SidePanel, Tiny } from "./jx";
import { Concrete, Subs, clamp, easeOut, k, voClock8 } from "./lk";

const ITAL: React.CSSProperties = { fontFamily: INTER, fontStyle: "italic", fontWeight: 800, letterSpacing: 0.5 };
const grow = (f: number, a: number, n = 20) => interpolate(f, [a, a + n], [0, 1], { ...clamp, easing: easeOut });

/* ============================== [m54]-[m55] do pros tilt? 0-2 comebacks, blown 2-0 leads ==============================
 * Ref: Jxmy "This MVP Race Makes No Sense" (eatF7QHwga4) g08 vbar-compare wins-contributed, 8:28-8:42. Frames opened:
 * g08/strip_p01.jpg, g08/frames/f_08m30.50s.jpg, f_08m33.00s.jpg, f_08m37.75s.jpg.
 * Measured [F]: light grey title box over the chart, heavy dark caps, a dark pill subtitle inside; y-axis on the left with
 * small ticks and a rotated label; tall pill bars (radius = half the width), colour at the top fading to the base, the
 * logo, the big number and a tiny label inside the top; a lighter side column on the right with one card per player
 * (round badge, tiny label, "16.0 -> 33.3%" in big numbers); "+" marks in the corners. Bars appear at 8:30.50 on a hard
 * cut, the side cards' numbers fill at about 8:33.
 * Ours: three pills for the 0-2 comebacks, each rising on the word that says it; the side column holds the series count
 * and then the m55 card (2-0 up, pegged back to 2-2).
 * Data: analysis/models-v3/c5_tilt.json comeback_from_0_2_all (742 series: came back 7.7%, plain Elo 11.1%, the model
 * that learns from the games already played 7.8%); blown_2_0_lead_game5_all (115 series: won 49.6%, model 50.4%). */
const CT = voClock8(["m54", "m55"]);
export const M54C5_DUR = CT.dur + 24;
const TB = [
  { key: "real", name: "CAME BACK", sub: "WHAT ACTUALLY HAPPENED", glyph: "0-2", v: 7.7, col: JX.gold },
  { key: "elo", name: "PLAIN ELO", sub: "EXPECTED", glyph: "ELO", v: 11.1, col: JX.grey },
  { key: "model", name: "THE MODEL", sub: "EXPECTED, AFTER GAMES 1 AND 2", glyph: "M", v: 7.8, col: JX.blue },
];
export const TiltBars: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = CT;
  const BASE = 900, PP = 52, AX0 = 250, AX1 = 1250, BW = 190, BX = [380, 700, 1020];
  const PX = 1390, PW = 480;
  const head = k(f, 0, 10);
  const cue = [wa(0, "seven"), wa(0, "eleven"), wa(0, "eight")];
  const g = cue.map((a) => grow(f, a));
  const num = cue.map((a) => k(f, a + 12, 8));
  const same = grow(f, wa(0, "exactly"), 16);
  const c1 = k(f, wa(0, "hundred"));
  const c2 = k(f, wa(1, "pegged"));
  const c2a = k(f, wa(1, "half"));
  const c2b = k(f, wa(1, "level"));
  const dimBars = 1 - 0.55 * k(f, wa(1, "pegged"));
  const yv = (v: number) => BASE - v * PP;
  return (
    <AbsoluteFill>
      <Concrete />
      <JTitle title="DO PROS TILT AT 0-2 DOWN?" sub="BEST OF FIVES, CHANCE OF COMING BACK" o={head} x={250} />
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: dimBars }}>
        {[0, 2, 4, 6, 8, 10, 12].map((v) => (
          <g key={v} opacity={head}>
            <line x1={AX0} x2={AX1} y1={yv(v)} y2={yv(v)} stroke="#fff" strokeOpacity={v === 0 ? 0.5 : 0.06} strokeWidth={2} />
            <text x={AX0 - 16} y={yv(v) + 9} textAnchor="end" fontFamily={INTER} fontWeight={800} fontSize={26} fill="#B5B1A6">{v}</text>
          </g>))}
        <text transform={`translate(${AX0 - 70} ${yv(6)}) rotate(-90)`} textAnchor="middle" fontFamily={INTER} fontWeight={800} fontSize={24} letterSpacing={1} fill="#B5B1A6" opacity={head}>CAME BACK TO WIN (%)</text>
        {/* "so they come back exactly as often as they should": the actual height carried across to the model's bar */}
        {(() => { const x0 = BX[0] + BW / 2, x1 = x0 + (BX[2] + BW / 2 - x0) * same; const segs = [[x0, Math.min(x1, BX[1] - 8)], [BX[1] + BW + 8, x1]]; return segs.map(([a, b], j) => b > a ? <line key={j} x1={a} x2={b} y1={yv(7.7)} y2={yv(7.7)} stroke={JX.gold} strokeWidth={4} strokeDasharray="14 10" /> : null); })()}
      </svg>
      <AbsoluteFill style={{ opacity: dimBars }}>
        {TB.map((b, i) => {
          const h = b.v * PP * g[i];
          const top = BASE - h;
          return (
            <React.Fragment key={b.key}>
              <PillBar x={BX[i]} base={BASE} w={BW} h={h} col={b.col} />
              <Badge x={BX[i] + BW / 2} y={top + 62} r={44} col={b.col} text={b.glyph} s={num[i]} size={b.glyph.length > 2 ? 28 : 34} />
              <div style={{ position: "absolute", left: BX[i], width: BW, top: top + 116, textAlign: "center", opacity: num[i] }}>
                <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 80, lineHeight: 1, color: JX.ink }}>{b.v.toFixed(1)}%</div>
              </div>
              <div style={{ position: "absolute", left: BX[i] - 60, width: BW + 120, top: BASE + 14, textAlign: "center", opacity: num[i] }}>
                <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 36, letterSpacing: 1.5, color: JX.ink, lineHeight: 1.1 }}>{b.name}</div>
              </div>
            </React.Fragment>
          );
        })}
      </AbsoluteFill>
      <SidePanel x={PX} y={150} w={PW} h={790} o={c1} />
      <div style={{ position: "absolute", left: PX, width: PW, top: 196, textAlign: "center", opacity: c1, transform: `translateX(${(1 - c1) * 18}px)` }}>
        <div style={{ position: "relative", height: 100 }}><Badge x={PW / 2} y={48} r={46} col={JX.gold} text="0-2" size={30} /></div>
        <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 96, lineHeight: 1.05, color: JX.ink }}>742</div>
      </div>
      <div style={{ position: "absolute", left: PX, width: PW, top: 540, textAlign: "center", opacity: c2, transform: `translateX(${(1 - c2) * 18}px)` }}>
        <div style={{ position: "relative", height: 100 }}><Badge x={PW / 2} y={48} r={46} col={JX.purple} text="2-2" size={30} /></div>
        <Tiny size={24} col="#B5B1A6">2-0 UP, PEGGED BACK TO 2-2</Tiny>
        <Tiny size={22} col="#B5B1A6" style={{ marginTop: 4 }}>GAME 5</Tiny>
        <div style={{ position: "relative", height: 110, marginTop: 14 }}>
          <div style={{ position: "absolute", width: 210, left: PW / 2 - 105 - 115 * c2b, top: 0, opacity: c2a }}>
            <Tiny size={22} col="#B5B1A6">STILL WON</Tiny>
            <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 62, lineHeight: 1, color: JX.gold }}>49.6%</div>
          </div>
          <div style={{ position: "absolute", width: 210, left: PW / 2 - 105 + 115, top: 0, opacity: c2b }}>
            <Tiny size={22} col="#B5B1A6">THEIR LEVEL SAYS</Tiny>
            <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 62, lineHeight: 1, color: JX.blue }}>50.4%</div>
          </div>
        </div>
      </div>
      <Corners />
      <Subs show={sub} ids={["m54", "m55"]} texts={CT.texts} clock={CT} />
    </AbsoluteFill>
  );
};

/* ============================== [8]-[41c] Chovy's lane, every game at Worlds 2026, and what Gen.G did anyway ==============================
 * Ref: Jxmy eatF7QHwga4 g09 dot-plot teams-with-and-without-their-star, 8:53-9:29. Frames opened: g09/strip_p01.jpg,
 * strip_p03.jpg, frames/f_09m29.25s.jpg.
 * Measured [F]: 8:53.75 hard cut, title box top centre, every face dot sitting on the zero line; 8:56.25-8:57.50 the dots
 * slide to their values (about 1.25 s, ease out); grey y-axis numbers with "+" signs and a rotated label; big green
 * callouts in heavy caps with a tiny caps line under them; "+" corner marks.
 * Ours: one face dot per game (Chovy's gold lead on his opponent at 15), W or L under it, and two callouts with Gen.G's
 * Elo win chance (the 8.1 lines: Gen.G won anyway because they were much better; the final was an equal team). Jxmy's
 * second dot and arrow are dropped, because the line no longer talks about the other four.
 * Data: analysis/models-v3/c2_chovy_worlds2026_by_game.csv (golddiffat15, win), c2b_graph_behind_games_by_stage.csv:
 * the 7 games before the final that Chovy was behind, Gen.G won 6 as 74% favourites; the final's 3, lost all 3 as 63%. */
const CG = voClock8(["8", "41c"]);
export const L8C2_DUR = CG.dur + 24;
const GG = [
  ["Invictus_Gaming", -538, 1], ["Hanwha_Life_Esports", -103, 1], ["LYON", -468, 0], ["LYON", 714, 1],
  ["LYON", -1355, 1], ["LYON", 560, 1], ["LYON", 1005, 1], ["LYON", -514, 1], ["Invictus_Gaming", -367, 1],
  ["Invictus_Gaming", 624, 1], ["Invictus_Gaming", -584, 1],
  ["Bilibili_Gaming", 42, 1], ["Bilibili_Gaming", -785, 0], ["Bilibili_Gaming", -129, 0], ["Bilibili_Gaming", -1209, 0],
] as const;
export const GoldByGame: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = CG;
  const X0 = 300, STEP = 92, GAP = 70, Y0 = 560, PPG = 0.2; // zero line, px per gold
  const xg = (i: number) => X0 + i * STEP + (i >= 11 ? GAP : 0);
  const yg = (v: number) => Y0 - v * PPG;
  const head = k(f, 0, 10);
  const spreadA = grow(f, wa(0, "behind"), 38);
  const ring7 = k(f, wa(0, "seven"));
  const wl7 = k(f, wa(0, "six"));
  const callA = k(f, wa(0, "six"));
  const axL = k(f, wa(0, "behind"), 10);
  const tour = k(f, wa(1, "tournament"), 10);
  const fin = k(f, wa(1, "final"));
  const spreadB = grow(f, wa(1, "final"), 30);
  const ring3 = k(f, wa(1, "three"));
  const wl3 = k(f, wa(1, "lost", 2));
  const callB = k(f, wa(1, "lost", 2));
  return (
    <AbsoluteFill>
      <Concrete />
      <JTitle title="CHOVY'S LANE AT WORLDS 2026" sub="GOLD AHEAD OF HIS OPPONENT AT 15 MINUTES, EVERY GAME" o={head} x={560} />
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        {[-1500, -1000, -500, 0, 500, 1000, 1500].map((v) => (
          <g key={v} opacity={v === 0 ? head : axL}>
            <line x1={X0 - 50} x2={xg(14) + 50} y1={yg(v)} y2={yg(v)} stroke="#fff" strokeOpacity={v === 0 ? 0.45 : 0.06} strokeWidth={2} />
            <text x={X0 - 66} y={yg(v) + 7} textAnchor="end" fontFamily={INTER} fontWeight={800} fontSize={24} fill={JX.mute}>{v > 0 ? `+${v.toLocaleString("en-GB")}` : v.toLocaleString("en-GB").replace("-", "−")}</text>
          </g>))}
        <text transform={`translate(${X0 - 150} ${Y0}) rotate(-90)`} textAnchor="middle" fontFamily={INTER} fontWeight={800} fontSize={20} letterSpacing={1} fill={JX.mute} opacity={axL}>GOLD AHEAD AT 15 MIN</text>
        <line x1={(xg(10) + xg(11)) / 2} x2={(xg(10) + xg(11)) / 2} y1={210} y2={1000} stroke="#fff" strokeOpacity={0.18 * fin} strokeWidth={2} strokeDasharray="8 8" />
      </svg>
      {GG.map(([logo, me, win], i) => {
        const isF = i >= 11;
        const sp = isF ? spreadB : spreadA;
        const show = isF ? fin : head;
        const behind = me < 0;
        const dim = isF ? 1 : 1 - 0.6 * fin * (behind ? 1 - tour : 1);
        const ring = behind ? (isF ? ring3 : ring7) : 0;
        const wl = behind ? (isF ? wl3 : wl7) : 0;
        const y1 = yg(me * sp);
        const R = 30;
        return (
          <React.Fragment key={i}>
            <div style={{ position: "absolute", left: xg(i) - R, top: y1 - R, width: 2 * R, height: 2 * R, borderRadius: "50%", overflow: "hidden", opacity: show * dim,
              border: `4px solid ${ring > 0.5 ? JX.red : JX.grey}`, boxSizing: "border-box", background: "#22262A", filter: `grayscale(${1 - ring})` }}>
              <Img src={staticFile("players/chovy.png")} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: "50% 15%" }} />
            </div>
            <div style={{ position: "absolute", left: xg(i) - 26, top: 896, width: 52, height: 52, borderRadius: "50%", background: logo === "Bilibili_Gaming" || logo === "LYON" ? "#1A1C20" : "#E4E4E0", border: "2px solid rgba(255,255,255,0.7)", boxSizing: "border-box", opacity: show * (isF ? 1 : 1 - 0.4 * fin), display: "flex", alignItems: "center", justifyContent: "center" }}>
              <Img src={staticFile(`logos/${logo}.png`)} style={{ width: 38, height: 38, objectFit: "contain" }} />
            </div>
            <div style={{ position: "absolute", left: xg(i) - 30, width: 60, top: 952, textAlign: "center", opacity: wl * dim, fontFamily: OSW, fontWeight: 700, fontSize: 32, color: win ? JX.good : JX.red }}>{win ? "W" : "L"}</div>
          </React.Fragment>
        );
      })}
      <div style={{ position: "absolute", left: (xg(11) + xg(14)) / 2 - 150, width: 300, top: 166, textAlign: "center", opacity: fin }}>
        <Tiny size={26} col={JX.ink}>THE FINAL VS BLG</Tiny>
      </div>
      <div style={{ position: "absolute", left: xg(1), top: 220, opacity: callA * (1 - 0.6 * fin), transform: `translateY(${(1 - callA) * 10}px)` }}>
        <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 64, lineHeight: 1, color: JX.good }}>WON 6 OF 7</div>
      </div>
      <div style={{ position: "absolute", left: xg(11) - 40, top: 220, opacity: callB, transform: `translateY(${(1 - callB) * 10}px)` }}>
        <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 64, lineHeight: 1, color: JX.red }}>LOST 3 OF 3</div>
      </div>
      <Corners />
      <Subs show={sub} ids={["8", "41c"]} texts={CG.texts} clock={CG} />
    </AbsoluteFill>
  );
};

/* ============================== [8n] Chovy and Faker vs their own teammates, favourite losses ==============================
 * Ref: Jxmy eatF7QHwga4 g06 vbar-compare all-in-one-metrics, 6:31.75-6:44.75. Frames opened: g06/strip_p01.jpg,
 * frames/f_06m39.75s.jpg.
 * Measured [F]: title box top centre with pill; each group has its own thin y-axis (0-10, rotated label) and a header of
 * the player's cut-out face over his name in big pale ghost caps; touching pill bars with a round face badge and the value
 * ("+9.1") in the top; bars rise group by group: 6:32.00 group 1, 6:32.75 group 2, 6:33.50 group 3 (each about 0.5 s,
 * ease out, left bar first); "DATA VIA" line at the bottom.
 * Ours: two groups (Chovy, Faker), two bars each (the player, his teammates), rising on the words that say them.
 * Data: analysis/models-v3/c1_graph_chovy_faker_own_vs_mates.csv: in the best of fives each lost as the favourite, how far
 * below his own normal level each player played (combined score, in standard deviations): Chovy 0.49 vs his teammates
 * 0.28 (12 series); Faker 0.23 vs his teammates 0.24 (19 series). c1_graph_mids_gap_in_favourite_losses.csv: Chovy's gap
 * is the biggest of the 16 mids. */
// Council 8.1 fix 2 (2 Dec): the clip now runs on through [8n2] (gap 0.18 s, as cut in draft 8.1) and hard cuts on "farm"
// to three plain rows, each lit as said (MODELS-3 A1, c1_dip_vs_teammates): CS a minute vs his normal (Chovy -0.5, his
// teammates -0.2, same 52 games), deaths about the same, damage share +2% (games 1,000+ behind at 15). Frame 0 shows the
// axes and Chovy's head ("himself") so the cut never opens on an empty ground (03:37 black frame).
const CN = voClock8(["8n", "8n2"], 0.18);
export const L8N_C1_DUR = CN.end(1) + 45;
export const OwnVsMates: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  // Critic round 1: bars hang DOWN from a zero line ("fell", "dropped"), flat fills, no in-bar numbers (never said), each
  // label lands with its word, a gold bracket marks the gap on "biggest".
  const f = useCurrentFrame();
  const { wa } = CN;
  const ZERO = 400, PP = 900, BW = 170;
  const head = k(f, wa(0, "twelve") - 4, 10);
  const axes = 1;
  const rowsCut = wa(1, "farm");
  const cues = [wa(0, "twice"), wa(0, "teammates"), wa(0, "faker"), wa(0, "exactly")];
  const g = cues.map((a) => grow(f, a, 16));
  const lab = cues.map((a) => k(f, a, 8));
  const big = k(f, wa(0, "biggest"));
  const grp = [
    { x: 330, name: "CHOVY", face: "chovy.png", logo: "GenG.png", bars: [{ v: 0.49, col: JX.gold, who: "CHOVY", i: 0 }, { v: 0.28, col: JX.grey, who: "HIS TEAMMATES", i: 1 }] },
    { x: 1170, name: "FAKER", face: "faker.png", logo: "T1.png", bars: [{ v: 0.23, col: JX.red, who: "FAKER", i: 2 }, { v: 0.24, col: JX.grey, who: "HIS TEAMMATES", i: 3 }] },
  ];
  const gHead = [1, k(f, cues[2] - 6, 10)];
  if (f >= rowsCut) return <PlainRows f={f} sub={sub} />;
  const gAx = [axes, gHead[1]];
  const bx = 330 + 60 + 2 * (BW + 10) + 4;
  return (
    <AbsoluteFill>
      <Concrete />
      <JTitle title="WHEN THE FAVOURITE LOSES" sub="HOW FAR BELOW THEIR OWN NORMAL LEVEL THEY PLAYED" o={head} x={560} />
      {grp.map((G, gi) => (
        <React.Fragment key={gi}>
          <div style={{ position: "absolute", left: G.x - 40, width: 560, top: 190, height: 190, overflow: "hidden", opacity: gHead[gi] }}>
            <div style={{ position: "absolute", left: 0, width: 560, top: 40, textAlign: "center", fontFamily: OSW, fontWeight: 700, fontSize: 120, letterSpacing: 8, color: "rgba(255,255,255,0.13)", lineHeight: 1 }}>{G.name}</div>
            <Img src={staticFile(`players/${G.face}`)} style={{ position: "absolute", left: 180, top: 0, width: 200, height: 200, objectFit: "cover", objectPosition: "50% 10%" }} />
          </div>
          <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: gAx[gi] }}>
            {[0, 0.1, 0.2, 0.3, 0.4, 0.5].map((v) => (
              <g key={v}>
                <line x1={G.x - 20} x2={G.x + 480} y1={ZERO + v * PP} y2={ZERO + v * PP} stroke="#fff" strokeOpacity={v === 0 ? 0.7 : 0.08} strokeWidth={v === 0 ? 4 : 2} />
                <text x={G.x - 32} y={ZERO + v * PP + 9} textAnchor="end" fontFamily={INTER} fontWeight={800} fontSize={26} fill={JX.mute}>{v === 0 ? "0" : `−${v.toFixed(1)}`}</text>
              </g>))}
            <text transform={`translate(${G.x - 100} ${ZERO + 0.25 * PP}) rotate(-90)`} textAnchor="middle" fontFamily={INTER} fontWeight={800} fontSize={24} letterSpacing={1} fill={JX.mute}>SD BELOW NORMAL</text>
          </svg>
          {G.bars.map((b, j) => {
            const x = G.x + 60 + j * (BW + 10);
            const h = b.v * PP * g[b.i];
            return (
              <React.Fragment key={j}>
                {h > 0 && <div style={{ position: "absolute", left: x, top: ZERO, width: BW, height: h, borderRadius: `0 0 ${BW / 2}px ${BW / 2}px`, background: b.col }} />}
                {h > 100 && (
                  <div style={{ position: "absolute", left: x + BW / 2 - 40, top: ZERO + h - 92, width: 80, height: 80, borderRadius: "50%", overflow: "hidden", border: `4px solid ${JX.ink}`, boxSizing: "border-box", background: "#1A1C20", opacity: lab[b.i], display: "flex", alignItems: "center", justifyContent: "center" }}>
                    {b.who === "HIS TEAMMATES"
                      ? <Img src={staticFile(`logos/${G.logo}`)} style={{ width: 54, height: 54, objectFit: "contain" }} />
                      : <Img src={staticFile(`players/${G.face}`)} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: "50% 15%" }} />}
                  </div>)}
                <div style={{ position: "absolute", left: x - 20, width: BW + 40, top: ZERO + 0.5 * PP + 24, textAlign: "center", opacity: lab[b.i] }}>
                  <Tiny size={30} col={b.who === "HIS TEAMMATES" ? JX.mute : JX.ink}>{b.who}</Tiny>
                </div>
              </React.Fragment>
            );
          })}
        </React.Fragment>
      ))}
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: big }}>
        <path d={`M ${bx} ${ZERO + 0.28 * PP} H ${bx + 26} V ${ZERO + 0.49 * PP} H ${bx}`} fill="none" stroke={JX.gold} strokeWidth={5} />
      </svg>
      <div style={{ position: "absolute", left: bx + 44, top: ZERO + 0.385 * PP - 46, opacity: big, transform: `translateX(${(1 - big) * 12}px)` }}>
        <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 46, color: JX.gold, lineHeight: 1 }}>BIGGEST GAP</div>
        <Tiny size={26} col={JX.gold}>OF THE 16 MIDS</Tiny>
      </div>
      <Corners />
      <Subs show={sub} ids={["8n", "8n2"]} texts={CN.texts} clock={CN} />
    </AbsoluteFill>
  );
};

const PlainRows: React.FC<{ f: number; sub: boolean }> = ({ f, sub }) => {
  const { wa } = CN;
  const rows = [
    { stat: "CS A MINUTE", note: "VS HIS NORMAL", a: wa(1, "farm"), c: "−0.5", cAt: wa(1, "half"), m: "−0.2", mAt: wa(1, "normal"), span: false, cCol: JX.gold },
    { stat: "DEATHS", note: "VS HIS TEAMMATES", a: wa(1, "die"), c: "ABOUT THE SAME", cAt: wa(1, "teammates"), m: "", mAt: 0, span: true, cCol: JX.gold },
    { stat: "DAMAGE SHARE", note: "OF HIS TEAM'S DAMAGE", a: wa(1, "damage"), c: "+2%", cAt: wa(1, "damage"), m: "", mAt: 0, span: false, cCol: JX.gold },
  ];
  const X0 = 250, CX = 1010, MX = 1400, CW = 330, ROW0 = 330, RH = 190;
  const colC = 1, colM = k(f, wa(1, "normal"), 8);
  return (
    <AbsoluteFill>
      <Concrete />
      <JTitle title="WHEN THE FAVOURITE LOSES" sub="WHAT DROPS" o={1} x={560} />
      <div style={{ position: "absolute", left: CX, width: CW, top: 190, height: 110, display: "flex", flexDirection: "column", alignItems: "center", gap: 6, opacity: colC }}>
        <Img src={staticFile("players/chovy.png")} style={{ width: 76, height: 76, borderRadius: "50%", objectFit: "cover", objectPosition: "50% 12%", border: `3px solid ${JX.gold}` }} />
        <Tiny size={28}>CHOVY</Tiny>
      </div>
      <div style={{ position: "absolute", left: MX, width: CW, top: 190, height: 110, display: "flex", flexDirection: "column", alignItems: "center", gap: 6, opacity: colM }}>
        <div style={{ width: 76, height: 76, borderRadius: "50%", background: "#1A1C20", display: "flex", alignItems: "center", justifyContent: "center", border: "3px solid #555" }}>
          <Img src={staticFile("logos/GenG.png")} style={{ width: 50, height: 50, objectFit: "contain" }} />
        </div>
        <Tiny size={28} col={JX.mute}>HIS TEAMMATES</Tiny>
      </div>
      {rows.map((r, i) => {
        const o = k(f, r.a, 8), oc = k(f, r.cAt, 8), om = r.m ? k(f, r.mAt, 8) : 0;
        const y = ROW0 + i * RH;
        const lit = oc > 0;
        return (
          <div key={i} style={{ position: "absolute", left: X0, top: y, width: 1480, height: RH - 30, opacity: o, transform: `translateY(${(1 - o) * 14}px)` }}>
            <div style={{ position: "absolute", inset: 0, background: lit ? "rgba(255,255,255,0.07)" : "rgba(255,255,255,0.03)", borderLeft: `8px solid ${lit ? r.cCol : "#444"}` }} />
            <div style={{ position: "absolute", left: 40, top: 26, fontFamily: OSW, fontWeight: 700, fontSize: 64, color: JX.ink, lineHeight: 1 }}>{r.stat}</div>
            <div style={{ position: "absolute", left: 42, top: 104 }}><Tiny size={24} col={JX.mute}>{r.note}</Tiny></div>
            <div style={{ position: "absolute", left: CX - X0, width: r.span ? MX + CW - CX : CW, top: 0, height: RH - 30, display: "flex", alignItems: "center", justifyContent: "center", opacity: oc, transform: `scale(${0.85 + 0.15 * oc})` }}>
              <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: r.span ? 64 : 96, color: r.cCol, lineHeight: 1, whiteSpace: "nowrap" }}>{r.c}</div>
            </div>
            {r.m && (
              <div style={{ position: "absolute", left: MX - X0, width: CW, top: 0, height: RH - 30, display: "flex", alignItems: "center", justifyContent: "center", opacity: om }}>
                <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 80, color: JX.mute, lineHeight: 1 }}>{r.m}</div>
              </div>)}
          </div>
        );
      })}
      <Corners />
      <Subs show={sub} ids={["8n", "8n2"]} texts={CN.texts} clock={CN} />
    </AbsoluteFill>
  );
};

/* ============================== [18] knight vs Chovy, game 4 of the Worlds 2026 final ==============================
 * Ref: Jxmy "The Greatest MVP Race of Our Time" (GPH4nK5sQ-8) g01 head-to-head box-score-stats two-player board,
 * 2:21.75-2:29.75. Frames opened: g01/strip_p01.jpg, frames/f_02m24.75s.jpg.
 * Measured [F]: 2:21.75 hard cut to the whole board: a team-colour strip down each outer edge, each player's big photo
 * standing on the bottom edge, his name in small white caps above; a dark centre column with a thin condensed title and a
 * hairline under it; rows of "value  STAT  value", values white heavy italic, the stat in small caps between, a round
 * green tick beside the better value. Holds still for 8 s.
 * The only change: Jxmy's rows are all on at the cut; ours land row by row as they are said (rule R4, screen = speech).
 * Data: analysis/models-v3/c18_final_chovy_knight_by_game.csv (Oracle's Elixir), game 4: knight +1,209 gold at 15, CS -2
 * (Chovy +2), kill participation 90.5% vs 54.5%. Champions from analysis/lastpick/raw/players_2026.csv (Leaguepedia):
 * game 4 Finals_1_4, Chovy Akali (5/4/1), knight Twisted Fate (2/1/17), which confirms ay's note 13. */
const CK18 = voClock8(["18"]);
export const L18C18_DUR = CK18.dur + 20;
const BLG = "#2FA8E0";
export const KnightBoard: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = CK18;
  const head = k(f, wa(0, "knight") - 4, 8), headR = k(f, wa(0, "game") - 4, 8);
  // Critic round 1: only what's said. Chovy's mirror gold and his 55% KP were never said, so his side shows a dash there;
  // the CS row is "EVEN" (the line says "the same CS").
  const rows = [
    { l: "TWISTED FATE", stat: "CHAMPION", r: "AKALI", a: [wa(0, "twisted"), wa(0, "akali")], tick: 0 },
    { l: "+1.2K", stat: "GOLD AT 15", r: "—", a: [wa(0, "twelve"), wa(0, "twelve") + 6], tick: 1 },
    { l: "EVEN", stat: "CS AT 15", r: "EVEN", a: [wa(0, "same"), wa(0, "same")], tick: 0 },
    { l: "91%", stat: "IN BLG'S KILLS", r: "—", a: [wa(0, "ninety"), wa(0, "ninety") + 6], tick: 1 },
  ];
  const ROW0 = 330, RH = 150;
  const Tick: React.FC<{ o: number }> = ({ o }) => (
    <div style={{ width: 46, height: 46, borderRadius: "50%", background: "#2BB24C", display: "flex", alignItems: "center", justifyContent: "center", opacity: o, transform: `scale(${0.6 + 0.4 * o})` }}>
      <svg width={26} height={26}><path d="M4 13 L10 19 L22 6" stroke="#fff" strokeWidth={4} fill="none" strokeLinecap="round" strokeLinejoin="round" /></svg>
    </div>
  );
  return (
    <AbsoluteFill style={{ background: "#151617" }}>
      <div style={{ position: "absolute", left: 0, top: 0, width: 170, height: 1080, background: BLG, opacity: head }} />
      <div style={{ position: "absolute", right: 0, top: 0, width: 170, height: 1080, background: JX.gold, opacity: headR }} />
      <div style={{ position: "absolute", left: 170, top: 0, width: 360, height: 1080, background: "#1E2023", opacity: head }} />
      <div style={{ position: "absolute", right: 170, top: 0, width: 360, height: 1080, background: "#1E2023", opacity: headR }} />
      <Img src={staticFile("players/knight-zhuo-ding.png")} style={{ position: "absolute", left: 40, top: 420, width: 660, height: 660, objectFit: "cover", objectPosition: "50% 0%", opacity: head }} />
      <Img src={staticFile("players/chovy.png")} style={{ position: "absolute", right: 40, top: 420, width: 660, height: 660, objectFit: "cover", objectPosition: "50% 0%", opacity: headR }} />
      <div style={{ position: "absolute", left: 170, width: 360, top: 40, textAlign: "center", opacity: head }}><Tiny size={34}>KNIGHT</Tiny></div>
      <div style={{ position: "absolute", right: 170, width: 360, top: 40, textAlign: "center", opacity: headR }}><Tiny size={34}>CHOVY</Tiny></div>
      <div style={{ position: "absolute", left: 530, width: 860, top: 50, textAlign: "center", opacity: headR }}>
        <div style={{ fontFamily: OSW, fontWeight: 400, fontSize: 76, letterSpacing: 1, color: JX.ink, lineHeight: 1 }}>THE FINAL, GAME 4</div>
        <div style={{ width: 520, height: 2, background: "rgba(255,255,255,0.6)", margin: "14px auto 0" }} />
      </div>
      {rows.map((r, i) => {
        const oL = k(f, r.a[0], 8), oR = k(f, r.a[1], 8), oS = Math.max(oL, oR);
        const y = ROW0 + i * RH;
        const small = r.l.length > 6;
        return (
          <React.Fragment key={i}>
            <div style={{ position: "absolute", left: 500, width: 330, top: y, height: 90, display: "flex", alignItems: "center", justifyContent: "flex-end", gap: 16, whiteSpace: "nowrap", opacity: oL }}>
              {r.tick ? <Tick o={k(f, r.a[1] + 8, 8)} /> : null}
              <div style={{ ...ITAL, fontSize: small ? 44 : 68, color: JX.ink }}>{r.l}</div>
            </div>
            <div style={{ position: "absolute", left: 840, width: 240, top: y, height: 90, display: "flex", alignItems: "center", justifyContent: "center", textAlign: "center", opacity: oS }}>
              <div style={{ fontFamily: INTER, fontWeight: 800, fontSize: 32, letterSpacing: 1, color: JX.mute, lineHeight: 1.1 }}>{r.stat}</div>
            </div>
            <div style={{ position: "absolute", left: 1090, width: 330, top: y, height: 90, display: "flex", alignItems: "center", justifyContent: "flex-start", gap: 16, whiteSpace: "nowrap", opacity: oR }}>
              <div style={{ ...ITAL, fontSize: small ? 44 : 68, color: r.r === "—" ? JX.mute : JX.ink }}>{r.r}</div>
            </div>
          </React.Fragment>
        );
      })}
      <Subs show={sub} ids={["18"]} texts={CK18.texts} clock={CK18} />
    </AbsoluteFill>
  );
};

/* ============================== [U1] underdogs vs Elo in finals, knockouts and game fives ==============================
 * Ref: Jxmy "We Are Witnessing The Worst Pro Sports Team Of All-Time" (4lbvnNVGd-I) g04 record-counter sharks-vs-pistons,
 * 4:19-4:31. Frames opened: g04/strip_p01.jpg, frames/f_04m30.00s.jpg.
 * Measured [F]: near-black teal ground; 4:19.75 the round logo slides in from the left (about 0.5 s); the name in small
 * bold italic caps with a thin italic line under it; "9 - 24" types in left to right with a cursor (about 0.75 s), with
 * WINS / LOSSES in thin italic under it; "WIN PERCENTAGE" types, then "27.2%" types (4:22.00-4:22.75); 4:24.25-4:24.75 the
 * first row slides up and the second row's logo slides in under it, and its numbers type in the same way. Big numbers in
 * white medium italic, no boxes, no bars.
 * Ours: one row per context, each typing in as it's said; the right number is what Elo expected. Numbers rounded as
 * spoken (critic round 1): 40.2 -> 40, 38.1 -> 38, 43.2 -> 43; game counts dropped (never said).
 * Data: analysis/models-v3/c4_underdogs.json: finals 731 games, won 40.5%, Elo 40.2%; Worlds/MSI knockouts 567, 38.1 vs
 * 38.1; underdogs_game5_big 322, 43.2 vs 43.2. */
const CU1 = voClock8(["U1"]);
export const LU1_DUR = CU1.dur + 20;
const TEAL0 = "#0E1414";
const typed = (s: string, p: number) => s.slice(0, Math.round(s.length * Math.max(0, Math.min(1, p))));
export const UnderdogCounter: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = CU1;
  const T = (a: number, n = 18) => interpolate(f, [a, a + n], [0, 1], clamp);
  const rows = [
    { glyph: "F", col: "#B8901E", name: "FINALS", won: "40.5%", elo: "40%", a: [wa(0, "finals") - 4, wa(0, "forty"), wa(0, "says")] },
    { glyph: "KO", col: JX.blue, name: "WORLDS AND MSI KNOCKOUTS", won: "38%", elo: "38%", a: [wa(0, "knockouts") - 4, wa(0, "thirty"), wa(0, "exactly")] },
    { glyph: "G5", col: JX.purple, name: "GAME FIVES", won: "43%", elo: "43%", a: [wa(0, "fives") - 4, wa(0, "three"), wa(0, "also")] },
  ];
  const RH = 270;
  const nRows = interpolate(f, [rows[0].a[0], rows[0].a[0] + 14], [0, 1], { ...clamp, easing: easeOut }) + interpolate(f, [rows[1].a[0], rows[1].a[0] + 14], [0, 1], { ...clamp, easing: easeOut }) + interpolate(f, [rows[2].a[0], rows[2].a[0] + 14], [0, 1], { ...clamp, easing: easeOut });
  const top0 = 540 - (Math.max(1, nRows) * RH) / 2 + 50;
  const caret = (t: number) => (t > 0 && t < 1 ? "|" : "");
  return (
    <AbsoluteFill style={{ background: TEAL0 }}>
      <div style={{ position: "absolute", left: 0, width: 1920, top: 50, textAlign: "center", opacity: k(f, wa(0, "underdogs"), 10) }}>
        <div style={{ ...ITAL, fontSize: 44, color: JX.ink }}>UNDERDOGS WITH NOTHING TO LOSE</div>
      </div>
      {rows.map((r, i) => {
        const slide = interpolate(f, [r.a[0], r.a[0] + 14], [0, 1], { ...clamp, easing: easeOut });
        if (slide <= 0) return null;
        const y = top0 + i * RH;
        const tN = T(r.a[0] + 6, 14), tW = T(r.a[1], 14), tE = T(r.a[2], 14);
        return (
          <div key={i} style={{ position: "absolute", left: 0, top: y, width: 1920, height: RH }}>
            <div style={{ position: "relative", left: 620 - (1 - slide) * 260, opacity: slide }}><Badge x={80} y={105} r={86} col={r.col} text={r.glyph} size={52} /></div>
            <div style={{ position: "absolute", left: 840, top: 14 }}>
              <div style={{ fontFamily: INTER, fontStyle: "italic", fontWeight: 800, fontSize: 38, color: JX.ink, whiteSpace: "nowrap" }}>{typed(r.name, tN)}{caret(tN)}</div>
            </div>
            <div style={{ position: "absolute", left: 840, top: 80 }}>
              <div style={{ fontFamily: INTER, fontStyle: "italic", fontWeight: 400, fontSize: 34, color: JX.mute, whiteSpace: "nowrap" }}>{typed("UNDERDOGS WON", tW * 2)}</div>
              <div style={{ fontFamily: INTER, fontStyle: "italic", fontWeight: 600, fontSize: 100, color: JX.ink, lineHeight: 1 }}>{typed(r.won, tW * 2 - 0.6)}{caret(tW * 2 - 0.6)}</div>
            </div>
            <div style={{ position: "absolute", left: 1340, top: 80 }}>
              <div style={{ fontFamily: INTER, fontStyle: "italic", fontWeight: 400, fontSize: 34, color: JX.mute, whiteSpace: "nowrap" }}>{typed("ELO EXPECTED", tE * 2)}</div>
              <div style={{ fontFamily: INTER, fontStyle: "italic", fontWeight: 600, fontSize: 100, color: JX.mute, lineHeight: 1 }}>{typed(r.elo, tE * 2 - 0.6)}{caret(tE * 2 - 0.6)}</div>
            </div>
          </div>
        );
      })}
      <Subs show={sub} ids={["U1"]} texts={CU1.texts} clock={CU1} />
    </AbsoluteFill>
  );
};

/* ============================== [U2] the same lead at 15, in a big game: underdogs vs favourites ==============================
 * Ref: Jxmy GPH4nK5sQ-8 g13 head-to-head ceiling-vs-floor-raising, 11:00-11:18.5. Frames opened: g13/strip_p01.jpg,
 * frames/f_11m12.00s.jpg.
 * Measured [F]: dark ground; small white heavy title at the top, a thin italic line under it; two narrow vertical number
 * lines in the centre (tick every 1, small grey numbers), each team a small logo at its value, the highlighted team's two
 * values ("+5.8 WITHOUT", "+18.3 WITH") in orange or yellow heavy caps with a thin arrow between them; huge orange/yellow
 * heavy caps beside each player ("GREAT TO GREATEST", "BAD TO GREAT"), the right side first (11:02.5-11:03.5, built word
 * by word), then the left (11:06-11:07).
 * Ours: no photos (no player is named here), so the big caps carry each side. Each column starts at 0 (a normal game) and
 * the dot drops to the big-game value on the word that says it.
 * Data: analysis/models-v3/c4b_graph_ahead_at_15_big_vs_normal.csv (logistic model of winning from the lead at 15 and Elo,
 * big game vs normal game): underdog ahead -5.0 points of win chance at the normal rate (-7.8 to -2.3; 7,254 games, 1,977
 * big); favourite ahead -0.3 (-2.1 to +1.5; 10,558 games). */
const CU2 = voClock8(["U2"]);
export const LU2_DUR = CU2.dur + 20;
const ORNG = "#E8762C", YEL = "#F2C230";
export const AheadColumns: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = CU2;
  const head = k(f, wa(0, "underdog") - 4, 10);
  const Y0 = 330, PPU = 85; // y of +1 ... value v at Y0 + (1 - v) * PPU
  const yv = (v: number) => Y0 + (1 - v) * PPU;
  const cols = [
    { x: 840, col: ORNG, v: -5.0, ci: [-7.8, -2.3], big: ["UNDERDOG", "AHEAD"], a: [wa(0, "underdog"), wa(0, "five")], side: "L", txt: "−5%" },
    { x: 1080, col: YEL, v: -0.3, ci: [-2.1, 1.5], big: ["FAVOURITE", "AHEAD"], a: [wa(0, "favourites"), wa(0, "problem")], side: "R", txt: "NO DROP" },
  ];
  return (
    <AbsoluteFill style={{ background: "#141513" }}>
      <div style={{ position: "absolute", left: 0, width: 1920, top: 40, textAlign: "center", opacity: head }}>
        <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 56, letterSpacing: 1, color: JX.ink }}>THE SAME LEAD AT 15, IN A BIG GAME</div>
      </div>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: head }}>
        {cols.map((c) => (
          <g key={c.x}>
            {Array.from({ length: 8 }, (_, j) => 1 - j).map((v) => (
              <g key={v}>
                <line x1={c.x - (v === 0 ? 30 : 16)} x2={c.x + (v === 0 ? 30 : 16)} y1={yv(v)} y2={yv(v)} stroke="#fff" strokeOpacity={v === 0 ? 0.8 : 0.4} strokeWidth={v === 0 ? 4 : 3} />
                <text x={c.x + (c.side === "L" ? -40 : 40)} y={yv(v) + 9} textAnchor={c.side === "L" ? "end" : "start"} fontFamily={INTER} fontWeight={700} fontSize={26} fill={JX.mute}>{v > 0 ? `+${v}%` : v < 0 ? `−${-v}%` : "0"}</text>
              </g>))}
          </g>))}
      </svg>
      {cols.map((c, i) => {
        const on = k(f, c.a[0], 10);
        const drop = interpolate(f, [c.a[1], c.a[1] + 20], [0, 1], { ...clamp, easing: easeOut });
        const y = yv(c.v * drop);
        const L = c.side === "L";
        const moves = Math.abs(c.v) >= 1;
        return (
          <React.Fragment key={i}>
            <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
              {moves && drop > 0.05 && <line x1={c.x} x2={c.x} y1={yv(0) + 20} y2={y - 20} stroke={c.col} strokeWidth={6} opacity={on} />}
              {moves && <circle cx={c.x} cy={yv(0)} r={14} fill="none" stroke={c.col} strokeWidth={4} opacity={on * (drop > 0.05 ? 1 : 0)} />}
              <circle cx={c.x} cy={y} r={16} fill={c.col} opacity={on} />
            </svg>
            <div style={{ position: "absolute", [L ? "right" : "left"]: L ? 1920 - c.x + 140 : c.x + 140, top: yv(c.v) - 28, textAlign: L ? "right" : "left", opacity: drop >= 0.95 ? on : 0, whiteSpace: "nowrap" } as React.CSSProperties}>
              <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 52, color: c.col, lineHeight: 1 }}>{c.txt}</div>
            </div>
            <div style={{ position: "absolute", [L ? "right" : "left"]: L ? 1920 - c.x + 300 : c.x + 300, top: 150, textAlign: L ? "right" : "left", opacity: on } as React.CSSProperties}>
              {c.big.map((w, j) => (
                <div key={j} style={{ fontFamily: OSW, fontWeight: 700, fontSize: 96, lineHeight: 0.95, whiteSpace: "nowrap", color: c.col, opacity: k(f, c.a[0] + j * 5, 8) }}>{w}</div>
              ))}
            </div>
          </React.Fragment>
        );
      })}
      <div style={{ position: "absolute", left: 870, width: 180, top: yv(0) - 30, textAlign: "center", opacity: k(f, wa(0, "normal"), 10), fontFamily: INTER, fontWeight: 800, fontSize: 24, lineHeight: 1.1, letterSpacing: 1, color: JX.ink }}>NORMAL<br />GAME = 0</div>
      <Subs show={sub} ids={["U2"]} texts={CU2.texts} clock={CU2} />
    </AbsoluteFill>
  );
};

/* ============================== [45]-[46b] late first time picks in clutch games: mixing players, then each vs himself ==============================
 * Ref: Jxmy "Luka Doncic Is The Worst Defender In NBA History" (Rlyp8PLqFS0) g07 diverging-bars impact-on-team-defense,
 * 7:41-8:01. Frames opened: g07/strip_p01.jpg, strip_p02.jpg (0.25 s tiles; the full-size frames were not kept) and the
 * style sheet style-sheets/diverging-bars_p1.jpg (7:46, 7:53, 8:00 at 320 px).
 * Measured [F]: 7:42.50 cut to the light title box (dark caps, dark pill) top left of centre; a dotted value axis along the
 * top; one vertical zero line; horizontal bars growing out of the zero line one at a time (about 0.25 s each, 7:43-7:51),
 * green to the left, red to the right; a small dark value tag with a face badge at each bar's end; row names in small caps
 * by the zero line. Holds from 7:51.
 * Ours: one row (the 8.1 lines name only the high-spread pick). In [45] it grows left in red (mixing players); on "himself" it pulls back into the zero line and grows
 * right in green ([46b], each player against his own comfort picks in the same month). The flip is the Simpson's paradox.
 * Data: analysis/models-v3/c3_graph_late_clutch_comfort_vs_first_time.csv, late_important: first_high_spread looks -3.1,
 * fair +3.4 (-2.1 to +8.8; 1,269 picks vs 8,738 comfort); first_blind_safe looks -3.0, fair +2.0 (-4.9 to +8.9; 749). */
const C45 = voClock8(["45", "46b"]);
export const L45C3_DUR = C45.dur + 20;
export const FirstTimeFlip: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  // Critic round 1: the red bar stays as a dim ghost after "himself"; "no less" shows the likely range crossing zero, the
  // green bar grows on "more", and on "flips" the ghost swings across zero into it. Values as spoken (-3%); the +3.4 tag
  // is gone (never said). Labels land on their words; flat fills.
  const f = useCurrentFrame();
  const { wa } = C45;
  const head = k(f, 0, 10);
  const ZX = 840, PPU = 84, Y = 420, BH = 150;
  const flip = wa(1, "himself");
  const r = { a: -3.1, b: 3.4, lo: -2.1, hi: 8.8 };
  const ca = wa(0, "three"), cLess = wa(1, "less"), cMore = wa(1, "more"), cFlips = wa(1, "flips");
  const gA = interpolate(f, [ca, ca + 12], [0, 1], { ...clamp, easing: easeOut });
  const gB = interpolate(f, [cMore, cMore + 14], [0, 1], { ...clamp, easing: easeOut });
  const ghostO = interpolate(f, [flip, flip + 10], [1, 0.28], clamp);
  const sw = interpolate(f, [cFlips, cFlips + 14], [0, 1], { ...clamp, easing: easeOut });
  const ghostV = r.a + (r.b - r.a) * sw;
  const range = k(f, cLess, 10);
  const stageA = k(f, wa(0, "compare"));
  const stageB = k(f, flip + 10);
  const simp = k(f, wa(1, "simpson"));
  const labA = k(f, wa(0, "first"), 8) * (1 - k(f, flip, 8));
  const labB = k(f, wa(1, "high"), 8), labB2 = k(f, wa(1, "right"), 8);
  const dirO = k(f, ca, 8);
  const who = f < flip ? "A" : "HIS";
  const Bar: React.FC<{ v: number; col: string; o: number }> = ({ v, col, o }) => {
    const w = Math.abs(v) * PPU;
    return w > 0.5 ? <div style={{ position: "absolute", left: v < 0 ? ZX - w : ZX, top: Y, width: w, height: BH, background: col, opacity: o }} /> : null;
  };
  return (
    <AbsoluteFill>
      <Concrete />
      <JTitle title="LATE FIRST TIME PICKS IN CLUTCH GAMES" sub="WIN RATE COMPARED WITH A COMFORT PICK" o={head} x={400} />
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: head }}>
        {[-5, -4, -3, -2, -1, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9].map((v) => (
          <g key={v}>
            <circle cx={ZX + v * PPU} cy={300} r={4} fill={JX.mute} />
            <text x={ZX + v * PPU} y={282} textAnchor="middle" fontFamily={INTER} fontWeight={800} fontSize={22} fill="#B5B1A6">{v > 0 ? `+${v}%` : v < 0 ? `−${-v}%` : "0"}</text>
            <line x1={ZX + v * PPU} x2={ZX + v * PPU} y1={310} y2={740} stroke="#fff" strokeOpacity={v === 0 ? 0 : 0.05} strokeWidth={2} />
          </g>))}
        <line x1={ZX} x2={ZX} y1={310} y2={750} stroke="#fff" strokeOpacity={0.55} strokeWidth={3} />
      </svg>
      <div style={{ position: "absolute", left: ZX - 600, width: 580, top: 690, textAlign: "right", opacity: dirO }}><Tiny size={24} col={JX.red}>◀ WORSE THAN {who} COMFORT PICK</Tiny></div>
      <div style={{ position: "absolute", left: ZX + 20, width: 580, top: 690, textAlign: "left", opacity: dirO }}><Tiny size={24} col={JX.good}>BETTER THAN {who} COMFORT PICK ▶</Tiny></div>
      {/* stage A bar, then its ghost; on "flips" the ghost swings across zero */}
      <Bar v={ghostV * gA} col={sw > 0 ? JX.good : JX.red} o={f < flip ? 1 : ghostO * (1 - sw * 0.5)} />
      <Bar v={r.b * gB} col={JX.good} o={1} />
      {f < flip + 10 && gA > 0 && (
        <div style={{ position: "absolute", left: ZX + r.a * gA * PPU - 176, top: Y + BH / 2 - 36, width: 162, height: 72, background: "#121315", border: `2px solid ${JX.red}`, display: "flex", alignItems: "center", justifyContent: "center", opacity: k(f, ca + 8, 6) * (1 - k(f, flip, 8)) }}>
          <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 50, color: JX.ink }}>−3%</div>
        </div>)}
      <div style={{ position: "absolute", left: ZX + r.lo * PPU, top: Y + BH + 22, width: (r.hi - r.lo) * PPU, height: 0, borderTop: `4px solid ${JX.ink}`, opacity: range }}>
        <div style={{ position: "absolute", left: -2, top: -14, width: 4, height: 24, background: JX.ink }} />
        <div style={{ position: "absolute", right: -2, top: -14, width: 4, height: 24, background: JX.ink }} />
        <div style={{ position: "absolute", left: (r.hi - r.lo) * PPU + 14, top: -16, whiteSpace: "nowrap" }}><Tiny size={24} col={JX.ink}>LIKELY RANGE</Tiny></div>
      </div>
      <div style={{ position: "absolute", left: ZX + 22, top: Y + 22, opacity: labA }}>
        <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 44, letterSpacing: 1, color: JX.ink, lineHeight: 1.05 }}>FIRST TIME PICK</div>
        <Tiny size={24} col="#B5B1A6">LATE IN THE DRAFT</Tiny>
      </div>
      <div style={{ position: "absolute", right: 1920 - ZX + 22, top: Y + 22, textAlign: "right", whiteSpace: "nowrap" }}>
        <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 44, letterSpacing: 1, color: JX.ink, lineHeight: 1.05, opacity: labB }}>FIRST TIME, HIGH SPREAD</div>
        <div style={{ opacity: labB2 }}><Tiny size={24} col="#B5B1A6">ONLY GOOD IN THE RIGHT MATCHUP</Tiny></div>
      </div>
      <div style={{ position: "absolute", left: 0, width: 1920, top: 790, textAlign: "center" }}>
        <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 40, letterSpacing: 1.5, color: JX.ink, opacity: stageA * (1 - k(f, flip, 6)), position: "absolute", left: 0, width: 1920 }}>MIXING ALL THE PLAYERS TOGETHER</div>
        <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 40, letterSpacing: 1.5, color: JX.good, opacity: stageB, position: "absolute", left: 0, width: 1920 }}>EACH PRO AGAINST HIMSELF, SAME MONTH</div>
        <div style={{ position: "absolute", left: 0, width: 1920, top: 70, opacity: simp, fontFamily: OSW, fontWeight: 700, fontSize: 56, letterSpacing: 2, color: JX.gold }}>SIMPSON'S PARADOX</div>
      </div>
      <Corners />
      <Subs show={sub} ids={["45", "46b"]} texts={C45.texts} clock={C45} />
    </AbsoluteFill>
  );
};

/* ============================== [19b] after losing a game: 43.6% won the next, the model expected 43.4% ==============================
 * Ref: Jxmy "Are NBA Players Today Actually Better Than Players Of The Past?" (WyYOm44eQyI) g02 big-number 25-5-5 count-in,
 * 3:47.5-3:53. Frames opened: g02/strip_p01.jpg (0.25 s tiles).
 * Measured [F]: 3:47.50 hard cut to a plain dark grey ground; 3:48.50 "25" switches on (no motion) in the centre, cream
 * condensed numerals with a tiny caps label under them; 3:49.00 it has moved left and "5" switches on beside it, 3:49.50 the
 * last "5"; each number lands on its word, then holds.
 * Data: analysis/models-v3/c5_tilt.json after_losing_a_game_all: 12,113 games, won 43.6%, the model (team strength only,
 * learning from the games already played) 43.4%. */
const C19 = voClock8(["19b"]);
export const L19B_DUR = C19.dur + 20;
export const NextGame: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = C19;
  const a1 = wa(0, "forty"), a2 = wa(0, "model");
  const on1 = f >= a1 ? 1 : 0, on2 = f >= a2 ? 1 : 0;
  const shift = interpolate(f, [a2 - 4, a2], [0, 1], { ...clamp, easing: easeOut });
  const CRM = "#EDE8D8";
  const Num: React.FC<{ v: string; l: string; x: number; o: number; col?: string }> = ({ v, l, x, o, col = CRM }) => (
    <div style={{ position: "absolute", left: x - 300, width: 600, top: 400, textAlign: "center", opacity: o }}>
      <div style={{ fontFamily: OSW, fontWeight: 500, fontSize: 210, lineHeight: 1, color: col }}>{v}</div>
      <div style={{ fontFamily: INTER, fontWeight: 800, fontSize: 34, letterSpacing: 1.5, color: col, marginTop: 10, whiteSpace: "nowrap" }}>{l}</div>
    </div>
  );
  return (
    <AbsoluteFill style={{ background: "#1F201E" }}>
      <Num v="43.6%" l="WON THE NEXT GAME" x={960 - 330 * shift} o={on1} />
      <Num v="43.4%" l="THE MODEL EXPECTED" x={960 + 330} o={on2} col={JX.mute} />
      <div style={{ position: "absolute", left: 0, width: 1920, top: 730, textAlign: "center", opacity: on1, fontFamily: INTER, fontWeight: 700, fontSize: 28, letterSpacing: 1.5, color: "#B5B1A6" }}>AFTER A LOSS · 12,113 GAMES</div>
      <Subs show={sub} ids={["19b"]} texts={C19.texts} clock={C19} />
    </AbsoluteFill>
  );
};

/* ============================== [S3] the home crowd: host region teams at every Worlds and MSI ==============================
 * Ref: Jxmy "Are NBA Players Getting Too Good At Basketball?" (NKrTSqZXOI8) g05 dot-plot 130-point-games strip builds,
 * 4:48.5-5:17.5. Frames opened: g05/strip_p01.jpg, frames/f_05m17.50s.jpg.
 * Measured [F]: black ground; heavy italic white title with an italic year line under it; one thin horizontal timeline
 * with orange italic month names under its ticks; each game a thin white spike up or down from the line with a small
 * italic caps label at its tip ("137 - CLIPPERS"); spikes switch on one at a time in date order (about 0.25-0.5 s apart,
 * 4:49-4:55), then hold.
 * The change: Jxmy's spike lengths only stagger the labels; ours are the data (host teams' win rate above or below Elo),
 * so a light % scale sits on the left. On "LCS" the LCS-hosted events turn red and the rest dim.
 * Data: analysis/models-v3/c6c_graph_host_region_by_event.csv (above = won minus Elo expected, in %), c6_new_angles.json
 * c_home_effect_pts: -2.6 (-7.3 to +2.1; 551 home games vs 1,866 away). */
const CS3 = voClock8(["S3"]);
export const LS3_DUR = CS3.dur + 20;
const HOST = [
  ["MSI", 2015, "LCS", -33.5], ["MSI", 2016, "LPL", 1.8], ["MSI", 2018, "LEC", -20.1], ["MSI", 2022, "LCK", 5.5], ["MSI", 2023, "LEC", -2.0],
  ["MSI", 2024, "LPL", -1.3], ["MSI", 2026, "LCK", 6.8], ["WORLDS", 2015, "LEC", -3.3], ["WORLDS", 2016, "LCS", -13.1], ["WORLDS", 2017, "LPL", 5.5],
  ["WORLDS", 2018, "LCK", -6.0], ["WORLDS", 2019, "LEC", 3.0], ["WORLDS", 2020, "LPL", 8.2], ["WORLDS", 2022, "LCS", -11.7], ["WORLDS", 2023, "LCK", 12.8],
  ["WORLDS", 2024, "LEC", -7.8], ["WORLDS", 2025, "LPL", -6.2], ["WORLDS", 2026, "LCS", -16.1],
] as const;
export const HostSpikes: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = CS3;
  const head = k(f, 0, 10);
  const AX = 470, PPU = 13, X0 = 330, YW = 120;
  const xe = (kind: string, yr: number) => X0 + (yr - 2015) * YW + (kind === "MSI" ? 30 : 90);
  const order = [...HOST].sort((a, b) => a[1] - b[1] || (a[0] === "MSI" ? -1 : 1));
  const s0 = wa(0, "home"), s1 = wa(0, "help");
  const big = k(f, wa(0, "two"));
  const lcs = k(f, wa(0, "lcs"));
  const nth = k(f, wa(0, "nothing"), 10);
  return (
    <AbsoluteFill style={{ background: "#0A0A0A" }}>
      <div style={{ position: "absolute", left: 0, width: 1920, top: 46, textAlign: "center", opacity: head }}>
        <div style={{ ...ITAL, fontSize: 52, color: JX.ink }}>PLAYING WORLDS OR MSI AT HOME</div>
        <div style={{ fontFamily: INTER, fontStyle: "italic", fontWeight: 500, fontSize: 24, color: JX.mute }}>host region teams, wins above or below what Elo expected</div>
      </div>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        <g opacity={head}>
          {[10, 0, -10, -20, -30].map((v) => (
            <g key={v}>
              <line x1={X0 - 30} x2={X0 - 18} y1={AX - v * PPU} y2={AX - v * PPU} stroke={JX.mute} strokeWidth={2} />
              <text x={X0 - 40} y={AX - v * PPU + 6} textAnchor="end" fontFamily={INTER} fontStyle="italic" fontWeight={600} fontSize={24} fill={JX.mute}>{v > 0 ? `+${v}%` : v < 0 ? `−${-v}%` : "0"}</text>
            </g>))}
          <line x1={X0 - 24} x2={X0 + 12 * YW} y1={AX} y2={AX} stroke="#E0965A" strokeWidth={3} />
          {Array.from({ length: 12 }, (_, i) => 2015 + i).map((yr) => (
            <g key={yr}>
              <line x1={X0 + (yr - 2015) * YW} x2={X0 + (yr - 2015) * YW} y1={AX - 8} y2={AX + 8} stroke="#E0965A" strokeWidth={2} />
              <text x={X0 + (yr - 2015) * YW + YW / 2} y={AX + 36 * PPU + 60} textAnchor="middle" fontFamily={INTER} fontStyle="italic" fontWeight={800} fontSize={22} fill="#E0965A" opacity={0.9}>{yr}</text>
            </g>))}
        </g>
        {order.map(([kind, yr, reg, v], i) => {
          const a = s0 + ((s1 - s0) * i) / order.length;
          const on = f >= a ? 1 : 0;
          const x = xe(kind, yr), y = AX - v * PPU;
          const isL = reg === "LCS";
          const col = isL ? (lcs > 0.5 ? JX.red : "#fff") : "#fff";
          const dim = isL ? 1 : 1 - 0.5 * lcs;
          return on ? (
            <g key={i} opacity={dim}>
              <line x1={x} x2={x} y1={AX} y2={y} stroke={col} strokeWidth={isL && lcs > 0.5 ? 7 : 5} />
              <text x={x} y={v >= 0 ? y - 12 : y + 28} textAnchor="middle" fontFamily={INTER} fontStyle="italic" fontWeight={800} fontSize={24} fill={col}>{reg}</text>
            </g>) : null;
        })}
        <line x1={X0 - 24} x2={X0 - 24 + (12 * YW + 24) * nth} y1={AX + 2.6 * PPU} y2={AX + 2.6 * PPU} stroke="#fff" strokeWidth={4} strokeDasharray="14 10" opacity={1 - 0.6 * lcs} />
      </svg>
      <div style={{ position: "absolute", left: 1330, top: 770, textAlign: "left", opacity: big * (1 - 0.6 * lcs), transform: `translateY(${(1 - big) * 10}px)` }}>
        <div style={{ ...ITAL, fontSize: 96, color: JX.ink, lineHeight: 1 }}>−2.6%</div>
        <div style={{ fontFamily: INTER, fontStyle: "italic", fontWeight: 600, fontSize: 28, color: JX.mute }}>HOST TEAMS VS ELO</div>
      </div>
      <Subs show={sub} ids={["S3"]} texts={CS3.texts} clock={CS3} />
    </AbsoluteFill>
  );
};

/* ============================== [S4] finals are cagey? playoffs vs the same team's regular season ==============================
 * Ref: Jxmy "Luka Doncic Is The Worst Defender In NBA History" (Rlyp8PLqFS0) g03 vbar-compare percentile bars beside a
 * player cut-out, 4:14-4:36.5. Frames opened: g03/strip_p01.jpg (0.5 s tiles; full frames not kept).
 * Measured [F]: 4:14.00 cut; ghost name in big grey caps top left behind a full-body cut-out; light title box top right
 * over a row of tall dark-grey track bars, each filling from the bottom with a red-to-yellow-to-green fill (4:14.5-4:16,
 * about 1.5 s, all together); tiny caps labels over each track, numbers under; 4:18.00 a big white heavy callout
 * ("*52ND PERCENTILE DEFENDER") lands beside the cut-out, then holds.
 * Ours: no player, so the ghost word is "PLAYOFFS"; four tracks (kills a minute and game length, regular season vs
 * playoffs); the callout is "+2.8% MORE KILLS A MINUTE".
 * Data: analysis/models-v3/c6k_graph_playoffs_vs_regular_pace.csv: 393 team seasons, kills a minute 0.750 regular vs
 * 0.771 playoffs (+0.021, +0.011 to +0.032), game length 33.88 vs 33.61 minutes (17 s shorter). */
const CS4 = voClock8(["S4"]);
export const LS4_DUR = CS4.dur + 20;
export const PaceTracks: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = CS4;
  const head = k(f, wa(0, "opposite"), 10);
  const blood = k(f, wa(0, "bloodier"), 10);
  const fillK = grow(f, wa(0, "kills"), 40), fillL = grow(f, wa(0, "shorter"), 40);
  const call = k(f, wa(0, "three"));
  const call2 = k(f, wa(0, "shorter") + 20);
  const TB = 860, TH = 560, TW = 120;
  const tracks = [
    { who: "REGULAR", v: 0.75, max: 1, txt: "0.75", x: 1060, g: fillK, col: "#C9A227", dim: 0 },
    { who: "PLAYOFFS", v: 0.771, max: 1, txt: "0.77", x: 1210, g: fillK, col: JX.good, dim: 0 },
    { who: "REGULAR", v: 33.88, max: 40, txt: "33:53", x: 1450, g: fillL, col: "#C9A227", dim: blood },
    { who: "PLAYOFFS", v: 33.6, max: 40, txt: "33:36", x: 1600, g: fillL, col: JX.good, dim: blood },
  ];
  return (
    <AbsoluteFill>
      <Concrete />
      <div style={{ position: "absolute", left: 60, top: 60, fontFamily: OSW, fontWeight: 700, fontSize: 210, letterSpacing: 6, color: "rgba(255,255,255,0.28)", lineHeight: 1, opacity: head }}>PLAYOFFS</div>
      <JTitle title="PLAYOFF PACE" sub="THE SAME TEAM, PLAYOFFS VS ITS REGULAR SEASON" o={head} x={1060} y={60} />
      {[["KILLS A MINUTE", 1060, 0, "0", "1.0"], ["GAME LENGTH", 1450, blood, "0", "40 MIN"]].map(([g, x, dm, lo, hi]) => (
        <React.Fragment key={g as string}>
          <div style={{ position: "absolute", left: x as number, width: 270, top: TB - TH - 96, textAlign: "center", opacity: head * (1 - 0.65 * (dm as number)), fontFamily: INTER, fontWeight: 800, fontSize: 28, letterSpacing: 1, color: JX.ink }}>{g}</div>
          <div style={{ position: "absolute", left: (x as number) - 70, width: 60, top: TB - TH - 12, textAlign: "right", opacity: head * (1 - 0.65 * (dm as number)), fontFamily: INTER, fontWeight: 600, fontSize: 22, color: JX.mute }}>{hi}</div>
          <div style={{ position: "absolute", left: (x as number) - 70, width: 60, top: TB - 26, textAlign: "right", opacity: head * (1 - 0.65 * (dm as number)), fontFamily: INTER, fontWeight: 600, fontSize: 22, color: JX.mute }}>{lo}</div>
        </React.Fragment>))}
      {tracks.map((t, i) => {
        const h = TH * (t.v / t.max) * t.g;
        return (
          <div key={i} style={{ position: "absolute", inset: 0, opacity: 1 - 0.65 * t.dim }}>
            <div style={{ position: "absolute", left: t.x, top: TB - TH, width: TW, height: TH, background: "#2A2C2F", borderRadius: 4, opacity: head }} />
            <div style={{ position: "absolute", left: t.x, top: TB - h, width: TW, height: h, borderRadius: 4, background: t.col }} />
            <div style={{ position: "absolute", left: t.x - 30, width: TW + 60, top: TB - TH - 46, textAlign: "center", opacity: t.g > 0 ? 1 : 0, fontFamily: INTER, fontWeight: 700, fontSize: 22, letterSpacing: 1, color: JX.ink }}>{t.who}</div>
            <div style={{ position: "absolute", left: t.x - 30, width: TW + 60, top: TB + 12, textAlign: "center", opacity: t.g > 0.9 ? 1 : 0, fontFamily: OSW, fontWeight: 700, fontSize: 38, color: JX.ink }}>{t.txt}</div>
          </div>
        );
      })}
      <div style={{ position: "absolute", left: 120, top: 420, opacity: call, transform: `translateX(${(1 - call) * -14}px)` }}>
        <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 150, color: JX.ink, lineHeight: 1 }}>+3%</div>
        <div style={{ fontFamily: INTER, fontWeight: 800, fontSize: 30, letterSpacing: 1, color: JX.ink }}>MORE KILLS A MINUTE</div>
      </div>
      <div style={{ position: "absolute", left: 120, top: 680, opacity: call2 }}>
        <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 64, color: JX.mute, lineHeight: 1, opacity: 1 - 0.65 * blood }}>GAMES SLIGHTLY SHORTER</div>
      </div>
      <Subs show={sub} ids={["S4"]} texts={CS4.texts} clock={CS4} />
    </AbsoluteFill>
  );
};

/* ============================== [m55b] losing streaks: the next game vs Elo ==============================
 * Ref: Jxmy "NBA Myths We All Believed Were True" (E-F0qcmdWRA) g05 line-chart hot-hand effect, 7:04.25-7:25.75. Frames
 * opened: g05/strip_p01.jpg, frames/f_07m25.75s.jpg. (The models thread suggested g10 of the same video; g05 is the same
 * question, streak then next shot, and the editing thread asked to vary the refs away from one template.)
 * Measured [F]: warm near-black ground; white heavy caps title with a hairline under it and a grey caps subtitle; y-axis
 * from -7% to +7% with a 0 line; categories along the bottom ("After First Make" ...) and an axis title; at 7:04.75 the
 * first point of each line is on, then each line extends one segment at a time (about 0.5 s per segment, each landing on
 * its words: 7:06.0, 7:11.75, 7:13.0), a round dot and an italic value label at each point.
 * Ours: one line, games won minus Elo expected, after 1, 2, 3, 4 and 5+ straight losses.
 * Data: analysis/models-v3/c6n_graph_losing_streaks_vs_elo.csv: +1.3 (10,480 games), +0.2 (5,264), -0.3 (2,846),
 * -1.4 (1,646), -0.5 (2,775), each give or take about 1-2. */
const CM55B = voClock8(["m55b"]);
export const LM55B_DUR = CM55B.dur + 20;
const STK = [1.3, 0.2, -0.3, -1.4, -0.5];
export const StreakLine: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = CM55B;
  const head = k(f, 0, 10);
  const X0 = 420, X1 = 1500, Y0 = 560, PPU = 48;
  const xs = (i: number) => X0 + (i * (X1 - X0)) / 4;
  const ys = (v: number) => Y0 - v * PPU;
  const cue = [wa(0, "teams"), wa(0, "teams") + 8, wa(0, "three"), wa(0, "four"), wa(0, "five")];
  const pts = cue.map((a) => interpolate(f, [a, a + 15], [0, 1], { ...clamp, easing: easeOut }));
  const band = k(f, wa(0, "exactly"), 12), eloL = k(f, wa(0, "elo"), 10);
  let d = "";
  for (let i = 0; i < 5; i++) {
    if (pts[i] <= 0) break;
    if (i === 0) d = `M ${xs(0)} ${ys(STK[0])}`;
    else d += ` L ${xs(i - 1) + (xs(i) - xs(i - 1)) * pts[i]} ${ys(STK[i - 1]) + (ys(STK[i]) - ys(STK[i - 1])) * pts[i]}`;
  }
  const GOLDL = "#E3B33C";
  return (
    <AbsoluteFill style={{ background: "#1C1A16" }}>
      <div style={{ position: "absolute", left: 0, width: 1920, top: 44, textAlign: "center", opacity: head }}>
        <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 64, letterSpacing: 1, color: JX.ink, lineHeight: 1 }}>THE LOSING STREAK EFFECT</div>
        <div style={{ width: 700, height: 2, background: "rgba(255,255,255,0.5)", margin: "10px auto 8px" }} />
        <div style={{ fontFamily: INTER, fontWeight: 500, fontSize: 24, letterSpacing: 1, color: JX.mute }}>NEXT GAME: WON MINUS WHAT ELO EXPECTED</div>
      </div>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        <rect x={X0 - 100} width={X1 - X0 + 200} y={ys(2)} height={ys(-2) - ys(2)} fill="#fff" opacity={0.08 * band} />
        <g opacity={head}>
          {[6, 4, 2, 0, -2, -4, -6].map((v) => (
            <g key={v}>
              <line x1={X0 - 100} x2={X1 + 100} y1={ys(v)} y2={ys(v)} stroke="#fff" strokeOpacity={v === 0 ? 0.35 + 0.5 * band : 0.05} strokeWidth={v === 0 ? 3 : 2} />
              <text x={X0 - 130} y={ys(v) + 9} textAnchor="end" fontFamily={INTER} fontWeight={600} fontSize={26} fill={JX.ink} fillOpacity={0.7}>{v > 0 ? `+${v}%` : v < 0 ? `−${-v}%` : "0%"}</text>
            </g>))}
          {["After 1 loss", "After 2 in a row", "After 3 in a row", "After 4 in a row", "After 5 or more"].map((t, i) => (
            <text key={i} x={xs(i)} y={ys(-6) + 54} textAnchor="middle" fontFamily={INTER} fontWeight={600} fontSize={26} fill={JX.ink}>{t}</text>))}
          <text x={(X0 + X1) / 2} y={ys(-6) + 116} textAnchor="middle" fontFamily={INTER} fontWeight={600} fontSize={28} letterSpacing={1} fill={JX.ink}># OF STRAIGHT LOSSES</text>
        </g>
        <text x={X1 + 100} y={ys(0) - 14} textAnchor="end" opacity={eloL} fontFamily={INTER} fontWeight={800} fontSize={26} letterSpacing={1} fill={JX.ink}>ELO EXPECTED</text>
        {d && <path d={d} fill="none" stroke={GOLDL} strokeWidth={5} strokeLinejoin="round" />}
        {STK.map((v, i) => pts[i] >= 1 ? (
          <g key={i}>
            <circle cx={xs(i)} cy={ys(v)} r={10} fill={GOLDL} />
            <text x={xs(i)} y={ys(v) + (v >= 0 ? -24 : 40)} textAnchor="middle" fontFamily={INTER} fontStyle="italic" fontWeight={600} fontSize={26} fill={GOLDL}>{v > 0 ? "+" : v < 0 ? "−" : ""}{Math.abs(v).toFixed(1)}%</text>
          </g>) : null)}
      </svg>
      <Subs show={sub} ids={["m55b"]} texts={CM55B.texts} clock={CM55B} />
    </AbsoluteFill>
  );
};

/* ============================== [S2] debut nerves: players at their first Worlds or MSI ==============================
 * Ref: Jxmy "The Odds Of This Happening Are 1 In 12,728,144" (l38FEWdJnhg) g04 big-number 1-in-millions count-up,
 * 8:03-8:22.75. Frames opened: g04/strip_p01.jpg, frames/f_08m12.75s.jpg.
 * Measured [F]: 8:03.50 cut; a small "1", "IN" and a big white bold grotesque number with commas, centred, counting up
 * linearly (about 160,000 per 0.25 s, no easing) while the background tiles of footage multiply (1, then 4, then a
 * dense grid); the number stops dead at its value and holds.
 * Ours: the count is the 296 debutants; the background grid is 296 small dots filling as the count runs (we have no
 * footage of those players). Then the number steps up and the lane result and the team result land under it.
 * Data: analysis/models-v3/c6a_graph_debut_lane.csv: first Worlds/MSI, 296 players, lane gold at 15 vs their own form
 * going in +38.9 (-9.4 to +82.7); later events -24.6 (604 player-events). c6a_graph_debutants_vs_elo.csv: rosters with
 * 4-5 debutants won 0.6% less than Elo expected (give or take 3.1), 856 games; shown as "won as often as Elo said", as the
 * line says (critic round 1: the -0.6% and "4-5" are never said). */
const CS2 = voClock8(["S2"]);
export const LS2_DUR = CS2.dur + 20;
export const DebutCount: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = CS2;
  const c0 = wa(0, "two");
  const cnt = Math.round(interpolate(f, [c0, Math.max(c0 + 36, wa(0, "event"))], [0, 296], clamp));
  const up = interpolate(f, [wa(0, "forty") - 6, wa(0, "forty") + 6], [0, 1], { ...clamp, easing: easeOut });
  const g39 = Math.round(interpolate(f, [wa(0, "forty"), wa(0, "forty") + 18], [1, 39], clamp));
  const formL = k(f, wa(0, "form"), 8);
  const on39 = f >= wa(0, "forty") ? 1 : 0;
  const team = k(f, wa(0, "teams"));
  const head = k(f, c0 - 6, 8);
  const COLS = 37;
  return (
    <AbsoluteFill style={{ background: "#0C0C0C" }}>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        {Array.from({ length: 296 }, (_, i) => {
          const cx = 60 + (i % COLS) * 50, cy = 90 + Math.floor(i / COLS) * 118;
          return i < cnt ? <circle key={i} cx={cx} cy={cy} r={14} fill="#34383D" opacity={1 - 0.6 * up} /> : null;
        })}
      </svg>
      <div style={{ position: "absolute", left: 0, width: 1920, top: 330 - 170 * up, textAlign: "center", opacity: head, fontFamily: "Inter", fontWeight: 800, color: "#fff" }}>
        <div style={{ fontSize: 200, lineHeight: 1, letterSpacing: -4 }}>{cnt}</div>
        <div style={{ fontSize: 38, letterSpacing: 1, marginTop: 6 }}>PLAYERS AT THEIR FIRST WORLDS OR MSI</div>
      </div>
      <div style={{ position: "absolute", left: 0, width: 1920, top: 560, textAlign: "center", opacity: on39, fontFamily: "Inter", fontWeight: 800, color: JX.good }}>
        <div style={{ fontSize: 150, lineHeight: 1, letterSpacing: -3 }}>+{g39} GOLD</div>
        <div style={{ fontSize: 38, letterSpacing: 1, marginTop: 6, color: "#fff", opacity: formL }}>IN LANE, VS THEIR OWN FORM GOING IN</div>
      </div>
      <div style={{ position: "absolute", left: 0, width: 1920, top: 850, textAlign: "center", opacity: team, fontFamily: "Inter", fontWeight: 800, color: "#fff" }}>
        <div style={{ fontSize: 56, letterSpacing: 1 }}>TEAMS FULL OF DEBUTANTS: <span style={{ color: JX.good }}>WON AS OFTEN AS ELO SAID</span></div>
      </div>
      <Subs show={sub} ids={["S2"]} texts={CS2.texts} clock={CS2} />
    </AbsoluteFill>
  );
};
