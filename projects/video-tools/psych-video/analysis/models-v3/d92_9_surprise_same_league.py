"""D92-9 (ay G17): surprise pick = nobody had played the champion in the SAME league in the last 60 days.
Domestic games: same league only (LCK, LPL, LEC incl. EU LCS, LCS incl. NA LCS). Worlds/MSI games: the picking team's home
league plus that event so far (a champion played at the event already isn't a surprise). Everything else as c12:
expected win = Elo + the average blue-side edge, March 2017 to Nov 2026; 30/60/90-day windows as a check."""
import sys, glob, json, numpy as np, pandas as pd
from collections import defaultdict, deque
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v2"); import base
G = base.games().copy()
G["lp"] = np.log(G.e1 / (1 - G.e1))
X = np.c_[np.ones(len(G)), G.lp.values]; yv = G.y1.values.astype(float); beta = np.zeros(2)
for _ in range(25):
    pr = 1 / (1 + np.exp(-X @ beta)); Wt = pr * (1 - pr); beta += np.linalg.solve(X.T @ (X * Wt[:, None]), X.T @ (yv - pr))
G["p_blue_adj"] = 1 / (1 + np.exp(-(beta[0] + beta[1] * G.lp)))
LG = {"LCK": "LCK", "Champions": "LCK", "LPL": "LPL", "LEC": "LEC", "EU LCS": "LEC", "LCS": "LCS", "NA LCS": "LCS"}
G["dom"] = G.OverviewPage.str.split("/").str[0].map(LG)
home = pd.concat([G[["Team1", "dom"]].rename(columns={"Team1": "team"}), G[["Team2", "dom"]].rename(columns={"Team2": "team"})]).dropna().groupby("team").dom.agg(lambda x: x.value_counts().index[0])
def ci(x, p):
    x, p = np.asarray(x, float), np.asarray(p, float); n = len(x)
    d = 100 * (x.mean() - p.mean()); se = 100 * np.sqrt((p * (1 - p)).sum()) / n
    return dict(n=int(n), won=int(x.sum()), expected_wins=round(p.sum(), 1), actual=round(100 * x.mean(), 1), expected=round(100 * p.mean(), 1), above=round(d, 1), ci=[round(d - 1.96 * se, 1), round(d + 1.96 * se, 1)])
P = pd.concat([pd.read_csv(f, dtype=str) for f in glob.glob(base.R + "/picks_*.csv")]).drop_duplicates("GameId")
P = P.merge(G[["GameId", "t", "y1", "p_blue_adj", "intl", "playoff", "year", "Team1", "Team2", "dom", "OverviewPage"]].rename(columns={"Team1": "T1", "Team2": "T2", "OverviewPage": "OPage"}), on="GameId")
# FIX (3 Dec audit): the picks table's Team1 is NOT always the games table's Team1 (blue side): 7% of games differ.
# Map each pick side to its own team and take that team's result and Elo chance (c12 assumed they matched).
P["same"] = P.Team1 == P.T1
rows = []
for pre in ("Team1", "Team2"):
    isblue = P.same if pre == "Team1" else ~P.same
    for k in range(1, 6):
        rows.append(pd.DataFrame({"GameId": P.GameId, "t": P.t, "champ": P[f"{pre}Pick{k}"], "side": pre, "team": P[pre], "dom": P.dom, "page": P.OPage,
                                  "win": np.where(isblue, P.y1, 1 - P.y1), "exp": np.where(isblue, P.p_blue_adj, 1 - P.p_blue_adj),
                                  "big": P.intl | P.playoff, "intl": P.intl, "year": P.year, "slot": k}))
K = pd.concat(rows).dropna(subset=["champ"]).sort_values("t").reset_index(drop=True); K["champ"] = K.champ.str.strip()
K["scope"] = np.where(K.intl, K.page, K.dom); K["home"] = K.team.map(home)
hist = defaultdict(deque); c = {30: [], 60: [], 90: []}
def recent(key, t):
    h = hist[key]
    while h and (t - h[0]).days > 90: h.popleft()
    return [(t - x).days for x in h]
