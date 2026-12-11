// Draft 9.5 reference rebuilds (5 Dec 2026, ay 04:36 "show me what references you used"): the two flip panels.
// REFS (open while building): video-research/win-chance-panel-refs/
//   01 Jxmy "Are NBA Players Getting Too Good" 9:30 (NKrTSqZXOI8): framed panel, header strip, one side vs the other with the
//      photo/logo at each edge, stat rows down the middle with each side's number either side of the row name, better number in gold italics.
//   02 Jxmy "Worst Pro Sports Team" 4:31 (4lbvnNVGd-I): small italic "WIN PERCENTAGE" label over a big italic % that counts.
//   03 LoL Esports broadcast, Worlds 2024 final G5 28:57: the in-game icons for gold, towers, dragons, Baron, kills.
// ay's idea (win-chance-panel-refs/SOURCES.md): T1 one side, BLG the other, what each has underneath, win chance before vs after, same graphic twice.
// Data: analysis/models-v3/c25_flip_panel_states.json (Riot timelines; gold interpolated to the moment) + c21b win chances.
import React from "react";
import { AbsoluteFill, Easing, Img, interpolate, staticFile, useCurrentFrame } from "remotion";
import { JX, OSW, INTER } from "./jx";
import { Concrete, Subs, clamp } from "./lk";
import { voClock9, BoxTitle } from "./P9";
import ST from "../data/c25_flip_panel_states.json";

