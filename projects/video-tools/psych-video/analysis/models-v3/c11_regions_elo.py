"""C11 (plan 9, items 2 and 3): regions vs Elo at internationals, and T1 / Gen.G at Worlds vs every team.
Same games and Elo as every psych number (models-v2/base.py: Leaguepedia LCK/LPL/LEC/LCS/Worlds/MSI, K 28, 25% pull to
1500 each new year). Result above Elo = wins minus Elo's expected wins, per 100 games.
Regions: a team's home league = the league it played most domestic games in (LCK, LPL, LEC incl. EU LCS, LCS incl.
NA LCS). Teams with no domestic games in our data (minor regions) are mapped by hand from Leaguepedia's Teams.Region
(cargo query, 2 Dec 2026) and corrected to the league they qualified from (e.g. Isurus = LLA, PSG Talon = PCS).
Only CROSS-REGION games count for a region (a game between two LCK teams adds +x and -x to LCK, so it is always 0).
Events: Worlds and MSI 2016-2026 (First Stand isn't in our Leaguepedia pull)."""
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v2"); import base
G = base.games()
MINOR = {"Vietnam (VCS)": ["EVOS Esports", "GAM Esports", "Team Whales", "Team Secret Whales", "MVK Esports", "Lowkey Esports.Vietnam",
                           "Phong Vũ Buffalo", "Saigon Buffalo", "Young Generation", "Vikings Esports (2023 Vietnamese Team)", "GIGABYTE Marines"],
         "Taiwan / Pacific (LMS, PCS)": ["Flash Wolves", "ahq eSports Club", "MAD Team", "Machi Esports", "J Team", "Hong Kong Attitude", "G-Rex",
                                         "PSG Talon", "Beyond Gaming", "CTBC Flying Oyster", "Deep Cross Gaming", "MEGA", "Ascension Gaming"],
         "Japan (LJL)": ["DetonatioN FocusMe", "Rampage", "PENTAGRAM", "V3 Esports", "Fukuoka SoftBank HAWKS gaming"],
         "Brazil (CBLOL)": ["FURIA", "INTZ", "LOUD", "LØS", "RED Canids", "Team oNe eSports", "Vivo Keyd Stars", "paiN Gaming", "Flamengo Esports", "KaBuM! Esports"],
         "Latin America (LLA)": ["INFINITY", "Movistar R7", "Rainbow7", "Kaos Latin Gamers", "Lyon Gaming (2013 Latin American Team)", "Estral Esports", "Team Aze", "Isurus"],
         "Turkey (TCL)": ["Fenerbahçe Esports", "Galatasaray Esports", "Istanbul Wildcats", "Royal Youth", "SuperMassive Esports", "Papara SuperMassive"],
         "CIS (LCL)": ["Albus NoX Luna", "Gambit Esports", "Unicorns of Love.CIS", "Vega Squadron", "Virtus.pro"],
         "Oceania (OPL, LCO)": ["Chiefs Esports Club", "Dire Wolves", "Legacy Esports", "MAMMOTH", "ORDER", "Bombers", "PEACE (Oceanic Team)", "Pentanet.GG"]}
LG = {"LCK": "LCK", "Champions": "LCK", "LPL": "LPL", "LEC": "LEC", "EU LCS": "LEC", "LCS": "LCS", "NA LCS": "LCS"}
rows = []
for r in G.itertuples():
    pg = str(r.OverviewPage)
    ev = "Worlds" if "World Championship" in pg else "MSI" if "Mid-Season Invitational" in pg else "home"
    for tm, op, y, p, el in ((r.Team1, r.Team2, r.y1, r.e1, r.elo1), (r.Team2, r.Team1, 1 - r.y1, 1 - r.e1, r.elo2)):
        rows.append(dict(gid=r.GameId, team=tm, opp=op, year=r.year, ev=ev, won=y, exp=p, elo=el, page=pg, mid=r.MatchId))
D = pd.DataFrame(rows); D["res"] = D.won - D.exp
dom = D[D.ev == "home"].assign(lg=lambda d: d.page.str.split("/").str[0].map(LG))
team_lg = dom.groupby("team").lg.agg(lambda s: s.value_counts().index[0]).to_dict()
for reg, ts in MINOR.items():
    for t in ts: team_lg[t] = reg
D["reg"] = D.team.map(team_lg); D["opp_reg"] = D.opp.map(team_lg)
I = D[(D.ev != "home") & (D.year >= 2016)].copy()
assert I.reg.notna().all(), I[I.reg.isna()].team.unique()
X = I[I.reg != I.opp_reg].copy()
MAJ = ["LCK", "LPL", "LEC", "LCS"]
X["region"] = np.where(X.reg.isin(MAJ), X.reg, "Other regions")
rng = np.random.default_rng(11)
def ci(v):
    b = [v[rng.integers(0, len(v), len(v))].mean() for _ in range(2000)]
    return [round(100 * x, 1) for x in np.percentile(b, [2.5, 97.5])]
def summ(g):
    v = g.res.values
    return dict(games=int(len(g)), wins=int(g.won.sum()), win_rate=round(100 * g.won.mean(), 1), elo_expected=round(100 * g.exp.mean(), 1),
                above_elo_per100=round(100 * v.mean(), 1), ci=ci(v), avg_elo=round(float(g.elo.mean())))
