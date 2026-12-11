# Script v19b (24 Nov 2026, ay picked it at 14:23): same lines as v19, new order for the first half.
# The recipe comes first, then "Faker was 14th" and the LPL problem back to back, and each part's winners come straight
# after its method (STRUCTURE-CHECK.md). Entries are the v19 ones, reordered, with the handover lines changed here.
from script_v19 import S as S19, TAIL_FROM
E = {e["id"]: dict(e) for e in S19}
def edit(id, say, why, scratch="keep", status="EDIT"):
    e = E[id]; e["say"] = say; e["status"] = status if e["status"] != "NEW" else "NEW"; e["why"] = why
    if scratch != "keep": e["scratch"] = scratch
edit("10c", "So here's how this is gonna go. First I'll show you how the model scores every player, and who comes out on top in each part. Then we'll test how much we can actually trust it, and then we'll build the final ranking together, tier by tier.",
     "ay 14:54: the old map names (six parts, how sure, GOAT pyramid) meant nothing to a new viewer. Plain words: how it scores, testing it, the final ranking.")
edit("11", "But before any of that, a lot went wrong at the start. My first version somehow had Faker in 14th place.",
     "v19b: Faker 14th now comes after the recipe (every reference explains what's measured before any problem).")
edit("47", "So that's skill. It's basically your season rating, adjusted for who you played against and which region you played in, and the model looks at your five best years and your single best year.",
     "v19b: closes the skill part and hands over to its winners (Jxmy shows each category's leaders straight after it).")
edit("51", "So add all of that up and you get trophy points, every title you've won, how hard it was and your share of it. And only two players have ever passed 700, Canyon at 714 and Ruler at 705.",
     "v19b: closes the trophies part and opens its winners, the trophy cabinet.")
edit("46", "So put all of that together, and Bin tops the whole big games and clutch part, but only just, with Knight right behind him and Zeus third.",
     "ay 14:54: say the board is #1 of the whole part. The whole part (big-game play, big series won and clutch) is Bin 100, Knight 99.3, Zeus 94.5, Faker 93.0 (draft_scores_v15.3 c_big_stage_clutch); Knight only tops the big-stage half.")
# ay 14:54: the weights are explained once, in the Monte Carlo part (the recipe bar and the My Weights graph are gone)
edit("56", "But how sure can we actually be?", "ay 14:54: the weights move here, so 56 just opens the part.")
edit("15b", "Because honestly, the hardest part of this whole project was the weights. How much is a trophy worth next to skill? There's no right answer, it's subjective.",
     "ay 14:54: the weights are covered once, here, over the dice graph (the trophies bar at the start is gone).")
edit("15d", "But I went with 30% for trophies. They matter most, but they're not everything.", "ay 14:54: moved into the Monte Carlo part.")
E["15e"]["why"] = "ay 14:54: moved into the Monte Carlo part; each number lands on its bar of the dice graph."
E["56b"] = dict(id="56b", status="NEW", scratch=None, pause=0.6,
                say="But those are my choices, so if you move them around a bit, the answer could move too.",
                why="ay 14:54: the half of old line 56 that leads into the test.")
# ay 14:54: Elo like ranked (steal points; the favourite drops more losing to an underdog)
edit("19", "Then there's who you play against. Stomping a bottom team isn't the same as beating Gen.G, so the model gives every team a rating, kind of like your rank in solo queue.",
     "ay 14:54: ranked is the comparison viewers know, not chess.")
edit("20", "And it works just like ranked. Win, and you steal points off the team you beat, and the higher they're rated, the more you steal. And the model does that for every one of those 26,000 games.",
     "ay 14:54: stealing points, like LP in ranked.")
edit("20a", "So say the underdog is rated about 1,300 and the favourite about 1,700. If the favourite wins, they only get 2 points, because they were meant to win. But if the underdog wins, they steal 22, so losing to an underdog hurts the favourite way more.",
     "ay 14:54: show both sides, and that the favourite loses more to an underdog. Elo with the model's K of 24: 1,700 v 1,300 gives +2 / -2 or +22 / -22 (fixed 24 Nov, was K 32).")
# ay 14:54: every winner board says it is #1 of the whole part
edit("49", "So over a whole career, Chovy tops the whole skill part, with Knight just behind him.",
     "ay 14:54: say the board is #1 of the whole part (skill: Chovy 100, Knight 97.8).")
