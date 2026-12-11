# Script v19 for the League polish pass (24 Nov 2026). One entry per voice line, in video order.
# id      : line id (old ids kept so every graphic still finds its cue word; new ids are new lines)
# status  : KEEP = say it as before (old take can stay), EDIT = small change, re-record, NEW = new line
# say     : what ay records (in ay's own spoken style, VOICE-GUIDE.md)
# scratch : what the scratch draft plays: ("old", line, first_word, last_word_excl) = ay's take from the final,
#           None = silence at ay's pace with the line as a subtitle
# pause   : seconds of silence after the line in the scratch timeline (graph holds live here)
# why     : the reason for the change (reference or ay's note)
S = []
def L(id, status, say, scratch=None, pause=0.45, why=""):
    S.append(dict(id=id, status=status, say=say, scratch=scratch, pause=pause, why=why))

# ---------------- COLD OPEN (the moment, then context) ----------------
L("1", "KEEP", "BLG just won Worlds by running the LCK gauntlet.", ("old", "1", 0, 9), 0.35)
L("1b", "NEW", "They beat DK in the quarters, then T1 in the semis, and then Gen.G in the final, so three of the best teams in Korea back to back, and Knight walked away with Finals MVP.",
  None, 0.4, "ay: intro too fast, add context to the first scene. Footage as proof (rival study): DK, T1, Gen.G clips under it.")
L("1c", "KEEP", "And this Worlds has changed a lot of legacies.", ("old", "1", 13, None), 0.6)
L("3", "KEEP", "Faker's always gonna be the GOAT, but the race for number 2 is wide open.", ("old", "3", 0, 16), 0.35)
L("3b", "NEW", "He's won Worlds six times, which is basically the Super Bowl of League, and nobody else has won it more than three.",
  None, 0.4, "Council seat 5: viewers outside League are never told why Faker is the GOAT. Jxmy sets the stakes before the question.")
L("3c", "KEEP", "So who's the second best player ever?", ("old", "3", 16, None), 0.7)
L("5", "KEEP", "Ask any League fan, and you'll get like 10 different answers.", ("old", "5", 0, None))
L("6", "KEEP", "Some will say Keria, the best support we've ever seen.", ("old", "6", 0, None))
L("7", "KEEP", "Some might say Chovy, probably the best mechanical player we've ever seen.", ("old", "7", 0, None), 0.6)
L("9", "KEEP", "Everyone's got an opinion, but this time I wanted an answer.", ("old", "9", 0, None), 0.5)
L("10", "KEEP", "So I built a model that scores every pro from 2011 to now. 527 players, Faker included, and it found its number 2.", ("old", "10", 0, None), 0.4)
L("10b", "NEW", "I pulled every pro game I could find from Leaguepedia and Oracle's Elixir, which comes out to about 26,000 games, so this isn't just me picking my favourites.",
  None, 0.4, "Rival study: name the sources out loud (ZeKay every 90 s, MachineLoLing too). We only credited them in the description.")
L("10c", "NEW", "So here's how this is gonna go. First I'll show you how the model works, then who wins each part, and then we'll build the GOAT pyramid together, tier by tier.",
  None, 0.8, "3Blue1Brown and Thinking Basketball preview the chapters; gives the viewer a map so the method part feels like a path, not a wall.")

# ---------------- VERSION 1 (the hook) ----------------
L("11", "KEEP", "A lot went wrong at the start. My first version somehow had Faker in 14th place.", ("old", "11", 0, None), 0.5)
L("11b", "NEW", "And yeah, I knew straight away that couldn't be right.", None, 0.4,
  "Jxmy reacts to his own surprising number before explaining it (SPEECH-STUDY 4).")
L("13", "KEEP", "But it wasn't the trophies, it was the data. He's been playing so long that a lot of his early games weren't even tracked.", ("old", "13", 0, None))
L("13b", "KEEP", "And the games before 2020 didn't have any damage stats at all.", ("old", "13b", 0, None))
L("14", "KEEP", "Basically this guy won so much and played so long that the model couldn't even compute all of his stats.", ("old", "14", 0, None), 0.5)
L("15", "KEEP", "So I fixed it for every old player, including Faker. I filled in the missing games and made up for the missing stats.", ("old", "15", 0, None), 0.3)
L("15x", "NEW", "And once I'd done that, Faker went straight back to where he belongs, at number 1.", None, 1.2,
  "ay's note (1:08): the sentence needs a close and the panel needs longer on screen.")

