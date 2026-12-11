"""C13 (ay 23:45 and 23:47, plan 9 section 6 items 11 and 12).
Same data and lane model as c10 (full Oracle's Elixir at 15 + Leaguepedia/Elo; per-lane gold, XP, CS and kills-minus-
deaths at 15, plus first blood, first dragon, grubs and Elo; refit on every game as c10's final model).
A) Chovy's style. First-15-minute numbers only (whole-game CS and kill participation are inflated by winning):
   farm side = his CS at 15 and his share of the team's CS at 15; help side = his kills + assists at 15.
   Each is a z-score against every major-league mid that year, so years are comparable. Style score = farm minus help
   (higher = more 'robot'). Shift: his yearly averages vs LCK mids. Win test (Gen.G 2022-26): does Gen.G win more
   when he plays farm-first or help-first, (1) with Elo held equal, (2) with the whole 15-minute state held equal
   (lane model win chance). Style is measured against his own yearly average. Then the same test on every mid.
B) Trade-offs. Every major-league and international game 2022-26: when the enemy mid is ahead of yours at 15 (mid
   lane's lane-model win chance, Shapley credit), how do your jungler's and other lanes' numbers move vs what Elo
   expects? Again with the enemy mid on TF, Galio, Ryze or Taliyah. Compared with the same link for top and bot
   lane, so we can see if mid is special. Then Canyon, Chovy and knight game by game in the final.
   This shows a link, not blame: mid and jungle fight together, so one side's lead and the other's deficit move as one."""
import sys, glob, json, itertools, math, numpy as np, pandas as pd, statsmodels.api as sm
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v2"); import base, n0_playergames as n0
from sklearn.linear_model import LogisticRegression
ROLES = ["top", "jng", "mid", "bot", "sup"]
D = pd.concat([pd.read_csv(f, low_memory=False) for f in sorted(glob.glob("/mnt/project-files/psych-video/analysis/oracles-elixir-full/oe_at15_*.csv.gz"))], ignore_index=True)
D = D[D.year >= 2016]
pl = D[D.position.isin(ROLES) & D.playername.notna()].copy(); tm = D[D.position == "team"].copy()
pl["name"] = pl.playername.astype(str).str.lower().str.strip()
P = n0.load()[["GameId", "MatchId", "gameid", "name", "player", "Team", "opp_player", "elo_logit", "need", "n", "year", "t", "intl", "playoff", "OverviewPage", "win"]]
P = P[P.gameid.notna()]
X = pl.merge(P.drop(columns="year"), on=["gameid", "name"], how="inner").drop_duplicates(["gameid", "name"])
X["kd"] = X.killsat15 - X.opp_killsat15; X["dd"] = X.deathsat15 - X.opp_deathsat15; X["nd"] = X.kd - X.dd
X["ka15"] = X.killsat15 + X.assistsat15
feat = {"g": "golddiffat15", "x": "xpdiffat15", "c": "csdiffat15", "m": "nd", "cs": "csat15", "ka": "ka15", "k15": "killsat15", "dt": "deathsat15"}
wide = X.pivot_table(index=["gameid", "Team"], columns="position", values=list(feat.values()), aggfunc="first")
wide.columns = [f"{k}_{p}" for v, p in wide.columns for k in feat if feat[k] == v]
names = X.pivot_table(index=["gameid", "Team"], columns="position", values=["player", "champion"], aggfunc="first")
names.columns = [f"{v}_{p}" for v, p in names.columns]
info = X.groupby(["gameid", "Team"]).agg(teamname=("teamname", "first"), elo=("elo_logit", "first"), win=("win", "first"), year=("year", "first"),
                                         league=("league", "first"), MatchId=("MatchId", "first"), GameId=("GameId", "first"), n=("n", "first"))
W = wide.join(names).join(info).reset_index()
t = tm[["gameid", "teamname", "firstblood", "firstdragon", "void_grubs", "opp_void_grubs"]].drop_duplicates(["gameid", "teamname"])
W = W.merge(t, on=["gameid", "teamname"], how="left")
W["fb"] = W.firstblood.fillna(0); W["fd"] = W.firstdragon.fillna(0.5); W["grubs"] = (W.void_grubs - W.opp_void_grubs).fillna(0)
need = [f"{k}_{p}" for k in "gxcm" for p in ROLES]
W = W.dropna(subset=need + ["elo", "win"]); W = W[W.groupby("gameid").Team.transform("size") == 2].reset_index(drop=True)
for p in ROLES:
    W[f"g_{p}"] /= 1000; W[f"x_{p}"] /= 1000; W[f"c_{p}"] /= 10