edit("55", "Faker has 1,509 trophy points, more than double anyone else, so he tops trophies easily. And you can see the real fight is for second place.",
     "ay 14:54: say Faker is #1 of the trophies part.")
edit("37e", "That's about 21 extra wins every 100 games, just from having Faker on your team, so he tops team impact too.",
     "ay 14:54: say Faker is #1 of the team impact part.")
# ay 14:54: longevity and recognition get explained, with their winners (draft_scores_v15.3: longevity Faker 100, Deft 92,
# Knight and Chovy 90; recognition Chovy 100, Faker 89, Knight 87)
edit("38a", "The last two parts are a lot simpler. Longevity is how many great years you had at the top, and a monster year counts a bit more than a year where you only just made it.",
     "ay 14:54: the title had nothing after it. Model: each year 20+ games above the elite line counts, up to a cap, and a Worlds top 4 or league final counts as a great year.")
E["38c"] = dict(id="38c", status="NEW", scratch=None, pause=0.6,
                say="So Faker tops longevity, with 14 years at the top, then Deft, and then Knight and Chovy, who've been great every single year since 2018.",
                why="ay 14:54: the longevity winners. Years from season_ratings + title_credits (reproduces longevity_raw exactly).")
E["38d"] = dict(id="38d", status="NEW", scratch=None, pause=0.4,
                say="Recognition is what everyone else thinks of you. Every split, people vote for the best player in each role, that's the All-Pro team, and you get extra for MVPs. And back when there was no vote, the model picks the team itself.",
                why="ay 14:54: recognition explained (All-Pro votes, MVPs; model All-Pro where no vote was held, v13).")
E["38f"] = dict(id="38f", status="NEW", scratch=None, pause=0.8,
                say="And Chovy tops recognition, with Faker and Knight right behind him.",
                why="ay 14:54: the recognition winners.")
edit("38", "But how do we know the model actually picks the right players?", "Now leads from the model's own All-Pro picks into the test.")
edit("39", "Well, for the years that did have a vote, we can check it against the real All-Pro teams.",
     "38d already says what All-Pro votes are.")# ay 24 Nov 14:27: say why #2 is wide open (ay's own idea, worded in ay's voice)
E["3d"] = dict(id="3d", status="NEW", scratch=None, pause=0.4,
               say="And every year Faker doesn't win it, that number 2 spot changes hands, because there's always a few players an arm's length away from it.",
               why="ay 14:27: the intro claims the race is open but never says why.")
# ay 24 Nov 19:01 + 20:09: ay's own takes, game-specific (Jxmy talks about the sport itself: "the eye test would
# certainly say so", Rlyp8PLqFS0 3:40), and NOT always the second line of a part: skill opens on one, big games folds
# its example into line 28, trophies and longevity react to the result, team impact keeps 37f late in the part.
for _id, _say, _why in [
    ("16b", "And the eye test agrees too. For me, skill is winning your lane and still not dying, and Chovy looks mechanically flawless, he dodges everything and farms like a robot. Same with Bin, who's known for just running people over on Jax.",
     "ay 20:09: League-specific (Chovy like a robot, Bin on Jax). ay 25 Nov: it sat before the LPL problem and broke the flow, so it now reacts to the skill result after 49a. Clips: Chovy dodging in lane, Bin Jax vs Renekton (Worlds 2020)."),
    ("55b", "And that's the thing with trophies. Until you lift the Summoner's Cup, people will always hold it against you, just ask Chovy, who still hasn't won a Worlds.",
     "ay 20:09: 22b dropped (it sounded like ay's personal view). A reaction after the result instead. Chovy: 0 Worlds, lost the 2026 final to BLG. Clip: Chovy alone in the arena."),
    ("38e", "And staying at the top for 14 years, in a game that changes every single patch, is just ridiculous.",
     "ay 20:09: vary where the opinions sit; this one reacts to the longevity result.")]:
    E[_id] = dict(id=_id, status="NEW", scratch=None, pause=0.5, say=_say, why=_why)
edit("28", "Now for big games and clutch. Okay, this part's interesting, because some players just look clutch, like Faker in the Worlds 2024 final, where T1 were down 2 to 1 against BLG, came back to win the last two games, and Faker got Finals MVP.",
     "ay 20:09: 28b (clutch a myth) dropped. A real clutch moment instead, folded into the opener line so it isn't a second line. Over clip 45, the Worlds 2024 final game 5.")
