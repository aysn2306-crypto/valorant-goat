"""C25 (9.9, ay V23 on 9.8 F3): a fairer late-game score for each champion.
Old c18 score = win above Elo in 35+ min games minus under-28 min games. Flawed: a champion that wins early ends games early,
so its long games are the ones it already lost (snowball champions look like bad scalers, e.g. Jayce -12).
New score: how much MORE often the champion's team wins than its position at 15 minutes says it should.
  p15 = logistic model of win on Elo expectation (logit) + team gold lead at 15 (thousands), fitted on every game 2017-26.
  late score = mean(win - p15) over the champion's games in that role, shrunk toward 0 by n/(n+150). Units: percentage points.
  + = the team gains win chance after 15 minutes with this champion (scales); - = it loses ground after 15 (falls off).
Data: Leaguepedia picks + Elo (n0 table, team_gd15 from Oracle's Elixir), 2017-2026, every league in base.games()."""
import sys, json, numpy as np, pandas as pd, statsmodels.api as sm
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v2"); import base, n0_playergames as n0
P = n0.load()
P = P[(P.year >= 2017) & P.team_gd15.notna() & P.exp.between(0.01, 0.99)].copy()
T = P.drop_duplicates(["GameId", "Team"])
X = pd.DataFrame({"elo": np.log(T.exp / (1 - T.exp)), "gd": T.team_gd15 / 1000}); X = sm.add_constant(X)
m = sm.Logit(T.win, X).fit(disp=0)
P["p15"] = m.predict(sm.add_constant(pd.DataFrame({"elo": np.log(P.exp / (1 - P.exp)), "gd": P.team_gd15 / 1000})))
P["res"] = P.win - P.p15
K = 150
S = P.groupby(["Role", "Champion"]).agg(n=("res", "size"), raw=("res", "mean"), early_gd=("team_gd15", "mean"), winrate=("win", "mean")).reset_index()
S["late_pts"] = 100 * S.raw * S.n / (S.n + K)
S = S[S.n >= 150].sort_values("late_pts", ascending=False)
S.round(3).to_csv("c25_champion_late_scores.csv", index=False)
out = {"model": {"coef": m.params.round(3).to_dict(), "games": int(len(T) / 2), "accuracy": round(float(((m.predict(X) > .5) == T.win).mean()), 3)},
       "check": S[S.Champion.isin(["Jayce", "Ziggs", "Dr. Mundo", "Kassadin", "Kayle", "Vladimir", "Draven", "Lee Sin", "Renekton", "Aphelios", "Jinx", "Azir", "Smolder", "Ornn"])].round(3).to_dict("records"),
       "top_by_role": {r: S[S.Role == r].head(5)[["Champion", "late_pts", "n", "early_gd"]].round(2).to_dict("records") for r in ["Top", "Jungle", "Mid", "Bot", "Support"]},
       "bottom_by_role": {r: S[S.Role == r].tail(4)[["Champion", "late_pts", "n", "early_gd"]].round(2).to_dict("records") for r in ["Top", "Jungle", "Mid", "Bot", "Support"]}}
json.dump(out, open("c25_champion_late_scores.json", "w"), indent=1, default=str)
print(json.dumps(out, indent=1, default=str))
