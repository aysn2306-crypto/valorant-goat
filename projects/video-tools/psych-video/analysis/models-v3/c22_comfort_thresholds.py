"""C22 (ay 3 Dec 06:48): are the comfort (10+ / 20+) and low-played (under 5) cut-offs right?
Counts are earlier STAGE games on the champion (official matches in Leaguepedia's data: leagues, playoffs, internationals),
NOT solo queue or scrims, which aren't public. 1) How the counts are spread: all picks and late big-game picks.
2) Veterans (300+ stage games): how many champions they have 10+ games on, and their most-played champion.
3) A per-player cut: comfort = the champion is in HIS OWN top 3 (or top 5) by earlier stage games (5+ games floor),
   and c19's grid rerun with it (low-played stays 0-4 / 0-2 / 0 earlier stage games with high spread)."""
import sys, json, itertools, numpy as np, pandas as pd, statsmodels.formula.api as smf
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v2"); import base, n0_playergames as n0
A = n0.load().sort_values(["player", "t", "GameId"]).reset_index(drop=True)
# running counts per player, champion rank at the moment of the pick (1 = his most-played champion so far)
rank, nchamps10, check = np.zeros(len(A), int), np.zeros(len(A), int), np.zeros(len(A), int)
cur_player, cnt = None, {}
for i, (pl, ch) in enumerate(zip(A.player.values, A.Champion.values)):
    if pl != cur_player: cur_player, cnt = pl, {}
    c = cnt.get(ch, 0); check[i] = c
    rank[i] = 1 + sum(1 for v in cnt.values() if v > c); nchamps10[i] = sum(1 for v in cnt.values() if v >= 10)
    cnt[ch] = c + 1
A["own_rank"], A["champs_10plus_so_far"], A["my_prior"] = rank, nchamps10, check
out = {"note": "counts = earlier stage games on that champion (official matches only, not solo queue or scrims)",
       "my_count_matches_prior_champ_share": round(float((A.my_prior == A.prior_champ).mean()), 4)}
P = A[(A.year >= 2017) & A.slot.notna()].copy()
R7 = pd.read_pickle(base.CACHE + "/c7_rated.pkl")[["GameId", "player", "skill"]]
L10 = pd.read_pickle(base.CACHE + "/c10_lane_wpa.pkl")[["GameId", "player", "wpa3"]]
P = P.merge(R7, on=["GameId", "player"], how="left").merge(L10, on=["GameId", "player"], how="left")
P["pm"] = P.player + "_" + P.t.dt.strftime("%Y-%m"); P["winp"] = 100 * P.win
P["spread_z"] = (P.spread - P.spread.mean()) / P.spread.std(); P["spread_q4"] = P.spread >= P.spread.quantile(0.75)
P["champ_form"] = P.champ_form.fillna(0); P["matchup_edge"] = P.matchup_edge.fillna(0)
BIG = P[(P.slot >= 7) & (P.important == 1)]
def dist(d):
    x = d.prior_champ
    return dict(picks=len(d), median=float(x.median()), mean=round(float(x.mean()), 1), pct_0=round(100 * float((x == 0).mean()), 1), pct_0_4=round(100 * float((x <= 4).mean()), 1),
                pct_5_9=round(100 * float(x.between(5, 9).mean()), 1), pct_10plus=round(100 * float((x >= 10).mean()), 1), pct_20plus=round(100 * float((x >= 20).mean()), 1),
                pct_50plus=round(100 * float((x >= 50).mean()), 1), p75=float(x.quantile(.75)), p90=float(x.quantile(.9)))
out["all_picks_2017_26"] = dist(P); out["late_big_game_picks_2017_26"] = dist(BIG)
out["late_big_game_picks_fearless_2025_26"] = dist(BIG[BIG.year >= 2025])
vet = BIG[BIG.prior_total >= 300]
out["late_big_game_picks_by_players_with_300plus_stage_games"] = dist(vet)
out["share_of_big_late_picks_in_own_top3"] = round(100 * float(((BIG.own_rank <= 3) & (BIG.prior_champ >= 5)).mean()), 1)
out["share_of_big_late_picks_in_own_top5"] = round(100 * float(((BIG.own_rank <= 5) & (BIG.prior_champ >= 5)).mean()), 1)
# veterans' pools at the end of the data
car = A.groupby(["player", "Champion"]).size().rename("g").reset_index(); tot = car.groupby("player").g.sum()
v = car[car.player.isin(tot[tot >= 300].index)]
pool = v.groupby("player").agg(stage_games=("g", "sum"), champs_10plus=("g", lambda s: int((s >= 10).sum())), champs_20plus=("g", lambda s: int((s >= 20).sum())), top_champ_games=("g", "max"),
                               top3_threshold=("g", lambda s: int(s.nlargest(3).min())), top5_threshold=("g", lambda s: int(s.nlargest(5).min()))).reset_index()
