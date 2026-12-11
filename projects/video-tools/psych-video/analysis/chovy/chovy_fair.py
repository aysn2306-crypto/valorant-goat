"""Is Chovy a choker? (ay 1 Dec 22:03: be fair, show his clutch wins, and split his big-stage losses into his own dip,
his teammates' dip, and plain bad luck.)

Data: Leaguepedia games and player scoreboards, LCK/LPL/LEC/LCS/Worlds/MSI 2014-2026 (../lastpick/raw, pull.py).
Big series = every best-of-five (playoffs, finals, international knockouts), the same set as the momentum check.

1. Luck / expectation: each team's Elo before the series (same Elo as analyze.py: K 28, 25% pull each new year) gives
   the chance to win the best-of-five. Expected series wins = sum of those chances. A choker loses series he was
   expected to win; an unlucky player loses coin flips.
2. Own level: every player-game gets a performance score = the average of three z-scores inside his role and year
   (CS per minute, gold share of his team, log KDA). Then we subtract HIS OWN average for that season, so 0 = his
   normal level that year. Teammates get the same, averaged over the four of them.
3. For each player: wins above expected in big series, and his own level vs his teammates' level in the series won
   and lost. Bootstrapped 95% ranges over series.
"""
import glob, json, numpy as np, pandas as pd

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
G["len"] = pd.to_numeric(G["Gamelength Number"], errors="coerce")

P = pd.concat([pd.read_csv(f, dtype=str) for f in glob.glob(R + "/players_*.csv")]).drop_duplicates(["GameId", "Link"])
for c in ("Kills", "Deaths", "Assists", "CS", "Gold"): P[c] = pd.to_numeric(P[c], errors="coerce")
P = P.merge(G[["GameId", "len", "t", "MatchId"]], on="GameId")
P = P[P.len > 10].copy()
P["year"] = P.t.dt.year
P["cspm"] = P.CS / P.len
P["gshare"] = P.Gold / P.groupby(["GameId", "Team"]).Gold.transform("sum")
P["lkda"] = np.log((P.Kills + P.Assists + 1) / (P.Deaths + 1))
for c in ("cspm", "gshare", "lkda"):
    g = P.groupby(["Role", "year"])[c]
    P["z_" + c] = (P[c] - g.transform("mean")) / g.transform("std")
P["perf"] = P[["z_cspm", "z_gshare", "z_lkda"]].mean(axis=1)
P["vs_own"] = P.perf - P.groupby(["Link", "year"]).perf.transform("mean")


def p_bo5(p):  # chance to win a best-of-five at game win chance p
    q = 1 - p
    return p ** 3 * (1 + 3 * q + 6 * q * q)


series = []
for mid, g in G.groupby("MatchId"):
    teams = sorted(set(g.Team1) | set(g.Team2))
    if len(teams) != 2: continue
    wins = {t: (g.WinTeam == t).sum() for t in teams}
    if max(wins.values()) != 3: continue
    g = g.sort_values("t"); f = g.iloc[0]
    for tm in teams:
        p = f.e1 if f.Team1 == tm else 1 - f.e1
        series.append(dict(mid=mid, team=tm, opp=[x for x in teams if x != tm][0], p=p_bo5(p), won=int(wins[tm] == 3),
                           score=f"{wins[tm]}-{wins[[x for x in teams if x != tm][0]]}", t=f.t, page=f.OverviewPage))
S = pd.DataFrame(series)


def player(link, label):
    me = P[P.Link == link]
    mids = me.MatchId.unique()
    rows = []
    for mid in mids:
        s = S[(S.mid == mid)]
        team = me[me.MatchId == mid].Team.iloc[0]
        s = s[s.team == team]
        if s.empty: continue
        s = s.iloc[0]
        g = P[(P.MatchId == mid) & (P.Team == team)]
        rows.append(dict(s, own=g[g.Link == link].vs_own.mean(), mates=g[g.Link != link].groupby("Link").vs_own.mean().mean()))
    D = pd.DataFrame(rows).sort_values("t")
    rng = np.random.default_rng(1)
    boot = lambda f: np.percentile([f(D.iloc[rng.integers(0, len(D), len(D))]) for _ in range(2000)], [2.5, 97.5]).round(2).tolist()
    W, L = D[D.won == 1], D[D.won == 0]
    out = dict(player=label, series=len(D), won=int(D.won.sum()), expected=round(D.p.sum(), 1),
               above_per10=round(10 * (D.won - D.p).mean(), 2), above_per10_ci=[round(10 * x, 2) for x in boot(lambda d: (d.won - d.p).mean())],
               lost=len(L), lost_as_favourite=int((L.p > 0.5).sum()), lost_as_underdog=int((L.p <= 0.5).sum()),
               won_as_underdog=int((W.p < 0.5).sum()),
               own_in_wins=round(W.own.mean(), 2), own_in_losses=round(L.own.mean(), 2),
               mates_in_wins=round(W.mates.mean(), 2), mates_in_losses=round(L.mates.mean(), 2),
               own_drop=round(W.own.mean() - L.own.mean(), 2), mates_drop=round(W.mates.mean() - L.mates.mean(), 2))
    # each loss: who was further below their own level
    out["losses_own_lower_than_mates"] = int((L.own < L.mates).sum())
    out["losses_both_at_level"] = int(((L.own > -0.15) & (L.mates > -0.15)).sum())
    D.to_csv(f"series_{label.lower()}.csv", index=False)
    return out


if __name__ == "__main__":
    import os
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    res = [player(l, n) for l, n in [("Chovy", "Chovy"), ("Faker", "Faker"), ("Knight (Zhuo Ding)", "Knight"), ("Ruler", "Ruler"),
                                     ("Bin (Chen Ze-Bin)", "Bin"), ("Canyon", "Canyon"), ("ShowMaker", "ShowMaker")]]
    json.dump(res, open("results.json", "w"), indent=1, default=str)
    print(pd.DataFrame(res).set_index("player").T.to_string())
