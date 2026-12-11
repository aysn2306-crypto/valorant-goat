"""C19 (ay 3 Dec 05:25): comfort vs high-spread late picks, dug deeper, and is Ezreal truly blindable.
A) Late picks (7-10) in big games (playoffs, knockouts, Worlds/MSI). Every reasonable definition x control x outcome:
   low-played = 0 / 0-2 / 0-4 earlier stage games on the champion; comfort = 10+ / 20+; high-spread = spread above
   average / top quarter (lastpick/champion_spread.csv). Controls: (1) player-and-month fixed effects + Elo + side (as c3),
   (2) + the champion's form in the last 30 days (new picks are often the patch's strong champions) + the lane matchup's
   history. Outcomes: game won (points), lane model win chance for his lane (c10, points), GOAT Skill rating that game (c7).
   Also the fearless era alone. Clustered by game. The answer = what holds across the grid.
B) Ezreal: for every bot champion, results when picked BEFORE the enemy bot laner (blind, so it can be countered) vs
   AFTER (it can counter). A blindable champion loses little when picked first. Elo held; lane model and win."""
import sys, json, itertools, numpy as np, pandas as pd, statsmodels.formula.api as smf
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v2"); import base, n0_playergames as n0
P = n0.load(); P = P[(P.year >= 2017) & P.slot.notna()].copy()
R7 = pd.read_pickle(base.CACHE + "/c7_rated.pkl")[["GameId", "player", "skill"]]
L10 = pd.read_pickle(base.CACHE + "/c10_lane_wpa.pkl")[["GameId", "player", "wpa3"]]
P = P.merge(R7, on=["GameId", "player"], how="left").merge(L10, on=["GameId", "player"], how="left")
P["pm"] = P.player + "_" + P.t.dt.strftime("%Y-%m"); P["winp"] = 100 * P.win
P["spread_z"] = (P.spread - P.spread.mean()) / P.spread.std(); P["spread_q4"] = P.spread >= P.spread.quantile(0.75)
P["champ_form"] = P.champ_form.fillna(0); P["matchup_edge"] = P.matchup_edge.fillna(0)
BIG = P[(P.slot >= 7) & (P.important == 1)]
def fit(d, low_max, comf_min, spread, ctrl, y):
    hs = d.spread_z > 0 if spread == "above average" else d.spread_q4
    grp = np.select([d.prior_champ >= comf_min, (d.prior_champ <= low_max) & hs], ["comfort", "lowhs"], "other")
    d = d.assign(grp=grp); d = d[d.grp != "other"].dropna(subset=[y, "elo_logit"]); d = d[d.groupby("pm").grp.transform("nunique") > 1]
    if d.grp.eq("lowhs").sum() < 80: return None
    f = f"{y} ~ C(grp, Treatment('comfort')) + elo_logit + C(side) + C(pm)" + (" + champ_form + matchup_edge" if ctrl == "plus meta + matchup" else "")
    m = smf.ols(f, data=d).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(d.GameId)[0]})
    k = "C(grp, Treatment('comfort'))[T.lowhs]"
    return dict(effect=round(m.params[k], 2), lo=round(m.conf_int().loc[k, 0], 2), hi=round(m.conf_int().loc[k, 1], 2), p=round(m.pvalues[k], 3),
                n_lowplayed=int(d.grp.eq("lowhs").sum()), n_comfort=int(d.grp.eq("comfort").sum()))
rows = []
for era, d0 in (("all 2017-26", BIG), ("fearless 2025-26", BIG[BIG.year >= 2025])):
    for low_max, comf_min, spread, ctrl, y in itertools.product((0, 2, 4), (10, 20), ("above average", "top quarter"), ("player-month", "plus meta + matchup"), ("winp", "wpa3", "skill")):
        if era == "fearless 2025-26" and (comf_min == 20 or spread == "top quarter"): continue
        r = fit(d0, low_max, comf_min, spread, ctrl, y)
        if r: rows.append(dict(era=era, low_played=f"0-{low_max}" if low_max else "0", comfort=f"{comf_min}+", high_spread=spread, controls=ctrl,
                               outcome={"winp": "game won (points)", "wpa3": "lane win chance (points)", "skill": "Skill rating (SD)"}[y], **r))