edit("15d", "For trophies, most GOAT models out there give them somewhere between about 15 and 40%, so I went with 30%. They matter most, but they're not everything.",
     "ay 20:09: framed as what GOAT models use (our 18 Nov study found 14 to 42%), not ay's personal view.")
ORDER = ["1", "1b", "1c", "3", "3b", "3d", "3c", "5", "6", "7", "9", "10", "10b", "10c",
         # the recipe (the parts; the weights come in the Monte Carlo part, ay 14:54)
         "42p", "42", "43",
         # first problem: the data (Faker 14th)
         "11", "11b", "13", "13b", "14", "15", "15x",
         # skill: the LPL problem, own league, Elo, then the skill winners
         "16a", "16", "17", "17a", "18", "18a", "18b", "19", "20", "20a", "21", "47", "48", "49", "49a", "16b",
         # trophies, then the cabinet climb to Faker
         "22", "23", "23a", "24", "24b", "26", "27", "27b", "27c", "51", "53", "55", "55b",
         # big games and clutch, then the whole part's winners
         "28", "29", "30", "30a", "30c", "30b", "31", "31a", "46", "46a",
         # team impact (winner already in place)
         "32", "33", "34", "34a", "35", "37a", "37c", "37d", "37", "37e", "37b", "37f",
         # longevity and recognition, their winners, then the All-Pro test
         "38a", "38c", "38e", "38d", "38f", "38", "39", "40", "41", "42a",
         # how sure: the weights, then Monte Carlo
         "56", "15b", "15d", "15e", "56b", "57", "57b", "57c", "58", "59", "60", "61", "61a", "63"]
DROPPED = {"21a": "said 'I'll show you who comes out on top a bit later'; the winners now come straight after",
           "44": "the 'who wins each part?' chapter is gone", "45": "repeated what 31a says",
           "15f": "ay 14:54: the weights come in the Monte Carlo part now, so there's nothing to promise",
           "56a": "ay 14:54: paid off 15f, which is gone"}
assert set(ORDER) | set(DROPPED) == set(E), (set(E) - set(ORDER) - set(DROPPED), set(ORDER) - set(E))
# lines reworded on 24 Nov 14:54 play as silence with their subtitle in the scratch draft, so the new cue words exist
for i in ["19", "20", "49", "55", "38", "39", "56", "15b", "15d", "46"]: E[i]["scratch"] = None
S = [E[i] for i in ORDER]
# a pause before each new part, as in v19
for i in ["49a", "55", "46a", "42a"]: E[i]["pause"] = max(E[i]["pause"], 1.0)

# ay 25 Nov flow pass: the weights aren't ay's personal view (20:09), so 56b says "choices", not "my choices".
edit("56b", "But they're still just choices, so if you move them around a bit, the answer could move too.",
     "ay 25 Nov flow pass: 15d now says 30% is what GOAT models use, so 'my choices' no longer fit.")
# ay 25 Nov "is this a Jxmy-level script?": measured against 8 punctuated Jxmy transcripts (median 16 words a
# sentence, ours 12). Only real gaps fixed: a list read out (42), the Monte Carlo lines as a chain of short sentences
# (57b, 57c, 58), two parts opening the same way (28 and 32 both "Now for..."), and one more "let's" (30).
_j = "ay 25 Nov Jxmy check: "
edit("42", "The final score comes from six parts, which are trophies, skill, big games and clutch, team impact, longevity and recognition.",
     _j + "the guide flags lists read out as bare labels; one joined sentence, same six cue words.", scratch=None)
edit("30", "So let's look at every player with 40 or more big series.", _j + "bring the viewer along (Jxmy 'let's take a look').", scratch=None)
edit("32", "Next up is team impact, which is basically how a team does with him and without him.",
     _j + "28 already opens with 'Now for'; Jxmy varies his sign-posts. Keeps the cue words 'with' and 'how'.", scratch=None)
edit("57b", "It changes the inputs a little bit every time, and it's named after the casino in Monaco, because it's basically rolling dice over and over.",
     _j + "57b and 57c joined into one sentence (they were two short ones in a row).", scratch=None)
edit("58", "Basically, the model rolls the dice. One roll, trophies count a bit more and skill a bit less, the next roll it's the other way round, and then everyone gets ranked again.",
     _j + "three short sentences joined.", scratch=None)
