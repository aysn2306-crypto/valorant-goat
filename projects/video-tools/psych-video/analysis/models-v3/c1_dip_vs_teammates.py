"""C1 (ay note 8, 2 Dec 09:16): is Chovy worse than his own teammates when it goes wrong, and is Faker not?
ay remembers "Chovy 0.4 vs the rest 0.2" = analysis/chovy/REPORT.md: in the 12 best-of-fives his team lost as the
favourite, Chovy was 0.49 below his own level and his teammates 0.28 below; Faker -0.23 vs -0.24.
Fair version here, for EVERY player, so we know if Chovy's gap is unusual or just luck:
 - performance score per game (same as chovy_fair.py): mean of z-scores in role and year for CS/min, gold share and
   log KDA, minus the player's own average that season (0 = his normal). Names merged with base.canon().
 - per best-of-five: his score and his four teammates' average.
 - gap = his score minus teammates', in series lost as favourite, in all lost series, and in won series.
 - luck test: DerSimonian-Laird real spread across players (8+ favourite losses), where Chovy ranks, mids only too.
 - in-game version: games his team was 1,000+ gold behind at 15 (Oracle's Elixir), his death share and damage share
   minus his normal-game share, vs teammates' change."""
import sys, json, glob, numpy as np, pandas as pd
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v2"); import base
rng = np.random.default_rng(8)
G = base.games(); S = base.series(); S = S[S.need == 3]
P = pd.concat([pd.read_csv(f, dtype=str) for f in glob.glob(base.R + "/players_*.csv")]).drop_duplicates(["GameId", "Link"])
for c in ("Kills", "Deaths", "Assists", "CS", "Gold"): P[c] = pd.to_numeric(P[c], errors="coerce")
P = P.merge(G[["GameId", "len", "t", "MatchId", "year"]], on="GameId"); P = P[P.len > 10].copy()
P["player"] = base.canon(P.Link)
P["cspm"] = P.CS / P.len; P["gshare"] = P.Gold / P.groupby(["GameId", "Team"]).Gold.transform("sum")
P["lkda"] = np.log((P.Kills + P.Assists + 1) / (P.Deaths + 1))
for c in ("cspm", "gshare", "lkda"):
    g = P.groupby(["Role", "year"])[c]; P["z_" + c] = (P[c] - g.transform("mean")) / g.transform("std")
P["perf"] = P[["z_cspm", "z_gshare", "z_lkda"]].mean(axis=1)
P["vs_own"] = P.perf - P.groupby(["player", "year"]).perf.transform("mean")
for c in ("z_cspm", "z_gshare", "z_lkda"): P["o_" + c] = P[c] - P.groupby(["player", "year"])[c].transform("mean")
# series-level rows: player, his score, teammates' score
M = P[P.MatchId.isin(S.mid)]
team_mean = M.groupby(["MatchId", "Team", "player"])[["vs_own", "o_z_cspm", "o_z_gshare", "o_z_lkda"]].mean().reset_index()
tot = team_mean.groupby(["MatchId", "Team"])[["vs_own", "o_z_cspm", "o_z_gshare", "o_z_lkda"]].transform("sum")
cnt = team_mean.groupby(["MatchId", "Team"]).vs_own.transform("size")
for c in ("vs_own", "o_z_cspm", "o_z_gshare", "o_z_lkda"): team_mean["m_" + c] = (tot[c] - team_mean[c]) / (cnt - 1)
role = P.groupby("player").Role.agg(lambda x: x.value_counts().index[0])
Sx = pd.concat([S.assign(Team=S.a, p=S.pa_series, won=(S.wa > S.wb).astype(int)), S.assign(Team=S.b, p=1 - S.pa_series, won=(S.wb > S.wa).astype(int))])
D = team_mean.merge(Sx[["mid", "Team", "p", "won", "t", "page"]], left_on=["MatchId", "Team"], right_on=["mid", "Team"])
D = D[cnt.loc[D.index] >= 4] if False else D
D["gap"] = D.vs_own - D.m_vs_own; D["role"] = D.player.map(role)
D["grp"] = np.select([(D.won == 0) & (D.p > 0.5), D.won == 0], ["lost_as_fav", "lost_as_dog"], "won")
D.to_csv("c1_series_player_rows.csv.gz", index=False)
out = {}
def per_player(sub, min_n):
    g = sub.groupby("player").gap.agg(["mean", "var", "count"]); g = g[g["count"] >= min_n]
    se2 = (g["var"].fillna(g["var"].median()) / g["count"]).clip(lower=1e-4); eff = g["mean"]
    w = 1 / se2; mu = (w * eff).sum() / w.sum(); Q = (w * (eff - mu) ** 2).sum()
    tau2 = max(0.0, (Q - (len(eff) - 1)) / (w.sum() - (w ** 2).sum() / w.sum()))
    post = mu + tau2 / (tau2 + se2) * (eff - mu)
    T = pd.DataFrame({"series": g["count"], "gap": eff.round(3), "lo": (eff - 1.96 * np.sqrt(se2)).round(3), "hi": (eff + 1.96 * np.sqrt(se2)).round(3), "shrunk": post.round(3)})
    T["role"] = T.index.map(role)
    return T.sort_values("gap"), dict(players=len(T), average_gap=round(mu, 3), real_sd=round(float(np.sqrt(tau2)), 3), luck_sd=round(float(np.sqrt(se2.mean())), 3),
                                       Q=round(Q, 1), df=len(T) - 1)
