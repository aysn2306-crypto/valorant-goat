"""FU2 (6 Dec 2026): WHY big favourites lose best of fives more often than Elo says, and whether fearless changed it.
Model = Elo + series form: each game's chance is expit(beta * Elo log-odds + u), with u ~ N(0, sigma) shared by every
game of the same series (a random-intercept logistic model, fitted by maximum likelihood, fu_glmm.py).
 beta < 1 : Elo is a bit too sure of itself game by game (its big gaps are partly luck, like any rating).
 sigma > 0: series form. How a team shows up for that series (prep, draft plan, read of the patch, the match-up)
            carries through all its games, so a best of five is not five separate coin flips.
Held-out test: fit on 2015-24 only, then predict the fearless series it never saw. Placebo: hold out each earlier
two-year window the same way and see how often a window beats the model by as much as fearless does.
Also: favourite's games won vs Elo by game number (does the edge fade as champions run out?), the same model with a
separate beta per game, game-1 winners, 2-0 leads, sweeps, and "a best of five plays like a best of N"."""
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v3"); import fu_base as fb, fu_glmm as glmm
from scipy.special import expit
from scipy.optimize import brentq
S = fb.series(); B = S[S.need == 3].copy(); out = {}
rows = [(r.mid, r.F, r.win, r.lpl, k, r.xg, y) for r in B.itertuples() for k, y in enumerate(r.seq, 1)]
D = pd.DataFrame(rows, columns=["mid", "F", "win", "lpl", "k", "x", "y"])     # team a's view (a = first alphabetically)
def fitd(d): return glmm.fit(d[["x"]].values, d.y.values, d.mid.values), glmm.fit(d[["x"]].values, d.y.values, d.mid.values, fixed_sigma=1e-6)
fits = {}
for lab, d in (("2015-24", D[D.F == 0]), ("fearless 2025-26", D[D.F == 1])):
    f, f0 = fitd(d); fits[lab] = (f, f0)
    out.setdefault("model", {})[lab] = dict(series=int(d.mid.nunique()), games=int(len(d)), beta=round(f["b"][0], 3), beta_se=round(f["se"][0], 3), sigma=round(f["sigma"], 3),
                                             beta_without_form=round(f0["b"][0], 3), LR_form=round(2 * (f0["nll"] - f["nll"]), 2))
rng = np.random.default_rng(7)
for lab, d in (("2015-24", D[D.F == 0]), ("fearless 2025-26", D[D.F == 1])):
    ids = d.mid.unique(); grp = {m: g for m, g in d.groupby("mid")}; sig = []
    for _ in range(200):
        pick = rng.choice(ids, len(ids)); bb = pd.concat([grp[m].assign(mid=j) for j, m in enumerate(pick)])
        sig.append(glmm.fit(bb[["x"]].values, bb.y.values, bb.mid.values)["sigma"])
    out["model"][lab]["sigma_90pct"] = [round(float(q), 3) for q in np.percentile(sig, [5, 95])]
f, f0 = fits["2015-24"]; BETA, SIG, BETA0 = f["b"][0], f["sigma"], f0["b"][0]
# expected upsets: raw Elo -> + game-by-game fix -> + series form; P(at least the actual) under the full model
def expected(sub, beta, sigma, beta0):
    x = np.abs(sub.xg.values)
    raw = 1 - sub.pf.values
    fix = np.array([1 - fb.pbo(expit(beta0 * xi), 5) for xi in x])
    full = np.array([1 - fb.p_series_model(xi, beta, sigma) for xi in x])
    obs = int((1 - sub.fav_won).sum())
    sims = (np.random.default_rng(3).random((40000, len(full))) < full[None, :]).sum(1)
    return dict(series=int(len(sub)), upsets=obs, elo_expected=round(raw.sum(), 1), plus_game_fix=round(fix.sum(), 1), plus_series_form=round(full.sum(), 1),
                p_at_least_actual=round(float((sims >= obs).mean()), 3), extra_vs_model=round(obs - full.sum(), 1))
big = B.pf >= 0.8
dec = {"fearless 80%+": expected(B[big & (B.F == 1)], BETA, SIG, BETA0),
       "fearless 80%+ LPL": expected(B[big & (B.F == 1) & (B.lpl == 1)], BETA, SIG, BETA0),
       "fearless 80%+ not LPL": expected(B[big & (B.F == 1) & (B.lpl == 0)], BETA, SIG, BETA0),
       "fearless all favourites": expected(B[B.F == 1], BETA, SIG, BETA0),
       "fearless favourites 50-80%": expected(B[~big & (B.F == 1)], BETA, SIG, BETA0),
       "2015-24 80%+ (in sample)": expected(B[big & (B.F == 0)], BETA, SIG, BETA0),
       "2021-24 80%+ (in sample)": expected(B[big & (B.era == "2021-24")], BETA, SIG, BETA0),
       "2015-20 80%+ (in sample)": expected(B[big & (B.era == "2015-20")], BETA, SIG, BETA0)}
out["expected_upsets"] = dec
pd.DataFrame([dict(step=s, expected_upsets=dec["fearless 80%+"][k]) for s, k in (("Elo's series maths", "elo_expected"), ("+ Elo a bit too sure game by game", "plus_game_fix"),
              ("+ series form", "plus_series_form"), ("actual", "upsets"))]).to_csv("fu2_graph_expected_upsets_steps.csv", index=False)
