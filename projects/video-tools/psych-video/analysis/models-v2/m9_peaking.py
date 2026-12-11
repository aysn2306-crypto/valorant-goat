"""M9 Peaking at the right time, with the region effect taken out.
Elo only learns how strong a region is from international games, so a whole region can beat Elo at Worlds (if its
teams were under-rated). Fair measure: each team's Worlds result above Elo MINUS the average of the OTHER teams from
the same league at that same Worlds (leave-one-out, so T1 can't lift its own yardstick). Per org and per year, with
95% ranges (bootstrap over games), plus the regular-season number on the same scale. Then: is 'peaking at Worlds'
stable for an org from one year to the next (year-to-year correlation over every org with 2+ Worlds)?"""
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v2"); import base
G = base.games()
rows = []
for r in G.itertuples():
    pg = str(r.OverviewPage)
    st = "Worlds" if "World Championship" in pg else "MSI" if "Mid-Season" in pg else ("Playoffs" if "Playoffs" in pg else "Season")
    for tm, y, p in ((r.Team1, r.y1, r.e1), (r.Team2, 1 - r.y1, 1 - r.e1)):
        rows.append(dict(team=tm, year=r.year, stage=st, won=y, exp=p, page=pg, gid=r.GameId))
D = pd.DataFrame(rows); D["res"] = D.won - D.exp
LG = {"LCK": "LCK", "Champions": "LCK", "LPL": "LPL", "LEC": "LEC", "EU LCS": "LEC", "LCS": "LCS", "NA LCS": "LCS"}
home = {}
for r in D[D.stage.isin(["Season", "Playoffs"])].itertuples():
    k = LG.get(r.page.split("/")[0])
    if k: home.setdefault((r.team, r.year), k)
D["lg"] = [home.get((t, y)) for t, y in zip(D.team, D.year)]
ORG = {"T1": ["T1", "SK Telecom T1"], "Gen.G": ["Gen.G", "Samsung Galaxy", "KSV Esports"], "BLG": ["Bilibili Gaming"],
       "DRX": ["DRX", "DragonX", "Kingzone DragonX"], "Hanwha": ["Hanwha Life Esports"], "KT": ["KT Rolster"],
       "JDG": ["JD Gaming"], "G2": ["G2 Esports"], "Dplus/DWG": ["DAMWON Gaming", "DWG KIA", "Dplus KIA", "Dplus Kia"]}
D["org"] = None
for o, names in ORG.items(): D.loc[D.team.isin(names), "org"] = o
W = D[D.stage == "Worlds"].copy()
# leave-one-out league mean per (league, year), excluding the team's own games
sums = W.groupby(["lg", "year"]).res.agg(["sum", "count"])
own = W.groupby(["team", "lg", "year"]).res.agg(["sum", "count"]).rename(columns={"sum": "osum", "count": "ocnt"})
W = W.join(sums, on=["lg", "year"]).join(own, on=["team", "lg", "year"])
W["loo"] = (W["sum"] - W["osum"]) / (W["count"] - W["ocnt"]).replace(0, np.nan)
W["res_adj"] = W.res - W.loo
rng = np.random.default_rng(9)
def ci(v):
    v = v[~np.isnan(v)]
    if len(v) < 5: return None
    b = [v[rng.integers(0, len(v), len(v))].mean() for _ in range(3000)]
    return [round(100 * x, 1) for x in np.percentile(b, [2.5, 97.5])]
out = {}
for o in ORG:
    w = W[W.org == o]; s = D[(D.org == o) & (D.stage == "Season")]
    if w.empty: continue
    per_year = {}
    for y, g in w.groupby("year"):
        per_year[int(y)] = dict(games=len(g), raw=round(100 * g.res.mean(), 1), vs_other_same_league_teams=None if g.res_adj.isna().all() else round(100 * g.res_adj.mean(), 1))
    out[o] = dict(season_games=len(s), season_per100=round(100 * s.res.mean(), 1), season_ci=ci(s.res.values),
                  worlds_games=len(w), worlds_raw_per100=round(100 * w.res.mean(), 1), worlds_raw_ci=ci(w.res.values),
                  worlds_vs_league_mates_per100=round(100 * w.res_adj.mean(), 1), worlds_vs_league_mates_ci=ci(w.res_adj.values),
                  per_year=per_year)
# region effect itself: each league's average Worlds result above Elo
out["league_average_at_worlds_per100"] = {k: dict(games=int(v["count"]), per100=round(100 * v["sum"] / v["count"], 1))
                                          for k, v in W.groupby("lg").res.agg(["sum", "count"]).iterrows()}
# stability: org-year Worlds adjusted result vs the same org's next Worlds
oy = W[W.res_adj.notna()].groupby(["team", "year"]).agg(r=("res_adj", "mean"), n=("res_adj", "size")).reset_index()
oy = oy[oy.n >= 8]
pairs = []
for tm, g in oy.groupby("team"):
    g = g.sort_values("year")
    for a, b in zip(g.itertuples(), g.iloc[1:].itertuples()):
        if b.year - a.year == 1: pairs.append((a.r, b.r))
pairs = np.array(pairs)
out["worlds_peaking_year_to_next_year_r"] = dict(pairs=len(pairs), r=round(float(np.corrcoef(pairs[:, 0], pairs[:, 1])[0, 1]), 2))
json.dump(out, open("m9_peaking.json", "w"), indent=1, default=str)
print(json.dumps(out, indent=1, default=str))