ORDER.remove("57c")
# ay 25 Nov: "MachineLoLing sounds so much smarter". Checked with skills/goat-script (check.py): our counts of examples,
# sample sizes and baselines already match, but ML names each method, says why a cut-off exists and how a number
# was worked out. Four lines get that, one more "let's".
_m = "ay 25 Nov MachineLoLing check: "
edit("20", "It's called Elo, the same system chess uses to rank players, and it works just like ranked. Win, and you steal points off the team you beat, and the higher they're rated, the more you steal. And the model does that for every one of those 26,000 games.",
     _m + "name the method (ML names every method). Cue words steal, 26,000, games kept.", scratch=None)
edit("23a", "An LPL title comes in a bit lower at 35, because over the years, LCK champions have had to beat stronger teams to win it, so the model rates the LCK as the harder league to win.",
     _m + "say how the number was worked out (opponent Elo of each champion's run, research/data/lck_vs_lpl_titles.csv).", scratch=None)
edit("30", "So let's look at every player with 40 or more big series, because with fewer than that, it's way too easy to just get lucky.",
     _m + "say why the cut-off exists (ML: 'at low sample sizes, it fluctuates a great deal').", scratch=None)
edit("40", "So I hid them from the model and asked it to pick them itself, which is called a back-test. If you just picked players from the winning teams, you'd get 58% right.",
     _m + "name the test. Cue words asked, pick, model, winning kept.", scratch=None)
# ay 25 Nov 16:41: the gauntlet is four LCK teams, HLE included. Leaguepedia game data (games_all.csv, Worlds 2026 Main
# Event): Swiss round 5 BLG 2-0 Hanwha Life (the 3-2 decider), QF 3-0 Dplus Kia, SF 3-1 T1, Final 3-1 Gen.G.
edit("1b", "They beat Hanwha Life to get out of the Swiss stage, then DK in the quarters, T1 in the semis, and Gen.G in the final, so four of the best teams in Korea back to back, and Knight walked away with Finals MVP.",
     "ay 25 Nov: HLE was missing; the point of the gauntlet is four LCK teams in a row.", scratch=None)
# ay 25 Nov 16:48: "let's start with skill" was followed by the LPL problem, which isn't skill. Both problems (the data,
# then the LPL) now come first, and skill starts once every player is on a fair scale.
_i = ORDER.index("16a"); ORDER.remove("16a"); ORDER.insert(ORDER.index("18b") + 1, "16a")
edit("16a", "So now that everyone's on a fair scale, let's go through the parts, starting with skill, which is basically how well you play in every single game.",
     "ay 25 Nov: moved after the LPL problem (18b), so the skill part starts with skill.", scratch=None)
edit("19", "And a big part of skill is who you play against, because stomping a bottom team isn't the same as beating Gen.G, so the model gives every team a rating, kind of like your rank in solo queue.",
     "ay 25 Nov: now the first method line after 'starting with skill', so it ties itself to skill. Cue word 'bottom' kept.", scratch=None)

# ORDER changes above happen after S was first built (line 100), so rebuild it.
S[:] = [E[i] for i in ORDER]

# ay 25 Nov 18:10/18:11: the skill part opened on player skill, then jumped to team ratings and never said how a
# player's skill is measured. One chain now: what skill is -> the stats it uses (config/weights.yaml league_stats +
# fitted_season_weights.json: gold and XP lead at 15, kills, damage share, deaths) -> but LPL stats run hot, so own
# league -> but opponents differ, so team ratings (Elo) -> the season rating -> the results.
E["16c"] = dict(id="16c", status="NEW", scratch=None, pause=0.4,
    say="To measure that, the model looks at your stats from every game, like how far ahead you are in gold and CS at 15 minutes, your kills, your share of the team's damage and how often you die, and it only ever compares you to players in your own role.",
    why="ay 25 Nov 18:11: say how player skill is measured before any adjustment. Stats from config/weights.yaml (laning gd15/csd15/xpd15, kills, damage share, deaths), compared inside role.")
edit("16a", "So with the data fixed, let's go through the parts, starting with skill, which is basically how well you play in every single game.",
     "ay 25 Nov 18:10: back to right after the data problem; the LPL problem now sits inside skill, after the stats are explained.", scratch=None)
edit("16", "But that's where I ran into the next problem, because every LPL player looked like an absolute demon.",
     "ay 25 Nov 18:11: the LPL problem is a problem with the stats, so it comes after 16c says what the stats are. Cue words demon, absolute kept.", scratch=None)
