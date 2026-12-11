"""C6 robustness. (a) debut lift vs a fairer baseline: his own domestic games in the 120 days before the event (not the
whole year), and the same for later events. (k) kills per minute and game length in playoffs vs regular season, with
each TEAM-YEAR compared with itself (team-year fixed effects), so better teams being in playoffs can't explain it."""
import sys, json, numpy as np, pandas as pd, statsmodels.formula.api as smf
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v2"); import base, n0_playergames as n0
rng = np.random.default_rng(66); out = {}
P = n0.load()
L = P[P.lane_res.notna()].copy()
I = L[L.intl & L.OverviewPage.str.contains("World Championship|Mid-Season")].copy(); I["ev"] = I.OverviewPage.str.split("/").str[0]
E = I.groupby(["player", "ev"]).agg(start=("t", "min"), lane=("lane_res", "mean"), n=("lane_res", "size")).reset_index()
D = L[~L.intl & ~L.playoff][["player", "t", "lane_res"]]
base_ = []
for r in E.itertuples():
    d = D[(D.player == r.player) & (D.t < r.start) & (D.t >= r.start - pd.Timedelta(days=120))]
    base_.append(d.lane_res.mean() if len(d) >= 8 else np.nan)
E["pre"] = base_; E = E.dropna(subset=["pre"]); E["lift"] = E.lane - E.pre
E["debut"] = (E.start == E.groupby("player").start.transform("min")).astype(int)
pp = E.groupby(["player", "debut"]).lift.mean().unstack().dropna(); d = pp[1] - pp[0]
boot = [d.sample(len(d), replace=True, random_state=int(rng.integers(1e9))).mean() for _ in range(2000)]
out["a_debut_vs_pre_event_form"] = dict(players=len(d), debut_lift=round(pp[1].mean(), 1), later_lift=round(pp[0].mean(), 1), diff=round(d.mean(), 1), ci=[round(x, 1) for x in np.percentile(boot, [2.5, 97.5])])
pd.DataFrame(dict(event=["first Worlds/MSI", "later Worlds/MSI"], lane_gold_vs_own_form=[round(pp[1].mean(), 1), round(pp[0].mean(), 1)], players=len(d))).to_csv("c6a_graph_debut_lane.csv", index=False)
K = P.drop_duplicates(["GameId", "Team"]).copy(); K = K[K.team_kills.notna() & K.gamelength.notna() & ~K.intl]
tk = K.groupby("GameId").team_kills.sum(); K["kpm"] = K.GameId.map(tk) / (K.gamelength / 60); K["mins"] = K.gamelength / 60
K["ty"] = K.Team + "_" + K.year.astype(str); K["oty"] = K.opp_team + "_" + K.year.astype(str); K["gap"] = (K.exp - 0.5).abs()
# --- fixes (2 Dec): (a) every debutant, not only players who came back (no survivorship), vs his pre-event form.
#     (k) within team-year: each team-year's playoff average minus its own regular-season average.
allf = E[E.debut == 1].lift
bt = [allf.sample(len(allf), replace=True, random_state=int(rng.integers(1e9))).mean() for _ in range(2000)]
out["a_all_debutants_vs_pre_event_form"] = dict(players=len(allf), lift=round(allf.mean(), 1), ci=[round(x, 1) for x in np.percentile(bt, [2.5, 97.5])])
lat = E[E.debut == 0].lift
bt = [lat.sample(len(lat), replace=True, random_state=int(rng.integers(1e9))).mean() for _ in range(2000)]
out["a_all_later_events_vs_pre_event_form"] = dict(player_events=len(lat), lift=round(lat.mean(), 1), ci=[round(x, 1) for x in np.percentile(bt, [2.5, 97.5])])
w = K.groupby(["ty", "playoff"])[["kpm", "mins"]].mean().unstack().dropna()
for y in ("kpm", "mins"):
    dd = w[(y, True)] - w[(y, False)]; bt = [dd.sample(len(dd), replace=True, random_state=int(rng.integers(1e9))).mean() for _ in range(2000)]
    out[f"k_{y}_within_team_year"] = dict(team_years=len(dd), regular=round(w[(y, False)].mean(), 3), playoffs=round(w[(y, True)].mean(), 3), diff=round(dd.mean(), 3), ci=[round(x, 3) for x in np.percentile(bt, [2.5, 97.5])])
for k in ("k_kpm_same_team_year", "k_mins_same_team_year"): out.pop(k, None)
pd.DataFrame([dict(measure=y, **out[f"k_{y}_within_team_year"]) for y in ("kpm", "mins")]).to_csv("c6k_graph_playoffs_vs_regular_pace.csv", index=False)
json.dump(out, open("c6b_robust.json", "w"), indent=1); print(json.dumps(out, indent=1))
