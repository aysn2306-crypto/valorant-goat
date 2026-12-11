"""C10 (ay 2 Dec 22:22, full Oracle's Elixir now in the shared folder): finish the lane win-probability model.
Data: psych-video/analysis/oracles-elixir-full/oe_at15_*.csv.gz (copied from ay's PC; 2016-2026, player + team rows).
State at 15 minutes, for each of the five lanes: gold, XP and CS lead over the player opposite, and the lane's kills,
deaths and assists at 15 vs the player opposite. Team: first blood, first dragon, turret plates (they fall at 14:00, so
the game total is the laning-phase total) and void grubs (gone by about 14 minutes; 2024 on) vs the enemy. Plus both
teams' pre-game Elo. Left out on purpose: dragon and herald COUNTS (game totals, they include what happens after 15)
and first herald (spawns at 14:00 since 2024, so it is often taken after 15).
Compared on games it never saw (fit 2016-2024, test 2025-2026) with: gold only; c9 (gold, XP, CS per lane).
Credit: exact Shapley value over the five lanes (each lane = its six numbers); team objectives stay in the baseline,
credited to nobody. Opponent strength: ridge plus-minus of mid lanes 2025-26 (as c9b)."""
import sys, glob, json, itertools, math, numpy as np, pandas as pd
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v2"); import base, n0_playergames as n0
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import log_loss, brier_score_loss, roc_auc_score
ROLES = ["top", "jng", "mid", "bot", "sup"]
D = pd.concat([pd.read_csv(f, low_memory=False) for f in sorted(glob.glob("/mnt/project-files/psych-video/analysis/oracles-elixir-full/oe_at15_*.csv.gz"))], ignore_index=True)
D = D[D.year >= 2016]
pl = D[D.position.isin(ROLES) & D.playername.notna()].copy()
tm = D[D.position == "team"].copy()
pl["name"] = pl.playername.astype(str).str.lower().str.strip()
P = n0.load()[["GameId", "MatchId", "gameid", "name", "player", "Team", "opp_player", "elo_logit", "need", "n", "year", "t", "intl", "playoff", "OverviewPage", "win"]]
P = P[P.gameid.notna()]
X = pl.merge(P.drop(columns="year"), on=["gameid", "name"], how="inner").drop_duplicates(["gameid", "name"])
X["kd"] = X.killsat15 - X.opp_killsat15; X["dd"] = X.deathsat15 - X.opp_deathsat15; X["ad"] = X.assistsat15 - X.opp_assistsat15
# kills and deaths: summed over a team, kill lead = minus death lead, so a separate weight for each per lane is not
# identified (first fit gave deaths a POSITIVE weight). One number per lane instead: (kills - deaths) vs the player opposite.
X["nd"] = X.kd - X.dd
feat = {"g": "golddiffat15", "x": "xpdiffat15", "c": "csdiffat15", "m": "nd", "a": "ad", "k": "kd", "d": "dd"}
LANE = "gxcm"
wide = X.pivot_table(index=["gameid", "Team"], columns="position", values=list(feat.values()), aggfunc="first")
wide.columns = [f"{k}_{p}" for v, p in wide.columns for k in feat if feat[k] == v]
info = X.groupby(["gameid", "Team"]).agg(teamname=("teamname", "first"), elo=("elo_logit", "first"), win=("win", "first"), year=("year", "first"),
                                         MatchId=("MatchId", "first"), GameId=("GameId", "first"))
W = wide.join(info).reset_index()
t = tm[["gameid", "teamname", "firstblood", "firstdragon", "turretplates", "opp_turretplates", "void_grubs", "opp_void_grubs"]].drop_duplicates(["gameid", "teamname"])
W = W.merge(t, on=["gameid", "teamname"], how="left")
W["fb"] = W.firstblood.fillna(0); W["fd"] = W.firstdragon.fillna(0.5)
W["plates"] = (W.turretplates - W.opp_turretplates).fillna(0)
W["grubs"] = (W.void_grubs - W.opp_void_grubs).fillna(0)
need = [f"{k}_{p}" for k in feat for p in ROLES]
W = W.dropna(subset=need + ["elo", "win"])
W = W[W.groupby("gameid").Team.transform("size") == 2].reset_index(drop=True)
for p in ROLES:
    W[f"g_{p}"] /= 1000; W[f"x_{p}"] /= 1000; W[f"c_{p}"] /= 10