# ---------------- THE RECIPE (six parts and their weights, moved up from 4:57) ----------------
L("42p", "NEW", "So before I show you how each part works, here's the recipe.", None, 0.3,
  "ay asked what clutch and plus-minus are added to. The viewer can't know either, because the six parts only appear at 4:57, after every method. Show the recipe first, then each method fills a part.")
L("42", "KEEP", "The final score comes from six parts. Trophies, skill, big games and clutch, team impact, longevity and recognition.", ("old", "42", 8, None), 0.6)
L("43", "KEEP", "Every part works the same way. 50 is the middle of the pack, 100 is the best ever. So obviously for trophies, Faker's the 100, and everyone else is just a share of him.", ("old", "43", 0, None), 0.6)
L("15b", "EDIT", "Honestly, this was the hardest part of the whole project. How much is a trophy worth next to skill? There's no right answer, it's subjective.", ("old", "15b", 0, None), 0.5,
  "ay's note: 'the hardest part' came at 1:08, before the viewer knew anything. It now comes after the recipe, where the weights are on screen. 'video' becomes 'project'.")
L("15d", "KEEP", "But I went with 30%. Trophies matter most, but they're not everything.", ("old", "15d", 0, None), 0.4)
L("15e", "NEW", "Skill gets 21%, big games and clutch 16, team impact 14, and then about 11 and 8 for longevity and recognition.", None, 0.4,
  "Council seat 3 and ay's question: the weights were never shown. One sentence, numbers from MODEL-CURRENT v15.3 (30 / 21 / 16.3 / 14 / 10.5 / 8.2).")
L("15f", "NEW", "And don't worry, later on I'm gonna test whether that 30% is actually what's deciding the answer.", None, 0.9,
  "Plants the Monte Carlo test as a promise (VOICE-GUIDE rule 10, callbacks).")

# ---------------- SKILL: fair comparisons ----------------
L("16a", "NEW", "So let's start with skill, which is basically how well you play in every single game.", None, 0.3,
  "Each method now opens by naming its part, so the viewer knows where it goes.")
L("16", "KEEP", "The next problem I ran into was that every LPL player looked like an absolute demon.", ("old", "16", 0, None))
L("17", "KEEP", "Since 2016, an LPL game has about 3 more kills than an LCK game. They just fight more.", ("old", "17", 0, None), 0.3)
L("17a", "NEW", "You can see the LPL line sits above the LCK one almost every single year, and funny enough, this year the LCK finally caught up.", None, 0.6,
  "Jxmy: one sentence on what the graph shows before moving on. Data: stills.json kills (LCK 29.4 vs LPL 29.1 in 2026).")
L("18", "EDIT", "So the model only ever compares you to your own league, so an LPL mid in 2026 only gets compared to other LPL mids from 2026.", None, 0.3,
  "Rival study: 'same year and same role' is the AI 'same X, same Y' shape. Said as one concrete example instead.")
L("18a", "NEW", "Here's BLG against Anyone's Legend this year, and each player only gets lined up against the player in his own role, so Knight goes up against Shanks, not against a jungler.",
  None, 0.5, "Walks the head-to-head graphic, which was on screen with no words about it.")
L("18b", "KEEP", "This works for the old days too. A 2013 mid only gets compared to a 2013 mid, and where the old data is thin, the model scales it up so it's fair.", ("old", "18b", 0, None), 0.6)
L("19", "KEEP", "Then there's who you play against. Stomping a bottom team isn't the same as beating Gen.G, so the model rates every team like chess players.", ("old", "19", 0, None))
L("20", "EDIT", "Win, and you take points off the team you beat, and beat a way better team and you take a lot. And the model does that for every one of those 26,000 games.", ("old", "20", 0, None), 0.3,
  "RERECORD-LINES 23 Nov no. 9: ended on a dangling 'over about 26,000 games'.")
L("20a", "NEW", "So here, the underdog is rated about 1,300 and the favourite about 1,700, so when the underdog wins, they jump up 29 points in one game.",
  None, 0.4, "Walks the Elo towers with its own numbers (Thinking Basketball teaches with one worked example).")
