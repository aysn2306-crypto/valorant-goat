"""Draft-7 models (2 Dec 2026, after ay's draft-6 notes 14, 18, 24, 28, 34). One table, one row per player per game,
that every n*.py script reads:
  Leaguepedia scoreboards (who played what, pick order, result) + the same Elo as every psych number (base.games())
  + series state before the game (match point, facing elimination) + experience on the champion (merged names)
  + Oracle's Elixir at 15 minutes (lane gold vs the player opposite, the lane model's expectation from M5, team gold)
  + champion context: matchup edge into the champion opposite (leave-one-out, shrunk), the champion's 'spread'
    (how much its matchups swing, MachineLoLing's idea) and its form in the meta (results above Elo in the same role,
    +-30 days, leave-one-out, shrunk).
Cached to /tmp (too big for the shared folder); rebuild with python3 -I n0_playergames.py."""
import sys, glob, re, numpy as np, pandas as pd
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v2"); import base
OUT = base.CACHE + "/playergames.pkl"

def build():
    G = base.games()
    P = pd.concat([pd.read_csv(f, dtype=str, usecols=["GameId", "Link", "Champion", "Role", "Team", "PlayerWin", "DateTime UTC"])
                   for f in glob.glob(base.R + "/players_*.csv")]).drop_duplicates(["GameId", "Link"])
    P = P[P.GameId.isin(G.GameId)].copy()
    P["t"] = pd.to_datetime(P["DateTime UTC"]); P = P.sort_values("t").reset_index(drop=True)
    P["player"] = base.canon(P.Link)
    P["name"] = P.Link.str.replace(r"\s*\(.*\)$", "", regex=True).str.lower().str.strip()
    P["win"] = (P.PlayerWin == "Yes").astype(int)
    # experience before this game (merged spellings)
    P["prior_champ"] = P.groupby(["player", "Champion"]).cumcount()
    P["prior_total"] = P.groupby("player").cumcount()
    g = G[["GameId", "MatchId", "Team1", "Team2", "e1", "need", "n", "intl", "final", "playoff", "year", "OverviewPage", "t"]].rename(columns={"t": "gt"})
    P = P.merge(g, on="GameId")
    P["blue"] = (P.Team == P.Team1).astype(int)
    P["exp"] = np.where(P.blue == 1, P.e1, 1 - P.e1)
    P["opp_team"] = np.where(P.blue == 1, P.Team2, P.Team1)
    # series state before this game, from the team's point of view
    st = []
    for mid, s in G.sort_values("t").groupby("MatchId", sort=False):
        w = {}
        for r in s.itertuples():
            st.append((r.GameId, r.Team1, w.get(r.Team1, 0), w.get(r.Team2, 0)))
            w[r.WinTeam] = w.get(r.WinTeam, 0) + 1
    st = pd.DataFrame(st, columns=["GameId", "t1", "w1", "w2"])
    P = P.merge(st, on="GameId")
    P["wins_before"] = np.where(P.Team == P.t1, P.w1, P.w2); P["losses_before"] = np.where(P.Team == P.t1, P.w2, P.w1)
    P["match_point"] = ((P.need >= 2) & (P.wins_before == P.need - 1)).astype(int)
    P["facing_elim"] = ((P.need >= 2) & (P.losses_before == P.need - 1) & (P.playoff | P.intl)).astype(int)
    P["important"] = (P.playoff | P.intl | (P.facing_elim == 1)).astype(int)
    # pick order: Team1 is blue. Blue picks 1,4,5,8,9; red 2,3,6,7,10. Second phase = picks 7-10.
    PB = pd.concat([pd.read_csv(f, dtype=str) for f in glob.glob(base.R + "/picks_*.csv")]).drop_duplicates("GameId")
    slot = {("1", 1): 1, ("1", 2): 4, ("1", 3): 5, ("1", 4): 8, ("1", 5): 9, ("2", 1): 2, ("2", 2): 3, ("2", 3): 6, ("2", 4): 7, ("2", 5): 10}
    rows = []
    for r in PB.itertuples(index=False):
        d = r._asdict()
        for side in ("1", "2"):
            for k in range(1, 6):
                c = d.get(f"Team{side}Pick{k}")
                if isinstance(c, str): rows.append((r.GameId, side, c.strip(), slot[(side, k)], k))
    PK = pd.DataFrame(rows, columns=["GameId", "side", "Champion", "slot", "team_pick_no"])
    P["side"] = np.where(P.blue == 1, "1", "2")
    P = P.merge(PK, on=["GameId", "side", "Champion"], how="left")
    P["late_pick"] = (P.slot >= 7).astype(float).where(P.slot.notna())
    # opponent in the same role
    o = P[["GameId", "Team", "Role", "Champion", "player"]].rename(columns={"Team": "oT", "Champion": "opp_champ", "player": "opp_player"})
    P = P.merge(o, on=["GameId", "Role"]); P = P[P.Team != P.oT].drop(columns="oT").drop_duplicates(["GameId", "player"])
    # matchup edge (leave-one-out, shrunk to 50% with 10 pretend games) and champion spread (as analysis/lastpick)
    mu = P.groupby(["Role", "Champion", "opp_champ"]).win.agg(["sum", "count"]).reset_index()
    P = P.merge(mu, on=["Role", "Champion", "opp_champ"], how="left")
    P["matchup_n"] = P["count"] - 1
    P["matchup_edge"] = (P["sum"] - P.win + 5) / (P["count"] - 1 + 10) - 0.5
    P = P.drop(columns=["sum", "count"])
    mu["wr"] = (mu["sum"] + 5) / (mu["count"] + 10)
    m5 = mu[mu["count"] >= 5]
    sp = m5.groupby(["Role", "Champion"]).apply(lambda d: pd.Series({"spread": float(np.sqrt(np.average((d.wr - np.average(d.wr, weights=d["count"])) ** 2, weights=d["count"]))),
                                                                     "n_matchups": len(d)}), include_groups=False).reset_index()
    sp = sp[sp.n_matchups >= 5]
    P = P.merge(sp[["Role", "Champion", "spread"]], on=["Role", "Champion"], how="left")
    # champion form in the meta: results above Elo in this role, +-30 days, this game left out, shrunk (20 pretend games)
    P["wae"] = P.win - P.exp
    P = P.sort_values("t").reset_index(drop=True)
    form = np.full(len(P), np.nan); nwin = np.zeros(len(P))
    for _, idx in P.groupby(["Role", "Champion"]).indices.items():
        tt = P.t.values[idx].astype("datetime64[s]").astype(np.int64); v = P.wae.values[idx]
        cs = np.r_[0, np.cumsum(v)]
        lo = np.searchsorted(tt, tt - 30 * 86400, "left"); hi = np.searchsorted(tt, tt + 30 * 86400, "right")
        s = cs[hi] - cs[lo] - v; n = hi - lo - 1
        form[idx] = s / (n + 20); nwin[idx] = n
    P["champ_form"] = form; P["champ_games_30d"] = nwin
    # Oracle's Elixir: lane gold at 15 + the lane model's expectation (M5 cache) + team gold at 15
    d = base.oe()
    d = d[d.position.isin(["top", "jng", "mid", "bot", "sup"]) & d.playername.notna()].copy()
    d["pname"] = base.canon(d.playername.astype(str).str.strip())
    team = d.groupby(["gameid", "teamname"]).agg(team_gd15=("golddiffat15", "sum"), team_kills=("kills", "sum"), nn=("golddiffat15", "count")).reset_index()
    team.loc[team.nn != 5, "team_gd15"] = np.nan
    d = d.merge(team.drop(columns="nn"), on=["gameid", "teamname"], how="left")
    L = pd.read_pickle(base.CACHE + "/lane_res.pkl")[["gameid", "pname", "exp", "res"]].rename(columns={"exp": "lane_exp", "res": "lane_res"})
    d = d.merge(L.drop_duplicates(["gameid", "pname"]), on=["gameid", "pname"], how="left")
    d["name"] = d.playername.astype(str).str.lower().str.strip()
    d["day"] = d.date.dt.floor("D"); d["g"] = pd.to_numeric(d.game, errors="coerce")
    keep = ["name", "day", "g", "gameid", "golddiffat15", "csdiffat15", "golddiffat10", "lane_exp", "lane_res", "team_gd15", "team_kills",
            "kills", "deaths", "assists", "damageshare", "damagetochampions", "gamelength", "league"]
    d = d[keep].drop_duplicates(["name", "day", "g"])
    P["g"] = P.n.astype(float)
    out = None
    for off in (0, -1, 1):
        P["day"] = (P.t + pd.Timedelta(days=off)).dt.floor("D")
        m = P[["GameId", "player", "name", "day", "g"]].merge(d, on=["name", "day", "g"])
        out = m if out is None else pd.concat([out, m[~m.set_index(["GameId", "player"]).index.isin(out.set_index(["GameId", "player"]).index)]])
    out = out.drop(columns=["name", "day", "g"]).drop_duplicates(["GameId", "player"])
    P = P.drop(columns=["day", "g"]).merge(out, on=["GameId", "player"], how="left")
    P["elo_logit"] = np.log(P.exp / (1 - P.exp))
    P.to_pickle(OUT)
    return P

def load():
    import os
    return pd.read_pickle(OUT) if os.path.exists(OUT) else build()

if __name__ == "__main__":
    P = build()
    print(len(P), P.GameId.nunique(), "games;", P.golddiffat15.notna().mean().round(3), "have OE lane gold;",
          P.slot.notna().mean().round(3), "have pick slot;", P.spread.notna().mean().round(3), "have spread")
    print(P.groupby("year").agg(rows=("GameId", "size"), oe=("golddiffat15", lambda x: round(x.notna().mean(), 2)),
                                team=("team_gd15", lambda x: round(x.notna().mean(), 2))).to_string())
