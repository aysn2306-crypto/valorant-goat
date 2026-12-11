"""For the last pick of each game 4/5 (red side pick 5), count how many pro games the player had on that champion
before the game, and their most-played champion at that point. Writes data/draft/last_picks.csv."""
import csv, sys
sys.path.insert(0, "/mnt/project-files/psych-video/tools")
from lp_cargo import q
R = list(csv.DictReader(open("/mnt/project-files/psych-video/data/draft/late_games.csv")))
ORDER = ["Top", "Jungle", "Mid", "Bot", "Support"]
out = []
for g in R:
    if not g["Date"] or not g["T2P5"]: continue
    champ, role = g["T2P5"], g["T2R5"]
    player = ""
    for side in ("T2", "T1"):  # ScoreboardGames' sides can differ from PicksAndBans' (2026: first pick is not tied to side)
        players = g[side + "Players"].split(","); picks = [x.strip() for x in g[side + "PicksRole"].split(",")]
        if champ in picks: player = players[picks.index(champ)].strip(); break
    if not player: continue
    pool = q("ScoreboardPlayers=SP", "SP.Champion=Champion,COUNT(*)=N", f'SP.Link="{player}" AND SP.DateTime_UTC < "{g["Date"]}"',
             "", "N DESC", 500, 0, "SP.Champion")
    # cargo group_by isn't in q(); fall back to counting rows if COUNT didn't group
    counts = {}
    for p in pool: counts[p["Champion"]] = counts.get(p["Champion"], 0) + int(p.get("N", 1) or 1)
    tot = sum(counts.values()); top = sorted(counts.items(), key=lambda x: -x[1])[:3]
    out.append(dict(date=g["Date"][:10], page=g["Page"], game=g["GameN"], red=g["T2"], blue=g["T1"], player=player, role=role,
                    last_pick=champ, prior_games_on_it=counts.get(champ, 0), prior_games_total=tot,
                    rank_in_pool=1 + sorted(counts.values(), reverse=True).index(counts[champ]) if champ in counts else "",
                    top3=";".join(f"{c}:{n}" for c, n in top), red_won=int(g["Win"] == "2"), gameid=g["GameId"]))
with open("/mnt/project-files/psych-video/data/draft/last_picks.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)
print(len(out))
