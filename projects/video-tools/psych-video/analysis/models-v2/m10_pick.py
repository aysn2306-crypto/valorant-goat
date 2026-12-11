"""M10 The pick. Built on analysis/lastpick (19,499 last picks 2017-2026, Elo, lane gold at 15 vs own average).
(a) Learning curve: the cost of a new champion in lane, fitted as the psychology 'power law of practice'
    (Newell & Rosenbloom 1981): cost(n) = floor + A * (n + 1)^-b, and as an exponential, with bootstrap ranges.
    Gives 'half the first-game cost is gone after N games'.
(b) Big games (game 4/5): Bayesian partial pooling. The game 4/5 estimate (846 picks) is too noisy alone, so it is
    combined with the all-games estimate, allowing big games to differ by a typical 2% (prior sd), which says how
    much the data can actually tell us.
(c) Fact checks for lines 49, 51, 67 (knight Mel, Chovy Cassiopeia, first-time rate since 2023)."""
import sys, glob, json, numpy as np, pandas as pd
from scipy.optimize import curve_fit
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v2"); import base
L = pd.read_csv("/mnt/project-files/psych-video/analysis/lastpick/lastpicks_full.csv", low_memory=False)
L = L[L.gd15_vs_own.notna()]
x = L.prior_on_champ.clip(upper=60).values.astype(float); y = L.gd15_vs_own.values
pw = lambda n, c, A, b: c + A * (n + 1) ** (-b)
ex = lambda n, c, A, tau: c + A * np.exp(-n / tau)
rng = np.random.default_rng(4); out = {}
p_pw, _ = curve_fit(pw, x, y, p0=[0, -100, 0.5], maxfev=20000)
p_ex, _ = curve_fit(ex, x, y, p0=[-40, -70, 3], maxfev=20000)
def half_pw(p):   # games until half the first-game cost (vs the floor) is gone
    c, A, b = p; return 2 ** (1 / b) - 1
bs_pw, bs_ex = [], []
for _ in range(500):
    i = rng.integers(0, len(x), len(x))
    try:
        q, _ = curve_fit(pw, x[i], y[i], p0=p_pw, maxfev=20000); bs_pw.append([q[1], half_pw(q), q[0]])
        q2, _ = curve_fit(ex, x[i], y[i], p0=p_ex, maxfev=20000); bs_ex.append([q2[1], q2[2] * np.log(2)])
    except Exception: pass
bs_pw, bs_ex = np.array(bs_pw), np.array(bs_ex)
out["power_law_of_practice"] = dict(picks=len(x), floor=round(p_pw[0]), first_game_cost=round(p_pw[1]), b=round(p_pw[2], 2),
    first_game_cost_ci=[round(v) for v in np.percentile(bs_pw[:, 0], [2.5, 97.5])],
    games_to_halve=round(half_pw(p_pw), 1), games_to_halve_ci=[round(v, 1) for v in np.percentile(bs_pw[:, 1], [2.5, 97.5])],
    curve={str(n): round(pw(n, *p_pw) - p_pw[0]) for n in (0, 1, 2, 3, 5, 10, 20, 40)})
out["exponential"] = dict(first_game_cost=round(p_ex[1]), half_life_games=round(p_ex[2] * np.log(2), 1),
    half_life_ci=[round(v, 1) for v in np.percentile(bs_ex[:, 1], [2.5, 97.5])])
out["mean_by_bin"] = L.assign(b=pd.cut(L.prior_on_champ, [-1, 0, 2, 5, 10, 20, 40, 999], labels=["0", "1-2", "3-5", "6-10", "11-20", "21-40", "41+"])) \
    .groupby("b", observed=True).gd15_vs_own.agg(["size", "mean"]).round(0).reset_index().astype({"b": str}).to_dict("records")
# (b) partial pooling of the comfort (10+) vs new (0-2) edge in wins above Elo
W = pd.read_csv("/mnt/project-files/psych-video/analysis/lastpick/lastpicks_full.csv", low_memory=False)
W["wae"] = W.win - W.exp_win
def diff(d):
    a, b_ = d[d.comfort == 1].wae.values, d[d.new == 1].wae.values
    bs = [a[rng.integers(0, len(a), len(a))].mean() - b_[rng.integers(0, len(b_), len(b_))].mean() for _ in range(3000)]
    return a.mean() - b_.mean(), np.std(bs), len(a) + len(b_)
m_all, se_all, n_all = diff(W[W.big == 0]); m_big, se_big, n_big = diff(W[W.big == 1])
tau = 0.02
prior_var = se_all ** 2 + tau ** 2
post_var = 1 / (1 / prior_var + 1 / se_big ** 2); post_m = post_var * (m_all / prior_var + m_big / se_big ** 2)
out["comfort_vs_new_partial_pooling"] = dict(normal_games=dict(picks=n_all, edge=round(100 * m_all, 1), se=round(100 * se_all, 1)),
    game4_5_alone=dict(picks=n_big, edge=round(100 * m_big, 1), se=round(100 * se_big, 1)),
    allowed_difference_sd_pct=100 * tau, game4_5_pooled=round(100 * post_m, 1),
    game4_5_pooled_95=[round(100 * (post_m - 1.96 * np.sqrt(post_var)), 1), round(100 * (post_m + 1.96 * np.sqrt(post_var)), 1)],
    weight_on_game4_5_data_pct=round(100 * (1 / se_big ** 2) / (1 / prior_var + 1 / se_big ** 2)))
# (c) fact checks
P = pd.concat([pd.read_csv(f, dtype=str) for f in glob.glob(base.R + "/players_*.csv")]).drop_duplicates(["GameId", "Link"])
P["t"] = pd.to_datetime(P["DateTime UTC"]); P = P.sort_values("t")
P["Link"] = base.canon(P.Link)
P["prior"] = P.groupby(["Link", "Champion"]).cumcount()
def first_rate(link, since="2023-01-01"):
    d = P[(P.Link.str.lower() == link.lower()) & (P.t >= since)]
    return dict(games=len(d), first_times=int((d.prior == 0).sum()), per100=round(100 * (d.prior == 0).mean(), 1))
out["first_time_rate_since_2023"] = {n: first_rate(l) for n, l in [("knight", "Knight (Zhuo Ding)"), ("Chovy", "Chovy"), ("Faker", "Faker"), ("ShowMaker", "ShowMaker"), ("Caps", "Caps")]}
k = P[(P.Link.str.lower() == "knight (zhuo ding)") & (P.Champion == "Mel")].head(3)
out["knight_first_Mel"] = k[["t", "OverviewPage", "GameId", "PlayerWin"]].astype(str).to_dict("records")
c = P[(P.Link == "Chovy") & (P.Champion == "Cassiopeia")]
out["chovy_cassiopeia_games"] = c[["t", "OverviewPage", "GameId", "PlayerWin"]].astype(str).to_dict("records")
lp = L[(L.player == "Chovy") & (L.champ == "Cassiopeia")]
out["chovy_cassio_lastpick_row"] = lp[["t", "page", "opp_player", "opp_champ", "prior_on_champ", "gd15", "win"]].astype(str).to_dict("records")
json.dump(out, open("m10_pick.json", "w"), indent=1, default=str)
print(json.dumps(out, indent=1, default=str))
