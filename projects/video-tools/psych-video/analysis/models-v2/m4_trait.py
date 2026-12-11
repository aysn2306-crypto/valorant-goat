"""M4 Is choking a trait? Three named tests on every player's big series (every best-of-five, 2014-2026).
1. Empirical-Bayes shrinkage (normal-normal, like batting averages early in a season): how much of the spread in
   'big series won above Elo' between players is real, and each star's estimate after shrinkage.
2. Reliability (split-half, Spearman-Brown) of the same measure, next to the reliability of regular-season level.
3. Regression to the mean: the worst 'chokers' in the first half of their big-series careers, and how they did next.
Results = the team's series result minus the Elo chance before the series (same as chovy_fair.py)."""
import sys, glob, json, numpy as np, pandas as pd
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v2"); import base
G = base.games(); S = base.series(); S = S[S.need == 3]
P = pd.concat([pd.read_csv(f, dtype=str) for f in glob.glob(base.R + "/players_*.csv")]).drop_duplicates(["GameId", "Link"])
P["Link"] = base.canon(P.Link)
P = P.merge(G[["GameId", "MatchId", "t"]], on="GameId")
PS = P[P.MatchId.isin(S.mid)][["Link", "MatchId", "Team", "Role"]].drop_duplicates(["Link", "MatchId"])
rows = []
Sx = S.set_index("mid")
for r in PS.itertuples():
    s = Sx.loc[r.MatchId]
    if r.Team == s.a: won, p = int(s.wa == 3), s.pa_series
    elif r.Team == s.b: won, p = int(s.wb == 3), 1 - s.pa_series
    else: continue
    rows.append(dict(player=r.Link, role=r.Role, mid=r.MatchId, t=s.t, won=won, p=p, intl=s.intl, page=s.page))
D = pd.DataFrame(rows).sort_values("t"); D["res"] = D.won - D.p; D["v"] = D.p * (1 - D.p)
out = {}
# ---------- 1. empirical Bayes
A = D.groupby("player").agg(n=("res", "size"), res=("res", "mean"), v=("v", "mean"), won=("won", "sum"), exp=("p", "sum"))
for MIN in (20, 40):
    a = A[A.n >= MIN].copy(); a["se2"] = a.v / a.n
    w = 1 / a.se2
    # method of moments (DerSimonian-Laird) for the true between-player variance tau^2
    mu = np.sum(w * a.res) / w.sum(); Q = np.sum(w * (a.res - mu) ** 2); k = len(a)
    tau2 = max(0.0, (Q - (k - 1)) / (w.sum() - (w ** 2).sum() / w.sum()))
    # bootstrap tau over players for a range
    rng = np.random.default_rng(5); tb = []
    for _ in range(2000):
        b = a.iloc[rng.integers(0, k, k)]; wb_ = 1 / b.se2; m_ = np.sum(wb_ * b.res) / wb_.sum()
        Qb = np.sum(wb_ * (b.res - m_) ** 2); tb.append(max(0.0, (Qb - (k - 1)) / (wb_.sum() - (wb_ ** 2).sum() / wb_.sum())))
    a["shrink"] = tau2 / (tau2 + a.se2)
    a["post"] = mu + a.shrink * (a.res - mu)
    obs_var = a.res.var()
    out[f"min_{MIN}_series"] = dict(players=k, mean_res_per10=round(10 * mu, 2), observed_sd_per10=round(10 * np.sqrt(obs_var), 2),
        luck_sd_per10=round(10 * np.sqrt(a.se2.mean()), 2), true_sd_per10=round(10 * np.sqrt(tau2), 2),
        true_sd_per10_ci=[round(10 * np.sqrt(x), 2) for x in np.percentile(tb, [2.5, 97.5])],
        share_of_spread_that_is_real_pct=round(100 * tau2 / obs_var, 0),
        Q=round(Q, 1), df=k - 1)
    if MIN == 20:
        keep = ["Faker", "Chovy", "Knight (Zhuo Ding)", "Ruler", "Bin (Chen Ze-Bin)", "Canyon", "ShowMaker", "Deft", "Keria",
                "Zeus", "Gumayusi", "Oner", "Caps", "Uzi", "Rookie", "Peanut", "Kiin", "Viper", "TheShy", "Scout"]
        lk = {i.lower(): i for i in a.index}
        t = a.loc[[lk[x.lower()] for x in keep if x.lower() in lk]].copy()
        t["won_minus_exp"] = (t.won - t.exp).round(1); t["per10_raw"] = (10 * t.res).round(2)
        t["per10_after_shrink"] = (10 * t.post).round(2); t["shrink_kept_pct"] = (100 * t.shrink).round(0)
        out["stars_min20"] = t[["n", "won", "exp", "won_minus_exp", "per10_raw", "per10_after_shrink", "shrink_kept_pct"]].round(1).reset_index().to_dict("records")
        a.sort_values("res").to_csv("trait_players_min20.csv")
        # how unusual is Faker's raw number among 'pure luck' worlds? simulate every player's series with p fixed
        sim_max = []
        grp = {pl: d.p.values for pl, d in D[D.player.isin(a.index)].groupby("player")}
        for _ in range(1000):
            z = [(np.sum((rng.random(len(p)) < p) - p) / np.sqrt(np.sum(p * (1 - p)))) for p in grp.values()]
            sim_max.append(max(z))
        fz = (A.loc["Faker", "won"] - A.loc["Faker", "exp"]) / np.sqrt(D[D.player == "Faker"].v.sum())
        out["faker_z"] = round(float(fz), 2)
        out["luck_only_best_player_z_median"] = round(float(np.median(sim_max)), 2)
        out["luck_only_share_with_someone_at_or_above_faker"] = round(float(np.mean(np.array(sim_max) >= fz)), 3)
