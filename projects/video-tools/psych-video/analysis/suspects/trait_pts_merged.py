"""Is choking a trait? If some players really choke, a player's big-series record in one half of his career should
predict the other half. Split every player's big best-of-fives (20+) into odd and even series (by date) and correlate.
Also the same for his own level (vs his season normal) in big series."""
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/chovy")
import importlib.util
spec = importlib.util.spec_from_file_location("cf", "/mnt/project-files/psych-video/analysis/chovy/chovy_fair.py"); cf = importlib.util.module_from_spec(spec); spec.loader.exec_module(cf)
P, S = cf.P, cf.S
P = P.copy(); P["Link"] = P.Link.str[0].str.upper() + P.Link.str[1:]
ps = P[P.MatchId.isin(S.mid)].groupby(["Link", "MatchId", "Team"]).vs_own.mean().reset_index()
D = ps.merge(S, left_on=["MatchId", "Team"], right_on=["mid", "team"]).sort_values("t")
D["over"] = D.won - D.p
cnt = D.groupby("Link").size(); keep = cnt[cnt >= 20].index
D = D[D.Link.isin(keep)].copy(); D["k"] = D.groupby("Link").cumcount()
h = D.groupby(["Link", D.k % 2]).agg(over=("over", "mean"), own=("vs_own", "mean")).unstack()
r_over = np.corrcoef(h["over"][0], h["over"][1])[0, 1]; r_own = np.corrcoef(h["own"][0], h["own"][1])[0, 1]
# the same split on regular-season games as a yardstick for how stable a real skill looks
rs = P[~P.MatchId.isin(S.mid)].copy(); rs = rs[rs.Link.isin(keep)].sort_values("t"); rs["k"] = rs.groupby("Link").cumcount()
hr = rs.groupby(["Link", rs.k % 2]).perf.mean().unstack(); r_skill = np.corrcoef(hr[0], hr[1])[0, 1]
rng = np.random.default_rng(2); L = h.index.values
boot = lambda col: np.percentile([np.corrcoef(*(h[col].loc[L[i]].values.T))[0, 1] for i in [rng.integers(0, len(L), len(L)) for _ in range(2000)]], [2.5, 97.5]).round(2).tolist()
out = dict(players=len(keep), split_half_r_series_results=round(r_over, 2), ci=boot("over"), split_half_r_own_level_big=round(r_own, 2), ci_own=boot("own"),
           split_half_r_regular_skill=round(r_skill, 2))
print(out)
import pandas as _pd
_o=_pd.DataFrame({"big_a":h["over"][0],"big_b":h["over"][1]}); _o=_o.join(_pd.DataFrame({"reg_a":hr[0],"reg_b":hr[1]}), how="left"); _o.to_csv("/tmp/claude-0/tr/trait_points_merged.csv"); print(len(_o))
