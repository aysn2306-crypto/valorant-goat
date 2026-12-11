import sys, json, numpy as np, pandas as pd
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v2"); import base
S = base.series(); S = S[S.need >= 2].reset_index(drop=True)
S["big"] = (S.intl | S.page.str.lower().str.contains("playoff|knockout|bracket|final|regional")).astype(int)
Gm = pd.read_csv("/mnt/project-files/psych-video/analysis/models-v2/series_games_with_learning_null.csv.gz").merge(S[["big"]], left_on="sid", right_index=True)
bo5 = Gm[Gm.need == 3].sort_values(["sid", "k"])
rows = []
for sid, g in bo5.groupby("sid"):
    y = g.y.values
    if len(y) < 3 or y[0] != y[1]: continue
    lead_is_a = y[0] == 1
    v = lambda arr: arr if lead_is_a else 1 - arr
    yl, pe, pl = v(g.y.values), v(g.p_elo.values), v(g.p_learn.values)
    # from the trailing team's view, games 3..5
    t_y, t_pe, t_pl = 1 - yl[2:], 1 - pe[2:], 1 - pl[2:]
    came_back = int(len(t_y) == 3 and t_y.all())
    rows.append(dict(sid=sid, big=g.big.iloc[0], year=int(S.loc[sid, "t"].year) if hasattr(S.loc[sid, "t"], "year") else None,
                     came_back=came_back, g3_won=int(t_y[0]), g3_p_elo=t_pe[0], g3_p_learn=t_pl[0]))
D = pd.DataFrame(rows)
# Elo-expected comeback = product of plain Elo game chances for games 3,4,5 (as c5/m3 do); use the stored per-game p_elo for game 3 and the same p for 4, 5 when unplayed
def exp_cb(sid):
    g = bo5[bo5.sid == sid].sort_values("k"); y = g.y.values; lead_a = y[0] == 1
    pe = g.p_elo.values; p3 = (1 - pe[2]) if lead_a else pe[2]
    return p3 ** 3      # plain Elo: same per-game chance each game (no learning)
D["exp_cb_elo"] = [exp_cb(s) for s in D.sid]
m3 = json.load(open("/mnt/project-files/psych-video/analysis/models-v2/m3_series_re.json"))["comeback_from_0_2"]
out = {}
for lab, d in (("all best-of-fives", D), ("big best-of-fives", D[D.big == 1])):
    n = len(d)
    out[lab] = dict(teams_down_0_2=n, came_back=int(d.came_back.sum()), elo_expected_comebacks=round(d.exp_cb_elo.sum(), 1),
                    converted_2_0=int(n - d.came_back.sum()), elo_expected_conversions=round(n - d.exp_cb_elo.sum(), 1),
                    game3_won_by_trailing=int(d.g3_won.sum()), game3_elo_expected=round(d.g3_p_elo.sum(), 1), game3_learning_expected=round(d.g3_p_learn.sum(), 1))
out["m3_reference_all"] = m3
out["m3_learning_expected_comebacks_all"] = round(m3["learning_null"] / 100 * m3["series"], 1)
print(json.dumps(out, indent=1))
json.dump(out, open("/mnt/project-files/psych-video/analysis/models-v3/d92_6_down_0_2_counts.json", "w"), indent=1)