L("21", "KEEP", "So the same stat line against a stronger team counts for more.", ("old", "21", 0, None), 0.3)
L("21a", "NEW", "And that's skill. I'll show you who comes out on top a bit later.", None, 0.9,
  "Closes the part. The 2-second 'Stronger teams count more' board is gone; the Elo graph stays up instead (ay's note).")

# ---------------- TROPHIES ----------------
L("22", "KEEP", "Now, trophies, the biggest part of any GOAT debate. But what's an MSI worth next to a Worlds?", ("old", "22", 0, None))
L("23", "KEEP", "The model works it out from how hard each title is to win. Worlds is rated at 100, MSI is 56, and an LCK title is worth 44.", ("old", "23", 0, None), 0.4)
L("23a", "NEW", "An LPL title comes in a bit lower at 35, because the model rates the LCK as the harder league to win.", None, 1.0,
  "Fans will ask where the LPL is (title values v11: LCK 44, LPL 35). Gives the bars time on screen.")
L("24", "KEEP", "Not every Worlds is equally hard though. Here's every winner ranked by how strong the teams they beat were. Down here is DAMWON in 2020, they had the easiest run of the last 10 years, worth 95. And all the way up here is T1 in 2024, they had the toughest field ever, worth 114.", ("old", "24", 0, None), 0.6)
L("24b", "KEEP", "The biggest underdog, however, was DRX in 2022. The model only gave them a 0.2% chance of winning Worlds that year. That run was legendary. But the model doesn't pay you for being the weaker team, only for who you beat.", ("old", "24b", 0, None), 0.7)
L("26", "EDIT", "Also, 5 players lift the trophy, so who gets the credit? I like basketball stats for this, because it's also 5 v 5, and there's a stat called win shares that splits a team's wins between its players.", ("old", "26", 0, None), 0.5,
  "Adds the question the section answers. The Win Shares page now comes up on 'basketball' (it was 3.6 s).")
L("27", "KEEP", "The model does the same with titles. Take IG in 2018. Each player's share comes from how they played across the whole tournament. Rookie gets the bigger slice, then TheShy,", ("old", "27", 0, None))
L("27b", "KEEP", "Baolan, JackeyLove and Ning. Funny enough, Ning was the Finals MVP, but he gets the smallest slice. It counts the whole tournament, not just the final.", ("old", "27b", 0, None), 0.3)
L("27c", "NEW", "Honestly, they're all pretty close, because that IG team was stacked everywhere.", None, 0.9,
  "Council seat 7: the shares are 19.2% to 20.8%, so ranking all five as if far apart misleads. One honest clause.")

# ---------------- BIG GAMES AND CLUTCH ----------------
L("28", "EDIT", "Now for big games and clutch. Okay, this part's interesting. Some players just look clutch, like they win every game 5.", ("old", "28", 0, None),
  why="Names the part (first sentence new).")
L("29", "KEEP", "But flip a coin 10 times and sometimes you get 8 heads, so the model asks how many more best of fives you win than expected.", ("old", "29", 0, None), 0.5)
L("30", "KEEP", "Here's every player with 40 or more big series.", ("old", "30", 0, 9), 0.3)
L("30a", "NEW", "Going right means more big series played, and the higher up you are, the more series you've won than you'd expect.", None, 0.4,
  "ay's note: say what the axes are, like Jxmy ('the further up the chart, the more...').")
L("30c", "KEEP", "And down at the bottom are players who weren't at their best when the lights were brightest, like Creme and JackeyLove.", ("old", "30", 15, None), 0.5)
L("30b", "KEEP", "In the middle, 369 and Doran play at about the level that's expected.", ("old", "30b", 0, None), 0.5)
L("31", "EDIT", "And up here are the clutch players, like Gumayusi and Zeka. And at number 1, it's Bin, with about one extra series won for every 10 he plays. Faker's not far behind either, in the top 10.", ("old", "31", 0, None), 0.4,
  "Fact fix (RERECORD-LINES no. 6): Faker is 7th, so 'not far behind' instead of 'just behind'.")
L("31a", "NEW", "And this clutch number goes into the big games part of the score, along with how well you actually play in playoffs, finals, Worlds and MSI.", None, 0.9,
  "ay's own question: where does clutch go? The video now says it.")

