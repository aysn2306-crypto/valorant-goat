"""BB20 (ay 10 Dec 08:40, T450): how does the data show DRX were clutch when down in 2022? Same best-of-fives and Elo as
psych-video/analysis/lastpick/momentum.py (Leaguepedia games 2014-26, Elo K=28, 25% pull to 1500 each new year).
For every game where a team is one loss from losing the series (0-2, 1-2, 2-2), compare the result with Elo's chance."""
import glob, json, numpy as np, pandas as pd
RAW = "/mnt/project-files/psych-video/analysis/lastpick/raw/games_*.csv"
G = pd.concat([pd.read_csv(f, dtype=str) for f in glob.glob(RAW)]).drop_duplicates("GameId")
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
sp = []  # (team, opp, series page, game no, score before, won, elo chance, year)
for mid, g in G.groupby("MatchId"):
    g = g.sort_values("t"); teams = sorted(set(g.Team1) | set(g.Team2))
    if len(teams) != 2: continue
    wins = {t: (g.WinTeam == t).sum() for t in teams}
    if max(wins.values()) != 3: continue
    w = {t: 0 for t in teams}
    for i, r in enumerate(g.itertuples()):
        for me in teams:
            op = [t for t in teams if t != me][0]
            if w[op] == 2:
                p = r.e1 if r.Team1 == me else 1 - r.e1
                sp.append(dict(team=me, opp=op, page=r.OverviewPage, game=i + 1, score=f"{w[me]}-{w[op]}", won=int(r.WinTeam == me), p=float(p), year=r.t.year, t=str(r.t)))
        if r.WinTeam in w: w[r.WinTeam] += 1
D = pd.DataFrame(sp)
allr = dict(n=len(D), won=int(D.won.sum()), rate=float(D.won.mean()), elo_expected=float(D.p.mean()))
drx = D[(D.team.str.contains("DRX")) & (D.year == 2022)].sort_values("t")
streak_p = float(np.prod(drx.p)) if len(drx) else None
# how many teams ever won 9+ series-point games in one year without a loss
yr = D.groupby(["team", "year"]).agg(n=("won", "size"), w=("won", "sum")).reset_index()
perfect = yr[(yr.n == yr.w) & (yr.n >= len(drx))].sort_values("n", ascending=False)
out = dict(all_series_point_games=allr, drx_2022=drx.to_dict("records"), drx_record=f"{int(drx.won.sum())}-{int(len(drx) - drx.won.sum())}",
           drx_elo_chance_all=streak_p, drx_mean_elo=float(drx.p.mean()) if len(drx) else None,
           teams_perfect_in_a_year_with_as_many=perfect.head(10).to_dict("records"))
json.dump(out, open("drx_series_point.json", "w"), indent=1, default=str)
print(json.dumps(allr)); print(drx[["t", "opp", "page", "game", "score", "won", "p"]].to_string()); print("DRX", out["drx_record"], "Elo chance of all", streak_p)
print(perfect.head(10).to_string())
# the run ay talks about: from the LCK Regional Finals (2 Sep 2022) to the Worlds final
run = drx[drx.t >= "2022-09-01"]
run_p = float(np.prod(run.p))
# longest streak of series-point wins in a row by any team (chronological, all events)
best = []
for tm, g in D.sort_values("t").groupby("team"):
    cur, start = 0, None
    for r in g.itertuples():
        if r.won: cur += 1; start = start or r.t
        else: cur, start = 0, None
        best.append((cur, tm, start, r.t))
best.sort(reverse=True)
out.update(drx_run=run.to_dict("records"), drx_run_record=f"{int(run.won.sum())}-{int(len(run) - run.won.sum())}", drx_run_elo_mean=float(run.p.mean()), drx_run_elo_chance_all=run_p, longest_series_point_streaks=[dict(n=b[0], team=b[1], first=b[2], last=b[3]) for b in best[:12]])
json.dump(out, open("drx_series_point.json", "w"), indent=1, default=str)
print("RUN", out["drx_run_record"], "mean Elo", round(out["drx_run_elo_mean"], 3), "chance all", run_p, "= 1 in", round(1 / run_p))
for b in best[:12]: print(b)
