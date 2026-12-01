// Lines 49e-49f: two real game 5 last picks on one board. DRX vs EDG (Worlds 2022 QF): Deft last-picks Ezreal, his most
// played champion (118 pro games before it), DRX win. Then the board turns over to DK vs Gen.G (Worlds 2022 QF, a day
// earlier): ShowMaker last-picks Syndra (his 2nd most played, 62 games) into Chovy's Viktor, DK lose.
// Reference: MachineLoLing champ-select rebuild (DraftBoard.tsx header), and his blindability video 00:08-00:10 for the red
// line from a pick to the enemy it faces.
// Data: psych-video/data/draft/late_games.csv + last_picks.csv (Leaguepedia), checked in script/CHECK-DRAFT2.1.md.
import React from "react";
import { AbsoluteFill, Sequence } from "remotion";
import { MLGround } from "../ml";
import { ScratchSub, Source, wordAt } from "../kit";
import { DraftBoard, fillTimes, Board } from "./DraftBoard";
import D from "../data/drafts.json";

const L49E = "Deft went comfort in game five of DRX's quarter final against EDG. He had the last pick, locked in Ezreal, his most played champion, and DRX won.";
const L49F = "A day earlier, ShowMaker did the same thing against Gen.G, last picking Syndra into Chovy's Viktor, and DK went out.";
const SE = 7.3, NE = 27, SF = 5.41, NF = 20;
const OF = Math.round(SE * 30);
export const L49EF_DUR = OF + Math.round(SF * 30) + 24;

const short = (t: string) => (t === "EDward Gaming" ? "EDG" : t === "DWG KIA" ? "DK" : t);
const board = (g: typeof D.drx, title: string): Board => ({ title, blue: short(g.blue), red: short(g.red), bluePicks: g.bluePicks, redPicks: g.redPicks });

export const GameFiveDrafts: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const we = (n: number) => wordAt(SE, NE, n);
  return (
    <AbsoluteFill>
      <MLGround />
      <Sequence durationInFrames={OF} layout="none">
        <DraftBoard b={board(D.drx, "WORLDS 2022 QUARTER-FINAL · GAME 5")} cue={{
          lockAt: fillTimes(4, we(12), we(19)),
          pickingAt: we(15),
          focus: { slug: "Ezreal", name: "Ezreal", at: we(19) },
          tag: { text: "DEFT'S MOST PLAYED · 118 GAMES", at: we(21) },
          result: { winner: "r", at: we(26) },
        }} />
      </Sequence>
      <Sequence from={OF} layout="none">
        <DraftBoard b={board(D.dk, "WORLDS 2022 QUARTER-FINAL · GAME 5")} cue={{
          lockAt: fillTimes(2, wordAt(SF, NF, 10), wordAt(SF, NF, 13)),
          pickingAt: wordAt(SF, NF, 11),
          focus: { slug: "Syndra", name: "Syndra", at: wordAt(SF, NF, 13) },
          tag: { text: "SHOWMAKER'S 2ND MOST PLAYED · 62 GAMES", at: wordAt(SF, NF, 14) },
          link: { to: 3, at: wordAt(SF, NF, 15) },
          result: { winner: "b", at: wordAt(SF, NF, 18) },
        }} />
      </Sequence>
      <Source text="Leaguepedia · pro games on the champion before that game" left top={20} />
      <ScratchSub text={`[49e] ${L49E}`} show={sub} to={OF - 1} sec={SE} />
      <ScratchSub text={`[49f] ${L49F}`} show={sub} from={OF} sec={SF} />
    </AbsoluteFill>
  );
};
