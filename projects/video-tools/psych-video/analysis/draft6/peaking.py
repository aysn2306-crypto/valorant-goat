"""Draft 6, category 4 'peaking at the right time' (ay 2 Dec). Same Elo as chovy_fair.py (K 28, 25% pull each year).
For every game: won - expected. Summed by team and stage (league regular season, league playoffs, MSI, Worlds).
Elo can't see how strong a region is except through international games, so Worlds numbers are also shown against
the other teams from the same league at the same Worlds (region effect removed)."""
import glob, json, pandas as pd, numpy as np
R = "/mnt/project-files/psych-video/analysis/lastpick/raw"
G = pd.concat([pd.read_csv(f, dtype=str) for f in glob.glob(R + "/games_*.csv")]).drop_duplicates("GameId")
G["t"] = pd.to_datetime(G["DateTime UTC"]); G = G.sort_values("t").reset_index(drop=True)
elo, ly, rows = {}, {}, []
for r in G.itertuples():
    a, b, y = r.Team1, r.Team2, r.t.year
    for tm in (a, b):
        elo.setdefault(tm, 1500.0)
        if ly.get(tm, y) != y: elo[tm] = 1500 + (elo[tm] - 1500) * 0.75
        ly[tm] = y
    ea = 1 / (1 + 10 ** ((elo[b] - elo[a]) / 400))
    if r.WinTeam not in (a, b): continue
    s = 1.0 if r.WinTeam == a else 0.0
    pg = str(r.OverviewPage)
    stage = "Worlds" if "World Championship" in pg else "MSI" if "Mid-Season Invitational" in pg else ("Playoffs" if "Playoffs" in pg else "Season")
    for tm, sc, ex in ((a, s, ea), (b, 1 - s, 1 - ea)):
        rows.append(dict(team=tm, year=y, stage=stage, won=sc, exp=ex, page=pg))
    elo[a] += 28 * (s - ea); elo[b] -= 28 * (s - ea)
D = pd.DataFrame(rows)
D["res"] = D.won - D.exp
ORG = {"T1": ["T1", "SK Telecom T1"], "Gen.G": ["Gen.G", "Samsung Galaxy", "KSV Esports"], "BLG": ["Bilibili Gaming"],
       "JDG": ["JD Gaming"], "G2": ["G2 Esports"], "DRX": ["DRX", "DragonX"], "KT": ["KT Rolster"], "Hanwha": ["Hanwha Life Esports"]}
out = {}
for org, names in ORG.items():
    d = D[D.team.isin(names)]
    g = d.groupby("stage").agg(games=("res", "size"), won=("won", "sum"), expected=("exp", "sum"))
    g["above_per100"] = (100 * (g.won - g.expected) / g.games).round(1)
    out[org] = g.round(1).reset_index().to_dict("records")
    print(org); print(g.round(1).to_string())
# region-adjusted Worlds: each LCK/LPL team's Worlds result vs same-league teams at the same Worlds
LEAGUE = {}
for r in D[D.stage.isin(["Season", "Playoffs"])].itertuples():
    LEAGUE.setdefault((r.team, r.year), r.page.split(" ")[0] if r.page.split(" ")[0] in ("LCK", "LPL", "LEC", "LCS", "EU", "NA", "Champions") else r.page.split("/")[0])
W = D[D.stage == "Worlds"].copy()
W["lg"] = [LEAGUE.get((t, y), "?") for t, y in zip(W.team, W.year)]
reg = W.groupby(["lg", "year"]).res.mean().rename("lg_mean")
W = W.join(reg, on=["lg", "year"]); W["res_adj"] = W.res - W.lg_mean
print("\nWorlds, vs same-league teams, per 100 games:")
for org, names in ORG.items():
    w = W[W.team.isin(names)]
    print(org, len(w), round(100 * w.res_adj.mean(), 1), "| per year:", {int(y): round(100 * v, 1) for y, v in w.groupby("year").res_adj.mean().items()})
    out[org + "_worlds_vs_league_mates_per100"] = round(100 * w.res_adj.mean(), 1)
    out[org + "_worlds_n"] = len(w)
json.dump(out, open("/mnt/project-files/psych-video/analysis/draft6/peaking.json", "w"), indent=1)
