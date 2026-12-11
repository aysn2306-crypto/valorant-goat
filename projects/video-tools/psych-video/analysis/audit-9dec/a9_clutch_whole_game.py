"""A9 (audit 9 Dec): CL1 says that once luck is taken out, clutch gaps between players almost disappear (c35: kills only).
Robustness check with A3's fuller whole-game WPA (gold, XP, kills, structures, every minute), measured vs team-mates so
team strength drops out: each player's WPA in DECIDING games (game 3 of a Bo3, game 5 of a Bo5) minus his WPA in his other
Worlds/MSI games 2021-26. Method of moments: how much of the spread between players is real (true sd) vs luck."""
import json, numpy as np, pandas as pd
W = pd.read_pickle("/tmp/claude-0/audit_wpa.pkl"); W["key"] = W.player.str.lower()
W["wv"] = W.wpa_game - W.groupby(["gid", "side"]).wpa_game.transform(lambda s: (s.sum() - s) / 4)
P = pd.read_pickle("/tmp/claude-0/models-v2-cache/playergames.pkl")[["GameId", "need", "wins_before", "losses_before"]].drop_duplicates("GameId")
W = W.merge(P, left_on="game", right_on="GameId", how="left")
W["decider"] = ((W.need >= 2) & (W.wins_before == W.need - 1) & (W.losses_before == W.need - 1)).astype(int)
out = {"rows_matched": int(W.need.notna().sum()), "decider_player_games": int(W.decider.sum())}
rows = []
for (k, r), d in W.groupby(["key", "role"]):
    a, b = d[d.decider == 1].wv, d[d.decider == 0].wv
    if len(a) >= 4 and len(b) >= 15:
        rows.append(dict(key=k, role=r, n_dec=len(a), n_oth=len(b), diff=a.mean() - b.mean(), se2=a.var() / len(a) + b.var() / len(b), name=d.player.iloc[0]))
Q = pd.DataFrame(rows)
obs = Q["diff"].var(); noise = Q.se2.mean(); tau2 = max(obs - noise, 0)
out.update(players=len(Q), observed_sd=round(float(np.sqrt(obs)), 2), luck_sd=round(float(np.sqrt(noise)), 2), true_sd=round(float(np.sqrt(tau2)), 2),
           share_real=round(float(tau2 / obs), 3), mean_diff=round(float(Q["diff"].mean()), 2))
Q["shrunk"] = Q["diff"] * tau2 / (tau2 + Q.se2) if tau2 > 0 else 0.0
out["top_raw"] = Q.sort_values("diff", ascending=False).head(5)[["name", "n_dec", "diff"]].round(1).values.tolist()
out["bottom_raw"] = Q.sort_values("diff").head(5)[["name", "n_dec", "diff"]].round(1).values.tolist()
for who in ("faker", "chovy", "knight"):
    q = Q[Q.key == who]
    if len(q): out[who] = q[["n_dec", "n_oth", "diff", "shrunk"]].round(2).iloc[0].to_dict()
json.dump(out, open("/mnt/project-files/psych-video/analysis/audit-9dec/a9_clutch_whole_game.json", "w"), indent=1)
print(json.dumps(out, indent=1))
