// Lines 64-65: Brooks 2014, karaoke accuracy 80% ("I am excited") vs 53% ("I am anxious"), as a slanted stat banner
// across the top of the footage; it stays on through line 65.
// Reference: Jxmy "I Added A 4 Point Line To The NBA And This Is What Happened" (XyihDTdpF8w) g02, stat banner 45 / 12 / 26.7%
// (video-research/jxmy-graphs/videos/XyihDTdpF8w/graphs/g02_callout-cards_stat-banner-45-12-pct/).
// Data: Alison Wood Brooks (2014), J. Experimental Psychology: General (psych-video/RESEARCH.md table: about 80% vs 53%).
import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { F } from "../theme";
import { Footage, PlaceholderTag, ScratchSub, Source, clamp, prog, wordAt } from "../kit";

const L64 = "In one study, people who said \"I am excited\" out loud before singing karaoke hit about 80 percent accuracy, against 53 percent for people who said they were anxious.";
const L65 = "Your body can't really tell nerves and excitement apart, so you're just giving the same feeling a better name.";
const S64 = 8.24, N64 = 29, S65 = 5.54;
const O65 = Math.round(S64 * 30);
export const G9_DUR = O65 + Math.round(S65 * 30) + 20;

export const Banner: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const tEx = wordAt(S64, N64, 9);
  const t80 = wordAt(S64, N64, 17);
  const t53 = wordAt(S64, N64, 21);
  const slide = prog(f, tEx - 4, tEx + 8);
  const v80 = Math.round(interpolate(f, [t80, t80 + 16], [0, 80], clamp));
  const v53 = Math.round(interpolate(f, [t53, t53 + 16], [0, 53], clamp));
  const Cell: React.FC<{ label: string; v: string; o: number; col?: string }> = ({ label, v, o, col = "#111" }) => (
    <div style={{ textAlign: "center", width: 300 }}>
      <div style={{ fontFamily: F.body, fontWeight: 700, fontSize: 17, letterSpacing: 1, color: "#8A8A8A" }}>{label}</div>
      <div style={{ fontFamily: F.body, fontWeight: 800, fontSize: 76, lineHeight: 1.05, color: col, fontVariantNumeric: "tabular-nums", opacity: o }}>{v}</div>
    </div>
  );
  return (
    <AbsoluteFill>
      <Footage src="footage/11_broll_blg_desk_laughing.mp4" from={5} rate={0.35} darken={0.08} dur={G9_DUR} />
      <div style={{ position: "absolute", left: 0, right: 0, top: 0, display: "flex", justifyContent: "center", transform: `translateY(${(1 - slide) * -190}px)` }}>
        <div style={{ position: "relative", width: 1240, height: 170 }}>
          <div style={{ position: "absolute", inset: 0, background: "#FFFFFF", clipPath: "polygon(0 0, 100% 0, 95% 100%, 5% 100%)" }} />
          <div style={{ position: "absolute", left: 0, right: 0, top: 16, textAlign: "center", fontFamily: F.body, fontWeight: 700, fontSize: 17, letterSpacing: 2, color: "#111" }}>KARAOKE ACCURACY</div>
          <div style={{ position: "absolute", left: 0, right: 0, top: 44, display: "flex", justifyContent: "center", gap: 40 }}>
            <Cell label={'SAID "I AM EXCITED"'} v={`${v80}%`} o={prog(f, t80 - 3, t80 + 4)} col="#0E7A63" />
            <Cell label={'SAID "I AM ANXIOUS"'} v={`${v53}%`} o={prog(f, t53 - 3, t53 + 4)} col="#B23A2C" />
          </div>
        </div>
      </div>
      <Source text="Brooks 2014, Journal of Experimental Psychology: General" opacity={slide} />
      <PlaceholderTag text="BLG at the desk (real shot: our own champ select, or a karaoke stand-in)" show={sub} bottom />
      <ScratchSub text={`[64] ${L64}`} show={sub} to={O65 - 1} sec={S64} />
      <ScratchSub text={`[65] ${L65}`} show={sub} from={O65} sec={S65} />
    </AbsoluteFill>
  );
};
