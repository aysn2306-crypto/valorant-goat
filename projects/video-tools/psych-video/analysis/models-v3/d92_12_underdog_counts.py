"""D92-12 (ay G12/G13, lines U1/U2): underdogs as COUNTS. (1) Underdogs (Elo game chance under 50%) in finals, Worlds/MSI
knockouts and big game 5s: games, wins, Elo-expected wins (same rows as c4). (2) Underdogs behind in gold at 15, big vs
normal games: games, comebacks, and expected comebacks from a model fitted on NORMAL games only (gold lead at 15 by era +
Elo), so 'expected' in big games = what the same deficit and Elo would give in a normal game (as c4b)."""
import sys, json, numpy as np, pandas as pd, statsmodels.formula.api as smf
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v2"); import base, n0_playergames as n0
P = n0.load(); T = P.drop_duplicates(["GameId", "Team"]).copy()
T["big"] = (T.playoff | T.intl).astype(int); T["dog"] = (T.exp < 0.5).astype(int)
D = T[T.dog == 1]
def c(d, pcol="exp"):
    se = np.sqrt((d[pcol] * (1 - d[pcol])).sum())
    return dict(games=len(d), underdog_wins=int(d.win.sum()), expected_wins=round(d[pcol].sum(), 1), above_wins=round(d.win.sum() - d[pcol].sum(), 1), range_wins=[round(d.win.sum() - d[pcol].sum() - 1.96 * se, 1), round(d.win.sum() - d[pcol].sum() + 1.96 * se, 1)])
out = {"finals": c(D[D.final]), "worlds_msi_knockouts": c(D[D.intl & D.playoff]), "worlds_msi_knockouts_not_finals": c(D[D.intl & D.playoff & ~D.final]), "game_fives_big": c(D[(D.n == 5) & (D.need == 3) & (D.big == 1)]),
       "big_games_all": c(D[D.big == 1]), "regular_season": c(D[(D.big == 0)])}
W = T[T.team_gd15.notna()].copy(); W["gd"] = W.team_gd15 / 1000
W["era"] = pd.cut(W.year, [2013, 2017, 2021, 2026], labels=["a", "b", "c"]).astype(str)
B = W[(W.dog == 1) & (W.gd < 0)].copy()
m = smf.logit("win ~ gd:C(era) + C(era) + elo_logit", data=B[B.big == 0]).fit(disp=0)
B["p_norm"] = m.predict(B)
out["underdog_behind_at_15_normal_games"] = c(B[B.big == 0], "p_norm")
out["underdog_behind_at_15_big_games"] = c(B[B.big == 1], "p_norm")
out["underdog_behind_at_15_big_games"]["note"] = "expected = same gold deficit and Elo in a normal game"
for k in ("underdog_behind_at_15_normal_games", "underdog_behind_at_15_big_games"):
    d = B[B.big == (1 if "big" in k else 0)]; out[k]["comeback_rate_pct"] = round(100 * d.win.mean(), 1); out[k]["avg_gold_behind"] = round(1000 * d.gd.mean())
print(json.dumps(out, indent=1))
json.dump(out, open("/mnt/project-files/psych-video/analysis/models-v3/d92_12_underdog_counts.json", "w"), indent=1)