const eo = (f: number, a: number, n: number) => interpolate(f, [a, a + n], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
const io = (f: number, a: number, n: number) => interpolate(f, [a, a + n], [0, 1], { ...clamp, easing: Easing.inOut(Easing.cubic) });
const ic = (n: string) => staticFile(`icons-lol/${n}.png`);
type Board = { kills: number; towers: number; dragons: number; barons: number; gold: number };
const Coin: React.FC<{ s: number }> = ({ s }) => (
  <svg width={s} height={s} viewBox="0 0 40 40"><circle cx={20} cy={20} r={18} fill="#B8862E" /><circle cx={20} cy={20} r={14} fill="#E2B652" stroke="#8C6420" strokeWidth={2} />
    <path d="M20 11 L27 20 L20 29 L13 20 Z" fill="#8C6420" opacity={0.55} /></svg>);
const Swords: React.FC<{ s: number }> = ({ s }) => (
  <svg width={s} height={s} viewBox="0 0 40 40" fill="none" stroke="#E9E4D4" strokeWidth={3.5} strokeLinecap="round">
    <path d="M8 8 L30 30" /><path d="M32 8 L10 30" /><path d="M26 34 L34 26" /><path d="M6 26 L14 34" /></svg>);
/** the broadcast scoreboard's count icons (ref 03), made neutral so neither team's colour sits in the middle */
const Cnt: React.FC<{ src: string }> = ({ src }) => <Img src={src} style={{ width: 52, height: 52, objectFit: "contain", filter: "grayscale(1) brightness(2.4)" }} />;
const Sq: React.FC<{ src: string }> = ({ src }) => <Img src={src} style={{ width: 52, height: 52, objectFit: "cover", borderRadius: 6, border: "2px solid rgba(255,255,255,0.35)" }} />;

const FlipPanel: React.FC<{
  f: number; title: string; sub: string; left: { tag: string; logo: string; col: string; b0: Board; b1: Board; w0: number; w1: number };
  right: { tag: string; logo: string; col: string; b0: Board; b1: Board; w0: number; w1: number };
  head0: string; head1: string; tIn: number; tSwap: number; tWin: number; note?: [string, number]; ids: string[]; clock: ReturnType<typeof voClock9>; sub2: boolean;
}> = ({ f, title, sub, left, right, head0, head1, tIn, tSwap, tWin, note, ids, clock, sub2 }) => {
  const m = io(f, tSwap, 24), mw = io(f, tWin, 24);
  const lerp = (a: number, b: number) => a + (b - a) * m;
  const rows: { k: keyof Board; lab: string; icon: React.ReactNode; fmt: (v: number) => string }[] = [
    { k: "gold", lab: "GOLD", icon: <Coin s={50} />, fmt: (v) => `${(v / 1000).toFixed(1)}K` },
    { k: "kills", lab: "KILLS", icon: <Swords s={46} />, fmt: (v) => `${Math.round(v)}` },
    { k: "towers", lab: "TOWERS", icon: <Sq src={ic("Tower_Structure")} />, fmt: (v) => `${Math.round(v)}` },
    { k: "dragons", lab: "DRAGONS", icon: <Cnt src={ic("Dragon_count_blue")} />, fmt: (v) => `${Math.round(v)}` },
    { k: "barons", lab: "BARON", icon: <Cnt src={ic("Baron_count_blue")} />, fmt: (v) => `${Math.round(v)}` },
  ];
  const PX = 230, PW = 1460, PY = 170, PH = 820, cx = 960;
  const side = (s: typeof left, a: "l" | "r") => (
    <div style={{ position: "absolute", top: PY + 130, width: 380, left: a === "l" ? PX + 30 : PX + PW - 410, textAlign: "center", opacity: eo(f, tIn, 8) }}>
      <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 56, letterSpacing: 3, color: s.col }}>{s.tag}</div>
      <Img src={staticFile(`logos/${s.logo}`)} style={{ width: 240, height: 240, objectFit: "contain", marginTop: 14 }} />
    </div>);
  const win = (s: typeof left, a: "l" | "r") => {
    const v = s.w0 + (s.w1 - s.w0) * mw, up = s.w1 > s.w0;
    return (<div style={{ position: "absolute", top: PY + 560, width: 380, left: a === "l" ? PX + 30 : PX + PW - 410, textAlign: "center", opacity: eo(f, tIn + 6, 8) }}>
      <div style={{ fontFamily: INTER, fontStyle: "italic", fontWeight: 500, fontSize: 28, color: JX.ink }}>CHANCE TO WIN</div>
      <div style={{ fontFamily: INTER, fontStyle: "italic", fontWeight: 600, fontSize: 116, lineHeight: 1.05, color: mw > 0.5 && up ? JX.gold : "#EDE6D6" }}>{Math.round(v)}%</div>
    </div>);
  };
  return (
    <AbsoluteFill>
      <Concrete />
      <BoxTitle t={title} sub={sub} o={eo(f, 0, 8)} cx={960} y={24} />
      {/* framed panel + header strip, as ref 01 */}
      <div style={{ position: "absolute", left: PX, top: PY, width: PW, height: PH, background: "rgba(10,11,13,0.82)", border: "2px solid rgba(255,255,255,0.22)", opacity: eo(f, tIn, 8) }} />
      <div style={{ position: "absolute", left: PX + 2, top: PY + 2, width: PW - 4, height: 64, background: "#1E2024", opacity: eo(f, tIn, 8), display: "flex", alignItems: "center", justifyContent: "center" }}>
        <span style={{ fontFamily: INTER, fontWeight: 800, fontSize: 30, letterSpacing: 2, color: JX.ink, opacity: 1 - m }}>{head0}</span>
        <span style={{ position: "absolute", fontFamily: INTER, fontWeight: 800, fontSize: 30, letterSpacing: 2, color: JX.gold, opacity: m }}>{head1}</span>
      </div>
      {side(left, "l")}{side(right, "r")}
      {rows.map((r, i) => {
        const y = PY + 110 + i * 92, L = lerp(left.b0[r.k], left.b1[r.k]), R = lerp(right.b0[r.k], right.b1[r.k]);
        const lb = L > R + (r.k === "gold" ? 300 : 0.5), rb = R > L + (r.k === "gold" ? 300 : 0.5);
        const num = (v: number, best: boolean, a: "l" | "r") => (
          <div style={{ position: "absolute", top: y, width: 220, textAlign: a === "l" ? "right" : "left", left: a === "l" ? cx - 420 : cx + 200,
            fontFamily: INTER, fontStyle: "italic", fontWeight: best ? 600 : 500, fontSize: 58, lineHeight: 1, color: best ? JX.gold : "#EDE6D6" }}>{r.fmt(v)}</div>);
        // 9.8 (ay P28: rows flashed in): each row eases in over 14 frames, 7 frames apart, rising 18 px
        const ro = io(f, tIn + 4 + i * 7, 14);
        return (<div key={r.k} style={{ opacity: ro, transform: `translateY(${(1 - ro) * 18}px)` }}>
          {num(L, lb, "l")}{num(R, rb, "r")}
          <div style={{ position: "absolute", top: y - 2, left: cx - 170, width: 340, display: "flex", alignItems: "center", justifyContent: "center", gap: 16 }}>
            {r.icon}<span style={{ fontFamily: INTER, fontWeight: 800, fontSize: 28, letterSpacing: 1, color: JX.ink }}>{r.lab}</span></div>
        </div>);
      })}
      {win(left, "l")}{win(right, "r")}
      {note && <div style={{ position: "absolute", top: PY + 650, left: cx - 330, width: 660, textAlign: "center", fontFamily: OSW, fontWeight: 700, fontSize: 36, letterSpacing: 2, color: JX.gold, opacity: eo(f, note[1], 8) }}>{note[0]}</div>}
      <Subs show={sub2} ids={ids} texts={clock.texts} clock={clock} />
    </AbsoluteFill>
  );
};