# ---------------- TEAM IMPACT (plus-minus) ----------------
L("32", "EDIT", "Now for team impact. How does a team do with him and without him?", ("old", "32", 0, None),
  why="Names the part (was 'Next question').")
L("33", "KEEP", "Gen.G won 77% of their games with Chovy, but only 64% without him. So is Chovy alone worth 13%? Not really.", ("old", "33", 0, None))
L("34", "KEEP", "Because teams usually change more than one player at a time. So the model uses something called plus-minus. It's the same idea they use in the NBA.", ("old", "34", 0, None), 0.4)
L("34a", "NEW", "Think about it like this. If Chovy left and a rookie came in, Gen.G would drop off a lot, but if Faker came in instead, they might not drop at all, and that wouldn't make Chovy any worse.",
  None, 0.5, "Thinking Basketball's best line on plus-minus is the swap example (Jordan for Myers or Kobe). Ours, in League.")
L("35", "EDIT", "Every game is 5 against 5. So over about 26,000 games, you can work out who makes their team win more than you'd expect from the lineup, and then you just count how many wins they add every 100 games.", ("old", "35", 0, None), 0.8,
  "RERECORD-LINES no. 2: one long report sentence, split and joined the way ay talks.")
L("37a", "NEW", "So here's every player with at least 300 games. Going right means more games played, and going up means more wins added for every 100 games.",
  None, 0.4, "ay's note (4:28): explain the axes first.")
L("37c", "NEW", "Down here under zero are the players whose teams actually did worse with them in it, like Apollo and Smoothie.", None, 0.4,
  "ay's note: bottom, middle, top like the clutch graph. Data: impact_v15_3_per100.csv (Apollo -6.0, Smoothie -5.9).")
L("37d", "NEW", "Most players sit in the middle, around plus 5, which is your normal solid pro, like Rekkles and CoreJJ.", None, 0.5,
  "Middle of the pool: median +5.1 (Rekkles 5.1, CoreJJ 4.8). Players not featured elsewhere in the video.")
L("37", "EDIT", "To give you an idea, plus 12 every 100 games is already elite, and only 15 players have ever got there. Ruler's second at about 18, and Faker's all the way up here at about 21.", ("old", "37", 6, None), 0.4,
  "RERECORD-LINES no. 5 wording.")
L("37e", "NEW", "That's about 21 extra wins every 100 games, just from having Faker on your team.", None, 0.5,
  "Jxmy turns a number into what it means for a fan (rule 10: numbers must mean something).")
L("37b", "KEEP", "Honestly, this video was meant to be about the second best player, but it's ended up just glazing Faker instead.", ("old", "37b", 0, None), 0.5)
L("37f", "NEW", "Personally, this is the graph where I'd want Keria higher, because a lot of what a support does never really shows up in the numbers.", None, 0.9,
  "Rival study item 8: ay's own opinion only appears in the outro. Jxmy says where he disagrees with his own list mid-video. OPTIONAL, ay decides.")

# ---------------- LONGEVITY, RECOGNITION, AND THE TEST ----------------
L("38a", "NEW", "The last two parts are a lot simpler. Longevity is how many years you stayed at the top, and recognition is the awards, so All-Pro teams and MVPs.",
  None, 0.5, "The six-part cards now came first, so these two parts get one line each here.")
L("38", "KEEP", "So how do we know the model actually works?", ("old", "38", 0, None))
L("39", "EDIT", "Every year, the people who actually watch the games vote for the best player at each position. These are called All-Pro votes.", ("old", "39", 0, None))
L("40", "EDIT", "So I hid them from the model and asked it to pick them itself. If you just picked players from the winning teams, you'd get 58% right.", ("old", "40", 0, None),
  why="RERECORD-LINES no. 3.")
L("41", "EDIT", "The model got 63%, so that's 5 more right out of every 100, which honestly was better than I expected.", ("old", "41", 0, None), 0.7,
  "Council: 'now I knew the model was legit' oversold it. A real reaction from ay instead.")
L("42a", "KEEP", "So now I knew the model was legit.", ("old", "42", 0, 8), 0.6)

# ---------------- WHO WINS EACH PART ----------------
L("44", "KEEP", "So, before the final ranking, who wins each part?", ("old", "44", 0, None), 0.6)
L("45", "EDIT", "Big games is how you play when it really matters, so playoffs, finals, Worlds and MSI, and whether you actually win those series.", ("old", "45", 0, None),
  why="RERECORD-LINES no. 4.")
