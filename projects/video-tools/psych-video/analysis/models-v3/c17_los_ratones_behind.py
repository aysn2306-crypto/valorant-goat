"""C17 (ay 3 Dec, Los Ratones link for U1-U2): how often were Los Ratones behind at 15, and how often did they come back?
Behind = the full lane model (c10/c13: per-lane gold, XP, CS, kills minus deaths at 15, first blood, first dragon,
grubs, Elo) gives them under 50% at 15. Comeback rate = games won from behind, against the wins the model expected from
those positions (it already knows the deficit and Elo). Compared with every other team in the same leagues and years."""
import sys, glob, json, itertools, math, numpy as np, pandas as pd, statsmodels.api as sm
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v2"); import base, n0_playergames as n0
from sklearn.linear_model import LogisticRegression
ROLES = ["top", "jng", "mid", "bot", "sup"]
D = pd.concat([pd.read_csv(f, low_memory=False) for f in sorted(glob.glob("/mnt/project-files/psych-video/analysis/oracles-elixir-full/oe_at15_*.csv.gz"))], ignore_index=True)
D = D[D.year >= 2016]
pl = D[D.position.isin(ROLES) & D.playername.notna()].copy(); tm = D[D.position == "team"].copy()
pl["name"] = pl.playername.astype(str).str.lower().str.strip()
P = n0.load()[["GameId", "MatchId", "gameid", "name", "player", "Team", "opp_player", "elo_logit", "need", "n", "year", "t", "intl", "playoff", "OverviewPage", "win"]]
P = P[P.gameid.notna()]
X = pl.merge(P.drop(columns="year"), on=["gameid", "name"], how="inner").drop_duplicates(["gameid", "name"])
X["kd"] = X.killsat15 - X.opp_killsat15; X["dd"] = X.deathsat15 - X.opp_deathsat15; X["nd"] = X.kd - X.dd
X["ka15"] = X.killsat15 + X.assistsat15
feat = {"g": "golddiffat15", "x": "xpdiffat15", "c": "csdiffat15", "m": "nd", "cs": "csat15", "ka": "ka15", "k15": "killsat15", "dt": "deathsat15"}
wide = X.pivot_table(index=["gameid", "Team"], columns="position", values=list(feat.values()), aggfunc="first")
wide.columns = [f"{k}_{p}" for v, p in wide.columns for k in feat if feat[k] == v]
names = X.pivot_table(index=["gameid", "Team"], columns="position", values=["player", "champion"], aggfunc="first")
names.columns = [f"{v}_{p}" for v, p in names.columns]
info = X.groupby(["gameid", "Team"]).agg(teamname=("teamname", "first"), elo=("elo_logit", "first"), win=("win", "first"), year=("year", "first"),
                                         league=("league", "first"), MatchId=("MatchId", "first"), GameId=("GameId", "first"), n=("n", "first"))
W = wide.join(names).join(info).reset_index()
t = tm[["gameid", "teamname", "firstblood", "firstdragon", "void_grubs", "opp_void_grubs"]].drop_duplicates(["gameid", "teamname"])
W = W.merge(t, on=["gameid", "teamname"], how="left")
W["fb"] = W.firstblood.fillna(0); W["fd"] = W.firstdragon.fillna(0.5); W["grubs"] = (W.void_grubs - W.opp_void_grubs).fillna(0)
need = [f"{k}_{p}" for k in "gxcm" for p in ROLES]
W = W.dropna(subset=need + ["elo", "win"]); W = W[W.groupby("gameid").Team.transform("size") == 2].reset_index(drop=True)
for p in ROLES:
    W[f"g_{p}"] /= 1000; W[f"x_{p}"] /= 1000; W[f"c_{p}"] /= 10
TEAM = ["fb", "fd", "grubs"]; cols = [f"{k}_{p}" for k in "gxcm" for p in ROLES] + TEAM
F = W.loc[W.groupby("gameid").sample(1, random_state=3).index]
M = LogisticRegression(C=1e6, max_iter=10000).fit(F[cols + ["elo"]], F.win)
b = dict(zip(cols + ["elo"], M.coef_[0])); b0 = M.intercept_[0]
sig = lambda z: 1 / (1 + np.exp(-z))
L = {p: sum(b[f"{k}_{p}"] * W[f"{k}_{p}"] for k in "gxcm").values for p in ROLES}
base_l = b0 + b["elo"] * W.elo.values + sum(b[c] * W[c].values for c in TEAM)
for p in ROLES:
    others = [q for q in ROLES if q != p]; s = np.zeros(len(W))
    for r in range(5):
        wgt = math.factorial(r) * math.factorial(4 - r) / math.factorial(5)
        for S in itertools.combinations(others, r):
            z = base_l + sum(L[q] for q in S); s += wgt * (sig(z + L[p]) - sig(z))
    W[f"wpa_{p}"] = 100 * s
W["p15"] = sig(base_l + sum(L.values())); W["p15_logit"] = np.log(W.p15 / (1 - W.p15))
W["exp_elo"] = sig(W.elo)
W["behind"] = W.p15 < 0.5
W["gold_behind"] = W.g_top + W.g_jng + W.g_mid + W.g_bot + W.g_sup < 0
LR = W[W.teamname == "Los Ratones"]
out = {"los_ratones_games_with_15min_data": int(len(LR)), "years": sorted(LR.year.unique().tolist()), "leagues": LR.league.value_counts().to_dict()}
def summ(d):
    b = d[d.behind]
    return dict(games=int(len(d)), behind_at_15_pct=round(100 * d.behind.mean(), 1), gold_behind_at_15_pct=round(100 * d.gold_behind.mean(), 1),
                behind_games=int(len(b)), comebacks=int(b.win.sum()), comeback_rate=round(100 * b.win.mean(), 1) if len(b) else None,
                model_expected_from_those_spots=round(100 * b.p15.mean(), 1) if len(b) else None,
                above_model=round(100 * (b.win - b.p15).mean(), 1) if len(b) else None,
                overall_win_rate=round(100 * d.win.mean(), 1), elo_expected=round(100 * d.exp_elo.mean(), 1))
out["los_ratones"] = summ(LR)
out["los_ratones_by_year_league"] = {f"{y} {lg}": summ(g) for (y, lg), g in LR.groupby(["year", "league"])}
peers = W[W.league.isin(LR.league.unique()) & W.year.isin(LR.year.unique()) & (W.teamname != "Los Ratones")]
out["other_teams_same_leagues_years"] = summ(peers)
dogs = peers[peers.exp_elo < 0.5]
out["other_underdogs_same_leagues_years"] = summ(dogs)
games = LR.assign(behind=LR.behind, p15=(100 * LR.p15).round(1))[["GameId", "year", "league", "n", "p15", "behind", "win"]]
games.to_csv("c17_los_ratones_games_at_15.csv", index=False)
json.dump(out, open("c17_los_ratones_behind.json", "w"), indent=1, default=str)
print(json.dumps(out, indent=1, default=str))
