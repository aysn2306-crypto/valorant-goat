"""Mind-games quick tests (2 Dec 2026). Same games + Elo as models-v2 (base.py).
Expected win = Elo chance + the average blue-side edge (fitted here), so "above" means above what team strength + side predict."""
import sys, glob, json, numpy as np, pandas as pd
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v2"); import base
R = base.R
G = base.games().copy()
G["lp"] = np.log(G.e1 / (1 - G.e1))
# blue edge: logistic fit of y1 ~ lp + const  (Team1 = blue on Leaguepedia)
X = np.c_[np.ones(len(G)), G.lp.values]; yv = G.y1.values.astype(float); beta = np.zeros(2)
for _ in range(25):
    pr = 1 / (1 + np.exp(-X @ beta)); Wt = pr * (1 - pr)
    beta += np.linalg.solve(X.T @ (X * Wt[:, None]), X.T @ (yv - pr))
b0, b1 = beta
G["p_blue_adj"] = 1 / (1 + np.exp(-(b0 + b1 * G.lp)))   # blue team's expected win incl. side
out = {"blue_edge_logit": round(b0, 3), "blue_win_pct_all": round(100 * G.y1.mean(), 1)}
def ci(x, p):
    x, p = np.asarray(x, float), np.asarray(p, float); n = len(x)
    d = 100 * (x.mean() - p.mean()); se = 100 * np.sqrt((p * (1 - p)).sum()) / n
    return dict(n=int(n), actual=round(100 * x.mean(), 1), expected=round(100 * p.mean(), 1), above=round(d, 1), ci=[round(d - 1.96 * se, 1), round(d + 1.96 * se, 1)])

# ---------- 1. side choice by the loser of the previous game (games 2+, 2017-2025; 2026 uses First Selection) ----------
G = G.sort_values("t"); G["prevwin"] = G.groupby("MatchId").WinTeam.shift(1)
S = G[(G.n >= 2) & G.prevwin.notna() & (G.year.between(2017, 2025)) & (G.intl | G.playoff)].copy()
S["chooser_blue"] = S.Team2 == S.prevwin            # loser of last game is on blue = chose blue
S["ch_win"] = np.where(S.chooser_blue, S.y1, 1 - S.y1)
S["ch_exp"] = np.where(S.chooser_blue, S.p_blue_adj, 1 - S.p_blue_adj)
S["ch_exp_noside"] = np.where(S.chooser_blue, S.e1, 1 - S.e1)
side = {"games": len(S), "chose_blue_pct": round(100 * S.chooser_blue.mean(), 1),
        "by_year_chose_blue_pct": {int(y): round(100 * g.chooser_blue.mean(), 1) for y, g in S.groupby("year")},
        "chooser_vs_strength_only": ci(S.ch_win, S.ch_exp_noside),
        "chooser_vs_strength_plus_avg_side": ci(S.ch_win, S.ch_exp),
        "chose_blue": ci(S[S.chooser_blue].ch_win, S[S.chooser_blue].ch_exp),
        "chose_red": ci(S[~S.chooser_blue].ch_win, S[~S.chooser_blue].ch_exp)}
# game 1 blue win (side not chosen by loser) vs game 2+ blue
side["blue_win_game1_pct"] = round(100 * G[(G.n == 1) & G.year.between(2017, 2025) & (G.intl | G.playoff)].y1.mean(), 1)
out["side_choice"] = side

# ---------- 2. surprise picks: champion nobody played in our leagues in the previous 60 days ----------
P = pd.concat([pd.read_csv(f, dtype=str) for f in glob.glob(R + "/picks_*.csv")]).drop_duplicates("GameId")
P = P.merge(G[["GameId", "t", "y1", "e1", "p_blue_adj", "intl", "playoff", "final", "n", "year"]], on="GameId")
rows = []
for side_, pre in (("blue", "Team1"), ("red", "Team2")):
    for k in range(1, 6):
        rows.append(pd.DataFrame({"GameId": P.GameId, "t": P.t, "champ": P[f"{pre}Pick{k}"], "slot": k, "side": side_,
                                  "win": np.where(side_ == "blue", P.y1, 1 - P.y1),
                                  "exp": np.where(side_ == "blue", P.p_blue_adj, 1 - P.p_blue_adj),
                                  "big": P.intl | P.playoff, "final": P.final, "year": P.year,
                                  "roles": P[f"{pre}PicksByRoleOrder"]}))
K = pd.concat(rows).dropna(subset=["champ"]).sort_values("t").reset_index(drop=True)
K["champ"] = K.champ.str.strip()
# role of each pick
def role_of(r):
    lst = [c.strip() for c in str(r.roles).split(",")]
    return ["Top", "Jungle", "Mid", "Bot", "Support"][lst.index(r.champ)] if r.champ in lst and len(lst) == 5 else None
K["role"] = K.apply(role_of, axis=1)
last = {}; gap = []; roles_seen = {}; flex = []
from collections import defaultdict, deque
hist = defaultdict(deque)   # champ -> deque of (t, role)
for r in K.itertuples():
    h = hist[r.champ]
    while h and (r.t - h[0][0]).days > 90: h.popleft()
    in60 = sum(1 for x in h if (r.t - x[0]).days <= 60)
    gap.append(in60); flex.append(len({x[1] for x in h if x[1]}) >= 2)
    h.append((r.t, r.role))