G = pd.DataFrame(rows); G.to_csv("c19_grid_comfort_vs_lowplayed_highspread.csv", index=False)
out = {"grid_specs": int(len(G))}
for oc, g in G.groupby(["era", "outcome"]):
    out[f"{oc[0]} | {oc[1]}"] = dict(specs=len(g), median_effect=round(g.effect.median(), 2), min=round(g.effect.min(), 2), max=round(g.effect.max(), 2),
                                     specs_clearly_positive=int((g.lo > 0).sum()), specs_clearly_negative=int((g.hi < 0).sum()))
# the headline spec (as H2 but with meta + matchup controls)
hd = G[(G.era == "all 2017-26") & (G.low_played == "0-4") & (G.comfort == "10+") & (G.high_spread == "above average")]
out["headline_rows"] = hd.to_dict("records")
# ---- B) blind vs counter, bot lane ----
B = P[P.Role == "Bot"][["GameId", "Team", "opp_team", "Champion", "slot", "win", "exp", "elo_logit", "wpa3", "lane_res"]]
opp = B[["GameId", "Team", "slot"]].rename(columns={"Team": "opp_team", "slot": "opp_slot"})
B = B.merge(opp, on=["GameId", "opp_team"], how="inner"); B["blind"] = B.slot < B.opp_slot; B["res"] = 100 * (B.win - B.exp)
rowsb = []
for ch, g in B.groupby("Champion"):
    a, c = g[g.blind], g[~g.blind]
    if len(a) < 60 or len(c) < 60: continue
    rowsb.append(dict(champ=ch, blind_picks=len(a), counter_picks=len(c), win_vs_elo_blind=round(a.res.mean(), 1), win_vs_elo_after=round(c.res.mean(), 1),
                      blind_cost_win=round(c.res.mean() - a.res.mean(), 1),
                      lane_blind=round(a.wpa3.mean(), 2), lane_after=round(c.wpa3.mean(), 2), blind_cost_lane=round(c.wpa3.mean() - a.wpa3.mean(), 2),
                      blind_share_pct=round(100 * len(a) / len(g))))
BB = pd.DataFrame(rowsb).sort_values("blind_cost_lane"); BB.to_csv("c19_graph_bot_blind_cost.csv", index=False)
allb, allc = B[B.blind], B[~B.blind]
out["bot_all_champions"] = dict(blind_cost_win=round(allc.res.mean() - allb.res.mean(), 1), blind_cost_lane=round(allc.wpa3.mean() - allb.wpa3.mean(), 2))
ez = BB[BB.champ == "Ezreal"].iloc[0].to_dict()
# Ezreal's blind cost vs the average, with a range (bootstrap)
rng = np.random.default_rng(19); e = B[B.Champion == "Ezreal"]
def cost(d, col): return d[~d.blind][col].mean() - d[d.blind][col].mean()
bs = [cost(e.iloc[rng.integers(0, len(e), len(e))], "wpa3") for _ in range(2000)]
bw = [cost(e.iloc[rng.integers(0, len(e), len(e))], "res") for _ in range(2000)]
ez["lane_cost_ci"] = [round(float(x), 2) for x in np.percentile(bs, [2.5, 97.5])]; ez["win_cost_ci"] = [round(float(x), 1) for x in np.percentile(bw, [2.5, 97.5])]
ez["rank_smallest_lane_cost"] = int(list(BB.champ).index("Ezreal") + 1); ez["bot_champions"] = int(len(BB))
out["ezreal_blind"] = ez
json.dump(out, open("c19_picks_deeper.json", "w"), indent=1, default=str)
print(json.dumps(out, indent=1, default=str)[:9000]); print(BB.to_string())
