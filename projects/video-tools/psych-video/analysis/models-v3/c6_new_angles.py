"""C6: new psychology angles our data can prove or bust (coordinator + editing thread, 2 Dec overnight).
 a. Debut nerves: a player's first Worlds/MSI vs his later ones (lane gold at 15 vs the lane model, minus his own
    domestic normal that year), and teams with many debutants vs Elo.
 b. Revenge: a team meeting the team that knocked it out of its last event. Wins vs Elo.
 c. Home crowd: teams from the host region at Worlds/MSI vs Elo, home events vs away events (host countries from
    Leaguepedia's Tournaments table, pulled 2 Dec; Worlds 2024 blank there, taken as Europe).
 d. Game 1 nerves: favourites in finals and knockouts by game number, vs the learning null (M3).
 k. Playing scared: are big games slower (kills per minute, game length) than the same league's regular season?
 n. Losing streaks: teams on 3, 4, 5+ straight losses (across matches) vs their (already lowered) Elo.
Shared Elo (K 28), Leaguepedia games, Oracle's Elixir lane data, merged names."""
import sys, json, numpy as np, pandas as pd, statsmodels.formula.api as smf
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v2"); import base, n0_playergames as n0
rng = np.random.default_rng(6)
P = n0.load(); G = base.games(); S = base.series()
out = {}
def mci(x):
    x = pd.Series(x).dropna(); return [round(float(x.mean()), 1), round(float(1.96 * x.std() / np.sqrt(len(x))), 1), int(len(x))]
# team region from domestic games
dom = P[~P.intl].copy(); dom["lg"] = dom.OverviewPage.str.split("/").str[0].str.replace("EU LCS", "LEC").str.replace("NA LCS", "LCS").str.replace("LTA North", "LCS").str.replace("LTA", "LCS")
reg = dom.groupby(["Team", "year"]).lg.agg(lambda x: x.value_counts().index[0])
# ---------- a. debut nerves
L = P[P.lane_res.notna()].copy(); L["big"] = (L.playoff | L.intl).astype(int)
own = L[(L.big == 0)].groupby(["player", "year"]).lane_res.mean().rename("own")
I = L[L.intl & L.OverviewPage.str.contains("World Championship|Mid-Season")].join(own, on=["player", "year"]).dropna(subset=["own"])
I["ev"] = I.OverviewPage.str.split("/").str[0]
I["lift"] = I.lane_res - I.own
first = I.groupby("player").t.transform("min")
evstart = I.groupby(["player", "ev"]).t.transform("min")
I["debut"] = (evstart == first).astype(int)
pp = I.groupby(["player", "debut"]).lift.mean().unstack().dropna()
d = pp[1] - pp[0]
boot = [d.sample(len(d), replace=True, random_state=int(rng.integers(1e9))).mean() for _ in range(2000)]
out["a_debut_lane_lift"] = dict(players=len(d), debut_lift=round(pp[1].mean(), 1), later_lift=round(pp[0].mean(), 1), debut_minus_later=round(d.mean(), 1),
                               ci=[round(x, 1) for x in np.percentile(boot, [2.5, 97.5])])
# team level: debutants per roster at Worlds/MSI vs Elo
T = P[P.intl & P.OverviewPage.str.contains("World Championship|Mid-Season")].copy(); T["ev"] = T.OverviewPage.str.split("/").str[0]
fst = P[P.intl & P.OverviewPage.str.contains("World Championship|Mid-Season")].assign(ev=lambda x: x.OverviewPage.str.split("/").str[0]).groupby("player").t.min()
evs = T.groupby(["player", "ev"]).t.min().rename("evstart").reset_index(); evs["deb"] = (evs.evstart == evs.player.map(fst)).astype(int)
T = T.merge(evs[["player", "ev", "deb"]], on=["player", "ev"])
tg = T.groupby(["GameId", "Team"]).agg(debutants=("deb", "sum"), win=("win", "first"), exp=("exp", "first"), ev=("ev", "first")).reset_index()
tg["grp"] = pd.cut(tg.debutants, [-1, 1, 3, 5], labels=["0-1 debutants", "2-3", "4-5"]).astype(str)
out["a_team_debutants_vs_elo"] = {g: mci(100 * (x.win - x.exp)) for g, x in tg.groupby("grp")}
pd.DataFrame([dict(group=k, above_elo_pts=v[0], ci=v[1], games=v[2]) for k, v in out["a_team_debutants_vs_elo"].items()]).to_csv("c6a_graph_debutants_vs_elo.csv", index=False)
# ---------- b. revenge
S2 = S.sort_values("t").copy()
S2["ko"] = S2.page.str.lower().str.contains("playoff|knockout|bracket|final|regional") | (S2.intl & (S2.need == 3))
S2["loser"] = np.where(S2.wa > S2.wb, S2.b, S2.a); S2["winner"] = np.where(S2.wa > S2.wb, S2.a, S2.b)
last = pd.concat([S2[["page", "t", "a"]].rename(columns={"a": "tm"}), S2[["page", "t", "b"]].rename(columns={"b": "tm"})]).groupby(["page", "tm"]).t.max()
S2["elim"] = S2.ko & (S2.apply(lambda r: last.get((r.page, r.loser)) == r.t, axis=1))
S2["pair"] = S2.apply(lambda r: tuple(sorted([r.a, r.b])), axis=1)
rows = []
for pair, g in S2.groupby("pair"):
    g = g.sort_values("t").reset_index(drop=True)
    for i in range(1, len(g)):
        prev, cur = g.iloc[i - 1], g.iloc[i]
        if (cur.t - prev.t).days > 400: continue
        tm = prev.loser
        p = cur.pa_series if cur.a == tm else 1 - cur.pa_series; pg = cur.pa_game if cur.a == tm else 1 - cur.pa_game
        won = int(cur.winner == tm); gw = cur.wa if cur.a == tm else cur.wb; gl = cur.wb if cur.a == tm else cur.wa
        rows.append(dict(kind="after elimination" if prev.elim else "after an ordinary loss", cur_ko=bool(cur.ko), won=won, p=p, games_won=gw, games=gw + gl, pg=pg))
