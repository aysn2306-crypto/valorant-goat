"""M3 the 'learning' null: a random-effects logistic model for every best-of-3 and best-of-5 (2014-2026).
Why: Elo before a series is only an estimate. When a favourite drops game 1, part of the reason is that it was never
as strong as Elo said, so a naive check (pre-series Elo vs later games) blames 'pressure' or 'momentum' for what is
really just learning. Here every series gets its own hidden strength gap (a random intercept, sd sigma) on top of
Elo and side, fitted by maximum likelihood (Gauss-Hermite quadrature). Stopping rules (first to 3) are ignorable for
the likelihood. Then we add one term at a time and see if it survives:
  momentum: +1 if this team won the previous game, -1 if it lost it, 0 in game 1
  pressure: Elo logit x Leverage Index (does the favourite's edge shrink as the stakes inside the series rise?)
  finals:   Elo logit x final (does the favourite's edge shrink in finals?)
Posterior predictive under the no-momentum, no-pressure model gives the PROPER expected rates for the script's
numbers (0-2 comebacks, blown 2-0, after a win, game 5 favourites)."""
import sys, json, numpy as np, pandas as pd
from math import comb
from scipy.optimize import minimize
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v2"); import base
S = base.series(); S = S[S.need >= 2].reset_index(drop=True)
lg = lambda p: np.log(p / (1 - p))
def win_from(p, need, x, y):
    ra, rb = need - x, need - y
    if ra <= 0: return 1.0
    if rb <= 0: return 0.0
    return sum(comb(ra - 1 + j, j) * p ** ra * (1 - p) ** j for j in range(rb))
rows = []
for i, s in enumerate(S.itertuples()):
    wa = wb = 0; prev = 0
    for k, (ya, ba, ln) in enumerate(zip(s.seq, s.blue_a, s.lens)):
        lev = win_from(s.pa_game, s.need, wa + 1, wb) - win_from(s.pa_game, s.need, wa, wb + 1)
        rows.append(dict(sid=i, y=ya, lp=lg(s.pa_game), blue=2 * ba - 1, prev=prev, lev=lev, k=k + 1, need=s.need,
                         final=int(s.final), wa=wa, wb=wb, stomp_prev=0))
        wa += ya; wb += 1 - ya; prev = 1 if ya else -1
D = pd.DataFrame(rows)
D["LI"] = D.lev / D.lev.mean()
D["lpLI"] = D.lp * (D.LI - 1)        # centred so 'lp' stays the normal-stakes slope
D["lpF"] = D.lp * D.final
sid = D.sid.values; y = D.y.values; nS = sid.max() + 1
gh_x, gh_w = np.polynomial.hermite.hermgauss(24); z = gh_x * np.sqrt(2); w = gh_w / np.sqrt(np.pi)

def nll(theta, cols):
    beta, ls = theta[:-1], theta[-1]; sig = np.exp(ls)
    X = D[cols].values; eta = X @ beta[1:] + beta[0]
    # log-lik per game for each quadrature node, summed per series
    E = eta[:, None] + sig * z[None, :]
    ll = y[:, None] * E - np.logaddexp(0, E)
    per = np.zeros((nS, len(z))); np.add.at(per, sid, ll)
    m = per.max(1, keepdims=True)
    return -np.sum(m[:, 0] + np.log(np.exp(per - m) @ w))

def fit(cols):
    th0 = np.zeros(len(cols) + 2); th0[1] = 1.0; th0[-1] = np.log(0.5)
    r = minimize(nll, th0, args=(cols,), method="BFGS")
    # standard errors from a numeric Hessian
    from scipy.optimize import approx_fprime
    h = 1e-4; n = len(r.x); H = np.zeros((n, n))
    g0 = lambda t: approx_fprime(t, nll, 1e-5, cols)
    for j in range(n):
        e = np.zeros(n); e[j] = h; H[:, j] = (g0(r.x + e) - g0(r.x - e)) / (2 * h)
    se = np.sqrt(np.diag(np.linalg.inv((H + H.T) / 2)))
    names = ["const"] + cols + ["log_sigma"]
    return r, dict(zip(names, np.round(r.x, 3))), dict(zip(names, np.round(se, 3))), -r.fun

out = {"series": int(nS), "games": len(D)}
base_cols = ["lp", "blue"]
r0, b0, se0, ll0 = fit(base_cols)
out["null_model"] = dict(coef=b0, se=se0, sigma=round(float(np.exp(r0.x[-1])), 3), loglik=round(ll0, 1))
for lab, extra in [("momentum", ["prev"]), ("pressure_leverage", ["lpLI"]), ("finals", ["lpF"]), ("all_three", ["prev", "lpLI", "lpF"])]:
    r, b, se, ll = fit(base_cols + extra)
    out[lab] = dict(coef=b, se=se, sigma=round(float(np.exp(r.x[-1])), 3), loglik=round(ll, 1), lr_vs_null=round(2 * (ll - ll0), 2))
# no-random-effect version of momentum, to show how much the naive test is fooled
import statsmodels.api as sm
mN = sm.Logit(D.y, sm.add_constant(D[["lp", "blue", "prev"]])).fit(disp=0, cov_type="cluster", cov_kwds={"groups": D.sid})
out["momentum_naive_no_random_effect"] = dict(coef=round(mN.params["prev"], 3), ci=[round(x, 3) for x in mN.conf_int().loc["prev"]])

