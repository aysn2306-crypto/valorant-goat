"""C33 (7 Dec, ay W7): when did Chovy turn team-oriented, and is it only in big games?
Kill participation (kills+assists / team kills), damage share, CS lead at 15, per half-year, big vs regular.
Big = international, playoffs or finals. Compared with every other major-region mid in the same half-year (meta control)."""
import sys, numpy as np, pandas as pd
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v2"); import n0_playergames as n0
P = n0.load()
P = P[(P.Role == "Mid") & (P.year >= 2019) & P.team_kills.gt(0)].copy()
P["kp"] = (P.kills + P.assists) / P.team_kills
P["half"] = P.year.astype(str) + np.where(P.t.dt.month <= 6, "a", "b")
P["big"] = (P.intl.fillna(0).astype(bool) | P.playoff.fillna(0).astype(bool) | P.final.fillna(0).astype(bool))
maj = P[P.league.isin(["LCK", "LPL", "LEC", "LCS", "MSI", "WLDs"])]
ref = maj[maj.player.str.lower() != "chovy"].groupby("half")[["kp", "damageshare", "csdiffat15"]].mean()
C = P[P.player.str.lower() == "chovy"]
g = C.groupby("half").agg(n=("kp", "size"), kp=("kp", "mean"), dmg=("damageshare", "mean"), cs15=("csdiffat15", "mean"), win=("win", "mean"))
g = g.join(ref.rename(columns=lambda c: "avg_" + c))
g["kp_vs_avg"] = g.kp - g.avg_kp; g["dmg_vs_avg"] = g.dmg - g.avg_damageshare
print(g.round(3).to_string())
b = C.groupby(["year", "big"]).agg(n=("kp", "size"), kp=("kp", "mean"), dmg=("damageshare", "mean"), cs15=("csdiffat15", "mean")).round(3)
print(b.to_string())
rb = maj[maj.player.str.lower() != "chovy"].groupby(["year", "big"]).kp.mean().round(3)
print("other mids KP big vs regular:\n", rb.unstack().to_string())
# within-year gap: Chovy big minus regular KP, vs other mids' same gap
cb = C.groupby(["year", "big"]).kp.mean().unstack(); ob = rb.unstack()
print("Chovy big-minus-regular KP:", (cb[True] - cb[False]).round(3).to_dict())
print("Others big-minus-regular KP:", (ob[True] - ob[False]).round(3).to_dict())
# Worlds 2026 knockouts vs his 2026 regular season
W = C[(C.year == 2026)]
print(W.groupby(["league", "big"]).agg(n=("kp", "size"), kp=("kp", "mean"), dmg=("damageshare", "mean"), cs15=("csdiffat15", "mean")).round(3).to_string())
g.round(3).to_csv("/mnt/project-files/psych-video/analysis/models-v3/c33-chovy-style/c33_by_half.csv")
