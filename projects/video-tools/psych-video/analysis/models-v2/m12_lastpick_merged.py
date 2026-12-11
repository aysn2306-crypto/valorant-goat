"""M12 The last-pick numbers (script 45-48) redone with merged player names. Leaguepedia splits 176 players by
letter case (e.g. 'knight (Zhuo Ding)' and 'Knight (Zhuo Ding)'), so the old count of games on a champion restarted
when the spelling changed and some experienced picks were counted as 'first time'. Same rows, same Elo, same lane
numbers as analysis/lastpick; only the experience count is fixed. Also a sturdier learning curve: power law of
practice with the floor at the player's normal lane (cost(n) = A * (n + 1)^-b), bootstrapped."""
import sys, glob, json, numpy as np, pandas as pd
from scipy.optimize import curve_fit
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v2"); import base
P = pd.concat([pd.read_csv(f, dtype=str, usecols=["GameId", "Link", "Champion", "DateTime UTC"]) for f in glob.glob(base.R + "/players_*.csv")]).drop_duplicates(["GameId", "Link"])
P["t"] = pd.to_datetime(P["DateTime UTC"]); P = P.sort_values("t")
P["canon"] = base.canon(P.Link)
P["prior_m"] = P.groupby(["canon", "Champion"]).cumcount()
L = pd.read_csv("/mnt/project-files/psych-video/analysis/lastpick/lastpicks_full.csv", low_memory=False)
L = L.merge(P[["GameId", "Link", "prior_m"]].rename(columns={"Link": "player"}), on=["GameId", "player"], how="left")
out = dict(lastpicks=len(L), changed_experience=int((L.prior_m != L.prior_on_champ).sum()),
           old_first_time_that_were_not=int(((L.prior_on_champ == 0) & (L.prior_m > 0)).sum()))
L["comfort"] = (L.prior_m >= 10).astype(int); L["new"] = (L.prior_m <= 2).astype(int); L["wae"] = L.win - L.exp_win
rng = np.random.default_rng(17)
def bd(d, col):
    a = d[d.comfort == 1][col].dropna().values; b = d[d.new == 1][col].dropna().values
    bs = [a[rng.integers(0, len(a), len(a))].mean() - b[rng.integers(0, len(b), len(b))].mean() for _ in range(3000)]
    return dict(comfort=round(float(a.mean()), 4), new=round(float(b.mean()), 4), n_comfort=len(a), n_new=len(b),
                diff=round(float(a.mean() - b.mean()), 4), ci=[round(float(x), 4) for x in np.percentile(bs, [2.5, 97.5])], se=float(np.std(bs)))
for scope, d in (("all", L), ("normal_games", L[L.big == 0]), ("game4_5", L[L.big == 1])):
    out[scope] = dict(raw_winrate=bd(d, "win"), wins_above_elo=bd(d, "wae"), lane_gold_vs_own=bd(d, "gd15_vs_own"))
# partial pooling for game 4/5
m_all, se_all = out["normal_games"]["wins_above_elo"]["diff"], out["normal_games"]["wins_above_elo"]["se"]
m_big, se_big = out["game4_5"]["wins_above_elo"]["diff"], out["game4_5"]["wins_above_elo"]["se"]
tau = 0.02; pv = se_all ** 2 + tau ** 2; post_v = 1 / (1 / pv + 1 / se_big ** 2); post_m = post_v * (m_all / pv + m_big / se_big ** 2)
out["game4_5_partial_pooling"] = dict(estimate=round(100 * post_m, 1), ci95=[round(100 * (post_m - 1.96 * post_v ** .5), 1), round(100 * (post_m + 1.96 * post_v ** .5), 1)],
                                      weight_on_game4_5_data_pct=round(100 * (1 / se_big ** 2) / (1 / pv + 1 / se_big ** 2)))
# curve
Lg = L[L.gd15_vs_own.notna()]
out["curve_bins"] = Lg.assign(b=pd.cut(Lg.prior_m, [-1, 0, 2, 5, 10, 20, 40, 999], labels=["0", "1-2", "3-5", "6-10", "11-20", "21-40", "41+"])) \
    .groupby("b", observed=True).agg(picks=("gd15_vs_own", "size"), lane_gold=("gd15_vs_own", "mean"), wins_above_elo=("wae", "mean")).round(3).reset_index().astype({"b": str}).to_dict("records")
x = Lg.prior_m.clip(upper=80).values.astype(float); y = Lg.gd15_vs_own.values - Lg[Lg.prior_m >= 41].gd15_vs_own.mean()
f = lambda n, A, b: A * (n + 1) ** (-b)
p0, _ = curve_fit(f, x, y, p0=[-100, 0.5], bounds=([-1000, 0.01], [0, 5]))
bs = []
for _ in range(400):
    i = rng.integers(0, len(x), len(x))
    q, _ = curve_fit(f, x[i], y[i], p0=p0, bounds=([-1000, 0.01], [0, 5])); bs.append([q[0], 2 ** (1 / q[1]) - 1])
bs = np.array(bs)
out["power_law_of_practice"] = dict(note="lane gold at 15 vs the player's own normal, measured against fully comfortable picks (41+ games)",
    first_game_cost=round(p0[0]), first_game_cost_ci=[round(v) for v in np.percentile(bs[:, 0], [2.5, 97.5])], b=round(p0[1], 2),
    games_to_halve=round(2 ** (1 / p0[1]) - 1, 1), games_to_halve_ci=[round(v, 1) for v in np.percentile(bs[:, 1], [2.5, 97.5])],
    curve={str(n): round(f(n, *p0)) for n in (0, 1, 2, 3, 5, 10, 20, 40)})
json.dump(out, open("m12_lastpick_merged.json", "w"), indent=1, default=str)
print(json.dumps(out, indent=1, default=str))
