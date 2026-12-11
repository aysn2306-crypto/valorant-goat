"""The suspects (title: The Truth Behind Why League Pros Choke, ay 1 Dec 22:08). Same games and Elo as the last-pick work.
Pressure test: if pressure makes favourites choke, favourites should win LESS than Elo says in bigger games."""
import glob, json, re, numpy as np, pandas as pd
R = "/mnt/project-files/psych-video/analysis/lastpick/raw"
G = pd.concat([pd.read_csv(f, dtype=str) for f in glob.glob(R + "/games_*.csv")]).drop_duplicates("GameId")
G["t"] = pd.to_datetime(G["DateTime UTC"]); G = G.sort_values("t").reset_index(drop=True)
elo, ly, E = {}, {}, []
for r in G.itertuples():
    a, b, y = r.Team1, r.Team2, r.t.year
    for tm in (a, b):
        elo.setdefault(tm, 1500.0)
        if ly.get(tm, y) != y: elo[tm] = 1500 + (elo[tm] - 1500) * 0.75
        ly[tm] = y
    ea = 1 / (1 + 10 ** ((elo[b] - elo[a]) / 400)); E.append(ea)
    if r.WinTeam in (a, b):
        s = 1.0 if r.WinTeam == a else 0.0; elo[a] += 28 * (s - ea); elo[b] -= 28 * (s - ea)
G["e1"] = E
G = G[G.WinTeam.isin(G.Team1) | G.WinTeam.isin(G.Team2)]
G = G[(G.WinTeam == G.Team1) | (G.WinTeam == G.Team2)].copy()
G["fav_p"] = np.maximum(G.e1, 1 - G.e1)
G["fav_won"] = np.where(G.e1 >= 0.5, G.WinTeam == G.Team1, G.WinTeam == G.Team2).astype(int)
G["n"] = pd.to_numeric(G["N GameInMatch"], errors="coerce")
mx = G.groupby("MatchId").n.transform("max")
wins = G.groupby(["MatchId", "WinTeam"]).size().groupby("MatchId").max()
G["bo5"] = G.MatchId.map(wins).eq(3)
pg = G.OverviewPage.str.lower() + " " + G.MatchId.str.lower()
G["final"] = pg.str.contains("final") & ~pg.str.contains("semi|quarter|regional final") & G.bo5
G["intl"] = pg.str.contains("world championship|mid-season")
G["stage"] = np.select([G.final, G.bo5, pg.str.contains("playoff|knockout|bracket")], ["finals", "other best-of-fives", "other playoff games"], "regular season")
G["decider"] = G.bo5 & (G.n == 5)
rng = np.random.default_rng(1)
def gap(d):
    o, e = d.fav_won.values, d.fav_p.values
    b = [np.mean(o[i] - e[i]) for i in [rng.integers(0, len(o), len(o)) for _ in range(2000)]]
    return dict(games=len(d), fav_win=round(100 * o.mean(), 1), elo_said=round(100 * e.mean(), 1),
                gap_pts=round(100 * (o - e).mean(), 1), ci=[round(100 * x, 1) for x in np.percentile(b, [2.5, 97.5])])
out = {s: gap(G[G.stage == s]) for s in ["regular season", "other playoff games", "other best-of-fives", "finals"]}
out["game 5 deciders"] = gap(G[G.decider]); out["Worlds/MSI best-of-fives"] = gap(G[G.bo5 & G.intl])
out["all games"] = gap(G)
json.dump(out, open("pressure.json", "w"), indent=1)
print(pd.DataFrame(out).T.to_string())
