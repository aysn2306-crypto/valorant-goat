"""M5 Opponent-adjusted lane model ('adjusted lane rating', the ridge idea behind basketball's RAPM, applied to the
lane): every game, a player's gold lead at 15 over the player opposite = his lane rating - the opponent's lane rating
+ noise. Fitted per role and year on every Oracle's Elixir league (internationals connect the regions), ridge
penalty = 10 pretend games at 0. Then:
 (a) the Worlds 2026 final: what each Gen.G/BLG laner 'should' have had against THAT opponent, what he had, and
     how unusual the gap was (a z-score against the player's own game-to-game spread);
 (b) every best-of-five game (2014-2026, major leagues + internationals): each player's lane result vs what the model
     expected, so 'does he drop in big games?' is measured in lane gold against the man opposite, not KDA."""
import sys, json, numpy as np, pandas as pd
from scipy.sparse import csr_matrix
from scipy.sparse.linalg import lsqr
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v2"); import base
d = base.oe()
d = d[d.position.isin(["top", "jng", "mid", "bot", "sup"]) & d.golddiffat15.notna() & d.playername.notna()].copy()
d["pname"] = base.canon(d.playername.str.strip())
FIN = {"LOLTMNT02_487405", "LOLTMNT02_487406", "LOLTMNT02_487408", "LOLTMNT02_488489"}
LAMBDA = 10.0
res_rows, ratings = [], {}
for (yr, pos), g in d.groupby(["year", "position"]):
    g = g.copy()
    # pair each player with the opponent in the same game and role
    opp = g[["gameid", "pname", "teamname"]].rename(columns={"pname": "opp", "teamname": "oppteam"})
    m = g.merge(opp, on="gameid"); m = m[m.teamname != m.oppteam]
    m = m.drop_duplicates(["gameid", "pname"])
    fit = m[~m.gameid.isin(FIN)]
    # each game appears twice (A vs B, B vs A); keep one direction for the fit
    fit = fit[fit.pname < fit.opp]
    names = pd.Index(sorted(set(fit.pname) | set(fit.opp)))
    i = names.get_indexer(fit.pname); j = names.get_indexer(fit.opp); n = len(fit)
    X = csr_matrix((np.r_[np.ones(n), -np.ones(n)], (np.r_[np.arange(n), np.arange(n)], np.r_[i, j])), shape=(n, len(names)))
    y = fit.golddiffat15.values
    s = lsqr(X, y, damp=np.sqrt(LAMBDA))[0]
    rt = pd.Series(s, index=names); ratings[(yr, pos)] = rt
    m["exp"] = m.pname.map(rt).fillna(0) - m.opp.map(rt).fillna(0)
    m["res"] = m.golddiffat15 - m.exp
    res_rows.append(m[["gameid", "league", "year", "date", "game", "pname", "teamname", "position", "opp", "golddiffat15", "exp", "res", "result", "damageshare"]])
R = pd.concat(res_rows, ignore_index=True)
R.to_pickle(base.CACHE + "/lane_res.pkl")
out = {}
resid_sd = R.groupby("position").res.std().round(0).to_dict(); out["game_to_game_noise_sd_gold"] = resid_sd
# ---------- (a) the final
F = R[R.gameid.isin(FIN)]
rows = []
for p, g in F.groupby("pname"):
    pos = g.position.iloc[0]; rt = ratings[(2026, pos)]
    own = R[(R.pname == p) & (R.year == 2026) & ~R.gameid.isin(FIN)]
    sd = own.res.std(); n = len(g)
    rows.append(dict(player=p, team=g.teamname.iloc[0], role=pos, opponent=g.opp.iloc[0], games=n,
                     season_avg_gd15=round(own.golddiffat15.mean()), lane_rating=round(rt.get(p, 0)),
                     opp_rating=round(rt.get(g.opp.iloc[0], 0)), expected_vs_this_opp=round(g.exp.mean()),
                     actual_final=round(g.golddiffat15.mean()), below_expected=round(g.res.mean()),
                     z=round(g.res.mean() / (sd / np.sqrt(n)), 2), own_game_sd=round(sd),
                     ci95=[round(g.res.mean() - 1.96 * sd / np.sqrt(n)), round(g.res.mean() + 1.96 * sd / np.sqrt(n))],
                     per_game=[int(x) for x in g.sort_values("date").golddiffat15]))
out["worlds_2026_final"] = rows
# ---------- (b) Chovy's final among all his best-of-five series: series = same day + same opponent team, 3 wins reached
R["day"] = R.date.dt.floor("D")
def series_tbl(p):
    me = R[(R.pname == p)].copy()
    opp_team = R[["gameid", "teamname"]].drop_duplicates()
    me = me.merge(opp_team.rename(columns={"teamname": "ot"}), on="gameid"); me = me[me.ot != me.teamname]
    me["key"] = me.day.astype(str) + "|" + me.ot
    t = me.groupby("key").agg(games=("res", "size"), wins=("result", "sum"), lane_vs_exp=("res", "mean"), league=("league", "first"),
                              date=("date", "min"), opp=("ot", "first"))
    t["losses"] = t.games - t.wins
    return t[(t.wins == 3) | (t.losses == 3)]
for p in ["Chovy", "Knight", "Faker"]:
    t = series_tbl(p).sort_values("lane_vs_exp")
    out[f"{p}_bo5_series_by_lane"] = dict(series=len(t), worst5=[dict(date=str(r.date.date()), opp=r.opp, league=r.league, games=int(r.games),
                                            lane_vs_exp=round(r.lane_vs_exp)) for r in t.head(5).itertuples()],
                                      median=round(t.lane_vs_exp.median()))
    if p == "Chovy":
        fin = t[(t.date.dt.date.astype(str) == "2026-11-14")]
        if len(fin): out["Chovy_final_rank_among_his_bo5s"] = f"{int((t.lane_vs_exp <= fin.lane_vs_exp.iloc[0]).sum())} of {len(t)} (1 = worst)"
json.dump(out, open("m5_lane.json", "w"), indent=1, default=str)
print(json.dumps(out, indent=1, default=str))
