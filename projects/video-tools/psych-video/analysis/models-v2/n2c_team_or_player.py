"""N2c: is 'holding up in big games' about the player or about his team? For each player-year with 10+ big games:
big-game lane gold at 15 vs the lane model, minus his normal games that year (as N2b). Then:
 - intraclass correlation between teammates in the same team-year (one-way random effects ANOVA). High = teammates
   rise or fall together = a team thing (preparation, peaking, the plan), low = a personal thing.
 - the same for the same player across different years (his own consistency), for comparison.
 - early-vs-late career correlation of the same-year big-game effect with a bootstrap range.
 - T1 and Gen.G players, year by year."""
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v2"); import base, n0_playergames as n0
rng = np.random.default_rng(183)
P = n0.load(); P = P[P.lane_res.notna()].copy()
P["big"] = (P.playoff | P.intl).astype(int)
g = P.groupby(["player", "year", "big"]).lane_res.agg(["mean", "count", "var"]).unstack()
g = g[(g[("count", 1)] >= 10) & (g[("count", 0)] >= 20)]
E = pd.DataFrame(dict(eff=g[("mean", 1)] - g[("mean", 0)], se2=g[("var", 1)] / g[("count", 1)] + g[("var", 0)] / g[("count", 0)], big_games=g[("count", 1)])).reset_index()
team = P[P.big == 1].groupby(["player", "year"]).Team.agg(lambda x: x.value_counts().index[0]).rename("team")
E = E.join(team, on=["player", "year"])
def icc(df, grp):
    d = df.groupby(grp).filter(lambda x: len(x) >= 2)
    k = d.groupby(grp).size(); n0_ = (len(d) - (k ** 2).sum() / len(d)) / (len(k) - 1)
    gm = d.eff.mean(); msb = (k * (d.groupby(grp).eff.mean() - gm) ** 2).sum() / (len(k) - 1)
    msw = ((d.eff - d.groupby(grp).eff.transform("mean")) ** 2).sum() / (len(d) - len(k))
    return (msb - msw) / (msb + (n0_ - 1) * msw), len(k), len(d)
out = {}
r, ng, n = icc(E, ["team", "year"]); bs = []
groups = E.groupby(["team", "year"]).filter(lambda x: len(x) >= 2).groupby(["team", "year"])
keys = list(groups.groups.keys())
for _ in range(500):
    pick = [keys[i] for i in rng.integers(0, len(keys), len(keys))]
    d = pd.concat([groups.get_group(kk).assign(gid=j) for j, kk in enumerate(pick)])
    bs.append(icc(d, "gid")[0])
out["teammates_same_year_icc"] = dict(icc=round(r, 3), ci=[round(float(x), 3) for x in np.percentile(bs, [2.5, 97.5])], team_years=ng, player_years=n)
r2, ng2, n2 = icc(E, "player"); bs2 = []
pg = E.groupby("player").filter(lambda x: len(x) >= 2).groupby("player"); pk = list(pg.groups.keys())
for _ in range(500):
    pick = [pk[i] for i in rng.integers(0, len(pk), len(pk))]
    d = pd.concat([pg.get_group(kk).assign(gid=j) for j, kk in enumerate(pick)]); bs2.append(icc(d, "gid")[0])
