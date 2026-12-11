"""C7 (ay 2 Dec 21:30): measure how Chovy played in the Worlds 2026 final with the League GOAT model's own methods,
not KDA, gold difference or CS z-scores.

1. GOAT Skill rating, per game. The same stat blend as the GOAT model's Skill part (lol-second-goat branch
   claude/project-thread-a343zy, scoring/score.py zscores() + config/fitted_season_weights.json): 13 stats, each
   compared to players in the same role, year and league, blended with the weights fitted to who actually gets
   All-Pro picks (logistic fit on 3,951 player-splits), win rate left out. Applied per game instead of per split,
   rescaled to SD units inside role + year + league, then the model's opponent adjustment (within-player slope on
   the opponent's Elo). 0 = an average player in that role; "vs own" = minus his own average that year.
2. Lane win probability added (WPA). Win chance from gold at 15 (logistic, by era, with both teams' Elo). The team's
   gain from the laning phase = P(win | gold at 15) - P(win | even at 15). It is split between the five players by
   the Shapley value (Aumann-Shapley for a sum: each player's share of the team's gold lead), so the five parts
   add up exactly to the team's gain. Percentage points of win chance.
3. Repeat test (is it a trait?): year-to-year correlation of each player's Skill rating, and of his big-game minus
   normal rating. A real trait repeats.
Inputs: n0 player-game table (Leaguepedia + Oracle's Elixir, models-v2), Leaguepedia CS and gold
(analysis/lastpick/raw/players_*.csv), Oracle's Elixir vision and XP (base.oe()), the shared Elo (base.games())."""
import sys, glob, json, numpy as np, pandas as pd
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v2"); import base, n0_playergames as n0
import statsmodels.formula.api as smf
rng = np.random.default_rng(7)
W = {"kda": -0.197, "kp": 0.0925, "dpm": -0.0465, "gold_share": -0.0966, "low_deaths": 0.3298, "kills_pm": 0.4702,
     "assists_pm": 0.2214, "dshare": 0.2547, "vis_pm": 0.0864, "gd15": 0.4857, "csd15": 0.1506, "xpd15": 0.274, "gap": 0.3453}
IMPACT = ["kda", "kp", "dpm", "gold_share", "low_deaths"]          # config/weights.yaml impact.impact (first pass, for the gap)

P = n0.load()
P = P[P.gameid.notna() & (P.year >= 2016)].copy()
LP = pd.concat([pd.read_csv(f, dtype=str, usecols=["GameId", "Link", "CS", "Gold"]) for f in glob.glob(base.R + "/players_*.csv")]).drop_duplicates(["GameId", "Link"])
for c in ("CS", "Gold"): LP[c] = pd.to_numeric(LP[c], errors="coerce")
P = P.merge(LP, on=["GameId", "Link"], how="left")
d = base.oe(); d = d[d.position.isin(["top", "jng", "mid", "bot", "sup"]) & d.playername.notna()].copy()
d["name"] = d.playername.astype(str).str.lower().str.strip()
d["visionscore"] = pd.to_numeric(d.visionscore, errors="coerce"); d["xpdiffat15"] = pd.to_numeric(d.xpdiffat15, errors="coerce")
P = P.merge(d[["gameid", "name", "visionscore", "xpdiffat15"]].drop_duplicates(["gameid", "name"]), on=["gameid", "name"], how="left")
P = P[P.gamelength > 600].drop_duplicates(["GameId", "player"]).copy()
mins = P.gamelength / 60
K, D, A = P.kills, P.deaths, P.assists
P["kda"] = (K + A) / D.clip(lower=1)
P["kp"] = (K + A) / P.team_kills.replace(0, np.nan)
P["dpm"] = P.damagetochampions / mins
P["gold_share"] = P.Gold / P.groupby(["GameId", "Team"]).Gold.transform("sum")
P["low_deaths"] = -D / mins
P["kills_pm"] = K / mins; P["assists_pm"] = A / mins
P["dshare"] = P.damageshare; P["vis_pm"] = P.visionscore / mins
P["gd15"] = P.golddiffat15; P["csd15"] = P.csdiffat15; P["xpd15"] = P.xpdiffat15
P["grp"] = P.league.fillna("other")
key = ["Role", "year", "grp"]
for m in IMPACT + ["vis_pm", "dshare", "kills_pm", "assists_pm", "gd15", "csd15", "xpd15"]:
    if "z_" + m in P: continue
    g = P.groupby(key)[m]
    P["z_" + m] = (P[m] - g.transform("mean")) / g.transform("std")