# ---------- 2. split-half reliability (odd/even series by date), same measure
a20 = A[A.n >= 20].index
d = D[D.player.isin(a20)].copy(); d["k"] = d.groupby("player").cumcount()
h = d.groupby(["player", d.k % 2]).res.mean().unstack()
r_half = np.corrcoef(h[0], h[1])[0, 1]
out["split_half_r_big_series"] = round(r_half, 2)
out["spearman_brown_full_career"] = round(2 * r_half / (1 + r_half), 2) if r_half > 0 else "below zero: no stable trait"
# regular season: the same measure (results above Elo), for the same players, odd/even games
GG = G[G.need != 3]
pr = P[P.MatchId.isin(GG.MatchId) & P.Link.isin(a20)][["Link", "GameId", "Team"]].drop_duplicates(["Link", "GameId"])
pr = pr.merge(GG[["GameId", "Team1", "e1", "y1", "t"]], on="GameId")
pr["won"] = np.where(pr.Team == pr.Team1, pr.y1, 1 - pr.y1); pr["p"] = np.where(pr.Team == pr.Team1, pr.e1, 1 - pr.e1)
pr = pr.sort_values("t"); pr["k"] = pr.groupby("Link").cumcount(); pr["res"] = pr.won - pr.p
hr = pr.groupby(["Link", pr.k % 2]).res.mean().unstack()
out["split_half_r_regular_results_above_elo"] = round(np.corrcoef(hr[0], hr[1])[0, 1], 2)
# ---------- 3. regression to the mean: first half vs second half of each career (by date)
d["half"] = (d.k >= d.groupby("player").k.transform("size") / 2).astype(int)
hh = d.groupby(["player", "half"]).agg(res=("res", "mean"), n=("res", "size")).unstack()
hh.columns = ["res1", "res2", "n1", "n2"]
hh["q"] = pd.qcut(hh.res1, 5, labels=["worst 20%", "2nd", "middle", "4th", "best 20%"])
rm = hh.groupby("q", observed=True).agg(players=("res1", "size"), first_half_per10=("res1", lambda x: round(10 * x.mean(), 2)),
                                        second_half_per10=("res2", lambda x: round(10 * x.mean(), 2)))
out["regression_to_mean_quintiles"] = rm.reset_index().to_dict("records")
worst = hh[hh.q == "worst 20%"].sort_values("res1")
out["worst_first_half_examples"] = [dict(player=i, first_half_per10=round(10 * r.res1, 2), second_half_per10=round(10 * r.res2, 2),
                                         series=int(r.n1 + r.n2)) for i, r in worst.head(12).iterrows()]
best = hh[hh.q == "best 20%"].sort_values("res1", ascending=False)
out["best_first_half_examples"] = [dict(player=i, first_half_per10=round(10 * r.res1, 2), second_half_per10=round(10 * r.res2, 2),
                                        series=int(r.n1 + r.n2)) for i, r in best.head(12).iterrows()]
rr = np.corrcoef(hh.res1, hh.res2)[0, 1]; out["first_vs_second_half_r"] = round(rr, 2)
hh.to_csv("trait_halves.csv")
json.dump(out, open("m4_trait.json", "w"), indent=1, default=str)
print(json.dumps(out, indent=1, default=str))