L("46", "KEEP", "And the best on the big stage is Knight, with Bin and Zeus just behind.", ("old", "46", 0, None), 0.3)
L("46a", "NEW", "This is per big game, so it's not just who played the most, and Faker's right there in fourth.", None, 0.8,
  "Council seat 1: fans read it as wrong without 'per game'. Data: big stage Knight, Bin, Zeus, Faker.")
L("47", "EDIT", "Skill is basically your season rating, adjusted for who you played against and which region you played in. The model looks at your five best years and your single best year.", ("old", "47", 0, None), 0.4,
  "RERECORD-LINES no. 1 (sounded like a definition being read).")
L("48", "KEEP", "Here are some of the best statistical seasons ever. Knight this year came in second, and at the top, by a hair, Chovy in 2025. This is about how well you played, not what you won, so that's why Chovy can top it without a Worlds.", ("old", "48", 0, None), 0.5)
L("49", "KEEP", "And over a whole career, Chovy's the most skilled too, with Knight just behind him.", ("old", "49", 0, None), 0.3)
L("49a", "NEW", "Chovy's ahead on CS, deaths and win rate, and Knight's ahead on gold and KDA, so honestly it's about as close as it gets.", None, 0.8,
  "The 'Most skilled' board was up 4 s with six rows of numbers. Walk it.")
L("51", "EDIT", "Now, trophy points. This is basically every title you've won, how hard it was and your share of it, all added up. And only two players have ever passed 700, Canyon at 714 and Ruler at 705.", ("old", "51", 0, None),
  why="RERECORD-LINES no. 10 and rival study 5 (a formula read out). The 5 s 'Trophy score' board is gone; the cabinet graph starts here.")
L("53", "KEEP", "But hold on. We're missing one name.", ("old", "53", 0, None), 1.5)
L("55", "KEEP", "Faker has 1,509 trophy points, more than double anyone else. So you can see the real fight is for second place.", ("old", "55", 0, None), 0.9)

# ---------------- HOW SURE (Monte Carlo) ----------------
L("56", "EDIT", "But how sure can we actually be? The weights of each part are my choices, so they're a little bit arbitrary, and if you move them a bit, the answers move too.", ("old", "56", 0, None), 0.3)
L("56a", "NEW", "Remember that 30% for trophies I said I'd test? This is where we test it.", None, 0.4,
  "Pays off line 15f. The weight bar from the recipe comes back on screen here, so the graphic matches the words.")
L("57", "KEEP", "So I used something called the Monte Carlo test.", ("old", "57", 0, None))
L("57b", "KEEP", "It changes the inputs each time.", ("old", "57b", 0, None), 0.3)
L("57c", "NEW", "It's named after the casino in Monaco, because it's basically rolling dice over and over.", None, 0.6,
  "The definition page says this; now the voice does too, so the page isn't up before ay mentions it (ay's note).")
L("58", "KEEP", "Basically, the model rolls the dice. One roll, trophies count a bit more and skill a bit less. The next, the other way round. Then everyone gets ranked again.", ("old", "58", 0, None))
L("59", "EDIT", "If someone's only number 2 because of my exact numbers, a thousand rolls will find out.", ("old", "59", 0, 16), 0.4,
  "Rival study 6: 'a thousand rules' could be misheard; ends on 'find out' now.")
L("60", "KEEP", "So the model ran it a thousand times.", ("old", "60", 0, None))
L("61", "KEEP", "Faker came first in all 1,000, as expected. But the number 2 player came second in all 1,000 too.", ("old", "61", 0, None), 0.6)
L("61a", "NEW", "Just keep in mind, this tests my weights, not the results, so one big final can still flip it, and you'll see exactly that in a bit.",
  None, 0.6, "Council fix 3: the dice test and the Gen.G twist looked like a contradiction. Now the twist is set up.")
L("63", "KEEP", "So who is it, you ask? We're almost there.", ("old", "63", 0, None), 0.8)
# From line 64 (the pyramid) to the end, nothing changes (ay: 'pretty strong'). See POLISH-PLAN.md for optional touches.
TAIL_FROM = "64"
