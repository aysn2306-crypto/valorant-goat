"""FU3 (6 Dec 2026): champion-pool stress and draft depth in fearless best of fives (and threes).
(a) Comfort by game number: the five players' earlier stage games on the champion they're on (Leaguepedia scoreboards,
    merged name spellings, last 365 days and all-time), favourite vs underdog, fearless vs 2015-24.
(b) Is comfort worth wins? Favourite won the game ~ Elo log-odds before that game + comfort gap (favourite minus
    underdog, log of 1 + last-365-day games, in SDs), with an extra term for games 3-5.
(c) Draft depth: champions each starter had played 4+ times on stage in the year before the series (mean of the five).
    Series won ~ Elo + depth gap (+ fearless extra), with games-played gap as a control (they move together, r 0.86).
Stage games only: solo queue and scrims aren't public."""
import sys, os, glob, json, numpy as np, pandas as pd, statsmodels.formula.api as smf
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v3"); import fu_base as fb
base = fb.base; CACHE = "/tmp/fu/pg.pkl"; os.makedirs("/tmp/fu", exist_ok=True)
def load_pg():
    if os.path.exists(CACHE): return pd.read_pickle(CACHE)
    G = base.games()
    P = pd.concat([pd.read_csv(f, dtype=str, usecols=["GameId", "Link", "Champion", "Role", "Team", "PlayerWin", "DateTime UTC"])
                   for f in glob.glob(base.R + "/players_*.csv")]).drop_duplicates(["GameId", "Link"])
    P = P[P.GameId.isin(G.GameId)].copy(); P["t"] = pd.to_datetime(P["DateTime UTC"]); P = P.sort_values(["t", "GameId"]).reset_index(drop=True)
    P["player"] = base.canon(P.Link); P["prior_champ"] = P.groupby(["player", "Champion"]).cumcount()
    tt = P.t.values.astype("datetime64[s]").astype(np.int64); o = np.zeros(len(P))
    for _, idx in P.groupby(["player", "Champion"]).indices.items():
        t = tt[idx]; o[idx] = np.arange(len(idx)) - np.searchsorted(t, t - 365 * 86400, "left")
    P["prior_champ_365"] = o
    P = P.merge(G[["GameId", "MatchId", "Team1", "Team2", "need", "n", "year", "OverviewPage"]], on="GameId"); P.to_pickle(CACHE); return P
P = load_pg(); S = fb.series(); out = {}
S["e2"] = np.where(S.F == 1, "fearless 2025-26", "2015-24")
P["lp"] = np.log1p(P.prior_champ_365); P["low"] = (P.prior_champ <= 4).astype(int)
T = P.groupby(["GameId", "Team"]).agg(exp=("lp", "mean"), low=("low", "sum"), pc=("prior_champ", "mean"), pc365=("prior_champ_365", "mean"), MatchId=("MatchId", "first"), n=("n", "first")).reset_index()
T = T.merge(S[["mid", "fav", "dog", "e2", "need", "lpl"]], left_on="MatchId", right_on="mid")
T["role"] = np.where(T.Team == T.fav, "fav", np.where(T.Team == T.dog, "dog", "x")); T = T[T.role != "x"]
W = T.pivot_table(index=["GameId", "MatchId", "n", "e2", "need", "lpl"], columns="role", values=["exp", "low", "pc", "pc365"]).reset_index()
W.columns = ["_".join([c for c in col if c]) for col in W.columns]
g = base.games().set_index("GameId"); favm = S.set_index("mid").fav
W["fav_win"] = (g.loc[W.GameId, "WinTeam"].values == favm.loc[W.MatchId].values).astype(int)
e1 = g.loc[W.GameId, "e1"].values; W["p_now"] = np.where(g.loc[W.GameId, "Team1"].values == favm.loc[W.MatchId].values, e1, 1 - e1)
W["x"] = fb.lg(W.p_now.values); W["gap"] = W.exp_fav - W.exp_dog; W["late"] = (W.n >= 3).astype(int)
sd_gap = float(W.gap.std()); W["gz"] = W.gap / sd_gap
# (a) by game number
a = W[W.need == 3].groupby(["e2", "n"]).agg(games=("fav_win", "size"), fav_stage_games_on_champ=("pc_fav", "mean"), dog_stage_games_on_champ=("pc_dog", "mean"),
        fav_last_year=("pc365_fav", "mean"), dog_last_year=("pc365_dog", "mean"), fav_players_low_played=("low_fav", "mean"), dog_players_low_played=("low_dog", "mean"),
        comfort_gap_log=("gap", "mean")).reset_index().round(2)
