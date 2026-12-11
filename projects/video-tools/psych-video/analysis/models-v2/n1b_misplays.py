"""N1b (ay note 14, Chovy's own words): "I tend to get anxious when ... the game is not going our way. This anxiety gets
to me, I think, and I start making misplays." Two ways to see misplays in the numbers, for the same key mid laners as N1:
 A. Deaths when the team is behind: the mid's share of his team's deaths in games behind 1,000+ gold at 15, minus his
    share when not behind, minus the change every mid shows. (Behind teams die more; this asks who dies MORE than that.)
 B. The lane spiral: when his own lane is behind at 10 minutes (300+ gold), does it get worse by 15 or does he stop the
    bleeding? Regression of lane gold at 15 on lane gold at 10 and the lane model's expectation (who he's facing), per
    era; the player's leftover when behind at 10, minus his leftover when not behind at 10.
Both in all games and in big games (playoffs + internationals). Split-half reliability for each."""
import sys, json, numpy as np, pandas as pd, statsmodels.formula.api as smf
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v2"); import base, n0_playergames as n0
rng = np.random.default_rng(141)
P = n0.load()
key = pd.read_csv("n1_comebacks_mids.csv", index_col=0).index.tolist()
tk = P.drop_duplicates(["GameId", "Team"])[["GameId", "Team", "team_kills"]]
P = P.merge(tk.rename(columns={"Team": "opp_team", "team_kills": "team_deaths"}), on=["GameId", "opp_team"], how="left")
M = P[(P.Role == "Mid") & P.team_gd15.notna() & (P.team_deaths > 0)].copy()
M["dshare"] = M.deaths / M.team_deaths
M["behind"] = (M.team_gd15 <= -1000).astype(int)
M["big"] = (M.playoff | M.intl).astype(int)
out = {}
base_chg = M.groupby("behind").dshare.mean()
out["all_mids_death_share_not_behind_vs_behind"] = [round(100 * base_chg[0], 1), round(100 * base_chg[1], 1)]
def step(df, ref):
    a = df[df.behind == 1].dshare; b = df[df.behind == 0].dshare
    if len(a) < 5 or len(b) < 5: return None
    diff = a.mean() - b.mean() - ref; se = np.sqrt(a.var() / len(a) + b.var() / len(b))
    return dict(behind=round(100 * a.mean(), 1), not_behind=round(100 * b.mean(), 1), extra_vs_other_mids=round(100 * diff, 1),
                ci=[round(100 * (diff - 1.96 * se), 1), round(100 * (diff + 1.96 * se), 1)], games_behind=len(a))
ref_all = base_chg[1] - base_chg[0]
bb = M[M.big == 1].groupby("behind").dshare.mean(); ref_big = bb[1] - bb[0]
A = []
for p in key:
    d = M[M.player == p]
    if len(d) == 0: continue
    r1 = step(d, ref_all); r2 = step(d[d.big == 1], ref_big)
    A.append(dict(player=p, **{f"all_{k}": v for k, v in (r1 or {}).items()}, **{f"big_{k}": v for k, v in (r2 or {}).items()}))
A = pd.DataFrame(A)
# reliability: odd/even games per player within behind / not-behind
M = M.sort_values("t"); M["half"] = M.groupby(["player", "behind"]).cumcount() % 2
q = M.groupby(["player", "half", "behind"]).dshare.mean().unstack(); q = (q[1] - q[0]).unstack()
nb = M[M.behind == 1].groupby("player").size(); q = q[q.index.isin(nb[nb >= 40].index)].dropna()
out["death_share_step_split_half"] = dict(players=len(q), r=round(q[0].corr(q[1]), 3))
# ---- B. lane spiral 10 -> 15
L = P[(P.Role == "Mid") & P.golddiffat10.notna() & P.golddiffat15.notna() & P.lane_exp.notna()].copy()
L["era"] = pd.cut(L.year, [2013, 2017, 2021, 2026], labels=["a", "b", "c"]).astype(str)
L["g10"] = L.golddiffat10 / 1000; L["g15"] = L.golddiffat15 / 1000; L["lx"] = L.lane_exp / 1000
m = smf.ols("g15 ~ C(era) * (g10 + lx)", data=L).fit()
L["left"] = 1000 * (L.g15 - m.predict(L))
L["behind10"] = (L.golddiffat10 <= -300).astype(int); L["big"] = (L.playoff | L.intl).astype(int)
out["spiral_model"] = dict(games=len(L), r2=round(m.rsquared, 3), sd_left=round(float(L.left.std())))
avgb = L.groupby("behind10").left.mean(); out["all_mids_left_not_behind_vs_behind10"] = [round(avgb[0]), round(avgb[1])]
B = []
for p in key:
    d = L[L.player == p]
    row = dict(player=p)
    for scope, dd in (("all", d), ("big", d[d.big == 1])):
        a = dd[dd.behind10 == 1].left; b = dd[dd.behind10 == 0].left
        if len(a) >= 5 and len(b) >= 5:
            diff = a.mean() - b.mean() - (avgb[1] - avgb[0]); se = np.sqrt(a.var() / len(a) + b.var() / len(b))
            row.update({f"{scope}_behind10_games": len(a), f"{scope}_left_when_behind10": round(a.mean()), f"{scope}_spiral_vs_other_mids": round(diff),
                        f"{scope}_ci": [round(diff - 1.96 * se), round(diff + 1.96 * se)]})
    B.append(row)
B = pd.DataFrame(B)
L = L.sort_values("t"); L["half"] = L.groupby(["player", "behind10"]).cumcount() % 2
q = L.groupby(["player", "half", "behind10"]).left.mean().unstack(); q = (q[1] - q[0]).unstack()
nb = L[L.behind10 == 1].groupby("player").size(); q = q[q.index.isin(nb[nb >= 40].index)].dropna()
out["spiral_split_half"] = dict(players=len(q), r=round(q[0].corr(q[1]), 3))
bs = [q.sample(len(q), replace=True, random_state=int(rng.integers(1e9))).corr().iloc[0, 1] for _ in range(1000)]
out["spiral_split_half"]["ci"] = [round(float(x), 3) for x in np.percentile(bs, [2.5, 97.5])]
# also: the level when behind (not the step) is it stable? (is 'good when behind' a trait, ignoring normal level)
q2 = L[L.behind10 == 1].groupby(["player", "half"]).left.mean().unstack(); q2 = q2[q2.index.isin(nb[nb >= 40].index)].dropna()
out["left_when_behind10_split_half_r"] = round(q2[0].corr(q2[1]), 3)
A.to_csv("n1b_deaths_when_behind_mids.csv", index=False); B.to_csv("n1b_lane_spiral_mids.csv", index=False)
out["deaths"] = A.to_dict("records"); out["spiral"] = B.to_dict("records")
json.dump(out, open("n1b_misplays.json", "w"), indent=1, default=str)
print(json.dumps({k: v for k, v in out.items() if k not in ("deaths", "spiral")}, indent=1))
pd.set_option("display.width", 250)
print(A.sort_values("all_extra_vs_other_mids").to_string())
print(B.sort_values("all_spiral_vs_other_mids").to_string())