P["z_impact"] = P[["z_" + c for c in IMPACT]].mean(axis=1, skipna=True)
tot = P.groupby(["GameId", "Team"]).z_impact.transform("sum"); cnt = P.groupby(["GameId", "Team"]).z_impact.transform("count")
P["z_gap"] = P.z_impact - (tot - P.z_impact.fillna(0)) / (cnt - P.z_impact.notna().astype(int)).replace(0, np.nan)
r = sum(W[c] * P["z_" + c].fillna(0).clip(-4, 4) for c in W)
P["r_raw"] = (r - r.groupby([P[k] for k in key]).transform("mean")) / r.groupby([P[k] for k in key]).transform("std")
# opponent adjustment, as score.opponent_adjust(): within player-year slope of the rating on the opponent's Elo
G = base.games()[["GameId", "Team1", "Team2", "elo1", "elo2"]]
P = P.merge(G, on="GameId", how="left", suffixes=("", "_g"))
P["opp_elo"] = np.where(P.Team == P.Team1_g, P.elo2, P.elo1)
dd = P[["player", "year", "opp_elo", "r_raw"]].dropna().copy()
for c in ("opp_elo", "r_raw"): dd[c + "_c"] = dd[c] - dd.groupby(["player", "year"])[c].transform("mean")
b = float((dd.opp_elo_c * dd.r_raw_c).sum() / (dd.opp_elo_c ** 2).sum())
P["skill"] = P.r_raw - b * (P.opp_elo - 1500)
P["skill_vs_own"] = P.skill - P.groupby(["player", "year"]).skill.transform("mean")
out = {"opponent_slope_sd_per_100_elo": round(-b * 100, 3), "games_rated": int(P.skill.notna().sum())}

# ---- 2. lane WPA (Shapley split of the team's win chance gained by 15 minutes)
T = P.drop_duplicates(["GameId", "Team"])[["GameId", "Team", "win", "team_gd15", "elo_logit", "year"]].dropna().copy()
T["era"] = pd.cut(T.year, [2015, 2018, 2021, 2023, 2026], labels=["16-18", "19-21", "22-23", "24-26"]).astype(str)
T["gd"] = T.team_gd15 / 1000
m15 = smf.logit("win ~ gd:C(era) + C(era) + elo_logit", T).fit(disp=0)
p1 = m15.predict(T); p0 = m15.predict(T.assign(gd=0.0))
T["team_wpa"] = (p1 - p0) * 100
slope0 = {e: m15.params[f"gd:C(era)[{e}]"] for e in T.era.unique()}
P = P.merge(T[["GameId", "Team", "team_wpa", "era"]], on=["GameId", "Team"], how="left")
share = P.gd15 / P.team_gd15.replace(0, np.nan)
pe = 1 / (1 + np.exp(-P.elo_logit))
deriv = P.era.map(slope0) * pe * (1 - pe) * 100 / 1000          # at an even game: points per gold
P["wpa"] = np.where(P.team_gd15.abs() >= 50, P.team_wpa * share, P.gd15 * deriv)
P["wpa_vs_own"] = P.wpa - P.groupby(["player", "year"]).wpa.transform("mean")
out["wpa_model"] = {"teams": int(len(T)), "points_per_1000_gold_at_15_even_game_24_26": round(float(slope0["24-26"] * 0.25 * 100), 1)}

