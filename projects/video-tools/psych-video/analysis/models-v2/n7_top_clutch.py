"""N7 (ay 2 Dec 06:29, after Caedrel's take): the CLUTCH side for top laners. Zeus vs Kiin ('Kiin consistent all year,
Zeus higher peaks when it matters'), and Bin (the League model's most clutch top laner: +0.93 big series won above
expected per 10, research/data/clutch_v15_3_per10.csv; Zeus +0.75, Kiin -0.14).
Per top laner with 60+ big games (playoffs, knockouts, Worlds, MSI) with Oracle's Elixir gold at 15:
 1. Year-round: lane gold at 15 vs the lane model in normal games, and game-to-game spread (lower = more consistent).
 2. Big games vs his own normal that year (as N2b), split into the team's lift and his own part (vs his teammates in
    the same games, as N2c), and by team era (Zeus at T1 vs Hanwha: if the lift follows him, it's his).
 3. Peaks: how often he wins lane by 1,000+ gold at 15, big vs normal; his 90th-percentile game.
 4. When his team is behind 1,000+ at 15 in big games: wins vs the win-chance model, and his share of the team's damage
    vs his own share when behind in normal games.
Note: no LPL gold at 15 for 2022-2025, so Bin's lane numbers are 2019-2021, 2026 and internationals only."""
import sys, json, numpy as np, pandas as pd, statsmodels.formula.api as smf
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v2"); import base, n0_playergames as n0
P = n0.load()
P["big"] = (P.playoff | P.intl).astype(int)
# win chance from 15 (as N1)
T = P[P.team_gd15.notna()].copy(); T["gd"] = T.team_gd15 / 1000
T["era"] = pd.cut(T.year, [2013, 2017, 2021, 2026], labels=["a", "b", "c"]).astype(str)
fit = T.drop_duplicates("GameId"); m = smf.logit("win ~ gd:C(era) + C(era) + elo_logit", data=fit).fit(disp=0)
P.loc[T.index, "p15"] = m.predict(T)
L = P[P.lane_res.notna()].copy()
L["tavg"] = L.groupby(["GameId", "Team"]).lane_res.transform("mean"); L["n5"] = L.groupby(["GameId", "Team"]).lane_res.transform("size")
L["dev"] = np.where(L.n5 == 5, L.lane_res - L.tavg, np.nan)
own = L[L.big == 0].groupby(["player", "year"]).agg(on=("lane_res", "mean"), od=("dev", "mean"), ot=("tavg", "mean"), odmg=("damageshare", "mean"))
L = L.join(own, on=["player", "year"])
top = L[L.Role == "Top"]
nb = top[top.big == 1].groupby("player").size(); players = nb[nb >= 60].index
def r0(x): return None if x is None or pd.isna(x) else round(float(x))
def ci(x):
    x = x.dropna()
    if len(x) == 0: return (None, None)
    return r0(x.mean()), (r0(1.96 * x.std() / np.sqrt(len(x))) if len(x) > 1 else 0)
rows = []
for p in players:
    d = top[top.player == p]; b = d[(d.big == 1) & d.on.notna()]; n = d[d.big == 0]
    if len(n) < 30 or len(b) < 20: continue
    tot = b.lane_res - b.on; team = b.tavg - b.ot; pers = b.dev - b.od
    beh_b = P[(P.player == p) & (P.big == 1) & (P.team_gd15 <= -1000)]; beh_n = P[(P.player == p) & (P.big == 0) & (P.team_gd15 <= -1000)]
    rows.append(dict(player=p, teams=", ".join(d.Team.value_counts().index[:3]), years=f"{d.year.min()}-{d.year.max()}", big_games=len(b), normal_games=len(n),
                     normal_level=r0(n.lane_res.mean()), normal_spread_sd=r0(n.lane_res.std()),
                     big_vs_own=ci(tot), team_part=ci(team), personal_part=ci(pers),
                     lane_win_1000_normal_pct=round(100 * (n.golddiffat15 >= 1000).mean(), 1), lane_win_1000_big_pct=round(100 * (b.golddiffat15 >= 1000).mean(), 1),
                     p90_normal=r0(n.lane_res.quantile(.9)), p90_big=r0(b.lane_res.quantile(.9)),
                     behind_big_games=len(beh_b), behind_big_won=int(beh_b.win.sum()), behind_big_expected=round(beh_b.p15.sum(), 1),
                     behind_big_dmg_vs_behind_normal_pts=round(100 * (beh_b.damageshare.mean() - beh_n.damageshare.mean()), 1) if beh_b.damageshare.notna().sum() > 5 else None))
R = pd.DataFrame(rows).sort_values("personal_part", key=lambda s: s.map(lambda v: -1e9 if v[0] is None else v[0]), ascending=False)
R.to_csv("n7_top_laners_big_games.csv", index=False)
# era split for Zeus (T1 vs Hanwha) and Kiin (Afreeca/KT vs Gen.G), Bin (SN vs BLG)
era = []
for p in ("Zeus", "Kiin", "Bin (Chen Ze-Bin)", "Doran (Choi Hyeon-jun)", "TheShy", "369"):
    d = top[(top.player == p) & (top.big == 1) & top.on.notna()]
    for tm, dd in d.groupby("Team"):
        if len(dd) < 10: continue
        era.append(dict(player=p, team=tm, years=f"{dd.year.min()}-{dd.year.max()}", big_games=len(dd), big_vs_own=ci(dd.lane_res - dd.on), team_part=ci(dd.tavg - dd.ot), personal_part=ci(dd.dev - dd.od)))
E = pd.DataFrame(era); E.to_csv("n7_top_laners_by_team.csv", index=False)
# by year for the three
yr = []
for p in ("Zeus", "Kiin", "Bin (Chen Ze-Bin)"):
    d = top[(top.player == p) & top.on.notna()]
    for y, dd in d.groupby("year"):
        b = dd[dd.big == 1]
        if len(b) < 8: continue
        yr.append(dict(player=p, year=y, team=b.Team.value_counts().index[0], big_games=len(b), normal_level=r0(dd[dd.big == 0].lane_res.mean()),
                       big_vs_own=r0((b.lane_res - b.on).mean()), personal_part=r0((b.dev - b.od).mean())))
Y = pd.DataFrame(yr); Y.to_csv("n7_zeus_kiin_bin_by_year.csv", index=False)
# where they rank among top laners (personal part), and the shrunk career number from N2b for comparison
nb2 = pd.read_csv("n2b_who_lane_gold.csv", index_col=0)
out = dict(top_laners=len(R), table=R.to_dict("records"), by_team=E.to_dict("records"), by_year=Y.to_dict("records"),
           n2b_shrunk={p: nb2.loc[p, ["big_games", "raw", "shrunk", "shrunk_lo", "shrunk_hi"]].round(1).to_dict() for p in ("Zeus", "Kiin", "Bin (Chen Ze-Bin)", "TheShy", "Doran (Choi Hyeon-jun)", "369") if p in nb2.index},
           top_rank_personal=list(R.player))
json.dump(out, open("n7_top_clutch.json", "w"), indent=1, default=str)
pd.set_option("display.width", 260)
print(R.drop(columns=["teams"]).to_string()); print(E.to_string()); print(Y.to_string()); print(json.dumps(out["n2b_shrunk"], indent=0))
