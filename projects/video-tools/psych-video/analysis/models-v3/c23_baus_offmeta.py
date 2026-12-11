"""C23 (editing thread, 3 Dec 06:54, for ay's Baus off-meta joke): Baus's LEC stage wins on off-meta top picks.
1) How off-meta each pick was: times the champion was played top in the LEC 2026 Versus Season (all 10 teams, whole split),
   and in the five big leagues (LCK, LPL, LEC, LCS/LTA, LCP) in the same weeks. Leaguepedia scoreboards (playergames cache).
2) A good moment per game, from Riot's timeline (Leaguepedia V5 data pages, analysis/timelines/lec-baus/): every fight Baus
   had a kill or assist in, with the c21 win-chance model (trained on Worlds and MSI games, so read it as a rough guide in the
   LEC). Clock = in-game time from Riot's timeline (mm:ss)."""
import io, contextlib, runpy, json, glob, numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
with contextlib.redirect_stdout(io.StringIO()): ns = runpy.run_path("c21_clutch_plays.py")
D, FEAT, feats, state, fights = ns["D"], ns["FEAT"], ns["feats"], ns["state"], ns["fights"]
full = LogisticRegression(C=1.0, max_iter=5000).fit(D[FEAT], D.blue_win)
PG = pd.read_pickle("/tmp/claude-0/models-v2-cache/playergames.pkl")
V = PG[PG.OverviewPage == "LEC/2026 Season/Versus Season"]
top = V[V.Role == "Top"]; cnt = top.Champion.value_counts()
lo, hi = V.t.min(), V.t.max()
big = PG[(PG.Role == "Top") & PG.t.between(lo, hi) & PG.league.isin(["LCK", "LPL", "LEC", "LCS", "LTA", "LTA North", "LCP"])]
bcnt = big.Champion.value_counts()
b = V[V.player == "Baus"].sort_values("t")
rows = []
for r in b.itertuples():
    rows.append(dict(game=r.GameId, date=str(r.t.date()), champion=r.Champion, won=bool(r.win), opponent_top=f"{r.opp_player} ({r.opp_champ})",
                     times_played_top_in_LEC_versus_split=int(cnt.get(r.Champion, 0)), rank_among_LEC_top_picks=int((cnt > cnt.get(r.Champion, 0)).sum() + 1),
                     distinct_top_champs_in_split=int(len(cnt)), times_top_in_big_leagues_same_weeks=int(bcnt.get(r.Champion, 0)),
                     top_games_in_big_leagues_same_weeks=int(len(big)), baus_earlier_stage_games_on_it=int(r.prior_champ), k=r.kills, d=r.deaths, a=r.assists, gold_diff_15=r.golddiffat15))
B = pd.DataFrame(rows); B.to_csv("c23_baus_picks.csv", index=False)
out = {"split": "LEC 2026 Versus Season", "top_games_in_split": int(len(top)), "most_played_top_champs_in_split": cnt.head(8).to_dict(), "baus_games": B.to_dict("records")}
# moments
mom = []
for f in glob.glob("/mnt/project-files/psych-video/analysis/timelines/lec-baus/LOLTMNT*.json"):
    g = json.load(open(f)); end = [e for e in g["events"] if e["type"] == "GAME_END"]
    g["winner"], g["end_ts"] = end[0]["winningTeam"], end[0]["timestamp"]; g["_E"] = sorted(g["events"], key=lambda e: e["timestamp"])
    me = [p for p in g["players"] if p["name"] and "baus" in p["name"].lower()][0]; side = me["team"]
    ns["P"] = None
    def Pm(gg, ts): return float(full.predict_proba(pd.DataFrame([feats(state(gg, ts))], columns=FEAT))[0, 1])
    ns["fights"].__globals__["P"] = Pm
    for x in fights(g):
        key = f'{me["name"]} ({me["champ"]})'; ka = x["kills_assists"].get(key)
        if not ka: continue
        sw = x["swing_blue"] if side == 100 else -x["swing_blue"]
        mom.append(dict(game=g["meta"]["GameId"], champion=me["champ"], clock=f'{int(x["start"])}:{int(round((x["start"] % 1) * 60)):02d}', minute=x["start"],
                        lr_kills=x["kills_blue"] if side == 100 else x["kills_red"], enemy_kills=x["kills_red"] if side == 100 else x["kills_blue"],
                        baus_kills_assists=ka, lr_win_before=round(x["p_blue_before"] if side == 100 else 100 - x["p_blue_before"], 1),
                        lr_win_after=round(x["p_blue_after"] if side == 100 else 100 - x["p_blue_after"], 1), swing=round(sw, 1), objectives=x["objectives"],
                        first_kill_by=x["first_kill_by"], first_victim=x["first_victim"], ended_game=x["ended_game"],
                        teams={s: ", ".join(f'{p["name"]} {p["champ"]}' for p in g["players"] if p["team"] == s) for s in (100, 200)}))
M = pd.DataFrame(mom).sort_values(["game", "minute"]); M.to_csv("c23_baus_moments.csv", index=False)
out["best_moment_per_game"] = M.sort_values("swing", ascending=False).groupby("game").head(2).to_dict("records")
json.dump(out, open("c23_baus_offmeta.json", "w"), indent=1, default=str)
pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 90)
print(B.to_string(index=False)); print(cnt.head(12).to_string())
print(M[["game", "champion", "clock", "lr_kills", "enemy_kills", "baus_kills_assists", "lr_win_before", "lr_win_after", "swing", "objectives", "first_kill_by", "first_victim", "ended_game"]].to_string(index=False))