TEAM = ["fb", "fd", "grubs"]; cols = [f"{k}_{p}" for k in "gxcm" for p in ROLES] + TEAM
F = W.loc[W.groupby("gameid").sample(1, random_state=3).index]
M = LogisticRegression(C=1e6, max_iter=10000).fit(F[cols + ["elo"]], F.win)
b = dict(zip(cols + ["elo"], M.coef_[0])); b0 = M.intercept_[0]
sig = lambda z: 1 / (1 + np.exp(-z))
L = {p: sum(b[f"{k}_{p}"] * W[f"{k}_{p}"] for k in "gxcm").values for p in ROLES}
base_l = b0 + b["elo"] * W.elo.values + sum(b[c] * W[c].values for c in TEAM)
for p in ROLES:
    others = [q for q in ROLES if q != p]; s = np.zeros(len(W))
    for r in range(5):
        wgt = math.factorial(r) * math.factorial(4 - r) / math.factorial(5)
        for S in itertools.combinations(others, r):
            z = base_l + sum(L[q] for q in S); s += wgt * (sig(z + L[p]) - sig(z))
    W[f"wpa_{p}"] = 100 * s
W["p15"] = sig(base_l + sum(L.values())); W["p15_logit"] = np.log(W.p15 / (1 - W.p15))
W["exp_elo"] = sig(W.elo)
W["team_cs15"] = W[[f"cs_{p}" for p in ROLES]].sum(axis=1); W["team_k15"] = W[[f"k15_{p}" for p in ROLES]].sum(axis=1)
W["cs_share15"] = W.cs_mid / W.team_cs15
W["ekp15"] = np.where(W.team_k15 > 0, W.ka_mid / W.team_k15.replace(0, np.nan), np.nan)
MAJ = W.league.isin(["LCK", "LPL", "LEC", "LCS", "WLDs", "MSI", "LTA", "LTA N", "LTA North"])
out = {"lane_model_refit_on_all_games": int(len(F))}
# ---------------- A) Chovy's style ----------------
Mid = W[MAJ & W.player_mid.notna()].copy()
for c in ("cs_mid", "cs_share15", "ka_mid"):
    Mid[c + "_z"] = Mid.groupby("year")[c].transform(lambda s: (s - s.mean()) / s.std())
Mid["farm_z"] = (Mid.cs_mid_z + Mid.cs_share15_z) / 2
Mid["style"] = Mid.farm_z - Mid.ka_mid_z                      # higher = more farm-first ('robot')
CH = Mid[Mid.player_mid == "Chovy"].copy()
LCKm = Mid[Mid.league == "LCK"]
R7 = pd.read_pickle(base.CACHE + "/c7_rated.pkl")
R7 = R7[R7.Role.str.lower().str.startswith("mid")] if "Role" in R7 else R7
R7["cspm"] = R7.CS / (R7.gamelength / 60)
shift = []
for y, g in CH.groupby("year"):
    lck = LCKm[LCKm.year == y]; wg = R7[(R7.player == "Chovy") & (R7.year == y)]; wl = R7[(R7.year == y) & (R7.league == "LCK")]
    shift.append(dict(year=int(y), games=len(g), cs_at_15=round(g.cs_mid.mean(), 1), lck_mids_cs_at_15=round(lck.cs_mid.mean(), 1),
                      cs_share_at_15=round(100 * g.cs_share15.mean(), 1), lck_mids_cs_share=round(100 * lck.cs_share15.mean(), 1),
                      kills_assists_at_15=round(g.ka_mid.mean(), 2), lck_mids_ka15=round(lck.ka_mid.mean(), 2),
                      early_kp_pct=round(100 * g.ekp15.mean(), 1), lck_mids_early_kp=round(100 * lck.ekp15.mean(), 1),
                      style_score=round(g["style"].mean(), 2), style_rank_among_lck_mids=None,
                      whole_game_cspm=round(wg.cspm.mean(), 2), whole_game_kp_pct=round(100 * wg.kp.mean(), 1),
                      lck_mids_whole_game_cspm=round(wl.cspm.mean(), 2)))
