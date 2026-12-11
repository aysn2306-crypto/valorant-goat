"""D92-11 (ay G8, line R4): home crowd per region, as counts. For every Worlds/MSI hosted in a major region, the host
region's teams: games, wins, Elo-expected wins. Plus each region's away record (Worlds/MSI held elsewhere). Hosts as c6
(Leaguepedia Tournaments table; Worlds 2024 taken as Europe). Region = the team's domestic league that year (nearest year
if it had none, e.g. LTA 2025); Champions = LCK, EU LCS = LEC, NA LCS/LTA = LCS. Expected = shared Elo game chance (e1)."""
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v2"); import base
G = base.games()
host = {("World", 2014): "LCK", ("World", 2015): "LEC", ("World", 2016): "LCS", ("World", 2017): "LPL", ("World", 2018): "LCK", ("World", 2019): "LEC", ("World", 2020): "LPL",
        ("World", 2022): "LCS", ("World", 2023): "LCK", ("World", 2024): "LEC", ("World", 2025): "LPL", ("World", 2026): "LCS",
        ("Mid", 2015): "LCS", ("Mid", 2016): "LPL", ("Mid", 2018): "LEC", ("Mid", 2022): "LCK", ("Mid", 2023): "LEC", ("Mid", 2024): "LPL", ("Mid", 2025): "LCS", ("Mid", 2026): "LCK"}
LG = {"LCK": "LCK", "Champions": "LCK", "LPL": "LPL", "LEC": "LEC", "EU LCS": "LEC", "LCS": "LCS", "NA LCS": "LCS", "LTA North": "LCS", "LTA": "LCS"}
T = pd.concat([pd.DataFrame(dict(GameId=G.GameId, Team=G.Team1, win=G.y1, exp=G.e1, intl=G.intl, page=G.OverviewPage, year=G.year)),
               pd.DataFrame(dict(GameId=G.GameId, Team=G.Team2, win=1 - G.y1, exp=1 - G.e1, intl=G.intl, page=G.OverviewPage, year=G.year))])
T["lg"] = T.page.str.split("/").str[0].map(LG)
dom = T[~T.intl & T.lg.notna()].groupby(["Team", "year"]).lg.agg(lambda x: x.value_counts().index[0]).reset_index()
def region(team, y):
    d = dom[dom.Team == team]
    if not len(d): return None
    return d.iloc[(d.year - y).abs().argsort().iloc[0]].lg
I = T[T.intl & T.page.str.contains("World Championship|Mid-Season Invitational")].copy()
I["kind"] = np.where(I.page.str.contains("World Championship"), "World", "Mid")
cache = {}
I["region"] = [cache.setdefault((t, y), region(t, y)) for t, y in zip(I.Team, I.year)]
I["host"] = [host.get((k, y)) for k, y in zip(I.kind, I.year)]
I = I[I.region.isin(["LCK", "LPL", "LEC", "LCS"])]
I["where"] = np.where(I.host.isna(), "neutral (no major-region host)", np.where(I.region == I.host, "home", "away"))
def s(d):
    se = np.sqrt((d.exp * (1 - d.exp)).sum())
    return dict(games=len(d), won=int(d.win.sum()), elo_expected=round(d.exp.sum(), 1), above_wins=round(d.win.sum() - d.exp.sum(), 1),
                above_pct=round(100 * (d.win.mean() - d.exp.mean()), 1), range_pct=[round(100 * (d.win.mean() - d.exp.mean()) - 196 * se / len(d), 1), round(100 * (d.win.mean() - d.exp.mean()) + 196 * se / len(d), 1)])
rows = []
for r in ["LCK", "LPL", "LEC", "LCS"]:
    for w in ["home", "away", "neutral (no major-region host)"]:
        d = I[(I.region == r) & (I["where"] == w)]
        if len(d): rows.append(dict(region=r, where=w, **s(d)))
R = pd.DataFrame(rows); print(R.to_string(index=False))
ev = I[I["where"] == "home"].groupby(["kind", "year", "host"]).apply(lambda d: pd.Series(s(d)), include_groups=False).reset_index()
ev["kind"] = ev.kind.map({"World": "Worlds", "Mid": "MSI"}); print(ev.to_string(index=False))
allh = s(I[I["where"] == "home"]); print("all host teams", allh)
R.to_csv("/mnt/project-files/psych-video/analysis/models-v3/d92_11_home_away_by_region.csv", index=False); ev.to_csv("/mnt/project-files/psych-video/analysis/models-v3/d92_11_host_events.csv", index=False)
json.dump(dict(by_region=rows, all_home=allh), open("/mnt/project-files/psych-video/analysis/models-v3/d92_11_home_crowd.json", "w"), indent=1)
import statsmodels.formula.api as smf
H = I[I["where"] != "neutral (no major-region host)"].copy(); H["home"] = (H["where"] == "home").astype(int); H["above"] = 100 * (H.win - H.exp)
m = smf.ols("above ~ home + C(region)", data=H).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(H.GameId)[0]})
eff = dict(effect=round(m.params["home"], 1), ci=[round(x, 1) for x in m.conf_int().loc["home"]], home_games=int(H.home.sum()), away_games=int((1 - H.home).sum()))
print("home vs away, same region", eff)
json.dump(dict(by_region=rows, all_home=allh, home_minus_away_same_region=eff), open("/mnt/project-files/psych-video/analysis/models-v3/d92_11_home_crowd.json", "w"), indent=1, default=float)
