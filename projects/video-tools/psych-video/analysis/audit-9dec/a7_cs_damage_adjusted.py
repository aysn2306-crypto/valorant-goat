"""A7 (audit 9 Dec): the CS and damage lines (CS1m, LP1b) with the two confounders hockey and basketball analysts adjust
for: what the champion normally does (champion-adjusted, like 'over expected' stats) and the game state (score effects:
a team that is behind or grouping farms differently). Source: Riot's per-minute player stats for the whole game
(timelines/fullstats, fetched 9 Dec by a2_fetch_fullstats.py; Worlds/MSI 2022-26, as many games as fetched).
 1) Damage to champions by minute 14, mid laners: expected = that champion's average at 14 in these games (shrunk to the
    mid average with 5 pretend games) -> damage over expected for each final game (Chovy, knight).
 2) CS per minute by phase (0-14, 15+) for Chovy: final vs his other games in the set.
 3) State-adjusted CS after 15: expected CS gain per minute for a mid given the minute and his team's gold lead (bucketed),
    from every mid in the set -> CS over expected per minute."""
import json, glob, pickle, numpy as np, pandas as pd
G = pickle.load(open("/tmp/claude-0/audit_games.pkl", "rb"))
rows = []; mins = []
for f in glob.glob("/mnt/project-files/psych-video/analysis/timelines/fullstats/*.json"):
    d = json.load(open(f)); gid = d["meta"]["RiotPlatformGameId"]; g = G.get(gid)
    if not g or not g.get("players") or len(g["players"]) != 10: continue
    pl = {p["pid"]: p for p in g["players"]}; fr = d["frames"]
    if len(fr) < 16: continue
    for pid in (3, 8):
        q = str(pid); team = pl[pid]["team"]; opp = str(8 if pid == 3 else 3)
        at14 = fr[14]["p"][q]; o14 = fr[14]["p"][opp]
        endi = len(fr) - 1
        rows.append(dict(gid=gid, game=d["meta"]["GameId"], player=pl[pid]["name"].split(" ", 1)[-1], champ=pl[pid]["champ"], win=int(g["winner"] == team),
                         dmg14=at14[3], opp_dmg14=o14[3], cs14=at14[2], cs_end=fr[endi]["p"][q][2], minutes=fr[endi]["ts"] / 60000))
        for k in range(15, len(fr)):
            a, b = fr[k - 1]["p"], fr[k]["p"]
            tg = sum(b[str(i)][0] for i in (range(1, 6) if team == 100 else range(6, 11))) - sum(b[str(i)][0] for i in (range(6, 11) if team == 100 else range(1, 6)))
            mins.append(dict(gid=gid, player=pl[pid]["name"].split(" ", 1)[-1], minute=k, cs_gain=b[q][2] - a[q][2], team_gd=tg))
M = pd.DataFrame(rows); Mi = pd.DataFrame(mins)
M["final26"] = M.game.str.contains("2026 Season World Championship/Main Event_Finals")
out = {"games_in_set": int(M.gid.nunique()), "mid_rows": int(len(M))}
# 1) champion-adjusted damage at 14 (leave the row itself out of its champion's average)
mu = M.dmg14.mean(); grp = M.groupby("champ").dmg14
M["ch_n"] = grp.transform("size") - 1; M["ch_sum"] = grp.transform("sum") - M.dmg14
M["dmg14_exp"] = (M.ch_sum + 5 * mu) / (M.ch_n + 5); M["dmg14_over"] = M.dmg14 - M.dmg14_exp
fin = M[M.final26].sort_values("game")
out["final_damage14"] = fin[["game", "player", "champ", "dmg14", "dmg14_exp", "dmg14_over", "ch_n"]].round(0).values.tolist()
for who in ("Chovy", "Knight"):
    d = M[M.player.str.lower() == who.lower()]
    out[f"{who}_damage14_over_expected"] = dict(other_games=int((~d.final26).sum()), other_mean=round(float(d[~d.final26].dmg14_over.mean())), final_mean=round(float(d[d.final26].dmg14_over.mean())),
                                               final_raw_mean=round(float(d[d.final26].dmg14.mean())), other_raw_mean=round(float(d[~d.final26].dmg14.mean())))
out["champion_explains_share_of_damage14_variance"] = round(float(1 - ((M.dmg14 - M.dmg14_exp) ** 2).mean() / M.dmg14.var()), 3)
# 2) CS by phase
M["cs_after_pm"] = (M.cs_end - M.cs14) / (M.minutes - 14); M["cs_lane_pm"] = M.cs14 / 14
c = M[M.player.str.lower() == "chovy"]
out["chovy_cs_per_min"] = dict(other_games=int((~c.final26).sum()), lane_other=round(float(c[~c.final26].cs_lane_pm.mean()), 2), lane_final=round(float(c[c.final26].cs_lane_pm.mean()), 2),
                               after15_other=round(float(c[~c.final26].cs_after_pm.mean()), 2), after15_final=round(float(c[c.final26].cs_after_pm.mean()), 2), all_mids_after15=round(float(M.cs_after_pm.mean()), 2))
# 3) state-adjusted CS after 15 (score effects)
Mi["mb"] = pd.cut(Mi.minute, [14, 20, 25, 30, 35, 100]).astype(str); Mi["gb"] = pd.cut(Mi.team_gd, [-1e9, -6000, -3000, -1000, 1000, 3000, 6000, 1e9]).astype(str)
Mi["exp"] = Mi.groupby(["mb", "gb"]).cs_gain.transform("mean"); Mi["over"] = Mi.cs_gain - Mi.exp
Mi = Mi.merge(M[["gid", "player", "final26"]], on=["gid", "player"])
cm = Mi[Mi.player.str.lower() == "chovy"]
out["chovy_cs_after15_state_adjusted"] = dict(other=round(float(cm[~cm.final26].over.mean()), 2), final=round(float(cm[cm.final26].over.mean()), 2),
                                              final_raw=round(float(cm[cm.final26].cs_gain.mean()), 2), final_expected=round(float(cm[cm.final26].exp.mean()), 2),
                                              other_raw=round(float(cm[~cm.final26].cs_gain.mean()), 2))
out["score_effect_cs_by_team_gold"] = Mi.groupby("gb").cs_gain.mean().round(2).to_dict()
M.to_csv("/mnt/project-files/psych-video/analysis/audit-9dec/a7_mid_rows.csv", index=False)
json.dump(out, open("/mnt/project-files/psych-video/analysis/audit-9dec/a7_cs_damage_adjusted.json", "w"), indent=1)
print(json.dumps(out, indent=1))