W["g_team"] = W[[f"g_{p}" for p in ROLES]].sum(axis=1)
F = W.loc[W.groupby("gameid").sample(1, random_state=3).index]
train, test = F[F.year <= 2024], F[F.year >= 2025]
# Turret plates are left out: Oracle's Elixir's 2026 numbers are on a different scale (2026 average 25 a team, max 45;
# every earlier year averages about 4, max 15), and there are none before 2021. Plate gold is already inside gold at 15.
TEAM = ["fb", "fd", "grubs"]
SPECS = {"gold_only": ["g_team"],
         "c9_gold_xp_cs_by_lane": [f"{k}_{p}" for k in "gxc" for p in ROLES] + ["fb"],
         "c9_plus_objectives": [f"{k}_{p}" for k in "gxc" for p in ROLES] + TEAM,
         "with_plates_2026_scale_broken": [f"{k}_{p}" for k in LANE for p in ROLES] + TEAM + ["plates"],
         "first_try_separate_kills_deaths_assists": [f"{k}_{p}" for k in "gxckda" for p in ROLES] + TEAM,
         "plus_assists": [f"{k}_{p}" for k in "gxcma" for p in ROLES] + TEAM,
         "full_lanes": [f"{k}_{p}" for k in LANE for p in ROLES] + TEAM}
res = {"games_train": int(len(train)), "games_test": int(len(test))}
for name, cols in SPECS.items():
    m = LogisticRegression(C=1e6, max_iter=10000).fit(train[cols + ["elo"]], train.win)
    p = m.predict_proba(test[cols + ["elo"]])[:, 1]
    res[name] = dict(log_loss=round(log_loss(test.win, p), 4), brier=round(brier_score_loss(test.win, p), 4),
                     accuracy=round(float(((p > 0.5) == test.win).mean()), 4), auc=round(roc_auc_score(test.win, p), 4))
    if name == "full_lanes":
        cb = pd.DataFrame({"p": p, "y": test.win.values}); cb["bin"] = pd.cut(cb.p, np.linspace(0, 1, 11))
        cal = cb.groupby("bin", observed=True).agg(games=("y", "size"), predicted=("p", "mean"), actual=("y", "mean")).reset_index()
        cal["bin"] = cal.bin.astype(str); cal.round(3).to_csv("c10_graph_calibration_full.csv", index=False)
        res[name]["calibration"] = cal.round(3).to_dict("records")
# bootstrap: is the full model really better than gold only on the test games?
cols_f, cols_g = SPECS["full_lanes"], SPECS["gold_only"]
mf = LogisticRegression(C=1e6, max_iter=10000).fit(train[cols_f + ["elo"]], train.win)
mg = LogisticRegression(C=1e6, max_iter=10000).fit(train[cols_g + ["elo"]], train.win)
pf, pg = mf.predict_proba(test[cols_f + ["elo"]])[:, 1], mg.predict_proba(test[cols_g + ["elo"]])[:, 1]
y = test.win.values; rng = np.random.default_rng(10)
ll = lambda yy, pp: -np.mean(yy * np.log(pp) + (1 - yy) * np.log(1 - pp))
diff = [ll(y[i], pg[i]) - ll(y[i], pf[i]) for i in (rng.integers(0, len(y), len(y)) for _ in range(1000))]
acc = [((pf[i] > .5) == y[i]).mean() - ((pg[i] > .5) == y[i]).mean() for i in (rng.integers(0, len(y), len(y)) for _ in range(1000))]
res["full_minus_gold_only"] = {"log_loss_gain": round(float(np.mean(diff)), 4), "ci": [round(float(np.percentile(diff, 2.5)), 4), round(float(np.percentile(diff, 97.5)), 4)],
                               "accuracy_gain_points": round(float(np.mean(acc) * 100), 2), "acc_ci": [round(float(np.percentile(acc, 2.5) * 100), 2), round(float(np.percentile(acc, 97.5) * 100), 2)]}
# final model on every year
M = LogisticRegression(C=1e6, max_iter=10000).fit(F[cols_f + ["elo"]], F.win)
b = dict(zip(cols_f + ["elo"], M.coef_[0])); b0 = M.intercept_[0]
res["coefficients"] = {k: round(v, 3) for k, v in b.items()}
res["units"] = "log-odds per 1,000 gold or XP, per 10 CS, per (kills - deaths) of difference at 15, per plate, per grub; fb/fd = 1 if the team got it"
sig = lambda z: 1 / (1 + np.exp(-z))
L = {p: sum(b[f"{k}_{p}"] * W[f"{k}_{p}"] for k in LANE).values for p in ROLES}
base_l = b0 + b["elo"] * W.elo.values + sum(b[c] * W[c].values for c in TEAM)
shap = {p: np.zeros(len(W)) for p in ROLES}
for p in ROLES:
    others = [q for q in ROLES if q != p]
    for r in range(5):
        wgt = math.factorial(r) * math.factorial(4 - r) / math.factorial(5)
        for S in itertools.combinations(others, r):
            z = base_l + sum(L[q] for q in S); shap[p] += wgt * (sig(z + L[p]) - sig(z))
