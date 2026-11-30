"""v16 test (30 Nov 2026, ay: ShowMaker and Rookie are punished for their team losing big series): own play in big
series, compared with the lane opponent.

The big games part is 70% results (series won, and won above expectation) and 30% the player's own rating in big
events. This measures the player himself in every game of every best-of-five that the results half counts:

    gold share   his share of his team's gold minus his lane opponent's share of theirs
    kill share   kill participation, his minus his lane opponent's
    deaths       his share of his team's deaths, his lane opponent's minus his (dying less is better)
    damage share his share of his team's damage minus his lane opponent's (tracked from 2020)

Shares of the team's own total, so a team that wins does not lift every player's numbers. Each stat is then compared
with every other player in the same role, same year, and same result (winners with winners, losers with losers),
so a mid who played well in a lost final scores well. A game's value is the average of its stats. Domestic games
count at that league's strength (LCK about 1.0, LEC/LCS lower: beating a weaker lane opponent is worth less);
international games count double, as in the results half. Career value = weighted average, pulled toward 0 for
players with few big games (K = 30 games).

Writes data/csv/v16_big_own.csv (Link, lane_big, big_games). Scored with BIGOWN16=<own share> BIGLANE16=1."""
import os, sys
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import score

CSV = score.CSV
K = 30
RG = {"Champions": "LCK", "LCK": "LCK", "LPL": "LPL", "LEC": "LEC", "EU LCS": "LEC", "LCS": "LCS", "NA LCS": "LCS",
      "LMS": "LMS", "LTA North": "LCS", "LTA": "LCS"}
INTL = r"World Championship|Mid-Season Invitational|First Stand|Mid-Season Cup"


def main():
    cl = pd.read_csv(os.path.join(CSV, os.environ.get("CLUTCH_FILE", "clutch_v16intl.csv")))
    b5 = cl[cl.kind == "bo5"].drop_duplicates("match")[["match", "Page", "year"]]
    g = pd.read_csv(os.path.join(CSV, "games_all.csv"), usecols=["Page", "Link", "Role", "Team", "GameId", "Kills", "Deaths",
                                                                  "Assists", "Gold", "Dmg", "Win"])
    g["match"] = g.GameId.str.rsplit("_", n=1).str[0]
    g = g[g.match.isin(set(b5.match)) & g.Win.isin(["Yes", "No"])].copy()
    g["Link"] = [score.redirect(l) for l in g.Link]
    n = g.groupby("GameId").agg(t=("Team", "nunique"), r=("Role", "size"))
    g = g[g.GameId.isin(n[(n.t == 2) & (n.r == 10)].index)]
    for c, tot in [("Kills", "tk"), ("Deaths", "td"), ("Gold", "tg"), ("Dmg", "tdm")]:
        g[tot] = g.groupby(["GameId", "Team"])[c].transform(lambda x: x.sum(min_count=5))
    g["gs"] = g.Gold / g.tg
    g["kp"] = (g.Kills + g.Assists) / g.tk.replace(0, np.nan)
    g["ds"] = g.Deaths / g.td.replace(0, np.nan)
    g["dm"] = g.Dmg / g.tdm
    opp = g[["GameId", "Role", "Team", "gs", "kp", "ds", "dm"]]
    m = g.merge(opp, on=["GameId", "Role"], suffixes=("", "_o"))
    m = m[m.Team != m.Team_o].copy()
    m["gold_share"] = m.gs - m.gs_o
    m["kill_share"] = m.kp - m.kp_o
    m["deaths"] = m.ds_o - m.ds
    m["damage_share"] = m.dm - m.dm_o
    m["year"] = m.match.map(b5.set_index("match").year).astype(int)
    stats = ["gold_share", "kill_share", "deaths", "damage_share"]
    if os.environ.get("RAW16"):   # raw differences with the lane opponent instead of shares of the team's totals
        o2 = g[["GameId", "Role", "Team", "Gold", "Kills", "Assists", "Deaths", "Dmg"]]
        m = m.merge(o2, left_on=["GameId", "Role", "Team_o"], right_on=["GameId", "Role", "Team"], suffixes=("", "_r"))
        m["gold_share"] = m.Gold - m.Gold_r
        m["kill_share"] = (m.Kills + m.Assists) - (m.Kills_r + m.Assists_r)
        m["deaths"] = m.Deaths_r - m.Deaths
        m["damage_share"] = m.Dmg - m.Dmg_r
    for s in stats:
        grp = m.groupby(["Role", "year", "Win"])[s]
        m["z_" + s] = ((m[s] - grp.transform("mean")) / grp.transform("std")).clip(-3, 3)
    m["v"] = m[["z_" + s for s in stats]].mean(axis=1)
    intl = m.Page.str.contains(INTL, regex=True)
    st = pd.read_csv(os.path.join(CSV, "region_strength.csv"), index_col=0)
    rg = m.Page.str.extract(r"^([^/]+)/")[0].map(RG)
    sw = np.array([st.loc[y, r] if (isinstance(r, str) and r in st.columns and y in st.index) else 1.0
                   for y, r in zip(m.year, rg)], dtype=float)
    m["v"] = np.where(intl, m.v, m.v * sw)
    m["w"] = np.where(intl, 2.0, 1.0)
    m = m.dropna(subset=["v"])
    out = m.groupby("Link").apply(lambda d: pd.Series({"lane_big": (d.v * d.w).sum() / (d.w.sum() + K),
                                                       "big_games": len(d)}), include_groups=False).reset_index()
    out.to_csv(os.path.join(CSV, "v16_big_own.csv"), index=False)
    if os.environ.get("DUMP"):
        m.to_pickle(os.environ["DUMP"])
    print(len(m), "player-games in", m.GameId.nunique(), "big games")
    print(out[out.big_games >= 60].sort_values("lane_big", ascending=False).head(20).round(3).to_string(index=False))
    for p in ["ShowMaker", "Rookie", "Perkz", "Mata", "Knight (Zhuo Ding)", "Ruler", "Faker", "Chovy", "Caps"]:
        r = out[out.Link == p]
        if len(r):
            print(p, r.lane_big.round(3).iloc[0], int(r.big_games.iloc[0]),
                  "rank", int((out[out.big_games >= 60].lane_big > r.lane_big.iloc[0]).sum()) + 1)


if __name__ == "__main__":
    main()