a.to_csv("fu3_graph_comfort_by_game_number.csv", index=False); out["bo5_comfort_by_game_number"] = a.to_dict("records")
out["bo3_comfort_by_game_number"] = W[W.need == 2].groupby(["e2", "n"]).agg(games=("fav_win", "size"), fav=("pc_fav", "mean"), dog=("pc_dog", "mean"), gap=("gap", "mean")).reset_index().round(2).to_dict("records")
# (b) is comfort worth wins
b = {}
for need, fmt in ((3, "bo5"), (2, "bo3")):
    for e in ("2015-24", "fearless 2025-26"):
        d = W[(W.need == need) & (W.e2 == e) & (W.n <= 2 * need - 1)]
        m = smf.logit("fav_win ~ x + gz + gz:late", d).fit(disp=0)
        b[f"{fmt} {e}"] = dict(games=int(len(d)), comfort_1sd_logit=round(m.params.gz, 3), p=round(m.pvalues.gz, 3), win_pts_per_sd=round(25 * m.params.gz, 1),
                               extra_in_games_3_plus=round(m.params["gz:late"], 3), p_extra=round(m.pvalues["gz:late"], 3))
out["comfort_worth"] = b; out["comfort_gap_sd_log_units"] = round(sd_gap, 3)
# what the shrinking comfort gap is worth: fearless bo5 game 1 vs game 5 gap, times the pooled effect
d = W[W.need >= 2]; mp = smf.logit("fav_win ~ x + gz", d).fit(disp=0)
g1, g5 = a[(a.e2 == "fearless 2025-26") & (a.n == 1)].comfort_gap_log.iloc[0], a[(a.e2 == "fearless 2025-26") & (a.n == 5)].comfort_gap_log.iloc[0]
out["comfort_shrink_worth"] = dict(pooled_logit_per_sd=round(mp.params.gz, 3), p=round(mp.pvalues.gz, 4), gap_game1=g1, gap_game5=g5,
                                   win_pts_lost_by_game5=round(25 * mp.params.gz * (g1 - g5) / sd_gap, 2))
# (c) draft depth at series start
P = P.sort_values("t"); tt = P.t.values.astype("datetime64[s]").astype(np.int64)
byp = {p: (tt[idx], P.Champion.values[idx]) for p, idx in P.groupby("player").indices.items()}
g1p = P[(P.n == 1) & P.MatchId.isin(S.mid)][["MatchId", "Team", "player", "t"]].copy()
def dep(r):
    ts, ch = byp[r.player]; t0 = np.datetime64(r.t, "s").astype(np.int64); lo, hi = np.searchsorted(ts, t0 - 365 * 86400), np.searchsorted(ts, t0)
    v = pd.Series(ch[lo:hi]).value_counts() if hi > lo else pd.Series(dtype=int); return int((v >= 4).sum()), hi - lo
dd = np.array([dep(r) for r in g1p.itertuples()]); g1p["depth"], g1p["g365"] = dd[:, 0], dd[:, 1]
Dp = g1p.groupby(["MatchId", "Team"]).agg(depth=("depth", "mean"), g365=("g365", "mean")).reset_index()
S2 = S.merge(Dp.rename(columns={"Team": "fav", "depth": "d_fav", "g365": "g_fav"}), left_on=["mid", "fav"], right_on=["MatchId", "fav"]).drop(columns="MatchId")
S2 = S2.merge(Dp.rename(columns={"Team": "dog", "depth": "d_dog", "g365": "g_dog"}), left_on=["mid", "dog"], right_on=["MatchId", "dog"]).drop(columns="MatchId")
S2["xf"] = fb.lg(S2.pf.values); S2["dz"] = (S2.d_fav - S2.d_dog); S2["gzz"] = np.log1p(S2.g_fav) - np.log1p(S2.g_dog)
c = {}
for need, fmt in ((3, "bo5"), (2, "bo3")):
    d = S2[S2.need == need].copy(); d["dz"] /= d.dz.std(); d["gzz"] /= d.gzz.std()
    m = smf.logit("fav_won ~ xf + dz + dz:F", d).fit(disp=0); m2 = smf.logit("fav_won ~ xf + gzz + dz + dz:F + gzz:F", d).fit(disp=0)
    c[fmt] = dict(series=int(len(d)), depth_fav=round(d.d_fav.mean(), 2), depth_dog=round(d.d_dog.mean(), 2),
                  by_era=d.groupby("e2").agg(fav=("d_fav", "mean"), dog=("d_dog", "mean")).round(2).to_dict("index"),
                  depth_1sd_logit=round(m.params.dz, 3), p=round(m.pvalues.dz, 4), fearless_extra=round(m.params["dz:F"], 3), p_extra=round(m.pvalues["dz:F"], 3),
                  with_games_control=dict(depth=round(m2.params.dz, 3), p=round(m2.pvalues.dz, 3), fearless_extra=round(m2.params["dz:F"], 3), p_extra=round(m2.pvalues["dz:F"], 3)),
                  corr_depth_vs_games=round(float(np.corrcoef(d.dz, d.gzz)[0, 1]), 2))
out["depth"] = c
json.dump(out, open("fu3_comfort_and_depth.json", "w"), indent=1, default=float)
print(json.dumps({k: out[k] for k in ("comfort_worth", "comfort_shrink_worth", "depth")}, indent=1, default=float)); print(a.to_string())
