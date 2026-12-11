"""M11 'Deeper than KDA' version of the choking tests (ay n14): uses the opponent-adjusted lane result from m5
(gold lead at 15 minus what the two players' lane ratings predicted).
1. Skill vs dip reliability: how stable is a player's lane level (odd vs even regular games) next to how stable his
   big-game dip is (odd vs even best-of-five series). Same yardstick for both, so the scatter in [8gh] is fair.
2. Does pressure widen the spread? If pressure makes some players freeze and others rise, the lane results in
   best-of-fives should be MORE spread out than in normal games (standard deviation by role, bootstrap range).
3. [8f] Chovy in the series his team lost as the favourite: his lane result vs his four teammates', with Faker and
   the other stars, and how unusual Chovy's gap is (bootstrap and rank among every player with 6+ such series)."""
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v2"); import base
R = pd.read_pickle(base.CACHE + "/lane_res.pkl")
MAJ = ["LCK", "LPL", "LEC", "EU LCS", "LCS", "NA LCS", "WLDs", "MSI"]
R = R[R.league.isin(MAJ)].copy()
R["day"] = R.date.dt.floor("D")
tm = R[["gameid", "teamname", "day", "result", "league"]].drop_duplicates(["gameid", "teamname"])
two = tm.groupby("gameid").teamname.apply(lambda x: "|".join(sorted(x))).rename("pair")
tm = tm.join(two, on="gameid")
ser = tm.groupby(["pair", "day", "teamname"]).result.sum().unstack("teamname")
wins = tm.groupby(["pair", "day", "teamname"]).result.sum().reset_index().groupby(["pair", "day"]).result.max()
big_keys = set(wins[wins == 3].index)
gkey = tm.drop_duplicates("gameid").set_index("gameid")[["pair", "day"]]
R = R.join(gkey, on="gameid", rsuffix="_g")
R["big"] = [(p, d) in big_keys for p, d in zip(R.pair, R.day_g)]
R["series"] = R.pair + "|" + R.day_g.astype(str)
rng = np.random.default_rng(13); out = {}
# 1. reliability
reg = R[~R.big].sort_values("date").copy(); reg["k"] = reg.groupby("pname").cumcount()
cnt = reg.groupby("pname").size(); keep_r = cnt[cnt >= 100].index
hr = reg[reg.pname.isin(keep_r)].groupby(["pname", reg.k % 2]).golddiffat15.mean().unstack()
big = R[R.big].copy()
bs = big.groupby(["pname", "series"]).agg(res=("res", "mean"), date=("date", "min")).reset_index().sort_values("date")
bs["k"] = bs.groupby("pname").cumcount()
c2 = bs.groupby("pname").size(); keep_b = c2[c2 >= 20].index
hb = bs[bs.pname.isin(keep_b)].groupby(["pname", bs.k % 2]).res.mean().unstack()
def boot_r(h):
    L = h.index.values; v = []
    for _ in range(2000):
        s = h.loc[L[rng.integers(0, len(L), len(L))]]; v.append(np.corrcoef(s[0], s[1])[0, 1])
    return [round(x, 2) for x in np.percentile(v, [2.5, 97.5])]
out["reliability"] = dict(
    lane_level_normal_games=dict(players=len(hr), r=round(np.corrcoef(hr[0], hr[1])[0, 1], 2), ci=boot_r(hr)),
    big_series_lane_dip=dict(players=len(hb), r=round(np.corrcoef(hb[0], hb[1])[0, 1], 2), ci=boot_r(hb)))
pd.DataFrame({"normal_a": hr[0], "normal_b": hr[1]}).join(pd.DataFrame({"big_a": hb[0], "big_b": hb[1]}), how="outer").round(1).to_csv("scatter_points_lane.csv")
# 2. spread
sp = {}
for pos, g in R.groupby("position"):
    a, b = g[g.big].res.values, g[~g.big].res.values
    bb = [np.std(a[rng.integers(0, len(a), len(a))]) - np.std(b[rng.integers(0, len(b), len(b))]) for _ in range(1000)]
    sp[pos] = dict(big_games=len(a), sd_big=round(np.std(a)), sd_normal=round(np.std(b)), diff=round(np.std(a) - np.std(b)),
                   ci=[round(x) for x in np.percentile(bb, [2.5, 97.5])])
out["spread_big_vs_normal"] = sp
# 3. favourite losses: need Elo favourite per series -> Leaguepedia series matched by day and the player's team result
S = base.series(); S = S[S.need == 3].copy(); S["day"] = S.t.dt.floor("D")
def fav_loss_days(team_names):
    rows = []
    for s in S.itertuples():
        for side, nm, won, p in (("a", s.a, s.wa == 3, s.pa_series), ("b", s.b, s.wb == 3, 1 - s.pa_series)):
            if nm in team_names and (not won) and p > 0.5: rows.append(s.day)
    return set(rows)
def player_fav(p, teams):
    days = fav_loss_days(teams)
    me = big[(big.pname == p) & big.day_g.isin(days | {d + pd.Timedelta(days=1) for d in days})]
    rows = []
    for sk, g in me.groupby("series"):
        team = g.teamname.iloc[0]
        mates = big[(big.series == sk) & (big.teamname == team) & (big.pname != p)]
        rows.append(dict(series=sk, own=g.res.mean(), mates=mates.groupby("pname").res.mean().mean()))
    D = pd.DataFrame(rows)
    if D.empty: return None
    gap = (D.own - D.mates).values
    bsg = [gap[rng.integers(0, len(gap), len(gap))].mean() for _ in range(3000)]
    return dict(series=len(D), own=round(D.own.mean()), teammates=round(D.mates.mean()), gap=round(gap.mean()),
                gap_ci=[round(x) for x in np.percentile(bsg, [2.5, 97.5])])
GENG = {"Gen.G", "Griffin", "DRX", "Hanwha Life Esports", "Gen.G Esports"}
out["fav_losses_lane"] = {"Chovy": player_fav("Chovy", GENG),
                          "Faker": player_fav("Faker", {"T1", "SK Telecom T1"}),
                          "Knight": player_fav("Knight", {"Bilibili Gaming", "Top Esports", "JD Gaming"}),
                          "Ruler": player_fav("Ruler", {"Gen.G", "Samsung Galaxy", "JD Gaming"}),
                          "ShowMaker": player_fav("ShowMaker", {"DAMWON Gaming", "DWG KIA", "Dplus KIA", "Dplus Kia"})}
json.dump(out, open("m11_lane_dip.json", "w"), indent=1, default=str)
print(json.dumps(out, indent=1, default=str))
