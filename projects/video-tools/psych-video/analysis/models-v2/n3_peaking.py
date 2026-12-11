"""N3 (ay notes 24, 28): peaking, one clear test, and Gen.G and T1 on one comparable scale, season vs Worlds.
Problem with raw Worlds numbers: Elo can't see that Korea is stronger than other regions (regions only meet at
internationals), so every LCK team 'beats Elo' at Worlds. Fix, the way chess federations link rating pools:
 1. Region offsets: for each year, a logistic model of every Worlds/MSI game: result ~ Elo gap (fixed slope, as Elo)
    + a strength offset per region. The offset (in Elo points) is how much stronger that region was than its own
    Elo said. Every international expectation is then corrected by the two regions' offsets.
 2. For each team and year: results above the corrected expectation, per 100 games, in (a) its domestic league games
    (regular season + playoffs), (b) MSI, (c) Worlds. 'Per 100' = that year's games only, scaled to 100.
    Plus a tournament performance rating (chess TPR): the Elo at which the team's expected score against the
    opponents it actually faced equals what it scored.
 3. The clear test: 'peak' = Worlds over-performance minus domestic over-performance. If peaking were luck, a team's
    peak in one year would tell you nothing about the next. Year-to-year correlation over every team that went to
    back-to-back Worlds, with a bootstrap range and a permutation p-value. Then a luck-only simulation for T1 and
    Gen.G 2022-2025: replay every Worlds game from its corrected expectation 20,000 times.
 4. Out-of-sample check: does the 2022-2025 pattern predict 2026?"""
import sys, json, numpy as np, pandas as pd, statsmodels.api as sm
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v2"); import base
rng = np.random.default_rng(24)
G = base.games().copy()
G["league"] = G.OverviewPage.str.split("/").str[0]
dom = G[~G.intl]
reg = pd.concat([dom[["Team1", "year", "league"]].rename(columns={"Team1": "team"}), dom[["Team2", "year", "league"]].rename(columns={"Team2": "team"})])
team_reg = reg.groupby(["team", "year"]).league.agg(lambda x: x.value_counts().index[0])
def R(t, y):
    r = team_reg.get((t, y))
    if r is None: r = team_reg.get((t, y - 1), "other")
    return {"LCK": "LCK", "LPL": "LPL", "LEC": "LEC", "EU LCS": "LEC", "LCS": "LCS", "NA LCS": "LCS", "LTA North": "LCS", "LTA": "LCS"}.get(r, "other")
G["r1"] = [R(a, y) for a, y in zip(G.Team1, G.year)]; G["r2"] = [R(b, y) for b, y in zip(G.Team2, G.year)]
I = G[G.intl].copy()
REG = ["LCK", "LPL", "LEC", "LCS", "other"]
off = {}
C = np.log(10) / 400
for y, d in I.groupby("year"):
    X = pd.DataFrame({r: (d.r1 == r).astype(float) - (d.r2 == r).astype(float) for r in REG if r != "LPL"})
    off_ = sm.GLM(d.y1, X, family=sm.families.Binomial(), offset=C * (d.elo1 - d.elo2)).fit_regularized(alpha=0.002, L1_wt=0.0)
    o = dict(zip(X.columns, off_.params / C)); o["LPL"] = 0.0
    off[y] = o
out = {"region_offsets_elo_points_vs_LPL": {int(y): {k: round(v) for k, v in o.items()} for y, o in off.items() if y >= 2017}}
G["o1"] = [off.get(y, {}).get(r, 0) if i else 0 for y, r, i in zip(G.year, G.r1, G.intl)]
G["o2"] = [off.get(y, {}).get(r, 0) if i else 0 for y, r, i in zip(G.year, G.r2, G.intl)]
G["pc"] = 1 / (1 + 10 ** (-((G.elo1 + G.o1) - (G.elo2 + G.o2)) / 400))     # corrected expectation for Team1
# long format, one row per team per game
A = pd.DataFrame(dict(team=G.Team1, opp=G.Team2, year=G.year, t=G.t, y=G.y1, p=G.pc, p_raw=G.e1, opp_elo=G.elo2 + G.o2 - G.o1, own_elo=G.elo1, page=G.OverviewPage, intl=G.intl))
B = pd.DataFrame(dict(team=G.Team2, opp=G.Team1, year=G.year, t=G.t, y=1 - G.y1, p=1 - G.pc, p_raw=1 - G.e1, opp_elo=G.elo1 + G.o1 - G.o2, own_elo=G.elo2, page=G.OverviewPage, intl=G.intl))
L = pd.concat([A, B], ignore_index=True)
L["event"] = np.where(L.page.str.contains("World Championship"), "Worlds", np.where(L.page.str.contains("Mid-Season"), "MSI", np.where(L.intl, "other intl", "domestic")))
def tpr(d):
    """chess tournament performance rating: the R where sum E(R vs opponents) = score (+1 pretend draw at own rating)"""
    lo, hi = 800.0, 2600.0; s = d.y.sum() + 0.5; oe = np.r_[d.opp_elo.values, d.own_elo.mean()]
    for _ in range(60):
        mid = (lo + hi) / 2; e = (1 / (1 + 10 ** ((oe - mid) / 400))).sum()
        lo, hi = (mid, hi) if e < s else (lo, mid)
    return (lo + hi) / 2
