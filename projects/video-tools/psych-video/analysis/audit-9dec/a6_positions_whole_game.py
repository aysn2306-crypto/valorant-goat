"""A6 (audit 9 Dec): the Chovy chapter says he "left his waves behind", "kept moving to help his team on one side" (T1b),
and knight had "the freedom to roam all over the map" (18n). c34 measured roaming only for minutes 3-14 of Worlds 2026.
Here: Riot's once-a-minute positions for every mid laner in every Worlds/MSI game 2021-26 with player names, for the
LANING phase (3-14) and the REST of the game (15+):
  away    = more than 2,500 units from the mid lane (the base-to-base diagonal) and outside his base (c34's rule)
  grouped = within 2,000 units of 2+ team-mates (playing with the team rather than alone)
  side    = within 2,000 units of the top or bottom lane (on a side wave)
Compared: Chovy in the final vs his other international games, every mid, and knight."""
import json, math, pickle, numpy as np, pandas as pd
G = pickle.load(open("/tmp/claude-0/audit_games.pkl", "rb"))
def dmid(p): return abs(p[0] - p[1]) / math.sqrt(2)
def inbase(p, team): return (p[0] + p[1] < 5200) if team == 100 else (p[0] + p[1] > 24500)
def side(p):  # top lane: x ~ 1,000-2,000 or y ~ 13,000-14,000 ; bottom lane: y ~ 1,000 or x ~ 13,500
    x, y = p; return (x < 2500 or y > 12300 or y < 2500 or x > 12300)
rows = []
for gid, g in G.items():
    if not g.get("players") or len(g["players"]) != 10: continue
    pl = {p["pid"]: p for p in g["players"]}
    for pid in (3, 8):
        team = pl[pid]["team"]; mates = [q for q in range(1, 11) if (q <= 5) == (pid <= 5) and q != pid]
        c = {"lane": [0, 0, 0, 0], "rest": [0, 0, 0, 0]}
        for f in g["frames"]:
            mi = f["ts"] / 60000
            if mi < 3 or f["ts"] >= g["end_ts"] or len(f["pos"]) != 10 or f["pos"][pid - 1][0] is None: continue
            ph = "lane" if mi <= 14 else "rest"; p = f["pos"][pid - 1]
            if inbase(p, team): continue
            near = sum(1 for q in mates if f["pos"][q - 1][0] is not None and math.dist(p, f["pos"][q - 1]) < 2000)
            c[ph][0] += 1; c[ph][1] += dmid(p) > 2500; c[ph][2] += near >= 2; c[ph][3] += side(p) and dmid(p) > 2500
        r = dict(gid=gid, game=g["meta"]["GameId"], player=pl[pid]["name"].split(" ", 1)[-1], key=pl[pid]["name"].split(" ", 1)[-1].lower(), team=team, win=int(g["winner"] == team))
        for ph in ("lane", "rest"):
            n = max(c[ph][0], 1); r[f"{ph}_min"] = c[ph][0]; r[f"{ph}_away"] = c[ph][1] / n; r[f"{ph}_grouped"] = c[ph][2] / n; r[f"{ph}_side"] = c[ph][3] / n
        rows.append(r)
M = pd.DataFrame(rows); M["final26"] = M.game.str.contains("2026 Season World Championship/Main Event_Finals")
M.to_csv("/mnt/project-files/psych-video/analysis/audit-9dec/a6_mid_positions.csv", index=False)
cols = ["lane_away", "lane_grouped", "rest_away", "rest_grouped", "rest_side"]
out = {"all_mids_2021_26": M[cols].mean().round(3).to_dict(), "all_mids_wins": M[M.win == 1][cols].mean().round(3).to_dict(), "all_mids_losses": M[M.win == 0][cols].mean().round(3).to_dict()}
for who in ("chovy", "knight", "faker"):
    d = M[M.key == who]
    out[who] = {"other_intl_games": dict(n=int((~d.final26).sum()), **d[~d.final26][cols].mean().round(3).to_dict()),
                "other_intl_losses": dict(n=int(((~d.final26) & (d.win == 0)).sum()), **d[(~d.final26) & (d.win == 0)][cols].mean().round(3).to_dict()),
                "final_2026": dict(n=int(d.final26.sum()), **d[d.final26][cols].mean().round(3).to_dict()),
                "final_by_game": d[d.final26].sort_values("game")[["game"] + cols].round(2).values.tolist()}
    # percentile of the final among his own games
    for c_ in cols:
        out[who]["final_2026"][c_ + "_pct_of_own_games"] = round(100 * float((d[~d.final26][c_] < d[d.final26][c_].mean()).mean()), 0)
json.dump(out, open("/mnt/project-files/psych-video/analysis/audit-9dec/a6_positions_whole_game.json", "w"), indent=1)
print(json.dumps(out, indent=1))
