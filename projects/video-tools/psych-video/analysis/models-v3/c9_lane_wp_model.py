"""C9 (ay 2 Dec 21:53): is "-6.5% a game" fair, or is it just gold at 15 again? A proper lane win-probability model.
1. Win model on the whole state at 15 minutes that the data has, per role: each lane's gold, XP and CS lead over
   the player opposite at 15 (and at 10), first blood, plus both teams' pre-game Elo. Compared with the gold-only model
   (c7) on games it never saw: fit on 2016-2024, tested on 2025-2026 (log loss, Brier, accuracy, calibration).
   Kills, deaths and assists AT 15, dragons, heralds, plates and towers at 15 are not in the cloud copy of Oracle's
   Elixir (trimmed to 24 columns on ay's PC; OE's site and Google Drive are blocked here). Gold and XP leads already
   carry most of them (a kill, a plate or a herald tower is gold; a death costs XP).
2. Credit: each player is credited for HIS OWN lane state (his gold, XP and CS vs the player opposite at 15), by the
   exact Shapley value over the five lanes: P(win | that lane as it was) vs P(win | that lane even), averaged over
   every order of adding lanes, so the five credits add up exactly to the team's gain from the first 15 minutes.
   Also shown: the simple version (team's chance minus the chance if only his lane had been even).
3. Fairness: what an average mid's lane WPA is against knight in 2026; Chovy's 75 best-of-fives re-ranked.
Inputs: base.oe() (Oracle's Elixir player rows), n0 player-game table (Elo, names, series), c7 cache (Skill)."""
import sys, json, itertools, math, numpy as np, pandas as pd
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v2"); import base, n0_playergames as n0
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import log_loss, brier_score_loss, roc_auc_score
rng = np.random.default_rng(15)
ROLES = ["top", "jng", "mid", "bot", "sup"]
d = base.oe(); d = d[d.position.isin(ROLES) & d.playername.notna()].copy()
for c in ("golddiffat10", "xpdiffat10", "csdiffat10", "firstbloodkill", "firstbloodassist"): d[c] = pd.to_numeric(d[c], errors="coerce")
d["name"] = d.playername.astype(str).str.lower().str.strip()
P = n0.load()[["GameId", "MatchId", "gameid", "name", "player", "Role", "Team", "opp_player", "elo_logit", "need", "n", "year", "t", "intl", "playoff", "final", "OverviewPage", "win"]]
P = P[P.gameid.notna()]
X = d.merge(P, on=["gameid", "name"], how="inner").drop_duplicates(["gameid", "name"])
X = X[X.year_x >= 2016].rename(columns={"year_x": "year"})
# wide table: one row per team-game, five lanes
feat = {"g15": "golddiffat15", "x15": "xpdiffat15", "c15": "csdiffat15", "g10": "golddiffat10", "x10": "xpdiffat10", "c10": "csdiffat10"}
rows = X.pivot_table(index=["gameid", "Team"], columns="position", values=list(feat.values()), aggfunc="first")
rows.columns = [f"{k}_{p}" for v, p in rows.columns for k in feat if feat[k] == v]
fb = X.groupby(["gameid", "Team"]).agg(fb=("firstbloodkill", "max"), elo=("elo_logit", "first"), win=("win", "first"), year=("year", "first"),
                                       MatchId=("MatchId", "first"), GameId=("GameId", "first"))
W = rows.join(fb).reset_index()
need = [f"{k}_{p}" for k in ("g15", "x15", "c15") for p in ROLES]
W = W.dropna(subset=need + ["elo", "win"])
W = W[W.groupby("gameid").Team.transform("size") == 2]
for k in ("g15", "x15", "c15", "g10", "x10", "c10"):
    W[k] = W[[f"{k}_{p}" for p in ROLES]].sum(axis=1, min_count=5)