const S2 = ST.C2o as unknown as { team_before: Board; opp_before: Board; team_after: Board; opp_after: Board };
const K2 = voClock9(["C2o"]);
export const G96_C2O_DUR = K2.dur + 15;
export const FlipPanelGalio: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame(); const { wa } = K2;
  const tB = wa(0, "baron"), tN = wa(0, "ninety");
  return <FlipPanel f={f} title="WORLDS 2024 FINAL · GAME 5" sub="2-2 · THE DECIDING GAME" ids={["C2o"]} clock={K2} sub2={sub} tIn={0} tSwap={tB} tWin={tN}
    head0="BEFORE THE FIGHT · 28:51" head1="AFTER THE FIGHT + BARON · 30:06"
    left={{ tag: "T1", logo: "T1.png", col: "#E4002B", b0: S2.team_before, b1: S2.team_after, w0: 61, w1: 91 }}
    right={{ tag: "BLG", logo: "Bilibili_Gaming.png", col: "#3A8FD6", b0: S2.opp_before, b1: S2.opp_after, w0: 39, w1: 9 }}
    note={["+30% FROM ONE FIGHT", wa(0, "thirty")]} />;
};
const S3 = ST.C3n as unknown as { team_before: Board; opp_before: Board; team_after: Board; opp_after: Board };
const K3 = voClock9(["C3n"]);
export const G96_C3N_DUR = K3.dur + 15;
export const FlipPanelBin: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame(); const { wa } = K3;
  const tS = wa(0, "seventy"), tIn = wa(0, "in", 4);
  return <FlipPanel f={f} title="WORLDS 2026 SEMIFINAL · GAME 3" sub="BLG VS T1 · 1-1" ids={["C3n"]} clock={K3} sub2={sub} tIn={0} tSwap={Math.max(tIn + 6, tS - 30)} tWin={tS - 20}
    head0="BEFORE VIPER'S CATCH · 26:48" head1="90 SECONDS LATER: FIGHT + BARON · 28:21" 
    left={{ tag: "BLG", logo: "Bilibili_Gaming.png", col: "#3A8FD6", b0: S3.team_before, b1: S3.team_after, w0: 39, w1: 70 }}
    right={{ tag: "T1", logo: "T1.png", col: "#E4002B", b0: S3.opp_before, b1: S3.opp_after, w0: 61, w1: 30 }}
    note={["IN 90 SECONDS", tIn]} />;
};