full = sig(base_l + sum(L[p] for p in ROLES))
long = []
for p in ROLES:
    tt = W[["gameid", "Team", "GameId", "MatchId", "year", "win"]].copy(); tt["position"] = p; tt["wpa3"] = shap[p] * 100
    for k in "gxcmkda": tt[k] = W[f"{k}_{p}"].values
    long.append(tt)
LG = pd.concat(long).merge(X[["gameid", "Team", "position", "player", "opp_player", "need", "n", "t"]], on=["gameid", "Team", "position"], how="left")
assert np.allclose(LG.groupby(["gameid", "Team"]).wpa3.sum().values, (pd.Series(full - sig(base_l), index=pd.MultiIndex.from_frame(W[["gameid", "Team"]])) * 100).reindex(LG.groupby(["gameid", "Team"]).wpa3.sum().index).values, atol=1e-6)
LG["vs_own"] = LG.wpa3 - LG.groupby(["player", "year"]).wpa3.transform("mean")
LG.to_pickle(base.CACHE + "/c10_lane_wpa.pkl")
c9 = pd.read_pickle(base.CACHE + "/c9_lane_wpa.pkl")[["GameId", "player", "wpa2"]]
LG = LG.merge(c9, on=["GameId", "player"], how="left")
res["corr_with_c9"] = round(float(LG[["wpa3", "wpa2"]].corr().iloc[0, 1]), 3)
FIN = "2026 Season World Championship/Main Event_Finals_1"; CH, KN = "Chovy", "knight (Zhuo Ding)"
f = LG[LG.MatchId == FIN]
norm = LG[(LG.year == 2026) & (LG.MatchId != FIN)].groupby("player").wpa3.mean().rename("normal_2026")
fin = f.groupby(["player", "Team", "position"]).agg(games=("wpa3", "size"), final=("wpa3", "mean"), final_c9=("wpa2", "mean")).reset_index().merge(norm, on="player", how="left")
fin.round(2).to_csv("c10_graph_final_lane_wpa_by_player.csv", index=False); res["final_by_player"] = fin.round(2).to_dict("records")
res["final_mid_by_game"] = f[f.position == "mid"][["n", "player", "wpa3", "wpa2", "g", "x", "c", "m", "k", "d", "a"]].rename(columns={"n": "game"}).round(2).sort_values(["game", "player"]).to_dict("records")
cb = LG[(LG.player == CH) & (LG.need == 3)].groupby("MatchId").agg(games=("n", "size"), vs_own=("vs_own", "mean"), raw=("wpa3", "mean")).reset_index()
cb = cb[cb.games >= 3].sort_values("vs_own"); cb.round(3).to_csv("c10_chovy_every_bo5_lane_wpa.csv", index=False)
res["chovy_bo5"] = {"count": int(len(cb)), "final_vs_own": round(float(cb[cb.MatchId == FIN].vs_own.iloc[0]), 2),
                    "rank_worst_first": int(list(cb.MatchId).index(FIN) + 1), "worst5": cb.head(5).round(2).to_dict("records")}
# opponent strength (ridge plus-minus, mid lanes 2025-26 before the final)
Mm = LG[(LG.position == "mid") & LG.year.isin([2025, 2026]) & (LG.MatchId != FIN) & LG.opp_player.notna()]
Mm = Mm[Mm.t < f.t.min()]
pls = pd.Index(sorted(set(Mm.player) | set(Mm.opp_player))); ix = pd.Series(range(len(pls)), index=pls)
A = np.zeros((len(Mm), len(pls))); A[np.arange(len(Mm)), ix[Mm.player].values] = 1; A[np.arange(len(Mm)), ix[Mm.opp_player].values] -= 1
s = pd.Series(np.linalg.solve(A.T @ A + 20 * np.eye(len(pls)), A.T @ Mm.wpa3.values), index=pls)
gms = pd.Series(np.abs(A).sum(0), index=pls); top = s[gms >= 60].sort_values(ascending=False)
top.round(2).to_csv("c10b_graph_mid_lane_strength_2025_26.csv")
act = f[f.player == CH].wpa3.mean()
res["opponent"] = {"chovy_rank": int(list(top.index).index(CH) + 1), "knight_rank": int(list(top.index).index(KN) + 1), "mids": int(len(top)),
                   "expected_chovy_vs_knight": round(float(s[CH] - s[KN]), 2), "actual": round(float(act), 2), "below_expected": round(float(act - (s[CH] - s[KN])), 2),
                   "top5": top.head(5).round(2).to_dict()}
json.dump(res, open("c10_lane_wp_full.json", "w"), indent=1, default=str)
print(json.dumps({k: v for k, v in res.items() if k not in ("final_by_player",)}, indent=1, default=str)[:6000])