W["fb"] = W.fb.fillna(0)
for c in [c for c in W.columns if c[:1] in "gxc" and c[1:3] in ("15", "10")]: W[c] = W[c] / 1000 if c.startswith(("g", "x")) else W[c] / 10
# one random team per game for fitting (the other row is the mirror)
pick = W.groupby("gameid").sample(1, random_state=3).index
F = W.loc[pick].copy()
train, test = F[F.year <= 2024], F[F.year >= 2025]
def design(df, kind):
    if kind == "gold_only": cols = ["g15"]
    elif kind == "team_state": cols = ["g15", "x15", "c15", "fb"]
    elif kind == "lanes": cols = [f"{k}_{p}" for k in ("g15", "x15", "c15") for p in ROLES] + ["fb"]
    elif kind == "lanes_10_15": cols = [f"{k}_{p}" for k in ("g15", "x15", "c15") for p in ROLES] + ["g10", "x10", "c10", "fb"]
    Z = df[cols].copy(); Z["elo"] = df.elo
    return Z.fillna(0), cols
res, models = {}, {}
for kind in ("gold_only", "team_state", "lanes", "lanes_10_15"):
    Ztr, cols = design(train, kind); Zte, _ = design(test, kind)
    m = LogisticRegression(C=1e6, max_iter=5000).fit(Ztr, train.win)
    p = m.predict_proba(Zte)[:, 1]
    res[kind] = dict(features=cols + ["elo"], test_games=int(len(test)), log_loss=round(log_loss(test.win, p), 4), brier=round(brier_score_loss(test.win, p), 4),
                     accuracy=round(float(((p > 0.5) == test.win).mean()), 4), auc=round(roc_auc_score(test.win, p), 4))
    models[kind] = (m, cols)
    if kind in ("gold_only", "lanes"):
        cb = pd.DataFrame({"p": p, "y": test.win.values}); cb["bin"] = pd.cut(cb.p, np.linspace(0, 1, 11))
        cal = cb.groupby("bin", observed=True).agg(games=("y", "size"), predicted=("p", "mean"), actual=("y", "mean")).reset_index()
        cal["bin"] = cal.bin.astype(str); res[kind]["calibration"] = cal.round(3).to_dict("records")
        cal.round(3).to_csv(f"c9_graph_calibration_{kind}.csv", index=False)
res["elo_only"] = {"log_loss": round(log_loss(test.win, LogisticRegression(C=1e6).fit(train[["elo"]], train.win).predict_proba(test[["elo"]])[:, 1]), 4)}
m, cols = models["lanes"]
coef = dict(zip(cols + ["elo"], m.coef_[0])); coef["intercept"] = m.intercept_[0]
res["lanes_coefficients_per_1000_gold_or_xp_or_10_cs"] = {k: round(v, 3) for k, v in coef.items()}
# refit the chosen model on every year for the credits (same features, all 2016-2026 games)
Zall, _ = design(F, "lanes"); M = LogisticRegression(C=1e6, max_iter=5000).fit(Zall, F.win)
b = dict(zip(cols + ["elo"], M.coef_[0])); b0 = M.intercept_[0]

# ---- Shapley credit over the five lanes (fb is a team event, kept in the baseline and the full state alike)
def lane_logit(df, p):
    return sum(b[f"{k}_{p}"] * df[f"{k}_{p}"].fillna(0) for k in ("g15", "x15", "c15"))
L = {p: lane_logit(W, p).values for p in ROLES}
base_logit = b0 + b["elo"] * W.elo.values + b["fb"] * W.fb.values
sig = lambda z: 1 / (1 + np.exp(-z))
p_even = sig(base_logit)
shap = {p: np.zeros(len(W)) for p in ROLES}
for i, p in enumerate(ROLES):
    others = [q for q in ROLES if q != p]
    for r in range(5):
        wgt = math.factorial(r) * math.factorial(4 - r) / math.factorial(5)
        for S in itertools.combinations(others, r):
            zS = base_logit + sum(L[q] for q in S)
            shap[p] += wgt * (sig(zS + L[p]) - sig(zS))
full = sig(base_logit + sum(L[p] for p in ROLES))
W["team_wpa15"] = (full - p_even) * 100
for p in ROLES:
    W[f"wpa_{p}"] = shap[p] * 100
    W[f"loo_{p}"] = (full - sig(base_logit + sum(L[q] for q in ROLES if q != p))) * 100