out = {"what": "cross-region games at Worlds and MSI 2016-2026; above_elo_per100 = wins above Elo's expectation per 100 games"}
out["by_region"] = {k: summ(g) for k, g in X.groupby("region")}
out["by_region_and_event"] = {f"{k[0]} {k[1]}": summ(g) for k, g in X.groupby(["region", "ev"])}
out["minor_regions_split"] = {k: summ(g) for k, g in X[~X.reg.isin(MAJ)].groupby("reg")}
# at home: the same measure in domestic games (Elo learns there, so it should sit near 0)
dom2 = D[(D.ev == "home") & (D.year >= 2016)].assign(region=lambda d: d.team.map(team_lg))
out["at_home_per100"] = {k: round(100 * g.res.mean(), 1) for k, g in dom2.groupby("region") if k in MAJ}
# how Elo sees regions: average rating of each region's teams going into internationals, and share of games that are cross-region
out["how_elo_sees_regions"] = dict(
    share_of_all_games_that_are_cross_region_international=round(100 * len(X) / 2 / len(D[D.year >= 2016]) * 2, 1),
    avg_elo_in_intl_games={k: round(float(g.elo.mean())) for k, g in X.groupby("region")},
    note="Elo is zero-sum inside a league, so each league's teams average close to 1,500 whatever the league's real level; only the few "
         "cross-region games move points between leagues, and each new year pulls every rating 25% back to 1,500.")
# per year, LCK and LPL at Worlds (graph)
py = X[X.ev == "Worlds"].groupby(["year", "region"]).res.agg(["mean", "size"]).reset_index()
py["above_elo_per100"] = (100 * py["mean"]).round(1)
py[["year", "region", "size", "above_elo_per100"]].rename(columns={"size": "games"}).to_csv("c11_graph_region_by_year_worlds.csv", index=False)
reg_tab = pd.DataFrame([dict(region=k, **{kk: vv for kk, vv in v.items() if kk != "ci"}, ci_low=v["ci"][0], ci_high=v["ci"][1])
                        for k, v in out["by_region"].items()]).sort_values("above_elo_per100", ascending=False)
reg_tab.to_csv("c11_graph_regions_vs_elo.csv", index=False)
ev_tab = pd.DataFrame([dict(key=k, **{kk: vv for kk, vv in v.items() if kk != "ci"}, ci_low=v["ci"][0], ci_high=v["ci"][1])
                       for k, v in out["by_region_and_event"].items()])
ev_tab.to_csv("c11_graph_regions_vs_elo_by_event.csv", index=False)
# ---- item 3: T1 and Gen.G at Worlds vs every team ----
ORG = {"T1": ["T1", "SK Telecom T1"], "Gen.G (since 2018)": ["Gen.G"], "Gen.G incl. Samsung Galaxy 2016-17": ["Gen.G", "Samsung Galaxy", "KSV Esports"]}
W = D[(D.ev == "Worlds") & (D.year >= 2016)].copy()
W["opp_lck"] = W.opp.map(team_lg).eq("LCK")
t_out = {}
for o, names in ORG.items():
    w = W[W.team.isin(names)]; s = D[(D.ev == "home") & D.team.isin(names) & (D.year >= 2016)]
    nk = w[~w.opp_lck]; k = w[w.opp_lck]
    t_out[o] = dict(season_per100=round(100 * s.res.mean(), 1), season_ci=ci(s.res.values), worlds_games=int(len(w)),
                    worlds_record=f"{int(w.won.sum())}-{int(len(w) - w.won.sum())}",
                    worlds_vs_all_teams_per100=round(100 * w.res.mean(), 1), worlds_vs_all_ci=ci(w.res.values),
                    vs_non_korean_teams=dict(games=int(len(nk)), record=f"{int(nk.won.sum())}-{int(len(nk) - nk.won.sum())}", per100=round(100 * nk.res.mean(), 1), ci=ci(nk.res.values)),
                    vs_korean_teams=dict(games=int(len(k)), record=f"{int(k.won.sum())}-{int(len(k) - k.won.sum())}", per100=round(100 * k.res.mean(), 1), ci=ci(k.res.values) if len(k) >= 5 else None),
                    by_year={int(y): dict(games=len(g), per100=round(100 * g.res.mean(), 1)) for y, g in w.groupby("year")})
# other LCK teams at the same Worlds, vs non-Korean teams (the 'Korea is underrated' part)
lck_other = W[(W.team.map(team_lg) == "LCK") & ~W.team.isin(ORG["T1"] + ORG["Gen.G incl. Samsung Galaxy 2016-17"]) & ~W.opp_lck]
t_out["other_LCK_teams_vs_non_korean"] = dict(games=int(len(lck_other)), per100=round(100 * lck_other.res.mean(), 1), ci=ci(lck_other.res.values))
out["t1_geng_worlds"] = t_out
pd.DataFrame([dict(team=o, season=v["season_per100"], worlds_vs_all=v["worlds_vs_all_teams_per100"], worlds_vs_non_korean=v["vs_non_korean_teams"]["per100"],
                   worlds_vs_korean=v["vs_korean_teams"]["per100"], worlds_games=v["worlds_games"]) for o, v in t_out.items() if "season_per100" in v]
             ).to_csv("c11_graph_t1_geng_worlds_vs_all.csv", index=False)
json.dump(out, open("c11_regions_elo.json", "w"), indent=1, default=str)
print(json.dumps(out, indent=1, default=str))
