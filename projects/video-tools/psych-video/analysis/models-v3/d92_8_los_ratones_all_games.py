"""D92-8 (ay G15): every Los Ratones game in Oracle's Elixir (NLC and EMEA Masters 2025, LEC 2026), how often behind at 15
and how often they won from there, vs every other team in the same leagues. Tier-2 leagues have no Elo in our system, so
'behind' and 'expected' here come from a 15-minute state model WITHOUT Elo, fitted per league on all other teams:
team gold lead + kill lead at 15 (+ first dragon). LEC dots: c17 lane model (with Elo), unchanged."""
import numpy as np, pandas as pd, statsmodels.formula.api as smf, json
d = pd.read_csv("/mnt/project-files/psych-video/analysis/oracles-elixir-full/oe_at15_2025-2026.csv.gz",
                usecols=["gameid", "league", "year", "split", "date", "position", "teamname", "result", "golddiffat15", "killsat15", "opp_killsat15", "firstdragon"], low_memory=False)
t = d[(d.position == "team") & d.league.isin(["NLC", "EM", "LEC"])].dropna(subset=["golddiffat15", "killsat15", "opp_killsat15"]).copy()
t["g15"] = t.golddiffat15 / 1000; t["k15"] = t.killsat15 - t.opp_killsat15; t["fd"] = t.firstdragon.fillna(0.5)
t["lr"] = t.teamname.str.contains("Ratones", case=False)
out = {}; rows = []
for lg, s in t.groupby("league"):
    m = smf.logit("result ~ g15 + k15 + fd", s[~s.lr]).fit(disp=0)
    t.loc[s.index, "p15"] = m.predict(s)
t["behind"] = t.p15 < 0.5
def summ(s):
    b = s[s.behind]
    return dict(games=len(s), won=int(s.result.sum()), behind=int(len(b)), behind_pct=round(100 * len(b) / max(len(s), 1), 1),
                won_from_behind=int(b.result.sum()), expected_from_behind=round(b.p15.sum(), 1),
                comeback_rate=round(100 * b.result.mean(), 1) if len(b) else None, expected_rate=round(100 * b.p15.mean(), 1) if len(b) else None)
for lg in ["NLC", "EM", "LEC"]:
    s = t[t.league == lg]
    out[lg] = dict(los_ratones=summ(s[s.lr]), other_teams=summ(s[~s.lr]))
lr = t[t.lr & t.league.isin(["NLC", "EM"])]; ot = t[~t.lr & t.league.isin(["NLC", "EM"])]
out["tier2_total"] = dict(los_ratones=summ(lr), other_teams=summ(ot))
out["all_los_ratones"] = summ(t[t.lr])
# strong-team comparison in tier 2: every team with 70%+ wins and 20+ games in a league-year
g = t[~t.lr & t.league.isin(["NLC", "EM"])].groupby(["teamname", "league", "year"])
strong = [k for k, s in g if len(s) >= 20 and s.result.mean() >= 0.70]
ss = pd.concat([g.get_group(k) for k in strong]) if strong else t.iloc[:0]
out["tier2_other_teams_winning_70pct_plus"] = dict(teams=[f"{a} ({b} {c})" for a, b, c in strong], **summ(ss))
print(json.dumps(out, indent=1))
json.dump(out, open("/mnt/project-files/psych-video/analysis/models-v3/d92_8_los_ratones_all_games.json", "w"), indent=1)
t[t.lr][["date", "league", "split", "result", "golddiffat15", "k15", "p15", "behind"]].sort_values("date").round(3).to_csv("/mnt/project-files/psych-video/analysis/models-v3/d92_8_los_ratones_every_game.csv", index=False)