R = pd.DataFrame(rows); R["above"] = R.won - R.p; R["g_above"] = R.games_won / R.games - R.pg
out["b_revenge"] = {k: dict(series=len(x), won=int(x.won.sum()), expected=round(x.p.sum(), 1), above_pts=round(100 * x.above.mean(), 1), ci=round(196 * x.above.std() / np.sqrt(len(x)), 1),
                            game_share_above_pts=round(100 * x.g_above.mean(), 1)) for k, x in R.groupby("kind")}
out["b_revenge_in_knockouts"] = {k: dict(series=len(x), won=int(x.won.sum()), expected=round(x.p.sum(), 1), above_pts=round(100 * x.above.mean(), 1), ci=round(196 * x.above.std() / np.sqrt(len(x)), 1)) for k, x in R[R.cur_ko].groupby("kind")}
pd.DataFrame([dict(kind=k, **v) for k, v in out["b_revenge"].items()]).to_csv("c6b_graph_revenge_vs_elo.csv", index=False)
# ---------- c. home crowd
host = {("World", 2014): "LCK", ("World", 2015): "LEC", ("World", 2016): "LCS", ("World", 2017): "LPL", ("World", 2018): "LCK", ("World", 2019): "LEC", ("World", 2020): "LPL",
        ("World", 2022): "LCS", ("World", 2023): "LCK", ("World", 2024): "LEC", ("World", 2025): "LPL", ("World", 2026): "LCS",
        ("Mid", 2015): "LCS", ("Mid", 2016): "LPL", ("Mid", 2018): "LEC", ("Mid", 2022): "LCK", ("Mid", 2023): "LEC", ("Mid", 2024): "LPL", ("Mid", 2025): "LCS", ("Mid", 2026): "LCK"}
H = P[P.intl].drop_duplicates(["GameId", "Team"]).copy()
H["kind"] = np.where(H.OverviewPage.str.contains("World Championship"), "World", "Mid")
H["region"] = [reg.get((t, y)) for t, y in zip(H.Team, H.year)]
H["host"] = [host.get((k, y)) for k, y in zip(H.kind, H.year)]
H = H[H.region.isin(["LCK", "LPL", "LEC", "LCS"]) & H.host.notna()]
H["home"] = (H.region == H.host).astype(int); H["above"] = 100 * (H.win - H.exp)
m = smf.ols("above ~ home + C(region)", data=H).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(H.GameId)[0]})
out["c_home_effect_pts"] = dict(effect=round(m.params["home"], 1), ci=[round(x, 1) for x in m.conf_int().loc["home"]], home_games=int(H.home.sum()), away_games=int((1 - H.home).sum()))
ev = H[H.home == 1].groupby(["kind", "year", "host"]).agg(games=("above", "size"), won=("win", "mean"), expected=("exp", "mean"), above=("above", "mean")).round(3).reset_index()
ev["kind"] = ev.kind.map({"World": "Worlds", "Mid": "MSI"}); ev.to_csv("c6c_graph_host_region_by_event.csv", index=False)
out["c_by_event"] = ev.to_dict("records")
out["c_by_region"] = {r: dict(home=mci(x[x.home == 1].above), away=mci(x[x.home == 0].above)) for r, x in H.groupby("region")}
# ---------- d. game 1 nerves (learning null)
N = pd.read_csv("/mnt/project-files/psych-video/analysis/models-v2/series_games_with_learning_null.csv.gz")
Sx = base.series(); Sx = Sx[Sx.need >= 2].reset_index(drop=True)
N = N.merge(Sx[["pa_game", "page", "intl"]], left_on="sid", right_index=True)
N["ko"] = N.page.str.lower().str.contains("playoff|knockout|bracket|final|regional") | N.intl
N["fav_a"] = N.pa_game >= 0.5
N["fy"] = np.where(N.fav_a, N.y, 1 - N.y); N["fp"] = np.where(N.fav_a, N.p_learn, 1 - N.p_learn); N["fe"] = np.where(N.fav_a, N.p_elo, 1 - N.p_elo)
dd = {}
for lab, x in (("finals", N[(N.final == 1) & (N.need == 3)]), ("all_bo5_knockouts", N[N.ko & (N.need == 3)])):
    dd[lab] = {int(k): dict(games=len(g), actual=round(100 * g.fy.mean(), 1), learning_null=round(100 * g.fp.mean(), 1), plain_elo=round(100 * g.fe.mean(), 1),
                            above=round(100 * (g.fy - g.fp).mean(), 1), ci=round(196 * np.sqrt((g.fp * (1 - g.fp)).sum()) / len(g), 1)) for k, g in x.groupby("k")}
