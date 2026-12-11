"""D92-10 (ay G18-G20): comfort per player, is 'fewer than 5' fair for rarely played, a SIMPLE comfort vs rarely-played
comparison for late picks in big games (won vs Elo-expected, no fixed effects), and real examples each way.
Counts = earlier STAGE games (Leaguepedia official matches). Late = picks 7-10. Big = playoffs, internationals or facing
elimination (n0 'important'). High spread = matchup spread above average (as c12/c19/c22)."""
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v2"); import base, n0_playergames as n0
A = n0.load().sort_values(["player", "t", "GameId"]).reset_index(drop=True)
rank, share, tot = np.zeros(len(A), int), np.zeros(len(A)), np.zeros(len(A), int)
cur, cnt, n = None, {}, 0
for i, (pl, ch) in enumerate(zip(A.player.values, A.Champion.values)):
    if pl != cur: cur, cnt, n = pl, {}, 0
    c = cnt.get(ch, 0); rank[i] = 1 + sum(1 for v in cnt.values() if v > c); share[i] = c / n if n else 0; tot[i] = n
    cnt[ch] = c + 1; n += 1
A["own_rank"], A["share"], A["career"] = rank, share, tot
P = A[(A.year >= 2017) & A.slot.notna()].copy()
R7 = pd.read_pickle(base.CACHE + "/c7_rated.pkl")[["GameId", "player", "skill"]]
P = P.merge(R7, on=["GameId", "player"], how="left")
P["spread_z"] = (P.spread - P.spread.mean()) / P.spread.std()
L = P[(P.slot >= 7) & (P.important == 1)].copy()
L["comfort_top3"] = (L.own_rank <= 3) & (L.prior_champ >= 5)
L["comfort_10"] = L.prior_champ >= 10
L["comfort_share"] = (L.share >= 0.05) & (L.prior_champ >= 5)
L["rare_hs"] = (L.prior_champ <= 4) & (L.spread_z > 0)
L["rare_safe"] = (L.prior_champ <= 4) & (L.spread_z <= 0)
def row(d, lab):
    return dict(group=lab, picks=len(d), won=int(d.win.sum()), elo_expected=round(d.exp.sum(), 1), win_pct=round(100 * d.win.mean(), 1),
                expected_pct=round(100 * d.exp.mean(), 1), above=round(100 * (d.win.mean() - d.exp.mean()), 1),
                range=[round(100 * (d.win.mean() - d.exp.mean()) - 196 * np.sqrt((d.exp * (1 - d.exp)).sum()) / len(d), 1),
                       round(100 * (d.win.mean() - d.exp.mean()) + 196 * np.sqrt((d.exp * (1 - d.exp)).sum()) / len(d), 1)],
                skill=round(d.skill.mean(), 2), median_career_games=int(d.career.median()))
out = {"simple_all_2017_26": [], "simple_fearless_2025_26": [], "veterans_300plus": []}
for key, D in (("simple_all_2017_26", L), ("simple_fearless_2025_26", L[L.year >= 2025]), ("veterans_300plus", L[L.career >= 300])):
    for col, lab in (("comfort_top3", "comfort: his own top 3 (5+ games)"), ("comfort_10", "comfort: 10+ stage games"), ("comfort_share", "comfort: 5%+ of his stage games"),
                     ("rare_hs", "rarely played (0-4), high spread"), ("rare_safe", "rarely played (0-4), blind-safe")):
        out[key].append(row(D[D[col]], lab))
for k in out: print(k); print(pd.DataFrame(out[k]).to_string(index=False))
# how rare is 'fewer than 5' vs '5 or fewer' for late big picks, by career size
L["band"] = pd.cut(L.career, [0, 100, 300, 600, 3000], labels=["<100", "100-299", "300-599", "600+"])
fr = L.groupby("band", observed=True).agg(picks=("win", "size"), pct_0_4=("prior_champ", lambda s: round(100 * (s <= 4).mean(), 1)),
                                           pct_0_5=("prior_champ", lambda s: round(100 * (s <= 5).mean(), 1)), median_prior=("prior_champ", "median"))
print(fr); out["rarity_by_career"] = fr.reset_index().astype(str).to_dict("records")
# examples: Worlds/MSI knockouts and domestic finals, 2019-26
E = L[(L.year >= 2019) & ((L.intl & L.playoff) | L.final | (L.intl & (L.facing_elim == 1)))].dropna(subset=["skill"])
cols = ["t", "OverviewPage", "Team", "opp_team", "player", "Role", "Champion", "slot", "prior_champ", "own_rank", "exp", "win", "skill", "n"]
ex_rare = E[E.rare_hs & (E.win == 1)].sort_values("skill", ascending=False)[cols].head(12)
ex_comf = E[E.comfort_top3 & (E.win == 1)].sort_values("skill", ascending=False)[cols].head(12)
ex_rare_fail = E[E.rare_hs & (E.win == 0)].sort_values("skill")[cols].head(6)
pd.set_option("display.width", 250)
print("RARE HIGH-SPREAD THAT WORKED"); print(ex_rare.round(2).to_string(index=False))
print("COMFORT THAT WORKED"); print(ex_comf.round(2).to_string(index=False))
print("RARE THAT FAILED"); print(ex_rare_fail.round(2).to_string(index=False))
pd.concat([ex_rare.assign(kind="rarely played high spread, won"), ex_comf.assign(kind="comfort (own top 3), won"), ex_rare_fail.assign(kind="rarely played high spread, lost")]).round(3).to_csv("/mnt/project-files/psych-video/analysis/models-v3/d92_10_examples_big_late_picks.csv", index=False)
json.dump(out, open("/mnt/project-files/psych-video/analysis/models-v3/d92_10_comfort_simple.json", "w"), indent=1, default=str)
