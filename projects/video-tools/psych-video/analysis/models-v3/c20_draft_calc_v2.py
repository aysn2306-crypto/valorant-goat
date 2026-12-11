"""C20 (ay 3 Dec 05:25): can a better draft calculator beat the coin flip? c14's draft-only model (champion form + lane
matchups) did no better than 'blue side wins'. Here we add, all from PAST games only:
  synergy  = how each pair of champions on the same team has done together (all 10 pairs, above Elo, 365-day fade, shrunk);
  scaling  = each champion's long-game minus short-game result (c18 method, from 2017-2024 games only, so no leak);
  comfort  = how many earlier stage games each player has on the champion he's playing (log, team average);
Fit 2018-2024, tested on the 3,867 unseen 2025-26 games, same as c14. 'Champions only' is a real draft calculator;
'+ comfort' also knows who is playing them."""
import sys, glob, json, itertools, numpy as np, pandas as pd
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v2"); import base, n0_playergames as n0
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import log_loss, roc_auc_score
G = base.games()
P = pd.concat([pd.read_csv(f, dtype=str) for f in glob.glob(base.R + "/picks_*.csv")]).drop_duplicates("GameId")
P = P.merge(G[["GameId", "t", "y1", "e1", "year", "MatchId", "n", "len"]], on="GameId").sort_values("t").reset_index(drop=True)
RO = ["Top", "Jungle", "Mid", "Bot", "Support"]
def roles(s):
    l = [c.strip() for c in str(s).split(",")]; return l if len(l) == 5 else None
P["b"] = P.Team1PicksByRoleOrder.map(roles); P["r"] = P.Team2PicksByRoleOrder.map(roles); P = P[P.b.notna() & P.r.notna()].reset_index(drop=True)
LN2 = np.log(2); form, mu, syn = {}, {}, {}
def get(d, k, t, hl):
    if k not in d: return 0.0, 0.0
    s, c, t0 = d[k]; f = np.exp(-LN2 * (t - t0).days / hl); return s * f, c * f
def add(d, k, t, hl, x):
    s, c = get(d, k, t, hl); d[k] = (s + x, c + 1, t)
xc, xm, xs = [], [], []
for g in P.itertuples():
    cf = sum(s / (c + 15) for s, c in (get(form, (RO[i], g.b[i]), g.t, 180) for i in range(5)))
    cr = sum(s / (c + 15) for s, c in (get(form, (RO[i], g.r[i]), g.t, 180) for i in range(5)))
    mm = sum(s / (c + 8) for s, c in (get(mu, (RO[i], g.b[i], g.r[i]), g.t, 365) for i in range(5)))
    sb = sum(s / (c + 10) for s, c in (get(syn, tuple(sorted(p)), g.t, 365) for p in itertools.combinations(g.b, 2)))
    sr = sum(s / (c + 10) for s, c in (get(syn, tuple(sorted(p)), g.t, 365) for p in itertools.combinations(g.r, 2)))
    xc.append(cf - cr); xm.append(mm); xs.append(sb - sr)
    res = g.y1 - g.e1
    for i in range(5):
        add(form, (RO[i], g.b[i]), g.t, 180, res); add(form, (RO[i], g.r[i]), g.t, 180, -res)
        add(mu, (RO[i], g.b[i], g.r[i]), g.t, 365, res); add(mu, (RO[i], g.r[i], g.b[i]), g.t, 365, -res)
    for p in itertools.combinations(g.b, 2): add(syn, tuple(sorted(p)), g.t, 365, res)
    for p in itertools.combinations(g.r, 2): add(syn, tuple(sorted(p)), g.t, 365, -res)
P["xc"], P["xm"], P["xs"] = xc, xm, xs; P["elo"] = np.log(P.e1 / (1 - P.e1))
# scaling scores from 2017-2024 only (c18 method)
Q = n0.load(); Q = Q[(Q.year >= 2017) & (Q.year <= 2024) & Q.gamelength.notna()].copy(); Q["mins"] = Q.gamelength / 60; Q["res"] = Q.win - Q.exp
sc = {}
for (ro, ch), d in Q.groupby(["Role", "Champion"]):
    lo, hi = d[d.mins < 28], d[d.mins >= 35]
    if len(lo) < 30 or len(hi) < 30: continue
    h = len(lo) * len(hi) / (len(lo) + len(hi)); sc[(ro, ch)] = (hi.res.mean() - lo.res.mean()) * h / (h + 40)
P["xsc"] = [sum(sc.get((RO[i], g.b[i]), 0) for i in range(5)) - sum(sc.get((RO[i], g.r[i]), 0) for i in range(5)) for g in P.itertuples()]
# player comfort per team-game (prior stage games on the champion, before this game)
N = n0.load(); N["lc"] = np.log1p(N.prior_champ)
cm = N.groupby(["GameId", "Team"]).lc.mean()
P["xcomf"] = [cm.get((g.GameId, g.Team1), np.nan) - cm.get((g.GameId, g.Team2), np.nan) for g in P.itertuples()]
P = P.dropna(subset=["xcomf"])
tr, te = P[(P.year >= 2018) & (P.year <= 2024)], P[P.year >= 2025]
SP = {"blue_side_only": [], "c14_champions_form_matchups": ["xc", "xm"], "champions_only_v2 (form, matchups, synergy, scaling)": ["xc", "xm", "xs", "xsc"],
      "champions_v2_plus_player_comfort": ["xc", "xm", "xs", "xsc", "xcomf"], "player_comfort_only": ["xcomf"], "elo_only": ["elo"],
      "elo_plus_everything": ["elo", "xc", "xm", "xs", "xsc", "xcomf"]}
res = {"train_games": int(len(tr)), "test_games": int(len(te))}; preds = {}
y = te.y1.values
for k, cols in SP.items():
    if cols:
        m = LogisticRegression(C=1.0, max_iter=5000).fit(tr[cols], tr.y1); p = m.predict_proba(te[cols])[:, 1]
        res[k] = dict(coef=dict(zip(cols, np.round(m.coef_[0], 3))))
    else: p = np.full(len(te), tr.y1.mean()); res[k] = {}
    preds[k] = p
    res[k].update(accuracy=round(100 * float(((p > .5) == y).mean()), 1), log_loss=round(log_loss(y, p), 4), auc=round(roc_auc_score(y, p), 3) if cols else None)
rng = np.random.default_rng(20); ll = lambda yy, pp: -np.mean(yy * np.log(pp) + (1 - yy) * np.log(1 - pp))
def gain(a, b):
    bs = []
    for _ in range(1000):
        i = rng.integers(0, len(y), len(y)); bs.append(ll(y[i], preds[a][i]) - ll(y[i], preds[b][i]))
    return dict(gain=round(float(np.mean(bs)), 4), ci=[round(float(np.percentile(bs, q)), 4) for q in (2.5, 97.5)])
res["gain_champions_v2_over_blue_side"] = gain("blue_side_only", "champions_only_v2 (form, matchups, synergy, scaling)")
res["gain_comfort_over_champions_v2"] = gain("champions_only_v2 (form, matchups, synergy, scaling)", "champions_v2_plus_player_comfort")
res["gain_everything_over_elo"] = gain("elo_only", "elo_plus_everything")
pc = preds["champions_only_v2 (form, matchups, synergy, scaling)"]
res["champions_v2_share_of_drafts_over_60_or_under_40"] = round(100 * float(((pc > .6) | (pc < .4)).mean()), 1)
json.dump(res, open("c20_draft_calc_v2.json", "w"), indent=1, default=str)
print(json.dumps(res, indent=1, default=str))
