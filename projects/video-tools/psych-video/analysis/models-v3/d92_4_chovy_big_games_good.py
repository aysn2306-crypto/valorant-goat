import sys, numpy as np, pandas as pd
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v2"); import base
P = pd.read_pickle(base.CACHE + "/c7_rated.pkl"); P["player"] = base.canon(P.player)
M = P[(P.Role == "Mid") & (P.year >= 2018)].copy()
M["cspm"] = M.CS / (M.gamelength / 60); M["kda"] = (M.kills + M.assists) / M.deaths.clip(lower=1)
M["big"] = M.playoff | M.intl
stats = {"skill": "Skill rating", "skill_vs_own": "Skill vs his own year", "kp": "kill participation", "dshare": "damage share", "deaths": "deaths per game",
         "kda": "KDA", "cspm": "CS per minute", "gold_share": "gold share", "xpd15": "XP lead at 15", "csd15": "CS lead at 15"}
rng = np.random.default_rng(3)
def diff(s, c):
    a = s[s.big][c].dropna().values; b = s[~s.big][c].dropna().values
    bs = [rng.choice(a, len(a)).mean() - rng.choice(b, len(b)).mean() for _ in range(1000)]
    return a.mean(), b.mean(), a.mean() - b.mean(), np.percentile(bs, [5, 95])
c = M[M.player == "Chovy"]
print("Chovy big games", int(c.big.sum()), "regular", int((~c.big).sum()))
rows = []
peers = M.groupby("player").filter(lambda s: s.big.sum() >= 100 and (~s.big).sum() >= 200)
for k, lab in stats.items():
    big, reg, d, ci = diff(c, k)
    g = peers.groupby("player").apply(lambda s: s[s.big][k].mean() - s[~s.big][k].mean())
    better = (-g if k == "deaths" else g)
    rank = int((better > (-d if k == "deaths" else d)).sum() + 1)
    rows.append(dict(stat=lab, big=round(big, 3), regular=round(reg, 3), diff=round(d, 3), lo=round(ci[0], 3), hi=round(ci[1], 3), rank_of=f"{rank} of {len(g)}"))
T = pd.DataFrame(rows); print(T.to_string(index=False)); T.to_csv("/mnt/project-files/psych-video/analysis/models-v3/d92_4_chovy_big_vs_regular.csv", index=False)
print(sorted(peers.player.unique()))
# skill in big games: rank among mids (level, not change)
lv = peers[peers.big].groupby("player").skill.agg(["mean", "size"]).sort_values("mean", ascending=False); lv["rank"] = range(1, len(lv) + 1)
print(lv.round(2).head(12).to_string())
lv.round(3).to_csv("/mnt/project-files/psych-video/analysis/models-v3/d92_4_mids_big_game_skill_level.csv")
# MSI runs and LCK finals
for pg in ["2024 Mid-Season Invitational", "2025 Mid-Season Invitational"]:
    e = M[M.OverviewPage.str.startswith(pg)]
    r = e.groupby("player").skill.agg(["mean", "size"]); r = r[r["size"] >= 5].sort_values("mean", ascending=False); r["rank"] = range(1, len(r) + 1)
    print(pg, r.loc["Chovy"].round(2).to_dict(), "of", len(r), "mids with 5+ games"); print(r.head(4).round(2).to_string())
lf = c[c.league.eq("LCK") & c.final]
print("LCK finals games", len(lf), "skill", round(lf.skill.mean(), 2), "win", round(lf.win.mean(), 2), lf.OverviewPage.unique().tolist())
