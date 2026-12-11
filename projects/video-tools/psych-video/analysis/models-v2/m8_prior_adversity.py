"""M8 Prior adversity ('whatever does not kill us', Seery, Holman & Silver 2010), built on draft6/already_lost.py.
Question: in a knockout best-of-five, does the team that has ALREADY lost a series at that event do better than Elo
expects, against an opponent that is still unbeaten there?
Bigger sample than draft 6: every best-of-five at Worlds, MSI and domestic playoffs (quarter-finals, semis, finals),
not just finals; Worlds Play-In counts as part of the same Worlds. Then:
 - Bayesian estimate with a sceptical prior (most likely zero, rarely more than 10%): normal-normal update
 - placebo: in regular seasons, do teams coming off a lost series beat Elo next time? (checks that Elo itself
   doesn't over-punish a loss, which would fake this effect)
 - finals only, and 'already lost a GAME' (not a series), as robustness rows."""
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v2"); import base
S = base.series().sort_values("t").reset_index(drop=True)
intl = S.page.str.contains("World Championship|Mid-Season|First Stand", na=False)
S["event"] = np.where(intl, S.page.str.split("/").str[0], np.where(S.page.str.contains("Playoffs", na=False), S.page, None))
rng = np.random.default_rng(21)
rows = []
for ev, g in S[S.event.notna()].groupby("event"):
    g = g.sort_values("t").reset_index(drop=True)
    pages = g.page.unique()
    for i, s in g.iterrows():
        if s.need != 3: continue
        if not ("Playoffs" in s.page or "Main Event" in s.page or "Knockout" in s.page or "Bracket" in s.page or "Mid-Season" in s.page or "World Championship" in s.page):
            continue
        prev = g.iloc[:i]
        def lost_series(tm):
            p = prev[(prev.a == tm) | (prev.b == tm)]
            return int(sum(((r.a == tm) and (r.wa < r.wb)) or ((r.b == tm) and (r.wb < r.wa)) for r in p.itertuples()))
        def lost_game(tm):
            p = prev[(prev.a == tm) | (prev.b == tm)]
            return int(sum((r.wb if r.a == tm else r.wa) for r in p.itertuples()))
        la, lb = lost_series(s.a), lost_series(s.b)
        ga, gb = lost_game(s.a), lost_game(s.b)
        is_last = (i == len(g) - 1)
        rows.append(dict(event=ev, page=s.page, t=s.t, a=s.a, b=s.b, la=la, lb=lb, ga=ga, gb=gb,
                         pa=s.pa_series, wa=int(s.wa == 3), final=bool(s.final or is_last), played_a=len(prev[(prev.a == s.a) | (prev.b == s.a)]),
                         played_b=len(prev[(prev.a == s.b) | (prev.b == s.b)])))
K = pd.DataFrame(rows)
def view(d, col_a, col_b):
    """rows where exactly one side has col > 0, seen from that side"""
    x = d[(d[col_a] > 0) != (d[col_b] > 0)].copy()
    sa = x[col_a] > 0
    x["won"] = np.where(sa, x.wa, 1 - x.wa); x["exp"] = np.where(sa, x.pa, 1 - x.pa)
    x["team"] = np.where(sa, x.a, x.b); x["opp"] = np.where(sa, x.b, x.a)
    return x
def summarise(x, prior_sd=0.05):
    v = (x.won - x.exp).values; n = len(v)
    if n == 0: return dict(series=0)
    bs = [v[rng.integers(0, n, n)].mean() for _ in range(4000)]
    se = np.std(bs); m = v.mean()
    post_var = 1 / (1 / prior_sd ** 2 + 1 / se ** 2); post_m = post_var * (m / se ** 2)
    from math import erf, sqrt
    p_pos = 0.5 * (1 + erf(post_m / sqrt(2 * post_var)))
    return dict(series=n, won=int(x.won.sum()), expected=round(x.exp.sum(), 1), won_pct=round(100 * x.won.mean(), 1),
                expected_pct=round(100 * x.exp.mean(), 1), above_per100=round(100 * m, 1),
                ci95=[round(100 * q, 1) for q in np.percentile(bs, [2.5, 97.5])],
                bayes_prior=f"normal(0, {int(prior_sd*100)}%)", bayes_estimate=round(100 * post_m, 1),
                bayes_95=[round(100 * (post_m - 1.96 * np.sqrt(post_var)), 1), round(100 * (post_m + 1.96 * np.sqrt(post_var)), 1)],
                chance_effect_above_zero_pct=round(100 * p_pos))
out = {}
X = view(K, "la", "lb")
out["all_knockout_bo5_already_lost_a_series"] = summarise(X)
out["finals_only"] = summarise(X[X.final])
out["international_only"] = summarise(X[X.event.str.contains("World|Mid-Season")])
out["domestic_playoffs_only"] = summarise(X[~X.event.str.contains("World|Mid-Season")])
Xg = view(K, "ga", "gb")
out["already_lost_a_GAME_not_series"] = summarise(Xg)
# fatigue / match practice: the already-lost side usually played more series at the event
out["already_lost_side_played_more_series_pct"] = round(100 * float(np.mean(np.where(X.la > 0, X.played_a > X.played_b, X.played_b > X.played_a))), 0)
# placebo: regular season best-of-threes/fives, the series right after a lost series vs right after a won series
R = S[S.page.str.contains("Season", na=False) & ~S.page.str.contains("Playoffs|World|Mid-Season", na=False) & (S.need >= 2)].copy()
last = {}; pl = []
for s in R.itertuples():
    for tm, won, p in ((s.a, int(s.wa > s.wb), s.pa_series), (s.b, int(s.wb > s.wa), 1 - s.pa_series)):
        if tm in last and (s.t - last[tm][1]).days < 21:
            pl.append(dict(after_loss=1 - last[tm][0], won=won, exp=p))
        last[tm] = (won, s.t)
PL = pd.DataFrame(pl)
out["placebo_regular_season"] = {k: dict(series=len(d), above_per100=round(100 * (d.won - d.exp).mean(), 1))
                                 for k, d in (("after_a_lost_series", PL[PL.after_loss == 1]), ("after_a_won_series", PL[PL.after_loss == 0]))}
X.sort_values("t")[["t", "page", "team", "opp", "won", "exp", "final"]].assign(exp=lambda d: d.exp.round(3)).to_csv("prior_adversity_series.csv", index=False)
out["worlds_2026_final_check"] = X[X.page.str.contains("2026 Season World") & X.final][["team", "opp", "won", "exp"]].round(3).to_dict("records")
json.dump(out, open("m8_prior_adversity.json", "w"), indent=1, default=str)
print(json.dumps(out, indent=1, default=str))
