"""Draft 5 = draft 4 cut to ~15 min (ay 22:36): break up chapter 1, fold the pros' habits into pressure, a few jokes in ay's voice."""
import re, json
s = open("/mnt/project-files/psych-video/script/DRAFT-4.md").read()
head, text = {}, {}
for m in re.finditer(r'(?m)^\*\*\[([^\]]+)\]\*\*([^\n]*)\n([^\n]+)', s):
    head.setdefault(m.group(1), m.group(2).strip()); text.setdefault(m.group(1), m.group(3).strip())
clips = {}
for m in re.finditer(r'(?m)^CLIP (\w+): ([^\n]+)', s): clips.setdefault(m.group(1), m.group(2))
T = dict(text)
T["6"] = "I went through the numbers for all ten players in that final, and here's every Gen.G player at the rest of Worlds against the final. Canyon went from a KDA of nine point six to under two, Kiin went from seven point four to two point two, Chovy dropped about the same, and the only Gen.G player who actually did more was Ruler, who did a third of the team's damage on his own."
T["4"] = "Like, is it the player himself, the pressure of the stage, the weight of being the favourite, momentum, or even the champion you lock in? At the end I'm going to rank them, and obviously tell you which ones are happening in your own games too."
T["8c"] = "So is he actually a choker? I went through every best of five Chovy has ever played on stage, all seventy five of them, and used Elo to work out how likely his team was to win each one before it started. He was expected to win about fifty and a half of them, and he won fifty."
T["8d"] = "So by results, Chovy wins basically exactly as many big series as his teams were good enough to win, which to be fair is kind of the opposite of choking. It's just that Faker wins about thirteen more than he should, which honestly isn't fair on anyone, and obviously that's who everyone compares him to."
T["8gh"] = "And then I checked something bigger. If being a choker is a real thing, a player who chokes in half of his big series should choke in the other half too. So I took every pro with twenty or more big series, two hundred and three of them, and split their careers in two. In normal games, one half predicts the other almost perfectly, but in big series, one half tells you basically nothing about the other."
T["8i"] = "So honestly, I feel like for almost every pro, choking isn't really who you are, it's more something that happens to you on a given day. But that still doesn't explain why the best team in Korea kind of fell apart in one final, so let's look at the stage itself."
T["11"] = "And there's a really famous experiment about what happens to a habit like that under pressure. In 2002, a psychologist called Sian Beilock had experienced footballers dribble through a line of cones, once while listening out for a beep, and once while paying attention to which part of their foot was touching the ball, and they were slower when they thought about their feet, which is the bit that sounds like it should help."
T["15"] = "So here's what I think happened. Leaving the wave to help his team was a habit Chovy had only been building this year, and under the biggest pressure of his career, it couldn't run on autopilot yet, so he was thinking about every single move."
T["23"] = "So think about your last promo. One win from Diamond, your duo's watching, and you're already thinking about what they'll say if you lose lane before the minions have even spawned. That's the threat feeling, and it's the exact same one Gen.G had, just with a slightly smaller prize pool."
T["60"] = "So what do pros actually do to feel normal on stage? And I promise it's not breathing exercises."
T["61"] = "DRX had a song. Before every big moment, someone would put on Silver Scrapes, which is honestly the most League thing I've ever heard."
T["30"] = "And when scoring would win the shootout, players scored about ninety two percent of the time, but when missing would lose it, that dropped to about sixty two. It's the same kick from the same spot, and the only thing that changes is whether you're thinking about winning or about losing."
T["m55"] = "And the series that feels completely lost, two nil up and pegged back to two all? The team that blew the lead still wins game five exactly half the time, when their Elo says forty nine. So momentum is honestly mostly a feeling."
T["53"] = "So yeah, a first time costs you about a hundred gold, it shrinks fast once you've played it a few times, and in the biggest games it doesn't decide anything. There's always a first time for every champion, even for knight in a league final."
T["V2"] = "The second one is where it actually is a choke. Under the most pressure, a player whose habits aren't on autopilot yet starts thinking about every move, and I feel like that's exactly what happened to Chovy, who was kind of in the middle of changing how he plays, and the final just came before the new version of him was ready."
ORDER = [("## 0. Cold open", None), "1", "C:0a", "2", "2b", "3", "4",
 ("## 1. Reason one: the player (YouTube chapter: \"Is Chovy Actually A Choker?\")", None), "6", "7", "8", "9", "C:1a", "8b", "8c", "8d", "8e", "8f", "8gh", "8i",
 ("## 2. Reason two: the pressure (YouTube chapter: \"Does Pressure Make Pros Worse?\")", None), "8j", "8k", "10", "11", "13", "15", "16", "C:1b", "17", "18", "C:1c", "19", "C:1d", "20", "22", "23", "60", "61", "C:5a", "23b",
 ("## 3. Reason three: the expectations (YouTube chapters: \"Nothing To Lose: DRX\", then \"Los Ratones\")", None), "C:2a", "25", "C:2b", "26", "C:2c", "28", "C:2d", "28b", "29", "30", "32", "C:2e", "C:2f", "34", "35", "36", "37", "38", "39", "40", "41b",
 ("## 4. Reason four: momentum (YouTube chapter: \"Momentum Is Mostly A Feeling\")", None), "m50", "m51", "m53", "m54", "m55", "m58",
 ("## 5. Reason five: the pick (YouTube chapter: \"Should You Ever First-Time?\")", None), "42", "43", "44", "45", "46", "47", "48", "49", "51", "53", "54",
 ("## 6. The truth (YouTube chapter: \"The Truth\")", None), "V1", "V2", "V3", "V4", "67", "68", "C:5c", "69"]
HEAD_NEW = {"8gh": head.get("8g", "") + " Then the same plots, the cloud lit."}
out = ["# The Truth Behind Why League Pros Choke: script draft 5 (for ay to read, NOT final)",
       "1 Dec 2026, night. This is draft 4, cut to about 15 minutes after ay's 22:30 review. What changed:",
       "- Chapter 1 is broken up with knight's clip and a question.",
       "- The pros' habits (Silver Scrapes) are folded into the pressure chapter.",
       "- A few jokes in ay's voice.",
       "- Beilock is one line, and Masters is cut.",
       "- Cut lines: [5], [27], [31], [41], [50], [52] and [m52b].",
       "- The verdict lines are spoken in ay's words.",
       "",
       "Voice: ay's own phrasing (VOICE-GUIDE, \"How ay talks\") mixed with Jxmy's set-ups. Structure: Jxmy's NBA Myths (moment, belief, numbers, nuance, verdict), with the ranking at the end.", ""]
lines = []
for o in ORDER:
    if isinstance(o, tuple): out += ["", o[0]]; continue
    if o.startswith("C:"): out.append(f"CLIP {o[2:]}: {clips[o[2:]]}"); continue
    h = HEAD_NEW.get(o, head.get(o, ""))
    out.append(f"**[{o}]** {h}\n{T[o]}\n"); lines.append(dict(id=o, text=T[o]))
open("/mnt/project-files/psych-video/script/DRAFT-5.md", "w").write("\n".join(out) + "\n")
json.dump(lines, open("/home/user/valorant-goat/projects/psych-scratch-vo/lines-draft5.json", "w"), indent=1, ensure_ascii=False)
w = sum(len(re.sub(r"\[[^\]]*\]", "", x["text"]).split()) for x in lines)
print(len(lines), "lines", w, "words", round(w / 3.15 / 60, 1), "min of voice")