# rank of Chovy's style among LCK mids with 30+ games each year
for r in shift:
    s = LCKm[LCKm.year == r["year"]].groupby("player_mid")["style"].agg(["mean", "size"]); s = s[s["size"] >= 30].sort_values("mean", ascending=False)
    if "Chovy" in s.index: r["style_rank_among_lck_mids"] = f"{list(s.index).index('Chovy') + 1} of {len(s)}"
pd.DataFrame(shift).to_csv("c13_graph_chovy_style_by_year.csv", index=False)
out["chovy_style_by_year"] = shift
# 2026 split: LCK vs MSI/Worlds; and the final
c26 = CH[CH.year == 2026]
out["chovy_2026_split"] = {k: dict(games=len(g), cs_at_15=round(g.cs_mid.mean(), 1), cs_share=round(100 * g.cs_share15.mean(), 1), ka15=round(g.ka_mid.mean(), 2),
                                    style=round(g["style"].mean(), 2))
                           for k, g in (("LCK and LCK cups", c26[c26.league.isin(["LCK"])]), ("MSI and Worlds", c26[c26.league.isin(["MSI", "WLDs"])]),
                                        ("Worlds final", c26[c26.MatchId == "2026 Season World Championship/Main Event_Finals_1"]))}
# year-to-year: is his yearly style shift big compared with other mids? (change in yearly mean style, mids with 30+ games both years)
ys = Mid.groupby(["player_mid", "year"])["style"].agg(["mean", "size"]).reset_index().rename(columns={"mean": "sm", "size": "sz"}); ys = ys[ys.sz >= 30]
chg = []
for pmid, g in ys.groupby("player_mid"):
    g = g.sort_values("year")
    for a, c in zip(g.itertuples(), g.iloc[1:].itertuples()):
        if c.year - a.year == 1: chg.append(dict(player=pmid, year=c.year, change=c.sm - a.sm))
chg = pd.DataFrame(chg); chg["abs"] = chg.change.abs()
ch_rows = chg[chg.player == "Chovy"].copy()
ch_rows["pct_of_mids_who_changed_less"] = [round(100 * (chg["abs"] < a).mean()) for a in ch_rows["abs"]]
out["chovy_yearly_style_change"] = ch_rows.round(2).to_dict("records")
out["all_mids_median_abs_change"] = round(float(chg["abs"].median()), 2)
# win test
def logit_effect(d, extra, var):
    Xm = sm.add_constant(d[[var] + extra]); m = sm.Logit(d.win, Xm).fit(disp=0)
    pbar = d.win.mean(); k = m.params[var]; lo, hi = m.conf_int().loc[var]
    f = pbar * (1 - pbar) * 100                                # points of win chance per 1 SD, at the average game
    return dict(points_per_1sd=round(k * f, 1), ci=[round(lo * f, 1), round(hi * f, 1)], p=round(m.pvalues[var], 3), games=int(len(d)))
def style_test(d):
    d = d.copy(); d["style_own"] = d["style"] - d.groupby(["player_mid", "year"])["style"].transform("mean")
    d["style_own"] /= d.style_own.std()
    d["farm_own"] = d.farm_z - d.groupby(["player_mid", "year"]).farm_z.transform("mean"); d["farm_own"] /= d.farm_own.std()
    d["help_own"] = d.ka_mid_z - d.groupby(["player_mid", "year"]).ka_mid_z.transform("mean"); d["help_own"] /= d.help_own.std()
    r = {"style_elo_held": logit_effect(d, ["elo"], "style_own"), "style_state_held": logit_effect(d, ["elo", "p15_logit"], "style_own")}
    d["third"] = pd.qcut(d.style_own, 3, labels=["help-first", "middle", "farm-first"])
    r["thirds"] = {str(k): dict(games=len(g), win_rate=round(100 * g.win.mean(), 1), elo_expected=round(100 * g.exp_elo.mean(), 1),
                                above_elo=round(100 * (g.win - g.exp_elo).mean(), 1), state15_expected=round(100 * g.p15.mean(), 1),
                                above_state15=round(100 * (g.win - g.p15).mean(), 1), lane_wpa_mid=round(g.wpa_mid.mean(), 1),
                                team_wpa_others=round((g.wpa_top + g.wpa_jng + g.wpa_bot + g.wpa_sup).mean(), 1))
                   for k, g in d.groupby("third", observed=True)}
    return r, d