# ---- the final: Worlds 2026, Gen.G vs BLG
F = P[(P.year == 2026) & P.final & P.intl & P.OverviewPage.str.contains("World", na=False)].copy()
fin_mid = F.MatchId.iloc[0] if len(F) else None
out["final_match"] = fin_mid
F = F[F.MatchId == fin_mid]
cols = ["n", "player", "Team", "Role", "Champion", "win", "skill", "skill_vs_own", "wpa", "wpa_vs_own", "gd15", "csd15", "xpd15", "kp", "dshare"]
F[cols].sort_values(["n", "Team", "Role"]).round(3).to_csv("c7_final_all_players_by_game.csv", index=False)
ser = F.groupby(["player", "Team", "Role"]).agg(games=("n", "size"), skill=("skill", "mean"), skill_vs_own=("skill_vs_own", "mean"),
                                               wpa=("wpa", "mean"), wpa_vs_own=("wpa_vs_own", "mean")).reset_index()
norm = P[P.year == 2026].groupby("player").agg(skill_2026=("skill", "mean"), wpa_2026=("wpa", "mean"), games_2026=("skill", "size"))
ser = ser.merge(norm, on="player", how="left")
ser.round(3).to_csv("c7_graph_final_skill_and_wpa_by_player.csv", index=False)
out["final_by_player"] = ser.round(2).to_dict("records")

# Chovy's every best-of-five, ranked by the Skill rating vs his own normal
def series_table(name, need=3):
    s = P[(P.player == name) & (P.need == need)].groupby(["MatchId", "OverviewPage", "opp_team", "year"]).agg(
        t=("t", "min"), games=("n", "size"), skill=("skill", "mean"), skill_vs_own=("skill_vs_own", "mean"),
        wpa=("wpa", "mean"), wpa_vs_own=("wpa_vs_own", "mean"), won_games=("win", "sum")).reset_index().sort_values("t")
    return s[s.games >= 3]
ch = series_table("Chovy"); ch.round(3).to_csv("c7_chovy_every_bo5.csv", index=False)
fr = ch[ch.MatchId == fin_mid]
out["chovy_bo5"] = {"count": int(len(ch)),
                    "final_skill_vs_own": round(float(fr.skill_vs_own.iloc[0]), 2) if len(fr) else None,
                    "final_rank_worst_first_by_skill_vs_own": int((ch.skill_vs_own < fr.skill_vs_own.iloc[0]).sum() + 1) if len(fr) else None,
                    "final_rank_worst_first_by_wpa_vs_own": int((ch.wpa_vs_own < fr.wpa_vs_own.iloc[0]).sum() + 1) if len(fr) else None,
                    "median_bo5_skill_vs_own": round(float(ch.skill_vs_own.median()), 2)}
c26 = ch[ch.year == 2026]
out["chovy_2026_bo5s"] = c26[["OverviewPage", "opp_team", "games", "won_games", "skill_vs_own", "wpa_vs_own"]].round(2).to_dict("records")

# every player in every Worlds final since 2016: performance vs his own season normal
WF = P[P.final & P.OverviewPage.str.contains("World Championship", na=False) & P.intl]
wf = WF.groupby(["year", "player", "Team", "Role"]).agg(games=("n", "size"), skill_vs_own=("skill_vs_own", "mean"),
                                                      wpa_vs_own=("wpa_vs_own", "mean"), games_won=("win", "sum")).reset_index()
wf["won_final"] = (wf.games_won > wf.games / 2).astype(int)
wf = wf.sort_values("skill_vs_own"); wf.round(3).to_csv("c7_graph_worlds_finals_all_players_vs_own.csv", index=False)
mids = wf[wf.Role == "Mid"].reset_index(drop=True)
mids.round(3).to_csv("c7_graph_worlds_finals_mids_vs_own.csv", index=False)
out["worlds_finals"] = {"players": int(len(wf)), "chovy_rank_worst_first_all": int((wf.reset_index(drop=True).player == "Chovy").idxmax() + 1),
                        "mids": mids[["year", "player", "Team", "skill_vs_own", "wpa_vs_own"]].round(2).to_dict("records")}

