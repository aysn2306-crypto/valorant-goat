"""Shared loaders for models-v2 (2 Dec 2026). Same games and the same Elo as the earlier psych analyses
(analysis/chovy/chovy_fair.py: K 28, 25% pull to 1500 each new year), so every number here lines up with DRAFT-6.
Leaguepedia raw games: analysis/lastpick/raw (LCK/LPL/LEC/LCS/Worlds/MSI 2014-2026, 24,455 games with a winner).
Oracle's Elixir players: lol-second-goat/research/data/oracles-elixir (2014-2026, to 17 Nov 2026)."""
import glob, os, numpy as np, pandas as pd
R = "/mnt/project-files/psych-video/analysis/lastpick/raw"
OE = "/mnt/project-files/lol-second-goat/research/data/oracles-elixir"
CACHE = "/tmp/claude-0/models-v2-cache"; os.makedirs(CACHE, exist_ok=True)
K, PULL = 28, 0.75

def p_bo(p, n):
    """chance to win a best-of-n at a fixed game win chance p"""
    from math import comb
    need = n // 2 + 1; q = 1 - p
    return sum(comb(need - 1 + k, k) * p ** need * q ** k for k in range(need))

def games():
    f = CACHE + "/games.pkl"
    if os.path.exists(f): return pd.read_pickle(f)
    G = pd.concat([pd.read_csv(x, dtype=str) for x in glob.glob(R + "/games_*.csv")]).drop_duplicates("GameId")
    G["t"] = pd.to_datetime(G["DateTime UTC"]); G = G.sort_values("t").reset_index(drop=True)
    elo, ly, E, EA, EB = {}, {}, [], [], []
    for r in G.itertuples():
        a, b, y = r.Team1, r.Team2, r.t.year
        for tm in (a, b):
            elo.setdefault(tm, 1500.0)
            if ly.get(tm, y) != y: elo[tm] = 1500 + (elo[tm] - 1500) * PULL
            ly[tm] = y
        ea = 1 / (1 + 10 ** ((elo[b] - elo[a]) / 400)); E.append(ea); EA.append(elo[a]); EB.append(elo[b])
        if r.WinTeam in (a, b):
            s = 1.0 if r.WinTeam == a else 0.0; elo[a] += K * (s - ea); elo[b] -= K * (s - ea)
    G["e1"], G["elo1"], G["elo2"] = E, EA, EB
    G = G[(G.WinTeam == G.Team1) | (G.WinTeam == G.Team2)].copy()
    G["y1"] = (G.WinTeam == G.Team1).astype(int)
    G["len"] = pd.to_numeric(G["Gamelength Number"], errors="coerce")
    G["n"] = pd.to_numeric(G["N GameInMatch"], errors="coerce")
    w = G.groupby(["MatchId", "WinTeam"]).size().groupby("MatchId").max()
    G["need"] = G.MatchId.map(w)               # 3 = best-of-five, 2 = best-of-three, 1 = single game
    pg = G.OverviewPage.str.lower() + " " + G.MatchId.str.lower()
    G["intl"] = pg.str.contains("world championship|mid-season")
    G["final"] = pg.str.contains("final") & ~pg.str.contains("semi|quarter|regional final") & (G.need == 3)
    G["playoff"] = pg.str.contains("playoff|knockout|bracket|final")
    G["year"] = G.t.dt.year
    G.to_pickle(f); return G

def series(G=None):
    """one row per match (2 teams, someone reached the needed wins): teams, score, pre-series Elo chance, game sequence"""
    f = CACHE + "/series.pkl"
    if os.path.exists(f) and G is None: return pd.read_pickle(f)
    G = games() if G is None else G
    rows = []
    for mid, g in G.groupby("MatchId", sort=False):
        teams = sorted(set(g.Team1) | set(g.Team2))
        if len(teams) != 2: continue
        g = g.sort_values("t"); need = int(g.need.iloc[0])
        w = {t: int((g.WinTeam == t).sum()) for t in teams}
        if max(w.values()) != need: continue
        f0 = g.iloc[0]; a = teams[0]
        pa = f0.e1 if f0.Team1 == a else 1 - f0.e1
        rows.append(dict(mid=mid, a=a, b=teams[1], wa=w[a], wb=w[teams[1]], need=need, pa_game=pa,
                         pa_series=p_bo(pa, 2 * need - 1), t=f0.t, page=f0.OverviewPage, intl=bool(f0.intl),
                         final=bool(f0.final), seq=[1 if x == a else 0 for x in g.WinTeam],
                         blue_a=[1 if x == a else 0 for x in g.Team1], lens=list(g.len)))
    S = pd.DataFrame(rows)
    S.to_pickle(CACHE + "/series.pkl"); return S

def oe():
    f = CACHE + "/oe.pkl"
    if os.path.exists(f): return pd.read_pickle(f)
    a = pd.read_csv(OE + "/oe_players_2014_2020.csv.gz", low_memory=False)
    b = pd.read_csv(OE + "/oe_players_2021_2026.csv.gz", low_memory=False)
    d = pd.concat([a, b], ignore_index=True)
    d["date"] = pd.to_datetime(d.date, errors="coerce")
    for c in ("golddiffat15", "csdiffat15", "xpdiffat15", "damageshare", "result", "gamelength"):
        d[c] = pd.to_numeric(d[c], errors="coerce")
    d.to_pickle(f); return d

def canon(names):
    """Leaguepedia and Oracle's Elixir split 176+ players by letter case (Ruler/ruler, Caps/caps, knight/Knight...).
    Map every spelling to the most common one for that lower-case key, so each player is one person."""
    s = pd.Series(names).astype(str)
    key = s.str.lower().str.strip()
    best = s.groupby(key).agg(lambda x: x.value_counts().index[0])
    return key.map(best).values
