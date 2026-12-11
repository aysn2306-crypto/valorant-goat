import sys, glob, json, pandas as pd, numpy as np
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v2"); import base
import statsmodels.api as sm
G = base.games(); S = base.series(); S = S[S.need == 3]
P = pd.concat([pd.read_csv(f, dtype=str) for f in glob.glob(base.R + "/players_*.csv")]).drop_duplicates(["GameId", "Link"])
P["Link"] = base.canon(P.Link)
P = P.merge(G[["GameId", "MatchId", "t"]], on="GameId")
PS = P[P.MatchId.isin(S.mid)][["Link", "MatchId", "Team", "Role"]].drop_duplicates(["Link", "MatchId"])
Sx = S.set_index("mid"); rows = []
for r in PS.itertuples():
    s = Sx.loc[r.MatchId]
    if r.Team == s.a: won, p = int(s.wa == 3), s.pa_series
    elif r.Team == s.b: won, p = int(s.wb == 3), 1 - s.pa_series
    else: continue
    rows.append(dict(player=r.Link, mid=r.MatchId, won=won, p=p))
D = pd.DataFrame(rows)
# symmetric logistic recalibration of the series chance on all best-of-fives
p = np.r_[S.pa_series.values, 1 - S.pa_series.values]; w = np.r_[(S.wa > S.wb).astype(int).values, (S.wb > S.wa).astype(int).values]
lg = lambda x: np.log(x / (1 - x))
X = lg(np.clip(p, 1e-4, 1 - 1e-4)).reshape(-1, 1)
m = sm.GLM(w, X, family=sm.families.Binomial()).fit()   # no intercept keeps it symmetric
k = float(m.params[0]); print("slope on logit", round(k, 3), m.conf_int().round(3).tolist())
D["p_cal"] = 1 / (1 + np.exp(-k * lg(np.clip(D.p, 1e-4, 1 - 1e-4))))
A = D.groupby("player").agg(n=("won", "size"), won=("won", "sum"), exp=("p", "sum"), exp_cal=("p_cal", "sum"))
A = A[A.n >= 20].copy(); A["above"] = A.won - A.exp; A["above_cal"] = A.won - A.exp_cal
A["rank"] = A.above.rank(ascending=False, method="min").astype(int); A["rank_cal"] = A.above_cal.rank(ascending=False, method="min").astype(int)
A["dog_series"] = D[D.p < 0.5].groupby("player").size().reindex(A.index).fillna(0).astype(int)
A["dog_wins"] = D[(D.p < 0.5) & (D.won == 1)].groupby("player").size().reindex(A.index).fillna(0).astype(int)
A["fav_series"] = A.n - A.dog_series
A["fav_losses"] = D[(D.p >= 0.5) & (D.won == 0)].groupby("player").size().reindex(A.index).fillna(0).astype(int)
print(len(A), "players")
for pl in ["Faker", "Chovy", "Knight (Zhuo Ding)", "Bin (Chen Ze-Bin)", "Ruler", "Canyon", "Kiin", "Peyz", "Keria", "Zeus", "ShowMaker"]:
    r = A[A.index.str.lower() == pl.lower()]
    if len(r): r = r.iloc[0]; print(f"{r.name:20s} n{int(r.n):4d} won {int(r.won):3d} exp {r.exp:5.1f} cal {r.exp_cal:5.1f} above {r.above:+5.1f} (#{int(r["rank"])}) cal {r.above_cal:+5.1f} (#{int(r.rank_cal)}) dog {r.dog_wins}/{r.dog_series} favloss {r.fav_losses}/{r.fav_series}")
A.round(2).sort_values("above", ascending=False).to_csv("/mnt/project-files/psych-video/analysis/models-v3/d92_2_series_above_elo_all_players.csv")