K["prior60"] = gap; K["flex"] = flex
K = K[K.t >= "2017-03-01"]
# one row per team-game: did the team have any surprise pick
TG = K.groupby(["GameId", "side"]).agg(win=("win", "first"), exp=("exp", "first"), big=("big", "first"), final=("final", "first"),
                                        surprise=("prior60", lambda s: (s == 0).any()),
                                        flex_early=("flex", lambda s: s.iloc[:3].any()), year=("year", "first")).reset_index()
sp = {"definition": "a champion with 0 picks in LCK/LPL/LEC/LCS/MSI/Worlds in the previous 60 days",
      "team_games_with_surprise_all": ci(TG[TG.surprise].win, TG[TG.surprise].exp),
      "team_games_with_surprise_playoffs_intl": ci(TG[TG.surprise & TG.big].win, TG[TG.surprise & TG.big].exp),
      "team_games_with_surprise_regular": ci(TG[TG.surprise & ~TG.big].win, TG[TG.surprise & ~TG.big].exp),
      "surprise_rate_pct_regular": round(100 * TG[~TG.big].surprise.mean(), 2), "surprise_rate_pct_big": round(100 * TG[TG.big].surprise.mean(), 2)}
# list the surprise picks in finals/intl knockout for examples
ex = K[(K.prior60 == 0) & K.big].copy()
ex["exp"] = ex.exp.round(2)
ex[["t", "GameId", "side", "champ", "role", "slot", "win", "exp"]].to_csv("/mnt/project-files/psych-video/research/mind-games/surprise_picks_big_games.csv", index=False)
out["surprise_picks"] = sp
out["flex_in_first_three_picks"] = {"definition": "one of the team's first 3 picks was played in 2+ roles in the previous 90 days",
                                     "all": ci(TG[TG.flex_early].win, TG[TG.flex_early].exp),
                                     "none": ci(TG[~TG.flex_early].win, TG[~TG.flex_early].exp)}

# ---------- 3. home crowd at Worlds ----------
HOST = {2015: "EU", 2016: "NA", 2017: "CN", 2018: "KR", 2019: "EU", 2020: "CN", 2022: "NA", 2023: "KR", 2024: "EU", 2025: "CN", 2026: "NA"}
lg = G.OverviewPage.str.split("/").str[0].map({"LPL": "CN", "LCK": "KR", "Champions": "KR", "LEC": "EU", "EU LCS": "EU", "LCS": "NA", "NA LCS": "NA"})
dom = pd.concat([pd.DataFrame({"team": G.Team1, "r": lg}), pd.DataFrame({"team": G.Team2, "r": lg})]).dropna()
REG = dom.groupby("team").r.agg(lambda s: s.value_counts().index[0]).to_dict()
W = G[G.OverviewPage.str.contains("Season World Championship") & G.year.isin(HOST.keys())].copy()
recs = []
for r in W.itertuples():
    for tm, win, exp in ((r.Team1, r.y1, r.p_blue_adj), (r.Team2, 1 - r.y1, 1 - r.p_blue_adj)):
        recs.append(dict(year=r.year, team=tm, reg=REG.get(tm), home=REG.get(tm) == HOST[r.year], win=win, exp=exp,
                         ko="Main Event" in r.OverviewPage and r.need == 3))
H = pd.DataFrame(recs); H = H[H.reg.notna()]
home = {"hosts_used": HOST, "home_all_games": ci(H[H.home].win, H[H.home].exp), "away_same_regions": ci(H[~H.home].win, H[~H.home].exp),
        "home_bo5_knockouts": ci(H[H.home & H.ko].win, H[H.home & H.ko].exp),
        "by_year_home": {int(y): ci(g.win, g.exp) for y, g in H[H.home].groupby("year")}}
out["home_crowd_worlds"] = home

# ---------- 4. verify trash-talk series results ----------
SS = base.series()
def find(a, b, page):
    x = SS[SS.page.str.contains(page) & (((SS.a == a) & (SS.b == b)) | ((SS.a == b) & (SS.b == a)))]
    return [dict(page=r.page, a=r.a, wa=r.wa, b=r.b, wb=r.wb, a_pre_series_pct=round(100 * r.pa_series, 1)) for r in x.itertuples()]
out["verify"] = {"msi2016_skt_clg": find("SK Telecom T1", "Counter Logic Gaming", "2016 Mid-Season"),
                 "worlds2019_fpx_g2": find("FunPlus Phoenix", "G2 Esports", "2019 Season World"),
                 "tsm_worlds2020": [dict(page=r.OverviewPage, t1=r.Team1, t2=r.Team2, win=r.WinTeam) for r in G[(G.year == 2020) & G.OverviewPage.str.contains("World") & ((G.Team1 == "TSM") | (G.Team2 == "TSM"))].itertuples()]}
json.dump(out, open("/mnt/project-files/psych-video/research/mind-games/mg_tests.json", "w"), indent=1, default=str)
print(json.dumps(out, indent=1, default=str)[:6000])