for lab, sub, mn in (("lost_as_fav", D[D.grp == "lost_as_fav"], 8), ("all_lost", D[D.won == 0], 12), ("won", D[D.won == 1], 12)):
    T, s = per_player(sub, mn); T.to_csv(f"c1_gap_{lab}.csv")
    s["n_mids"] = int((T.role == "Mid").sum())
    for p in ("Chovy", "Faker", "knight", "ShowMaker", "Caps", "Ruler", "Canyon", "Bin (Chen Ze-Bin)", "Zeus", "Keria"):
        k = [i for i in T.index if i.lower().startswith(p.lower())]
        if k: r = T.loc[k[0]]; s[p] = dict(series=int(r.series), gap=r.gap, ci=[r.lo, r.hi], shrunk=r.shrunk, rank_low_to_high=int(list(T.index).index(k[0]) + 1))
    mids = T[T.role == "Mid"]; s["mids_average_gap"] = round(mids.gap.mean(), 3)
    if "Chovy" in mids.index: s["chovy_rank_among_mids_low_to_high"] = int(list(mids.index).index("Chovy") + 1)
    out[lab] = s
# Chovy and Faker in favourite losses: own vs mates, and which part of the score drives the gap
for p in ("Chovy", "Faker"):
    d = D[(D.player == p) & (D.grp == "lost_as_fav")]
    boot = [d.iloc[rng.integers(0, len(d), len(d))].gap.mean() for _ in range(4000)]
    out[p + "_fav_losses"] = dict(series=len(d), own=round(d.vs_own.mean(), 2), mates=round(d.m_vs_own.mean(), 2), gap=round(d.gap.mean(), 2),
                                  gap_ci=[round(x, 2) for x in np.percentile(boot, [2.5, 97.5])],
                                  parts_own_minus_mates={c: round((d["o_" + c] - d["m_o_" + c]).mean(), 2) for c in ("z_cspm", "z_gshare", "z_lkda")},
                                  by_series=d.sort_values("t")[["page", "t", "p", "vs_own", "m_vs_own", "gap"]].round(2).astype(str).values.tolist())
# in-game version: behind 1,000+ at 15 (OE), share of team deaths and damage vs his own normal, minus teammates' change
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v2"); import n0_playergames as n0
Q = n0.load()
Q["dsh"] = Q.deaths / Q.groupby(["GameId", "Team"]).deaths.transform("sum").replace(0, np.nan)
Q["beh"] = (Q.team_gd15 <= -1000).astype(int)
Q = Q[Q.team_gd15.notna()]
base_ = Q[Q.beh == 0].groupby("player")[["dsh", "damageshare"]].mean()
Q = Q.join(base_, on="player", rsuffix="_norm"); Q["ddsh"] = Q.dsh - Q.dsh_norm; Q["ddmg"] = Q.damageshare - Q.damageshare_norm
B = Q[Q.beh == 1].copy()
mt = B.groupby(["GameId", "Team"])[["ddsh", "ddmg"]].transform("sum"); nn = B.groupby(["GameId", "Team"]).ddsh.transform("count")
B["m_ddsh"] = (mt.ddsh - B.ddsh) / (nn - 1); B["m_ddmg"] = (mt.ddmg - B.ddmg) / (nn - 1)
B["g_dsh"] = B.ddsh - B.m_ddsh; B["g_dmg"] = B.ddmg - B.m_ddmg
ig = {}
for p in ("Chovy", "Faker", "knight", "ShowMaker", "Caps", "Bdd"):
    d = B[B.player.str.lower().str.startswith(p.lower())].dropna(subset=["g_dsh"])
    if len(d) < 20: continue
    ig[p] = dict(games=len(d), death_share_change_pts=round(100 * d.ddsh.mean(), 1), mates_pts=round(100 * d.m_ddsh.mean(), 1),
                 gap_pts=round(100 * d.g_dsh.mean(), 1), gap_ci=round(196 * d.g_dsh.std() / np.sqrt(len(d)), 1),
                 dmg_gap_pts=round(100 * d.g_dmg.mean(), 1), dmg_gap_ci=round(196 * d.g_dmg.std() / np.sqrt(len(d)), 1))
out["behind_at_15_in_game"] = ig
# graph csv: mids with 8+ favourite losses, gap with CI, Chovy and Faker flagged
T = pd.read_csv("c1_gap_lost_as_fav.csv", index_col=0); T = T[T.role == "Mid"]
T.assign(highlight=T.index.isin(["Chovy", "Faker"])).to_csv("c1_graph_mids_gap_in_favourite_losses.csv")
json.dump(out, open("c1_dip_vs_teammates.json", "w"), indent=1, default=str)
print(json.dumps({k: v for k, v in out.items() if not k.endswith("_fav_losses")}, indent=1))
for p in ("Chovy", "Faker"): print(p, {k: v for k, v in out[p + "_fav_losses"].items() if k != "by_series"})
