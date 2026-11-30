"""v16 test (30 Nov 2026, viewer comments: "T1 teammates share Faker's team-impact credit"): plus-minus with a
box-score prior, the way the NBA's RPM-style models work.

The live team impact (scoring/rapm.py) is already adjusted plus-minus: all ten players in one ridge logistic fit, each
pulled toward AVERAGE. When five players almost always play together (T1 2021-26), the data cannot split their wins,
so the shrinkage splits them by whatever else is known, mostly Faker's long record with other teammates. Here each
player is pulled toward his own season rating from the box score instead of toward average:

    log-odds(A wins) = k * (sum of A's season ratings - B's)  +  sum of A's (career + season) plus-minus - B's

k is fitted first (one number: how much the box-score ratings explain results), then the plus-minus part is ridge-shrunk
exactly as in rapm.py. A player's season value = k * his season rating + his plus-minus. Players outside the pool have
no season rating and keep a prior of 0 (average), as before.

Run after a v16 score run that wrote data/csv/season_ratings_<VARIANT>.csv:
    python3 scoring/rapm_prior.py v16_final_blend      ->  data/csv/rapm_seasons_prior.csv
then score with RAPM_FILE=rapm_seasons_prior.csv."""
import sys, os
import numpy as np, pandas as pd, scipy.sparse as sp
from scipy.optimize import minimize, minimize_scalar

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import score

CSV = score.CSV
C = 0.05   # same ridge strength as rapm.py
variant = sys.argv[1]
g = pd.read_csv(os.path.join(CSV, "games_all.csv"), usecols=["Page", "Link", "Role", "Team", "GameId", "Win", "Date"])
g["Link"] = [score.redirect(l) for l in g.Link]
g["year"] = g.Date.astype(str).str[:4].astype(int)
g = g[g.Win.isin(["Yes", "No"])]
n = g.groupby("GameId").Team.agg(["nunique", "size"]); ok = n[(n["nunique"] == 2) & (n["size"] == 10)].index
g = g[g.GameId.isin(ok)].copy()
g["key"] = g.Link + "|" + g.year.astype(str)
sr = pd.read_csv(os.path.join(CSV, f"season_ratings_{variant}.csv"))
prior = pd.Series(sr.imp_s.values, index=sr.Link + "|" + sr.year.astype(str))
g["prior"] = g.key.map(prior).fillna(0.0)
keys = pd.Index(sorted(g.key.unique())); players = pd.Index(sorted(g.Link.unique()))
games = pd.Index(sorted(g.GameId.unique())); gix = pd.Series(range(len(games)), index=games)
first = g.groupby("GameId").Team.min()
g["side"] = np.where(g.Team.values == first.reindex(g.GameId).values, 1.0, -1.0)
nk, rows = len(keys), gix[g.GameId].values
Xs = sp.csr_matrix((g.side.values, (rows, pd.Series(range(nk), index=keys)[g.key].values)), shape=(len(games), nk))
Xc = sp.csr_matrix((g.side.values, (rows, pd.Series(range(len(players)), index=players)[g.Link].values)), shape=(len(games), len(players)))
X = sp.hstack([Xs, Xc]).tocsr()
d = np.bincount(rows, weights=g.side.values * g.prior.values, minlength=len(games))   # A's prior sum minus B's
yA = g[g.side == 1].groupby("GameId").Win.first().reindex(games).eq("Yes").astype(int).values
s = 2.0 * yA - 1.0   # +1 if A won

# 1) k: how much the box-score season ratings alone explain who wins
nll = lambda k: np.logaddexp(0, -s * k * d).sum()
k = 0.0 if os.environ.get("ZERO_PRIOR") else minimize_scalar(nll, bounds=(0, 20), method="bounded").x   # ZERO_PRIOR=1 checks this reproduces rapm.py
# PRIOR_MODE (30 Nov, ay: T1 players should not be underrated next to Faker, but stats should not count twice):
#   full  = the box score sets both how much a team's players are worth and how it is split between them
#   half  = the same at half strength
#   split = the box score only splits a team's credit between its own players: each player's prior is his rating
#           minus his team's average that year, so a team's total still comes from its results alone
MODE = os.environ.get("PRIOR_MODE", "full")
pk = g.key.map(prior).fillna(0.0)
if MODE == "split":
    g["pc"] = pk - g.groupby(["Team", "year"]).prior.transform("mean")
    pk = g.key.map(g.groupby("key").pc.mean())
kk = k * (0.5 if MODE == "half" else 1.0)
off = kk * np.bincount(rows, weights=g.side.values * pk.values, minlength=len(games))
mu = kk * g.groupby("key").apply(lambda q: pk.loc[q.index].mean(), include_groups=False)


# 2) ridge plus-minus on top of the prior (same objective as rapm.py: symmetric rows, penalty |w|^2 / 2C)
def f(w):
    z = s * (X @ w + off)
    loss = 2 * np.logaddexp(0, -z).sum() + (w @ w) / (2 * C)
    sig = -s * 0.5 * (1 - np.tanh(z / 2))   # d loss / d (Xw) per row
    grad = 2 * (X.T @ sig) + w / C
    return loss, grad


res = minimize(f, np.zeros(X.shape[1]), jac=True, method="L-BFGS-B", options={"maxiter": 3000})
w = res.x
cs = pd.Series(w[:nk], index=keys); cc = pd.Series(w[nk:], index=players)
ps = pd.DataFrame({"key": keys}); ps[["Link", "year"]] = ps.key.str.split("|", expand=True); ps.year = ps.year.astype(int)
ps["prior_part"] = ps.key.map(mu).fillna(0.0).values
ps["r"] = ps.prior_part + cs.values + cc.reindex(ps.Link).values
ps["G"] = g.groupby("key").size().reindex(ps.key).values
ps["waa"] = ps.G * ps.r / 4
ps[["key", "r", "Link", "year", "G", "waa", "prior_part"]].to_csv(os.path.join(CSV, "rapm_seasons_prior_check.csv" if os.environ.get("ZERO_PRIOR") else ("rapm_seasons_prior.csv" if MODE == "full" else f"rapm_seasons_prior_{MODE}.csv")), index=False)
print(f"games {len(games)}  k {k:.3f}  mode {MODE}  converged {res.success}")
car = ps[ps.G >= 10].groupby("Link").apply(lambda q: np.average(q.r, weights=q.G), include_groups=False)
print(car.sort_values(ascending=False).head(15).round(3).to_string())