pend = []
hist_any = defaultdict(deque); any60 = []; any30 = []; any90 = []
for r in K.itertuples():
    ha = hist_any[r.champ]
    while ha and (r.t - ha[0]).days > 90: ha.popleft()
    da = [(r.t - x).days for x in ha]
    any30.append(sum(x <= 30 for x in da)); any60.append(sum(x <= 60 for x in da)); any90.append(len(da)); ha.append(r.t)
    keys = [(r.page, r.champ), (r.home, r.champ)] if r.intl else [(r.dom, r.champ)]
    d = sum((recent(k, r.t) for k in keys), [])
    for w in c: c[w].append(sum(x <= w for x in d))
    hist[(r.scope, r.champ)].append(r.t)
for w in c: K[f"p{w}"] = c[w]
K["pany60"] = any60; K["pany30"] = any30; K["pany90"] = any90
K = K[(K.t >= "2017-03-01") & K.scope.notna()]
out = {"definition": "0 picks of that champion in the same league in the previous 60 days (Worlds/MSI: the team's home league plus the event so far), March 2017 to Nov 2026",
       "all_picks": int(len(K)), "surprise_picks_all": int((K.p60 == 0).sum()), "surprise_picks_big_games": int(((K.p60 == 0) & K.big).sum()),
       "surprise_picks_regular_season": int(((K.p60 == 0) & ~K.big).sum()), "surprise_picks_at_worlds_msi": int(((K.p60 == 0) & K.intl).sum())}
for w in (30, 60, 90):
    TG = K.groupby(["GameId", "side"]).agg(win=("win", "first"), exp=("exp", "first"), big=("big", "first"), intl=("intl", "first"), s=(f"p{w}", lambda s: (s == 0).any())).reset_index()
    out[f"window_{w}_days"] = dict(big=ci(TG[TG.s & TG.big].win, TG[TG.s & TG.big].exp), regular=ci(TG[TG.s & ~TG.big].win, TG[TG.s & ~TG.big].exp),
                                   worlds_msi=ci(TG[TG.s & TG.intl].win, TG[TG.s & TG.intl].exp))
TG = K.groupby(["GameId", "side"]).agg(win=("win", "first"), exp=("exp", "first"), big=("big", "first"), s=("pany60", lambda s: (s == 0).any())).reset_index()
out["old_rule_any_league_60_days_with_team_fix"] = dict(surprise_picks=int((K.pany60 == 0).sum()), big=ci(TG[TG.s & TG.big].win, TG[TG.s & TG.big].exp), regular=ci(TG[TG.s & ~TG.big].win, TG[TG.s & ~TG.big].exp))
for w in (30, 90):
    TG = K.groupby(["GameId", "side"]).agg(win=("win", "first"), exp=("exp", "first"), big=("big", "first"), s=(f"pany{w}", lambda s: (s == 0).any())).reset_index()
    out[f"old_rule_any_league_{w}_days_with_team_fix"] = dict(surprise_picks=int((K[f"pany{w}"] == 0).sum()), big=ci(TG[TG.s & TG.big].win, TG[TG.s & TG.big].exp), regular=ci(TG[TG.s & ~TG.big].win, TG[TG.s & ~TG.big].exp))
kb = K[(K.champ == "Blitzcrank") & (K.t.dt.year == 2026) & K.page.str.contains("LCK/2026 Season/Season Playoffs")]
out["keria_blitzcrank_check"] = kb[["t", "team", "p30", "p60", "p90"]].astype(str).to_dict("records")
print(json.dumps(out, indent=1))
json.dump(out, open("/mnt/project-files/psych-video/analysis/models-v3/d92_9_surprise_same_league.json", "w"), indent=1)