# placebo: hold out each earlier window, fit on the rest of 2015-24, compare big favourites to the model
pl = []
for w in sorted(B[B.F == 0].win.unique()) + ["2025-26"]:
    tr = D[(D.F == 0) & (D.win != w)]; ft, ft0 = fitd(tr)
    r = expected(B[big & (B.win == w)], ft["b"][0], ft["sigma"], ft0["b"][0]); r["window"] = w; r["ratio"] = round(r["upsets"] / r["plus_series_form"], 2); pl.append(r)
out["held_out_windows"] = pl; pd.DataFrame(pl).to_csv("fu2_held_out_windows.csv", index=False)
# favourite's games by game number (pre-game Elo, as Elo would quote it before that game)
G = fb.base.games().set_index("GameId")
gr = []
for r in B.itertuples():
    gids = G[G.MatchId == r.mid] if False else None
GG = fb.base.games(); GG = GG[GG.MatchId.isin(B.mid)].merge(B[["mid", "fav", "era", "F", "pg"]], left_on="MatchId", right_on="mid")
GG["p_fav_now"] = np.where(GG.Team1 == GG.fav, GG.e1, 1 - GG.e1); GG["fav_win"] = (GG.WinTeam == GG.fav).astype(int)
GG["e2"] = np.where(GG.F == 1, "fearless 2025-26", "2015-24")
gn = GG.groupby(["e2", "n"]).agg(games=("fav_win", "size"), fav_won_pct=("fav_win", "mean"), elo_pct=("p_fav_now", "mean")).reset_index()
gn["gap_pts"] = 100 * (gn.fav_won_pct - gn.elo_pct); gn[["fav_won_pct", "elo_pct"]] *= 100; gn = gn.round(1)
gn.to_csv("fu2_graph_fav_by_game_number.csv", index=False); out["fav_by_game_number"] = gn.to_dict("records")
# the model with its own beta for game 1, 2, 3, 4-5 (series form included, so later games aren't biased by who got there)
bg = {}
for lab, d in (("2015-24", D[D.F == 0]), ("fearless 2025-26", D[D.F == 1])):
    K = [1, 2, 3, 4]; kk = d.k.clip(upper=4)
    X = np.column_stack([d.x * (kk == k) for k in K]); f = glmm.fit(X, d.y.values, d.mid.values)
    bg[lab] = {f"game {k if k < 4 else '4-5'}": [round(f["b"][i], 3), round(f["se"][i], 3)] for i, k in enumerate(K)}
    c = np.zeros(4); c[0], c[3] = -1, 1; v = c @ f["cov"] @ c
    bg[lab]["games 4-5 minus game 1"] = [round(float(c @ f["b"]), 3), round(float(np.sqrt(max(v, 0))), 3)]
out["beta_by_game"] = bg
# series shape: game-1 winners, 2-0 leads, sweeps, game fives
sh = []
for e, d in B.groupby(B.F.map({0: "2015-24", 1: "fearless 2025-26"})):
    g1 = np.array([s[0] for s in d.seq]); aw = (d.wa > d.wb).values
    two0 = np.array([len(s) >= 2 and s[0] == s[1] for s in d.seq]); two0won = np.array([len(s) >= 2 and s[0] == s[1] and (aw[i] == (s[0] == 1)) for i, s in enumerate(d.seq)])
    p = d.pa_game.values
    sh.append(dict(era=e, series=len(d), game1_winner_won_series=round(float(((g1 == 1) == aw).mean()), 3), two0_leads=int(two0.sum()), two0_held=int(two0won.sum()),
                   sweeps=round(float((np.minimum(d.wa, d.wb) == 0).mean()), 3), sweeps_elo=round(float((p ** 3 + (1 - p) ** 3).mean()), 3),
                   went_to_game5=round(float(((d.wa + d.wb) == 5).mean()), 3), game5_elo=round(float((6 * p ** 2 * (1 - p) ** 2).mean()), 3),
                   sweeps_model=None))
out["series_shape"] = sh
# a best of five plays like a best of N (2015-24 model)
X_, W_ = np.polynomial.hermite.hermgauss(40)
def pbo_c(p, n):
    lo = int(np.floor((n - 1) / 2)) * 2 + 1; w = (n - lo) / 2; return (1 - w) * fb.pbo(p, lo) + w * fb.pbo(p, lo + 2)
eff = []
for pgm in (0.6, 0.65, 0.7, 0.75, 0.8):
    x = fb.lg(np.array(pgm)); pm = float((W_ * expit(BETA * x + np.sqrt(2) * SIG * X_)).sum() / np.sqrt(np.pi))
    s5 = fb.p_series_model(x, BETA, SIG, 5); s3 = fb.p_series_model(x, BETA, SIG, 3)
    eff.append(dict(elo_game_chance=pgm, elo_bo3=round(fb.pbo(pgm, 3), 3), elo_bo5=round(fb.pbo(pgm, 5), 3), real_game_chance=round(pm, 3), real_bo3=round(s3, 3), real_bo5=round(s5, 3),
                    bo5_plays_like_best_of=round(brentq(lambda n: pbo_c(pm, n) - s5, 1, 9), 2)))
out["effective_series_length"] = eff; pd.DataFrame(eff).to_csv("fu2_effective_series_length.csv", index=False)
json.dump(out, open("fu2_series_form.json", "w"), indent=1, default=float)
print(json.dumps(out, indent=1, default=float)[:6000])