pool["top_champ"] = v.loc[v.groupby("player").g.idxmax()].set_index("player").Champion.reindex(pool.player).values
pool.sort_values("stage_games", ascending=False).to_csv("c22_veteran_champion_pools.csv", index=False)
out["veterans_300plus"] = dict(players=len(pool), median_stage_games=float(pool.stage_games.median()), median_champs_10plus=float(pool.champs_10plus.median()),
                               median_champs_20plus=float(pool.champs_20plus.median()), median_top_champ_games=float(pool.top_champ_games.median()),
                               median_games_on_5th_most_played=float(pool.top5_threshold.median()), median_games_on_3rd_most_played=float(pool.top3_threshold.median()))
out["named_examples"] = pool[pool.player.isin(["Faker", "Chovy", "Knight (Zhuo Ding)", "Ruler", "Bin (Chen Ze-Bin)", "Keria", "Caps", "Deft", "Uzi"])].to_dict("records")
# ---- grid rerun with the per-player comfort cut ----
def fit(d, low_max, comf, spread, ctrl, y):
    hs = d.spread_z > 0 if spread == "above average" else d.spread_q4
    cm = {"own top 3 (5+ games)": (d.own_rank <= 3) & (d.prior_champ >= 5), "own top 5 (5+ games)": (d.own_rank <= 5) & (d.prior_champ >= 5),
          "10+": d.prior_champ >= 10, "20+": d.prior_champ >= 20}[comf]
    grp = np.select([cm, (d.prior_champ <= low_max) & hs], ["comfort", "lowhs"], "other")
    d = d.assign(grp=grp); d = d[d.grp != "other"].dropna(subset=[y, "elo_logit"]); d = d[d.groupby("pm").grp.transform("nunique") > 1]
    if d.grp.eq("lowhs").sum() < 80: return None
    f = f"{y} ~ C(grp, Treatment('comfort')) + elo_logit + C(side) + C(pm)" + (" + champ_form + matchup_edge" if ctrl == "plus meta + matchup" else "")
    m = smf.ols(f, data=d).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(d.GameId)[0]})
    k = "C(grp, Treatment('comfort'))[T.lowhs]"
    return dict(effect=round(m.params[k], 2), lo=round(m.conf_int().loc[k, 0], 2), hi=round(m.conf_int().loc[k, 1], 2), p=round(m.pvalues[k], 3),
                n_lowplayed=int(d.grp.eq("lowhs").sum()), n_comfort=int(d.grp.eq("comfort").sum()))
rows = []
for era, d0 in (("all 2017-26", BIG), ("fearless 2025-26", BIG[BIG.year >= 2025])):
    for low_max, comf, spread, ctrl, y in itertools.product((0, 2, 4), ("own top 3 (5+ games)", "own top 5 (5+ games)", "10+", "20+"), ("above average", "top quarter"),
                                                            ("player-month", "plus meta + matchup"), ("winp", "wpa3", "skill")):
        if era == "fearless 2025-26" and spread == "top quarter": continue
        r = fit(d0, low_max, comf, spread, ctrl, y)
        if r: rows.append(dict(era=era, low_played=f"0-{low_max}" if low_max else "0", comfort=comf, high_spread=spread, controls=ctrl,
                               outcome={"winp": "game won (points)", "wpa3": "lane win chance (points)", "skill": "Skill rating (SD)"}[y], **r))
G = pd.DataFrame(rows); G.to_csv("c22_grid_per_player_comfort.csv", index=False)
summ = []
for (era, comf, oc), g in G.groupby(["era", "comfort", "outcome"]):
    summ.append(dict(era=era, comfort=comf, outcome=oc, specs=len(g), median_effect=round(g.effect.median(), 2), min=round(g.effect.min(), 2), max=round(g.effect.max(), 2),
                     clearly_positive=int((g.lo > 0).sum()), clearly_negative=int((g.hi < 0).sum()), median_n_comfort=int(g.n_comfort.median()), median_n_lowplayed=int(g.n_lowplayed.median())))
S = pd.DataFrame(summ); S.to_csv("c22_graph_grid_summary_by_comfort_cut.csv", index=False); out["grid_summary"] = S.to_dict("records")
json.dump(out, open("c22_comfort_thresholds.json", "w"), indent=1, default=str)
print(json.dumps({k: v for k, v in out.items() if k != "grid_summary"}, indent=1, default=str)); print(S.to_string(index=False))