CHG = CH[CH.year >= 2022]
out["chovy_win_test_2022_26"], chd = style_test(CHG)
out["chovy_win_test_by_year"] = {int(y): {k: v for k, v in style_test(g)[0].items() if k != "thirds"} | {"thirds_above_state15": {kk: vv["above_state15"] for kk, vv in style_test(g)[0]["thirds"].items()}}
                                 for y, g in CHG.groupby("year")}
out["chovy_win_test_career_2018_26"] = style_test(CH)[0]
allm = Mid[Mid.year >= 2022]; allm = allm[allm.groupby(["player_mid", "year"]).win.transform("size") >= 20]
out["all_mids_2022_26"] = style_test(allm)[0]
pd.DataFrame([dict(who=w, third=k, **v) for w, r in (("Chovy 2022-26", out["chovy_win_test_2022_26"]), ("All mids 2022-26", out["all_mids_2022_26"]))
              for k, v in r["thirds"].items()]).to_csv("c13_graph_farm_vs_help_thirds.csv", index=False)
# ---------------- B) trade-offs ----------------
T = W[MAJ & (W.year >= 2022)].copy()
opp = T[["gameid", "Team", "champion_mid", "champion_top", "champion_bot"]].copy()
T = T.merge(T[["gameid", "Team", "champion_mid"]].rename(columns={"Team": "oTeam", "champion_mid": "enemy_mid_champ"}), on="gameid")
T = T[T.Team != T.oTeam].drop(columns="oTeam")
ROAM = ["Twisted Fate", "Galio", "Ryze", "Taliyah"]
T["enemy_roam"] = T.enemy_mid_champ.isin(ROAM)
# expected from Elo: each lane's win-chance number regressed on Elo; residual = above/below what team strength predicts
for p in ROLES:
    m = sm.OLS(T[f"wpa_{p}"], sm.add_constant(T.elo)).fit(); T[f"res_{p}"] = T[f"wpa_{p}"] - m.predict(sm.add_constant(T.elo))
    for k in ("g", "x", "m"):
        mm = sm.OLS(T[f"{k}_{p}"], sm.add_constant(T.elo)).fit(); T[f"res{k}_{p}"] = T[f"{k}_{p}"] - mm.predict(sm.add_constant(T.elo))
T["res_rest"] = T.res_top + T.res_bot + T.res_sup
bins = [-100, -6, -2, 2, 6, 100]; labs = ["enemy mid well ahead", "enemy mid ahead", "even", "your mid ahead", "your mid well ahead"]
T["mid_state"] = pd.cut(T.res_mid, bins, labels=labs)
def table(d):
    return {str(k): dict(games=len(g), jungle_wpa_vs_elo=round(g.res_jng.mean(), 2), jungle_gold_vs_elo=round(1000 * g.resg_jng.mean()),
                         jungle_kills_minus_deaths_vs_elo=round(g.resm_jng.mean(), 2), top_bot_sup_wpa_vs_elo=round(g.res_rest.mean(), 2))
            for k, g in d.groupby("mid_state", observed=True)}
def slopes(d):
    r = {}
    for lane in ("jng", "top", "bot"):
        src = "mid" if lane != "mid" else "top"
        m = sm.OLS(d[f"res_{lane}"], sm.add_constant(d.res_mid)).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(d.gameid)[0]})
        r[f"{lane}_per_point_of_mid"] = dict(slope=round(m.params.res_mid, 3), ci=[round(x, 3) for x in m.conf_int().loc["res_mid"]])
    # comparison: how the jungler moves with TOP lane's number, and with BOT lane's (is mid special?)
    for src in ("top", "bot"):
        m = sm.OLS(d.res_jng, sm.add_constant(d[f"res_{src}"])).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(d.gameid)[0]})
        r[f"jng_per_point_of_{src}"] = dict(slope=round(m.params[f"res_{src}"], 3), ci=[round(x, 3) for x in m.conf_int().loc[f"res_{src}"]])
    return r
out["tradeoff_2022_26"] = dict(all_games=table(T), roam_enemy_mid=table(T[T.enemy_roam]), other_enemy_mid=table(T[~T.enemy_roam]),
                               slopes_all=slopes(T), slopes_roam=slopes(T[T.enemy_roam]), slopes_other=slopes(T[~T.enemy_roam]),
                               roam_games=int(T.enemy_roam.sum()))