out["same_player_different_years_icc"] = dict(icc=round(r2, 3), ci=[round(float(x), 3) for x in np.percentile(bs2, [2.5, 97.5])], players=ng2, player_years=n2)
# luck share: how much of the spread between player-years is noise
out["player_year_spread"] = dict(observed_sd=round(float(E.eff.std())), luck_sd=round(float(np.sqrt(E.se2.mean()))))
# T1 and Gen.G by year (player-years with 10+ big games)
TG = E[E.team.isin(["T1", "SK Telecom T1", "Gen.G", "Samsung Galaxy", "Bilibili Gaming"]) & (E.year >= 2018)].copy()
TG["eff"] = TG.eff.round(); TG["team"] = TG.team.replace({"SK Telecom T1": "T1", "Samsung Galaxy": "Gen.G"})
out["t1_geng_blg_player_years"] = TG.sort_values(["team", "year", "eff"])[["team", "year", "player", "big_games", "eff"]].to_dict("records")
yr = TG.groupby(["team", "year"]).agg(players=("eff", "size"), team_avg=("eff", "mean")).round(0).reset_index()
out["team_year_avg"] = yr.to_dict("records")
yr.to_csv("n2c_t1_geng_blg_big_vs_normal_lane.csv", index=False)
TG.to_csv("n2c_t1_geng_blg_player_years.csv", index=False)
json.dump(out, open("n2c_team_or_player.json", "w"), indent=1, default=str)
print(json.dumps({k: v for k, v in out.items() if k != "t1_geng_blg_player_years"}, indent=1, default=str))
print(TG.sort_values(["team", "year"])[["team", "year", "player", "big_games", "eff"]].to_string())
# ---- proper split into team part and personal part (teammates share the same games, so their game-to-game luck is
# shared too; measure luck at the team level from team-game averages, and the personal part from deviations from the
# team's average in the same game)
P["team_avg_game"] = P.groupby(["GameId", "Team"]).lane_res.transform("mean")
P["n_in_team"] = P.groupby(["GameId", "Team"]).lane_res.transform("size")
TG5 = P[P.n_in_team == 5].drop_duplicates(["GameId", "Team"])
tg = TG5.groupby(["Team", "year", "big"]).team_avg_game.agg(["mean", "var", "count"]).unstack()
tg = tg[(tg[("count", 1)] >= 10) & (tg[("count", 0)] >= 20)]
te = tg[("mean", 1)] - tg[("mean", 0)]; tse2 = tg[("var", 1)] / tg[("count", 1)] + tg[("var", 0)] / tg[("count", 0)]
team_real = np.sqrt(max(0.0, te.var() - tse2.mean()))
Pd = P[P.n_in_team == 5].copy(); Pd["dev"] = Pd.lane_res - Pd.team_avg_game
pg_ = Pd.groupby(["player", "year", "big"]).dev.agg(["mean", "var", "count"]).unstack()
pg_ = pg_[(pg_[("count", 1)] >= 10) & (pg_[("count", 0)] >= 20)]
pe = pg_[("mean", 1)] - pg_[("mean", 0)]; pse2 = pg_[("var", 1)] / pg_[("count", 1)] + pg_[("var", 0)] / pg_[("count", 0)]
pers_real = np.sqrt(max(0.0, pe.var() - pse2.mean()))
out["split_team_vs_personal"] = dict(team_years=len(te), team_part_observed_sd=round(float(te.std())), team_part_luck_sd=round(float(np.sqrt(tse2.mean()))),
                                     team_part_real_sd=round(float(team_real)), player_years=len(pe), personal_part_observed_sd=round(float(pe.std())),
                                     personal_part_luck_sd=round(float(np.sqrt(pse2.mean()))), personal_part_real_sd=round(float(pers_real)),
                                     note="gold at 15 per player vs the lane model; team part = the whole team's average lane lift in big games")
# does the personal part repeat across years for the same player?
pe_df = pe.rename("eff").reset_index(); pe_df = pe_df[pe_df.groupby("player").year.transform("size") >= 2]
rr = []
for p_, d in pe_df.groupby("player"):
    d = d.sort_values("year"); rr += list(zip(d.eff.values[:-1], d.eff.values[1:]))
rr = np.array(rr); out["personal_part_year_to_next_r"] = dict(pairs=len(rr), r=round(float(np.corrcoef(rr.T)[0, 1]), 3))
te_df = te.rename("eff").reset_index(); qq = []
for t_, d in te_df.groupby("Team"):
    d = d.sort_values("year"); qq += list(zip(d.eff.values[:-1], d.eff.values[1:]))
qq = np.array(qq); out["team_part_year_to_next_r"] = dict(pairs=len(qq), r=round(float(np.corrcoef(qq.T)[0, 1]), 3))
json.dump(out, open("n2c_team_or_player.json", "w"), indent=1, default=str)
print(json.dumps({k: out[k] for k in ("split_team_vs_personal", "personal_part_year_to_next_r", "team_part_year_to_next_r")}, indent=1))