# ---------- posterior predictive under the null model (learning, no momentum, no pressure)
b = r0.x[:-1]; sig = np.exp(r0.x[-1])
D["eta0"] = b[0] + D[base_cols].values @ b[1:]
pred = np.zeros(len(D))
for s_id, g in D.groupby("sid"):
    logw = np.log(w).copy()
    for idx, r in zip(g.index, g.itertuples()):
        E = r.eta0 + sig * z; p = 1 / (1 + np.exp(-E))
        ww = np.exp(logw - logw.max()); ww /= ww.sum()
        pred[idx] = float(ww @ p)
        logw = logw + (np.log(p) if r.y else np.log(1 - p))
D["p_learn"] = pred
# Elo-only expectation (pre-series, plus side) for comparison
D["p_elo"] = 1 / (1 + np.exp(-(b[0] + D[base_cols].values @ b[1:])))
rng = np.random.default_rng(3)
def cmp(d, lab):
    o = d.y.values; a = d.p_learn.values; e = d.p_elo.values
    bs = [np.mean((o - a)[i]) for i in [rng.integers(0, len(o), len(o)) for _ in range(2000)]]
    return dict(what=lab, games=len(d), actual=round(100 * o.mean(), 1), elo_only=round(100 * e.mean(), 1),
                learning_null=round(100 * a.mean(), 1), above_learning=round(100 * (o - a).mean(), 1),
                ci=[round(100 * x, 1) for x in np.percentile(bs, [2.5, 97.5])])
res = []
# after winning the last game (from the winner's view): flip rows where prev == -1
A = D[D.prev != 0].copy(); flip = A.prev == -1
for c in ("y",): A.loc[flip, c] = 1 - A.loc[flip, c]
for c in ("p_learn", "p_elo"): A.loc[flip, c] = 1 - A.loc[flip, c]
res.append(cmp(A, "won the previous game, wins the next"))
# favourites in game 5 of best-of-fives (from the favourite's view)
F = D[(D.need == 3) & (D.k == 5)].copy(); fl = F.lp < 0
F.loc[fl, "y"] = 1 - F.loc[fl, "y"]; F.loc[fl, "p_learn"] = 1 - F.loc[fl, "p_learn"]; F.loc[fl, "p_elo"] = 1 - F.loc[fl, "p_elo"]
res.append(cmp(F, "favourite wins game 5 of a best-of-five"))
F3 = D[(D.need == 2) & (D.k == 3)].copy(); fl = F3.lp < 0
F3.loc[fl, "y"] = 1 - F3.loc[fl, "y"]; F3.loc[fl, "p_learn"] = 1 - F3.loc[fl, "p_learn"]; F3.loc[fl, "p_elo"] = 1 - F3.loc[fl, "p_elo"]
res.append(cmp(F3, "favourite wins game 3 of a best-of-three"))
out["posterior_predictive_checks"] = res

# series-level: 0-2 comebacks in best-of-fives and blown 2-0 leads, by simulation from each series' state after game 2
def sim_from(g, state_k, n=4000):
    """simulate the rest of a best-of-five from just before game state_k, under the null with posterior strength"""
    logw = np.log(w).copy()
    for r in g.itertuples():
        if r.k >= state_k: break
        E = r.eta0 + sig * z; p = 1 / (1 + np.exp(-E)); logw += np.log(p) if r.y else np.log(1 - p)
    ww = np.exp(logw - logw.max()); ww /= ww.sum()
    return ww
c02, c02e, c02l, b20, b20e = [], [], [], [], []
for s_id, g in D[D.need == 3].groupby("sid"):
    seq = list(g.y); s = S.iloc[s_id]
    if len(seq) < 3: continue
    for lead in (1, 0):   # lead = 1: team A led 2-0; 0: team B led 2-0
        if seq[0] == lead and seq[1] == lead:
            trail_won = int(seq.count(1 - lead) == 3)
            ww = sim_from(g, 3)
            # trail team must win games 3, 4, 5; each with its own side
            gg = g.reset_index(drop=True)
            blues = list(s.blue_a) + [None] * 5
            # sides for unplayed games: alternate (loser picks) -> trailing team blue each time (it keeps losing? no, it wins). Use average side 0.
            def pA(k):
                bl = (2 * blues[k - 1] - 1) if blues[k - 1] is not None and k <= len(seq) else 0
                return 1 / (1 + np.exp(-(b[0] + b[1] * gg.lp[0] + b[2] * bl + sig * z)))
            pt = [(pA(k) if lead == 0 else 1 - pA(k)) for k in (3, 4, 5)]
            c02.append(trail_won); c02l.append(float(ww @ (pt[0] * pt[1] * pt[2])))
            pe = 1 / (1 + np.exp(-(b[0] + b[1] * gg.lp[0])))
            pte = pe if lead == 0 else 1 - pe
            c02e.append(pte ** 3)
out["comeback_from_0_2"] = dict(series=len(c02), actual=round(100 * np.mean(c02), 1), elo_only=round(100 * np.mean(c02e), 1),
                               learning_null=round(100 * np.mean(c02l), 1))
bt = np.array(c02) - np.array(c02l)
bsb = [bt[rng.integers(0, len(bt), len(bt))].mean() for _ in range(2000)]
out["comeback_from_0_2"]["ci_above_learning"] = [round(100 * x, 1) for x in np.percentile(bsb, [2.5, 97.5])]
json.dump(out, open("m3_series_re.json", "w"), indent=1, default=float)
D.to_csv("series_games_with_learning_null.csv.gz", index=False)
print(json.dumps(out, indent=1, default=float))
