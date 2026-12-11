"""C15 (plan 9, item 7): fearless. (a) Check from the picks themselves when every series became fearless: in a fearless
series no champion is picked twice by the same team (hard fearless: by either team). (b) Game length by game number in
best-of-threes and best-of-fives, fearless (2025-26) vs before (2017-24; LPL Summer 2024 trial left out of 'before').
Also adjusted for how close the two teams are (Elo gap), since late games happen in closer series. (c) Kills per minute
vs game length per team-season (regular season vs playoffs/internationals), for the pace graph.
Data: Leaguepedia games + picks (LCK, LPL, LEC, LCS, MSI, Worlds; the 2025 Americas league LTA isn't in our pull)."""
import sys, glob, json, numpy as np, pandas as pd, statsmodels.formula.api as smf
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v2"); import base, n0_playergames as n0
G = base.games()
P = pd.concat([pd.read_csv(f, dtype=str) for f in glob.glob(base.R + "/picks_*.csv")]).drop_duplicates("GameId")
P = P.merge(G[["GameId", "MatchId", "OverviewPage", "year", "need", "n", "t"]], on="GameId")
def ev(pg):
    pg = str(pg)
    if "World Championship" in pg: return "Worlds"
    if "Mid-Season" in pg: return "MSI"
    return pg.split("/")[0]
P["event"] = P.OverviewPage.map(ev)
rep = []
for mid, g in P[P.need >= 2].groupby("MatchId"):
    if len(g) < 2: continue
    same, either = 0, 0
    teams = {}
    for r in g.itertuples():
        for tm, pre in ((r.Team1, "Team1"), (r.Team2, "Team2")):
            teams.setdefault(tm, []).extend([getattr(r, f"{pre}Pick{k}") for k in range(1, 6)])
    allp = [c for v in teams.values() for c in v if isinstance(c, str)]
    same = sum(len(v) - len(set(v)) for v in teams.values()); either = len(allp) - len(set(allp))
    rep.append(dict(MatchId=mid, event=g.event.iloc[0], year=int(g.year.iloc[0]), page=g.OverviewPage.iloc[0], games=len(g),
                    repeats_same_team=same, repeats_either_team=either))
R = pd.DataFrame(rep)
R["split"] = np.where(R.page.str.contains("Summer|Split 2|Split 3|Playoffs|Regional|Season Playoffs|Rounds 3-5"), "later", "early")
fear = R.groupby(["event", "year"]).agg(series=("MatchId", "size"), series_with_same_team_repeat=("repeats_same_team", lambda s: int((s > 0).sum())),
                                        series_with_any_repeat=("repeats_either_team", lambda s: int((s > 0).sum()))).reset_index()
fear = fear[fear.year >= 2023]
fear.to_csv("c15_fearless_check_by_event_year.csv", index=False)
# LPL 2024 by page (the summer trial)
lpl24 = R[(R.event == "LPL") & (R.year == 2024)].groupby("page").agg(series=("MatchId", "size"), with_repeat=("repeats_same_team", lambda s: int((s > 0).sum()))).reset_index()
out = {"fearless_check": fear.to_dict("records"), "lpl_2024_by_stage": lpl24.to_dict("records")}
# per-series fearless flag from the picks (no same-team repeat in a 3+ game series), plus by year
fearless_ids = set(R[(R.repeats_same_team == 0) & (R.games >= 3) & (R.year >= 2024)].MatchId)
S = G[G.need >= 2].copy(); S["event"] = S.OverviewPage.map(ev)
S["era"] = np.where(S.year >= 2025, "fearless (2025-26)", np.where(S.year <= 2023, "before (2017-23)", "2024"))
S.loc[(S.year == 2024), "era"] = "2024 (LPL summer trial, left out)"
S = S[S.year >= 2017]
S["gap"] = (S.elo1 - S.elo2).abs()
S["fmt"] = np.where(S.need == 3, "best of five", "best of three")
tab = S[S.era != "2024 (LPL summer trial, left out)"].groupby(["fmt", "era", "n"]).len.agg(["size", "mean", "std"]).reset_index()
tab["ci"] = 1.96 * tab["std"] / np.sqrt(tab["size"]); tab = tab.rename(columns={"size": "games", "mean": "avg_minutes"}).round(2)
tab.to_csv("c15_graph_length_by_game_number.csv", index=False)
out["length_by_game_number"] = tab.to_dict("records")
# adjusted: minutes ~ game number (as a category) + Elo gap + league-year, fearless vs before, best of fives
adj = {}
for era in ("before (2017-23)", "fearless (2025-26)"):
    for fmt in ("best of five", "best of three"):
        d = S[(S.era == era) & (S.fmt == fmt)].copy(); d["ly"] = d.event + d.year.astype(str)
        m = smf.ols("len ~ C(n) + gap + C(ly)", data=d).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(d.MatchId)[0]})
        adj[f"{fmt}, {era}"] = {f"game {k[-2]} minus game 1": dict(minutes=round(m.params[k], 2), ci=[round(x, 2) for x in m.conf_int().loc[k]])
                               for k in m.params.index if k.startswith("C(n)")}
out["adjusted_minutes_vs_game1"] = adj
# (c) kills per minute vs length per team-season
N = n0.load()[["GameId", "Team", "team_kills"]].drop_duplicates(["GameId", "Team"])
K = N.groupby("GameId").team_kills.sum().rename("kills").reset_index().merge(G[["GameId", "len", "year", "OverviewPage", "Team1", "Team2", "playoff", "intl"]], on="GameId")
K = K[K.len > 10]; K["kpm"] = K.kills / K.len
K["stage"] = np.where(K.playoff | K.intl, "playoffs and internationals", "regular season"); K["event"] = K.OverviewPage.map(ev)
long = pd.concat([K.assign(team=K.Team1), K.assign(team=K.Team2)])
ts = long.groupby(["team", "year", "event", "stage"]).agg(games=("kpm", "size"), kills_per_min=("kpm", "mean"), avg_minutes=("len", "mean")).reset_index()
ts = ts[ts.games >= 8].round(3); ts.to_csv("c15_graph_kills_per_min_vs_length_team_seasons.csv", index=False)
ly = K.groupby(["year", "stage"]).agg(games=("kpm", "size"), kills_per_min=("kpm", "mean"), avg_minutes=("len", "mean")).reset_index().round(3)
ly.to_csv("c15_graph_pace_by_year.csv", index=False)
out["pace_by_year"] = ly.to_dict("records")
out["corr_kpm_length_team_seasons"] = round(float(ts[["kills_per_min", "avg_minutes"]].corr().iloc[0, 1]), 2)
json.dump(out, open("c15_fearless.json", "w"), indent=1, default=str)
print(json.dumps(out, indent=1, default=str)[:9000])
