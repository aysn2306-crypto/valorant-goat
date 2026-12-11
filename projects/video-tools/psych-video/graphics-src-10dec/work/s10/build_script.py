import json, re
D = "/mnt/project-files/psych-video/draft-v9"
old = {x["id"]: x["text"] for x in json.load(open(D + "/scratch-vo/lines-11.json"))}
new = json.load(open("new_lines.json"))
AY = {"M12", "R6b", "W2", "TC3"}
def T(i):
    t = new.get(i, old.get(i))
    if i not in AY: t = re.sub(r"(^|(?<=[.?!]) )And (\w)", lambda m: m.group(1) + m.group(2).upper(), t)
    for a, b in [("players scored about ninety two percent", "players scored ninety two percent"), ("that dropped to about sixty two", "that dropped to sixty two")]: t = t.replace(a, b)
    return t
# (id, on-screen, tag)
S = [
 ("#", "Intro"), ("O1", "intro board (as watched)"), ("O2", ""), ("O3", ""), ("O4", "ends on Chovy's kill on ShowMaker"),
 ("#", "1. Was knight right about Chovy?"),
 ("1", "BLG lifting the trophy (as watched)"), ("CLIP", "knight on stream, ends on \"I feel so bad for him\""),
 ("K1r", "knight's stream picture held (no subtitles under it), then Chovy in game 4 of the final"),
 ("M12", "Worlds 2026 final game 4 champion select: broadcast draft panel and the players at the booth (download DR4)"),
 ("P1n", "how the model works: a win-chance line moving minute by minute, each jump tagged to the player who caused it"),
 ("P2n", "graph: Chovy's win chance added per game, his normal vs the 4 final games; game 4 lit as his worst of 118"),
 ("CLIP", "knight: \"I feel no pressure at all\""),
 ("PR2", "graph: Chovy vs knight in the final, game by game: deaths before 15, plates, kill participation; then game 4: CS level, 0 deaths, 1,209 gold behind"),
 ("PS", "graph: where Chovy was after 15 minutes, normal vs final (grouped with team / side wave / in lane), then CS a minute after 15"),
 ("SF", "same graph adds a SEMIFINAL column (matches the final), then Gen.G sweeping IG (download SF1)"),
 ("BL", "BLG losing to Movistar KOI and to Top Esports (downloads BL1, BL2)"),
 ("8c0k", "graph: BLG vs KOI as two bars with logos (1,756 vs 1,598), KOI's 29% chance, then 20 points moving across on the upset"),
 ("PSY", "study card (Seery, Holman and Silver 2010) then our number: +2 per 100, range shown"),
 ("18n", "knight's POV (as watched)"), ("T1", "chess (as watched)"), ("T1b", ""), ("T1c", ""), ("T1dn", ""),
 ("CLIP", "knight's gold card onto Chovy, game 4 (as watched)"),
 ("T2n", "roaming mids graph (as watched)"), ("T2b", "knight's TF footage (as watched)"),
 ("20b", "Chovy's April quote (as watched)"),
 ("TC1", "two Chovys graph, moved here, no knight clip before it"), ("TC2", ""), ("TC3", ""),
 ("17cm", "Chovy clearing a wave (as watched), no golf graphic, no casters clip"),
 ("8m", "Gen.G losing to KT (as watched)"), ("CLIP", "Chovy to Chaofun (as watched)"),
 ("8n", "graph (as watched)"), ("8d", "every player vs Elo (as watched)"), ("8en", "same graph"), ("E1r", "same graph"),
 ("#", "2. Regions"),
 ("R1", "regions question (as watched)"), ("R3n", "graph rebuilt: regions vs Elo, then the bars shrinking once Elo learns region strength"),
 ("R5n", "graph rebuilt: T1 +20 vs rest of LCK +1 vs Gen.G -4.5; label just \"T1\""),
 ("R6a", "as watched"),
 ("R6b", "T1 losing an LCK final to Gen.G, then T1 lifting the Worlds trophy; Karina only on \"It must be because...\" (downloads T1L, T1W)"),
 ("#", "3. Nothing to lose (DRX and Los Ratones)"),
 ("25", "as watched"), ("m51n", "Deft's POV teleporting in (download D10)"), ("CLIP", "casters, Deft in EDG's base"), ("m51b", "Deft's POV, nexus at 1 HP"),
 ("m54n", "as watched"), ("28r", "as watched"), ("CLIP", "T1 players (as watched)"), ("29", "as watched"), ("32", "as watched"), ("CLIP", "Ssong (as watched)"),
 ("E5n", "win-chance panel over the Elder fight"), ("CLIP", "casters, the Elder fight"), ("E5b", "panel lands on 84%"), ("32b", "as watched"),
 ("34", "as watched"), ("38b", "as watched"), ("LRF1", "as watched"), ("LRF3n", "as watched"), ("W2", "as watched"),
 ("35an", "strip graph"), ("CLIP", "Baus"), ("35b", "as watched"), ("CLIP", "Caedrel, ends on his own shot"), ("37", "strip graph"), ("38s", "strip graph"),
 ("39n", "Vitality game (as watched), stat sentence removed"), ("40r", "as watched"), ("CLIP", "Rekkles, then Los Ratones fade (as watched)"),
 ("#", "4. What makes players clutch"),
 ("C1n", "clutch circles (as watched), fearless chapter gone"), ("CL1n", "graph: 84 players' clutch scores sliding to zero once luck is taken out"),
 ("C4n", "question card HOW DOES FAKER SHOW UP?, then Faker's Rengar"), ("C4sn", "taper graph (as watched)"),
 ("C6", "as watched"), ("C5", "369's Valorant (as watched)"), ("C6b", "as watched"),
 ("RT", "graph: Worlds result vs Elo by length of break before Worlds, 149 teams, flat"),
 ("C7n", "Faker's Rengar (as watched)"),
 ("#", "Ending"), ("68", "as watched"), ("CLIP", "Deft, \"I'm not a machine\", fade to black"),
]
NEW = set(new); out = ["# New script for ay to read (9 Dec, after ay's 14:51 notes). No video yet.", "",
 "Title: What Makes League Pros Clutch (or \"I Used Data To Find What Makes League Pros Clutch\", your call). Each line shows what's on screen under it.",
 "**NEW** = new or rewritten today. No tag = exactly as in the version you watched. Plan: FIX-PLAN-9DEC.md.", ""]
for i, v in S:
    if i == "#": out += [f"## {v}", ""]; continue
    if i == "CLIP": out += [f"*clip: {v}*", ""]; continue
    tag = " **NEW**" if i in NEW else ""
    out += [f"**{i}.**{tag} {T(i)}", ""] + ([f"> On screen: {v}", ""] if v else [])
out += ["Cut from the version you watched: 2n9, 2x9, PR, CS1m and LP1b (gold-at-15 and damage graphs), the golf line 17b and its graphic, the casters clip on dropped waves, 1b (merged into K1r), the second knight clip before the two Chovys, the fearless chapter, and the stat sentence in 39.",
 "", "TC3 is your own wording and still ends \"You guys let me know in the comments\". Drop that sentence when you record if you'd rather just ask the question."]
open(D + "/vfinal/SCRIPT-NEW-9DEC.md", "w").write("\n".join(out)); print("ok", sum(1 for i, _ in S if i not in ("#", "CLIP")))