edit("19", "And there's one more thing that changes what your stats are worth, which is who you play against, because stomping a bottom team isn't the same as beating Gen.G, so the model gives every team a rating, kind of like your rank in solo queue.",
     "ay 25 Nov 18:10: says why team ratings come up inside skill (they adjust a player's stats). Cue word bottom kept.", scratch=None)
edit("20a", "So say the underdog is rated about 1,300 and the favourite about 1,700. If the favourite wins, they only get 2 points, because they were meant to win, but if the underdog wins, they steal 22, which hurts the favourite way more. That way, a team that keeps beating good teams climbs fast, and the ratings show who was actually strong that year.",
     "ay 25 Nov 18:10: ends on why it matters for skill. Cue words 2, steal, 22, hurts, way kept.", scratch=None)
edit("21", "So when the model scores your stats, the same stat line against a stronger team counts for more, and against a weak team it counts for less.",
     "ay 25 Nov 18:10: ties the ratings back to the player's stats.", scratch=None)
edit("47", "So that's skill. All of that gets rolled into one rating for each of your seasons, and the model looks at your five best years and your single best year.",
     "ay 25 Nov 18:10: 'season rating' was never explained; now it says what it is, and leads into the best seasons.", scratch=None)
edit("48", "So here are the best single seasons ever by that rating. Knight this year came in second, and at the top, by a hair, Chovy in 2025. This is about how well you played, not what you won, so that's why Chovy can top it without a Worlds.",
     "ay 25 Nov 18:10: says why the best seasons come now (they're the single best year from 47). Cue words knight, chovy, top kept.", scratch=None)
edit("49", "And putting his best years and his best season together, Chovy tops the whole skill part, with Knight just behind him.",
     "ay 25 Nov 18:10: 'over a whole career' contradicted 'five best years'. Cue words just, behind, knight kept.", scratch=None)
for _k in ["16a", "16c", "16", "17", "17a", "18", "18a", "18b"]:
    ORDER.remove(_k) if _k in ORDER else None
_at = ORDER.index("15x") + 1
ORDER[_at:_at] = ["16a", "16c", "16", "17", "17a", "18", "18a", "18b"]

# ay 25 Nov 18:11 cold read (CHECK-FLOW-25NOV.md): three lines failed "why am I hearing this now".
edit("18a", "Here's BLG against Anyone's Legend this year, so Knight's numbers only get lined up against other LPL mids like Shanks, never against an LCK mid or a jungler.",
     "cold read: repeated 'own role' from 16c; now shows league and role together. Cue word lined kept.", scratch=None)
edit("29", "But flip a coin 10 times and sometimes you get 8 heads, so the model checks how many more best of fives you win than the team ratings expected you to.",
     "cold read: 'than expected' never said expected by what; the team ratings from the skill part. Cue words flip, coin, heads, 8, expected kept.", scratch=None)
edit("34", "Because teams usually change more than one player at a time, so when Chovy wasn't there, other things changed too, and that 13% isn't all him. That's why the model uses something called plus-minus, which is the same idea they use in the NBA.",
     "cold read: never said why other changes matter. Cue words teams, change, plus, NBA kept.", scratch=None)

# ay 25 Nov 18:24: 46 read as contradicting 35 (underdogs steal more). Both true: Elo moves team ratings, a title's
# value comes from who you beat. DRX 2022 Worlds = 104.7 (video/src/draft/Bars.tsx WORLDS_VALUE, title_credits path).
edit("24b", 'The biggest underdog, however, was DRX in 2022. The model only gave them a 0.2% chance of winning Worlds that year, and that run was legendary. Every upset sent their rating flying, just like we saw, but the title itself is worth about 105, a bit more than a normal Worlds, because of who they beat on the way, not because nobody expected them to win.',
     "ay 25 Nov 18:24: says why an underdog run gains rating but not extra title value; DRX 104.7.", scratch=None)

# ay 25 Nov 18:38 (edited on the sheet by the coordinator at ay's request): no more Faker praise here, the video is about #2.
edit("38e", "Staying great for that long is crazy in League, because every couple of weeks there's a new patch, and every year the whole meta flips, so you basically have to relearn the game over and over.",
     "ay 25 Nov 18:38: general line about patches and metas, not about Faker.", scratch=None)
S[:] = [E[i] for i in ORDER]
