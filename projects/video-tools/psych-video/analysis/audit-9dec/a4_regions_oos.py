"""A4 (audit 9 Dec): R3 says "Korea plays bigger on the big stage and the West shrinks" from wins above Elo at Worlds/MSI.
But the shared Elo is one pool that only learns league strength from the ~8% of games that are cross-region, and pulls
every rating 25% to 1,500 each year, so it underrates strong leagues by design. Test: give Elo a REGION OFFSET learned
only from cross-region international games played BEFORE each event (rolling, last 3 years, ridge-shrunk), then ask
whether each region still beats that expectation at the next event. Same games, Elo and region map as c11.
If the LCK's +10 shrinks to ~0, R3's gap is 'Elo doesn't know the LCK is stronger', not 'plays bigger on the big stage'."""
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v2"); import base
src = open("/mnt/project-files/psych-video/analysis/models-v3/c11_regions_elo.py").read()
src = src.split('out = {"what"')[0]          # reuse c11's games, region map and cross-region table X exactly
ns = {}; exec(compile(src, "c11_part", "exec"), ns)
X, MAJ = ns["X"].copy(), ns["MAJ"]
X["regg"] = np.where(X.reg.isin(MAJ), X.reg, "Other"); X["oppg"] = np.where(X.opp_reg.isin(MAJ), X.opp_reg, "Other")
X["t"] = X.gid.map(base.games().set_index("GameId").t)
X["event_key"] = X.year.astype(str) + " " + X.ev
REG = ["LCK", "LPL", "LEC", "LCS", "Other"]
def fit_offsets(H, lam=4.0):
    """offsets o_r (logit units) so that P(win) = sigmoid(logit(exp) + o_reg - o_opp); one row per game per team -> use each game once"""
    H = H[H.regg < H.oppg]  # each cross-region game once
    if len(H) < 30: return dict.fromkeys(REG, 0.0)
    idx = {r: i for i, r in enumerate(REG)}; o = np.zeros(len(REG))
    a = H.regg.map(idx).values; b = H.oppg.map(idx).values; base_l = np.log(H.exp / (1 - H.exp)).values; y = H.won.values
    for _ in range(200):  # Newton steps on penalised log-likelihood (ridge toward 0, 'Other' anchored by the penalty)
        z = base_l + o[a] - o[b]; p = 1 / (1 + np.exp(-z)); g = np.zeros(len(REG)); Hm = np.zeros((len(REG), len(REG)))
        w = p * (1 - p)
        for k in range(len(REG)):
            xk = (a == k).astype(float) - (b == k).astype(float); g[k] = (xk * (y - p)).sum() - lam * o[k]
            for j in range(len(REG)):
                xj = (a == j).astype(float) - (b == j).astype(float); Hm[k, j] = -(w * xk * xj).sum() - (lam if k == j else 0)
        step = np.linalg.solve(Hm, g); o = o - step
        if np.abs(step).max() < 1e-7: break
    return dict(zip(REG, o))
rows = []; offsets_log = {}
events = X.sort_values("t").groupby("event_key").t.min().sort_values()
for ev, t0 in events.items():
    hist = X[(X.t < t0) & (X.t >= t0 - pd.Timedelta(days=3 * 365))]
    o = fit_offsets(hist); offsets_log[ev] = {k: round(v * 400 / np.log(10)) for k, v in o.items()}  # in Elo points
    cur = X[X.event_key == ev].copy()
    z = np.log(cur.exp / (1 - cur.exp)) + cur.regg.map(o) - cur.oppg.map(o)
    cur["exp_corr"] = 1 / (1 + np.exp(-z)); rows.append(cur)
R = pd.concat(rows); R = R[R.year >= 2017]  # need at least one prior year to learn offsets
R["res_plain"] = R.won - R.exp; R["res_corr"] = R.won - R.exp_corr
rng = np.random.default_rng(7)
def ci(v):
    b = [v[rng.integers(0, len(v), len(v))].mean() for _ in range(2000)]; return [round(100 * x, 1) for x in np.percentile(b, [2.5, 97.5])]
out = {"what": __doc__.strip().split("\n")[0], "games_2017_26": int(len(R) / 2)}
out["by_region"] = {r: dict(team_games=int(len(g)), plain_elo_per100=round(100 * g.res_plain.mean(), 1), plain_ci=ci(g.res_plain.values),
                            region_corrected_per100=round(100 * g.res_corr.mean(), 1), corrected_ci=ci(g.res_corr.values))
                    for r, g in R.groupby("regg")}
out["by_region_event"] = {f"{r} {e}": dict(team_games=int(len(g)), plain=round(100 * g.res_plain.mean(), 1), corrected=round(100 * g.res_corr.mean(), 1), corrected_ci=ci(g.res_corr.values))
                          for (r, e), g in R.groupby(["regg", "ev"]) if r in ("LCK", "LPL", "LEC", "LCS")}
out["offsets_elo_points_learned_before_each_event"] = offsets_log
# T1 at Worlds with the region-corrected expectation (R5)
t1 = R[(R.team == "T1") & (R.ev == "Worlds")]; out["T1_worlds_vs_foreign_corrected"] = dict(games=int(len(t1)), plain=round(100 * t1.res_plain.mean(), 1), corrected=round(100 * t1.res_corr.mean(), 1), ci=ci(t1.res_corr.values))
gg = R[(R.team == "Gen.G") & (R.ev == "Worlds")]; out["GenG_worlds_vs_foreign_corrected"] = dict(games=int(len(gg)), plain=round(100 * gg.res_plain.mean(), 1), corrected=round(100 * gg.res_corr.mean(), 1), ci=ci(gg.res_corr.values))
oth = R[(R.regg == "LCK") & (R.ev == "Worlds") & ~R.team.isin(["T1", "Gen.G"])]; out["other_LCK_worlds_vs_foreign_corrected"] = dict(games=int(len(oth)), corrected=round(100 * oth.res_corr.mean(), 1), ci=ci(oth.res_corr.values))
json.dump(out, open("/mnt/project-files/psych-video/analysis/audit-9dec/a4_regions_oos.json", "w"), indent=1)
print(json.dumps({k: v for k, v in out.items() if k != "offsets_elo_points_learned_before_each_event"}, indent=1))
print({k: v for k, v in list(offsets_log.items())[-6:]})