# ---- 3. repeat test: does a player's Skill repeat year to year, and does his big-game lift repeat?
P["big"] = (P.playoff | P.intl).astype(int)
py = P.groupby(["player", "year"]).agg(n=("skill", "size"), skill=("skill", "mean")).reset_index()
bg = P.groupby(["player", "year", "big"]).skill.agg(["mean", "size"]).unstack()
bg = bg[(bg[("size", 1)] >= 10) & (bg[("size", 0)] >= 20)]
lift = (bg[("mean", 1)] - bg[("mean", 0)]).rename("lift").reset_index()
wl = P.groupby(["player", "year", "big"]).wpa.mean().unstack().dropna()
def yoy(df, col, minn=None):
    a = df.copy(); a["year"] = a.year + 1
    m = df.merge(a, on=["player", "year"], suffixes=("", "_prev"))
    if minn: m = m[(m.n >= minn) & (m.n_prev >= minn)]
    r = np.corrcoef(m[col], m[col + "_prev"])[0, 1]
    bs = []
    for _ in range(500):
        i = rng.integers(0, len(m), len(m)); bs.append(np.corrcoef(m[col].values[i], m[col + "_prev"].values[i])[0, 1])
    return dict(r=round(float(r), 2), ci=[round(float(np.percentile(bs, 2.5)), 2), round(float(np.percentile(bs, 97.5)), 2)], pairs=int(len(m)))
out["repeat"] = {"skill_season_to_season": yoy(py, "skill", 30), "big_game_lift_season_to_season": yoy(lift, "lift")}
out["repeat"]["note"] = "skill = his average rating in a season (30+ games); lift = playoffs+international minus regular season (10+ and 20+ games)"

# ---- GOAT model parts as they stand (research/data, v15.3), for the same players
RD = "/mnt/project-files/lol-second-goat/research/data"
cl = pd.read_csv(RD + "/clutch_v15_3_per10.csv"); cl["rank"] = cl.series_above_per10.rank(ascending=False, method="min").astype(int)
im = pd.read_csv(RD + "/impact_v15_3_per100.csv")
rs = pd.read_csv(RD + "/rapm_seasons.csv")
goat = {}
for nm in ("Chovy", "Knight", "Faker", "Bin", "Ruler", "Viper"):
    c = cl[cl.player.str.lower() == nm.lower()]
    i = im[im.player.str.lower() == nm.lower()] if "player" in im else im[im.iloc[:, 1].str.lower() == nm.lower()]
    goat[nm] = {"clutch_big_series_above_elo_per10": float(c.series_above_per10.iloc[0]) if len(c) else None,
                "clutch_rank": f"{int(c['rank'].iloc[0])} of {len(cl)}" if len(c) else None,
                "big_series": int(c.big_series_weighted.iloc[0]) if len(c) else None,
                "team_impact_per100": i.to_dict("records")[0] if len(i) else None}
mid_rs = rs[rs.year == 2026].merge(P[P.year == 2026].groupby("player").Role.agg(lambda x: x.value_counts().index[0]).rename("role"),
                                   left_on="Link", right_index=True, how="left")
mid_rs = mid_rs[(mid_rs.role == "Mid") & (mid_rs.G >= 40)].sort_values("r", ascending=False).reset_index(drop=True)
mid_rs[["Link", "year", "G", "r", "waa"]].round(3).to_csv("c7_graph_team_impact_mids_2026.csv", index=False)
goat["team_impact_2026_mids_top5"] = mid_rs[["Link", "G", "r"]].head(5).round(3).to_dict("records")
goat["chovy_team_impact_by_season"] = rs[rs.Link == "Chovy"][["year", "G", "r"]].round(3).to_dict("records")
out["goat_model_parts"] = goat
json.dump(out, open("c7_skill_wpa.json", "w"), indent=1, default=str)
P[["GameId", "MatchId", "player", "Link", "Team", "opp_team", "opp_player", "Role", "Champion", "opp_champ", "year", "t", "n", "need", "win", "exp",
   "playoff", "intl", "final", "OverviewPage", "league", "skill", "skill_vs_own", "wpa", "wpa_vs_own", "gd15", "csd15", "xpd15", "golddiffat10",
   "lane_res", "kp", "dshare", "CS", "Gold", "gold_share", "kills", "deaths", "assists", "gamelength", "team_kills"]].to_pickle(base.CACHE + "/c7_rated.pkl")
print(json.dumps({k: out[k] for k in ("opponent_slope_sd_per_100_elo", "games_rated", "wpa_model", "final_match", "chovy_bo5", "repeat")}, indent=1, default=str))
print(ser.round(2).to_string())
print(mids.head(12).round(2).to_string())