out["d_favourite_by_game_number"] = dd
pd.DataFrame([dict(set=s, game=k, **v) for s, t in dd.items() for k, v in t.items()]).to_csv("c6d_graph_favourite_by_game_number.csv", index=False)
# ---------- k. playing scared: kills per minute and game length, big vs normal, same league-year
K = P.drop_duplicates(["GameId", "Team"]).copy()
K = K[K.team_kills.notna() & K.gamelength.notna()]
kg = K.groupby("GameId").agg(kills=("team_kills", "sum"), length=("gamelength", "first"), playoff=("playoff", "first"), intl=("intl", "first"), year=("year", "first"),
                              page=("OverviewPage", "first"), e1=("exp", "first"), final=("final", "first"))
kg = kg[~kg.intl].copy(); kg["lg"] = kg.page.str.split("/").str[0] + "_" + kg.year.astype(str)
kg["kpm"] = kg.kills / (kg.length / 60); kg["mins"] = kg.length / 60; kg["gap"] = (kg.e1 - 0.5).abs()
for y in ("kpm", "mins"):
    mm = smf.ols(f"{y} ~ playoff + gap + C(lg)", data=kg).fit(cov_type="HC1")
    out[f"k_{y}_playoffs_vs_regular"] = dict(effect=round(mm.params["playoff[T.True]"], 3), ci=[round(x, 3) for x in mm.conf_int().loc["playoff[T.True]"]], regular_mean=round(kg[~kg.playoff][y].mean(), 2), games=len(kg))
mm = smf.ols("kpm ~ final + playoff + gap + C(lg)", data=kg).fit(cov_type="HC1")
out["k_kpm_finals_extra"] = dict(effect=round(mm.params["final[T.True]"], 3), ci=[round(x, 3) for x in mm.conf_int().loc["final[T.True]"]])
# ---------- n. losing streaks across matches
Gs = G.sort_values("t"); streak = {}; rows = []
for r in Gs.itertuples():
    for tm, p, w in ((r.Team1, r.e1, r.y1), (r.Team2, 1 - r.e1, 1 - r.y1)):
        rows.append(dict(streak=streak.get(tm, 0), p=p, w=w, year=r.year)); streak[tm] = streak.get(tm, 0) + 1 if w == 0 else 0
Z = pd.DataFrame(rows); Z = Z[Z.year >= 2015]
Z["grp"] = pd.cut(Z.streak, [-1, 0, 1, 2, 3, 4, 99], labels=["won last", "1 loss", "2", "3", "4", "5+"]).astype(str)
out["n_losing_streak_vs_elo"] = {g: dict(games=len(x), won=round(100 * x.w.mean(), 1), expected=round(100 * x.p.mean(), 1), above=round(100 * (x.w - x.p).mean(), 1),
                                         ci=round(196 * (x.w - x.p).std() / np.sqrt(len(x)), 1)) for g, x in Z.groupby("grp")}
pd.DataFrame([dict(streak=k, **v) for k, v in out["n_losing_streak_vs_elo"].items()]).to_csv("c6n_graph_losing_streaks_vs_elo.csv", index=False)
json.dump(out, open("c6_new_angles.json", "w"), indent=1, default=str)
print(json.dumps({k: v for k, v in out.items() if k != "c_by_event"}, indent=1, default=str)); print(ev.to_string())