def per100(d):
    v = d.y - d.p; n = len(v)
    return 100 * v.mean(), 100 * 1.96 * np.sqrt((d.p * (1 - d.p)).sum()) / n
rows = []
TEAMS = {"T1": ["T1", "SK Telecom T1"], "Gen.G": ["Gen.G", "Samsung Galaxy"], "BLG": ["Bilibili Gaming"], "HLE": ["Hanwha Life Esports"]}
for lab, names in TEAMS.items():
    for y in range(2017, 2027):
        for ev in ("domestic", "MSI", "Worlds"):
            d = L[L.team.isin(names) & (L.year == y) & (L.event == ev)]
            if len(d) < 4: continue
            m, ci = per100(d)
            rows.append(dict(team=lab, year=y, event=ev, games=len(d), won=int(d.y.sum()), expected=round(d.p.sum(), 1), per100=round(m, 1), per100_ci=round(ci, 1),
                             raw_elo_per100=round(100 * (d.y - d.p_raw).mean(), 1), tpr=round(tpr(d)), rating_going_in=round(d.sort_values("t").own_elo.iloc[0])))
E = pd.DataFrame(rows)
E.to_csv("n3_t1_geng_season_msi_worlds.csv", index=False)
# ---- the clear test: peak = Worlds per100 - domestic per100, every team, back-to-back Worlds
pk = []
for (t, y), d in L[L.event.isin(["Worlds", "domestic"])].groupby(["team", "year"]):
    w = d[d.event == "Worlds"]; h = d[d.event == "domestic"]
    if len(w) >= 5 and len(h) >= 15:
        pk.append(dict(team=t, year=y, worlds_games=len(w), worlds=100 * (w.y - w.p).mean(), home=100 * (h.y - h.p).mean(),
                       se=100 * np.sqrt((w.p * (1 - w.p)).sum() / len(w) ** 2 + (h.p * (1 - h.p)).sum() / len(h) ** 2)))
PK = pd.DataFrame(pk); PK["peak"] = PK.worlds - PK.home
PK["team"] = PK.team.replace({"SK Telecom T1": "T1", "Samsung Galaxy": "Gen.G"})
pairs = PK.merge(PK.assign(year=PK.year - 1), on=["team", "year"], suffixes=("", "_next"))
r = pairs.peak.corr(pairs.peak_next)
bs = [pairs.sample(len(pairs), replace=True, random_state=int(rng.integers(1e9))).pipe(lambda d: d.peak.corr(d.peak_next)) for _ in range(4000)]
perm = [np.corrcoef(pairs.peak, rng.permutation(pairs.peak_next.values))[0, 1] for _ in range(4000)]
# how much of the spread in 'peak' is real (DerSimonian-Laird)
w_ = 1 / PK.se ** 2; mu = (w_ * PK.peak).sum() / w_.sum(); Q = (w_ * (PK.peak - mu) ** 2).sum()
tau2 = max(0, (Q - (len(PK) - 1)) / (w_.sum() - (w_ ** 2).sum() / w_.sum()))
out["clear_test"] = dict(team_years=len(PK), back_to_back_pairs=len(pairs), year_to_next_r=round(r, 3), r_ci=[round(float(x), 3) for x in np.percentile(bs, [2.5, 97.5])],
                         permutation_p_one_sided=round(float(np.mean(np.array(perm) >= r)), 4), average_peak=round(mu, 1), luck_sd=round(float(np.sqrt((PK.se ** 2).mean())), 1),
                         observed_sd=round(float(PK.peak.std()), 1), real_sd=round(float(np.sqrt(tau2)), 1))