# interaction test: is the jungle link stronger when the enemy mid is on a roaming champion?
d = T.assign(roam=T.enemy_roam.astype(float)); d["mid_x_roam"] = d.res_mid * d.roam
m = sm.OLS(d.res_jng, sm.add_constant(d[["res_mid", "roam", "mid_x_roam"]])).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(d.gameid)[0]})
out["tradeoff_roam_extra_slope_jng"] = dict(extra=round(m.params.mid_x_roam, 3), ci=[round(x, 3) for x in m.conf_int().loc["mid_x_roam"]], p=round(m.pvalues.mid_x_roam, 3))
m = sm.OLS(d.res_rest, sm.add_constant(d[["res_mid", "roam", "mid_x_roam"]])).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(d.gameid)[0]})
out["tradeoff_roam_extra_slope_other_lanes"] = dict(extra=round(m.params.mid_x_roam, 3), ci=[round(x, 3) for x in m.conf_int().loc["mid_x_roam"]], p=round(m.pvalues.mid_x_roam, 3))
rows = []
for grp, dd in (("all", T), ("enemy mid on TF/Galio/Ryze/Taliyah", T[T.enemy_roam]), ("other enemy mids", T[~T.enemy_roam])):
    for k, v in table(dd).items(): rows.append(dict(group=grp, mid_state=k, **v))
pd.DataFrame(rows).to_csv("c13_graph_tradeoff_mid_state_vs_jungle.csv", index=False)
# the final: every Gen.G and BLG lane, game by game
FIN = "2026 Season World Championship/Main Event_Finals_1"
f = W[W.MatchId == FIN].sort_values(["n", "Team"])
fin = []
for r in f.itertuples():
    for p in ROLES:
        fin.append(dict(game=int(r.n), team=r.teamname, role=p, player=getattr(r, f"player_{p}"), champion=getattr(r, f"champion_{p}"),
                        lane_wpa=round(getattr(r, f"wpa_{p}"), 1), gold15=round(1000 * getattr(r, f"g_{p}")), xp15=round(1000 * getattr(r, f"x_{p}")),
                        cs15=round(10 * getattr(r, f"c_{p}")), kills_minus_deaths15=getattr(r, f"m_{p}"), ka15=getattr(r, f"ka_{p}")))
FD = pd.DataFrame(fin); FD.to_csv("c13_final_every_lane_by_game.csv", index=False)
keyp = FD[FD.player.isin(["Canyon", "Chovy", "knight (Zhuo Ding)", "Xun"]) | ((FD.role == "jng") & (FD.team != "Gen.G"))]
out["final_key_lanes_by_game"] = keyp.to_dict("records")
norm = W[(W.year == 2026) & (W.MatchId != FIN)]
out["normal_2026_lane_wpa"] = {nm: round(float(pd.concat([norm.loc[norm[f"player_{p}"] == nm, f"wpa_{p}"] for p in ROLES]).mean()), 1)
                               for nm in ["Canyon", "Chovy", "knight (Zhuo Ding)", "Xun"] + list(keyp[keyp.role == "jng"].player.unique())}
json.dump(out, open("c13_style_and_tradeoffs.json", "w"), indent=1, default=str)
print(json.dumps(out, indent=1, default=str)[:20000])
# ---- addendum: your top/bot/support vs a roaming enemy mid, whatever the mid lane state ----
rng = np.random.default_rng(13)
def mci(v):
    b = [v[rng.integers(0, len(v), len(v))].mean() for _ in range(2000)]; return [round(float(x), 2) for x in np.percentile(b, [2.5, 97.5])]
ro, ot = T[T.enemy_roam].res_rest.values, T[~T.enemy_roam].res_rest.values
dif = [ro[rng.integers(0, len(ro), len(ro))].mean() - ot[rng.integers(0, len(ot), len(ot))].mean() for _ in range(2000)]
out["side_lanes_vs_roam_mid"] = dict(roam=round(float(ro.mean()), 2), roam_ci=mci(ro), other=round(float(ot.mean()), 2), other_ci=mci(ot),
                                     difference=round(float(ro.mean() - ot.mean()), 2), diff_ci=[round(float(x), 2) for x in np.percentile(dif, [2.5, 97.5])],
                                     by_champ={c: dict(games=int((T.enemy_mid_champ == c).sum()), side_lanes=round(float(T[T.enemy_mid_champ == c].res_rest.mean()), 2)) for c in ROAM})
json.dump(out, open("c13_style_and_tradeoffs.json", "w"), indent=1, default=str)
print(out["side_lanes_vs_roam_mid"])