assert np.allclose(sum(W[f"wpa_{p}"] for p in ROLES), W.team_wpa15, atol=1e-6)
# back to one row per player
long = []
for p in ROLES:
    t = W[["gameid", "Team", "GameId", "MatchId", "year", "win", f"wpa_{p}", f"loo_{p}", f"g15_{p}", f"x15_{p}", f"c15_{p}"]].copy()
    t.columns = ["gameid", "Team", "GameId", "MatchId", "year", "win", "wpa2", "loo", "g15", "x15", "c15"]; t["position"] = p; long.append(t)
LG = pd.concat(long)
LG = LG.merge(X[["gameid", "Team", "position", "player", "opp_player", "need", "n", "t", "intl", "playoff", "OverviewPage"]], on=["gameid", "Team", "position"], how="left")
old = pd.read_pickle(base.CACHE + "/c7_rated.pkl")[["GameId", "player", "wpa", "skill"]]
LG = LG.merge(old, on=["GameId", "player"], how="left")
LG["wpa2_vs_own"] = LG.wpa2 - LG.groupby(["player", "year"]).wpa2.transform("mean")
LG["wpa_old_vs_own"] = LG.wpa - LG.groupby(["player", "year"]).wpa.transform("mean")
LG.to_pickle(base.CACHE + "/c9_lane_wpa.pkl")
res["old_vs_new_correlation_per_player_game"] = round(float(LG[["wpa", "wpa2"]].corr().iloc[0, 1]), 3)

FIN = "2026 Season World Championship/Main Event_Finals_1"
CH, KN = "Chovy", "knight (Zhuo Ding)"
f = LG[LG.MatchId == FIN]
fin = f.groupby(["player", "Team", "position"]).agg(games=("wpa2", "size"), lane_wpa_new=("wpa2", "mean"), simple_credit=("loo", "mean"), lane_wpa_old=("wpa", "mean")).reset_index()
nm = LG[(LG.year == 2026) & (LG.MatchId != FIN)].groupby("player").agg(normal_new=("wpa2", "mean"), normal_old=("wpa", "mean"), games=("wpa2", "size"))
fin = fin.merge(nm, on="player", how="left").round(2)
fin.to_csv("c9_graph_final_lane_wpa_by_player.csv", index=False)
res["final_by_player"] = fin.to_dict("records")
res["final_by_game_mids"] = f[f.position == "mid"][["n", "player", "wpa2", "loo", "wpa", "g15", "x15", "c15"]].round(2).sort_values(["n", "player"]).to_dict("records")
# Chovy's 75 best-of-fives, re-ranked
cb = LG[(LG.player == CH) & (LG.need == 3)].groupby("MatchId").agg(games=("n", "size"), new=("wpa2_vs_own", "mean"), old=("wpa_old_vs_own", "mean"), raw=("wpa2", "mean")).reset_index()
cb = cb[cb.games >= 3]
res["chovy_bo5"] = {"count": int(len(cb)), "final_vs_own_new": round(float(cb[cb.MatchId == FIN].new.iloc[0]), 2),
                    "rank_worst_first_new": int((cb.new < cb[cb.MatchId == FIN].new.iloc[0]).sum() + 1),
                    "rank_worst_first_raw_new": int((cb.raw < cb[cb.MatchId == FIN].raw.iloc[0]).sum() + 1),
                    "next_worst": cb.sort_values("new").head(4).round(2).to_dict("records")}
cb.round(3).to_csv("c9_chovy_every_bo5_lane_wpa.csv", index=False)
# fairness: what do mids usually get against knight in 2026, and against Chovy?
for who in (KN, CH):
    o = LG[(LG.opp_player == who) & (LG.year == 2026) & (LG.MatchId != FIN) & (LG.position == "mid")]
    res[f"mids_facing_{who.split()[0]}_2026"] = {"games": int(len(o)), "their_lane_wpa": round(float(o.wpa2.mean()), 2),
                                                  "ci": [round(float(np.percentile([o.wpa2.sample(len(o), replace=True, random_state=i).mean() for i in range(1000)], q)), 2) for q in (2.5, 97.5)]}
json.dump(res, open("c9_lane_wp_model.json", "w"), indent=1, default=str)
print(json.dumps({k: v for k, v in res.items() if k not in ("final_by_game_mids",)}, indent=1, default=str)[:7000])
print(pd.DataFrame(res["final_by_game_mids"]).to_string())