# regression to the mean slope (next year's peak on this year's)
sl = np.polyfit(pairs.peak, pairs.peak_next, 1)[0]; out["clear_test"]["slope_next_on_this"] = round(sl, 2)
PK.round(1).to_csv("n3_peak_all_team_years.csv", index=False)
# ---- T1 and Gen.G 2022-2025: luck-only replay of every Worlds game (and their domestic games)
sim = {}
for lab in ("T1", "Gen.G"):
    d = L[L.team.isin(TEAMS[lab]) & L.year.between(2022, 2025) & L.event.isin(["Worlds", "domestic"])]
    obs = PK[(PK.team == lab) & PK.year.between(2022, 2025)].set_index("year").peak
    ps = {y: (g[g.event == "Worlds"].p.values, g[g.event == "domestic"].p.values) for y, g in d.groupby("year")}
    hits_avg, hits_each = 0, 0; N = 20000
    for _ in range(N):
        pk_s = []
        for y in obs.index:
            pw, ph = ps[y]
            sw = (rng.random(len(pw)) < pw).astype(float); sh = (rng.random(len(ph)) < ph).astype(float)
            pk_s.append(100 * (sw - pw).mean() - 100 * (sh - ph).mean())
        pk_s = np.array(pk_s)
        if lab == "T1":
            hits_avg += pk_s.mean() >= obs.mean(); hits_each += np.all(pk_s > 0)
        else:
            hits_avg += pk_s.mean() <= obs.mean(); hits_each += np.all(pk_s < 0)
    sim[lab] = dict(peak_by_year={int(k): round(v, 1) for k, v in obs.items()}, average=round(obs.mean(), 1),
                    luck_chance_of_an_average_this_extreme_pct=round(100 * hits_avg / N, 2), luck_chance_every_year_same_side_pct=round(100 * hits_each / N, 2))
out["t1_geng_2022_2025_luck_replay"] = sim
# ---- out of sample: 2026
out["out_of_sample_2026"] = PK[PK.team.isin(["T1", "Gen.G"]) & (PK.year == 2026)].round(1).to_dict("records")
# all teams: does the 2022-2025 average peak predict 2026?
hist = PK[PK.year.between(2022, 2025)].groupby("team").peak.mean(); nxt = PK[PK.year == 2026].set_index("team").peak
both = pd.concat([hist.rename("past"), nxt.rename("y2026")], axis=1).dropna()
out["out_of_sample_2026_all_teams"] = dict(teams=len(both), r=round(both.past.corr(both.y2026), 3), rows=both.round(1).reset_index().to_dict("records"))
json.dump(out, open("n3_peaking.json", "w"), indent=1, default=str)
print(json.dumps(out, indent=1, default=str))
print(E[E.team.isin(["T1", "Gen.G"]) & (E.year >= 2022)].to_string())
# ---- TPR gap (Worlds minus domestic, Elo points) with bootstrap ranges, T1 and Gen.G 2022-2026
gap = []
for lab in ("T1", "Gen.G"):
    for y in range(2022, 2027):
        w = L[L.team.isin(TEAMS[lab]) & (L.year == y) & (L.event == "Worlds")]; h = L[L.team.isin(TEAMS[lab]) & (L.year == y) & (L.event == "domestic")]
        if len(w) < 4: continue
        g0 = tpr(w) - tpr(h)
        bs = [tpr(w.sample(len(w), replace=True, random_state=int(rng.integers(1e9)))) - tpr(h.sample(len(h), replace=True, random_state=int(rng.integers(1e9)))) for _ in range(600)]
        gap.append(dict(team=lab, year=y, korea_tpr=round(tpr(h)), worlds_tpr=round(tpr(w)), gap=round(g0), lo=round(float(np.percentile(bs, 2.5))), hi=round(float(np.percentile(bs, 97.5))),
                        worlds_games=len(w), korea_games=len(h), worlds_record=f"{int(w.y.sum())}-{int(len(w) - w.y.sum())}"))
GAP = pd.DataFrame(gap); GAP.to_csv("n3_graph_t1_geng_worlds_vs_korea_tpr.csv", index=False)
out["tpr_gap_t1_geng"] = GAP.to_dict("records")
# ---- where does the peak come from? team lane gold at 15 vs the lane model, Worlds vs that year's domestic games
import n0_playergames as n0
PG = n0.load(); PG = PG[PG.lane_res.notna()]
PG["ev"] = np.where(PG.OverviewPage.str.contains("World Championship"), "Worlds", np.where(PG.intl, "intl", "domestic"))
TA = PG.groupby(["GameId", "Team", "year", "ev"]).lane_res.mean().reset_index()
TA["team"] = TA.Team.replace({"SK Telecom T1": "T1", "Samsung Galaxy": "Gen.G"})
lane = []
for lab in ("T1", "Gen.G"):
    for y in range(2022, 2027):
        w = TA[(TA.team == lab) & (TA.year == y) & (TA.ev == "Worlds")].lane_res; h = TA[(TA.team == lab) & (TA.year == y) & (TA.ev == "domestic")].lane_res
        if len(w) < 4: continue
        se = np.sqrt(w.var() / len(w) + h.var() / len(h))
        lane.append(dict(team=lab, year=y, worlds_games=len(w), lane_lift_per_player=round(w.mean() - h.mean()), ci=[round(w.mean() - h.mean() - 1.96 * se), round(w.mean() - h.mean() + 1.96 * se)]))
out["lane_lift_at_worlds_t1_geng"] = lane
json.dump(out, open("n3_peaking.json", "w"), indent=1, default=str)
print(GAP.to_string()); print(pd.DataFrame(lane).to_string())
