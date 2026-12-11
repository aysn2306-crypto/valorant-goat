"""C21 (ay 3 Dec 06:36-06:38): clutch plays measured with Riot's own game timelines.
Data: Leaguepedia's V5 data pages (Riot's per-minute frames + every kill, tower, inhibitor, dragon, baron, elder and
soul event with its timestamp), Worlds + MSI 2021-2026, 1,034 games, compact copies in analysis/timelines/compact/.
1) A minute-by-minute win-chance model (logistic): gold lead, XP lead, kills, towers, inhibitors (taken, and down right
   now), dragons, soul, elder buff active, baron buff active, grubs, heralds, Atakhan, and the game minute, with gold and
   XP allowed to matter more later. Cross-fitted by event: every game's win chance comes from a model that never saw
   that event. Tested on held-out events: accuracy, log loss and calibration by game phase.
2) Fights: kills less than 20 s apart are one fight. Win chance 5 s before the first kill vs after the fight (60 s after
   the last kill, or 5 s after the last objective the fight's winners took within 90 s of it). Swing = the change.
3) Faker's Worlds 2024 Sylas and Galio games: every fight, with Faker's part in it. 4) Worlds 2026 knockouts: the
   biggest flips. 5) Worlds title runs 2021-26: how many knockout wins were turned by one fight.
Measured: game state, timings, who got kills/assists, win chance. Not measured: who started a fight, what a player saw
or intended (needs the VOD)."""
import json, glob, os, numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import log_loss, roc_auc_score
C = "/mnt/project-files/psych-video/analysis/timelines/compact"
# 2021 games are Riot's older V4 format: no GAME_END event, no player names. Winner and length come from Leaguepedia's
# scoreboard (Team1 = blue side), names and champions from its player rows (participants 1-5 = blue top, jungle, mid, bot,
# support; checked on DK vs FPX 2021: participant 1 = champion 104 = Graves = Khan, participant 2 = 48 = Trundle = Canyon).
GS = pd.read_pickle("/tmp/claude-0/models-v2-cache/games.pkl").set_index("GameId")
PG = pd.read_pickle("/tmp/claude-0/models-v2-cache/playergames.pkl")[["GameId", "player", "Team", "Role", "blue", "Champion", "win"]]
PG = PG[PG.GameId.str.startswith("2021")]
ROLE_ORDER = {"Top": 0, "Jungle": 1, "Mid": 2, "Bot": 3, "Support": 4}
games = {}; v4_fixed = 0
for f in glob.glob(C + "/*.json"):
    g = json.load(open(f))
    if not g["frames"]: continue
    end = [e for e in g["events"] if e["type"] == "GAME_END"]
    if end:
        g["winner"] = end[0].get("winningTeam"); g["end_ts"] = end[0]["timestamp"]
    else:
        gm = g["meta"]["GameId"]
        if gm not in GS.index: continue
        r = GS.loc[gm]; g["winner"] = 100 if int(r["y1"]) == 1 else 200
        g["end_ts"] = max(float(r["Gamelength Number"]) * 60000, max(e["timestamp"] for e in g["events"]) + 1000)
        pr = PG[PG.GameId == gm]
        if len(pr) == 10:
            pl = []
            for side, blue in ((100, 1), (200, 0)):
                t = pr[pr.blue == blue].assign(o=lambda d: d.Role.map(ROLE_ORDER)).sort_values("o")
                for i, x in enumerate(t.itertuples()):
                    pl.append(dict(pid=(0 if side == 100 else 5) + i + 1, team=side, name=x.Team.replace(" ", "") + " " + x.player, champ=x.Champion.replace(" ", "").replace("'", ""), win=bool(x.win)))
            g["players"] = pl
        v4_fixed += 1
    if g["winner"] not in (100, 200): continue
    games[g["meta"]["RiotPlatformGameId"]] = g
def ev_of(g):
    E = sorted(g["events"], key=lambda e: e["timestamp"]); return E
def state(g, ts):
    """blue-minus-red state at time ts (ms)"""
    fr = g["frames"]; i = min(int(ts // 60000), len(fr) - 1); j = min(i + 1, len(fr) - 1)
    w = 0 if j == i else (ts - fr[i]["ts"]) / max(1, fr[j]["ts"] - fr[i]["ts"]); w = min(max(w, 0), 1)
    gold = [(1 - w) * a + w * b for a, b in zip(fr[i]["gold"], fr[j]["gold"])]; xp = [(1 - w) * a + w * b for a, b in zip(fr[i]["xp"], fr[j]["xp"])]
    s = dict(t=ts / 60000, gd=(sum(gold[:5]) - sum(gold[5:])) / 1000, xpd=(sum(xp[:5]) - sum(xp[5:])) / 1000, kd=0, td=0, inh=0, inh_down=0, drag=0,
             soul=0, elder=0, baron=0, grubs=0, herald=0, atak=0)
    for e in g["_E"]:
        if e["timestamp"] > ts: break
        sg = 0
        if e["type"] == "CHAMPION_KILL":
            v = e.get("victimId", 0); s["kd"] += 1 if v > 5 else -1 if v >= 1 else 0
        elif e["type"] == "BUILDING_KILL":
            sg = 1 if e.get("teamId") == 200 else -1
            if e.get("buildingType") == "TOWER_BUILDING": s["td"] += sg
            elif e.get("buildingType") == "INHIBITOR_BUILDING":
                s["inh"] += sg
                if ts - e["timestamp"] < 300000: s["inh_down"] += sg
        elif e["type"] == "ELITE_MONSTER_KILL":
            sg = 1 if e.get("killerTeamId") == 100 else -1; mt = e.get("monsterType"); st = e.get("monsterSubType", "")
            if mt == "DRAGON" and st == "ELDER_DRAGON":
                if ts - e["timestamp"] < 150000: s["elder"] += sg
            elif mt == "DRAGON": s["drag"] += sg
            elif mt == "BARON_NASHOR":
                if ts - e["timestamp"] < 180000: s["baron"] += sg
            elif mt == "HORDE": s["grubs"] += sg
            elif mt == "RIFTHERALD": s["herald"] += sg
            elif mt == "ATAKHAN": s["atak"] += sg
        elif e["type"] == "DRAGON_SOUL_GIVEN" and e.get("teamId") in (100, 200):  # 2025-26 data also logs the soul TYPE reveal with teamId 0: skip it
            s["soul"] += 1 if e.get("teamId") == 100 else -1
    return s
FEAT = ["gd", "gd_late", "xpd", "xpd_late", "kd", "td", "inh", "inh_down", "drag", "soul", "elder", "baron", "grubs", "herald", "atak"]
def feats(s):
    s = dict(s); s["gd_late"] = s["gd"] * s["t"] / 30; s["xpd_late"] = s["xpd"] * s["t"] / 30; return [s[k] for k in FEAT]
rows = []
for gid, g in games.items():
    g["_E"] = ev_of(g)
    for fr in g["frames"][1:]:
        if fr["ts"] >= g["end_ts"]: break
        rows.append([gid, g["meta"]["OverviewPage"], fr["ts"] / 60000] + feats(state(g, fr["ts"])) + [int(g["winner"] == 100)])
D = pd.DataFrame(rows, columns=["gid", "event", "t"] + FEAT + ["blue_win"])
out = {"games": len(games), "older_v4_games_fixed_from_scoreboard": v4_fixed, "frames": len(D), "events": int(D.event.nunique())}
models = {}
for ev in D.event.unique():
    tr = D[D.event != ev]; models[ev] = LogisticRegression(C=1.0, max_iter=5000).fit(tr[FEAT], tr.blue_win)
D["p"] = np.nan
for ev, m in models.items():
    k = D.event == ev; D.loc[k, "p"] = m.predict_proba(D.loc[k, FEAT])[:, 1]
out["held_out_test"] = dict(accuracy=round(100 * float(((D.p > .5) == D.blue_win).mean()), 1), log_loss=round(log_loss(D.blue_win, D.p), 4), auc=round(roc_auc_score(D.blue_win, D.p), 3))
D["phase"] = pd.cut(D.t, [0, 10, 20, 30, 100], labels=["0-10", "10-20", "20-30", "30+"])
out["held_out_by_phase"] = {str(k): dict(frames=len(g), accuracy=round(100 * float(((g.p > .5) == g.blue_win).mean()), 1)) for k, g in D.groupby("phase", observed=True)}
D["bin"] = pd.cut(D.p, np.linspace(0, 1, 11))
out["calibration_by_phase"] = {str(ph): g.groupby("bin", observed=True).agg(n=("p", "size"), predicted=("p", "mean"), actual=("blue_win", "mean")).round(3).reset_index().assign(bin=lambda d: d.bin.astype(str)).to_dict("records") for ph, g in D.groupby("phase", observed=True)}
cal = D.groupby("bin", observed=True).agg(frames=("p", "size"), predicted=("p", "mean"), actual=("blue_win", "mean")).reset_index(); cal["bin"] = cal.bin.astype(str)
cal.round(3).to_csv("c21_graph_minute_model_calibration.csv", index=False); out["calibration"] = cal.round(3).to_dict("records")
full = LogisticRegression(C=1.0, max_iter=5000).fit(D[FEAT], D.blue_win); out["coefficients"] = dict(zip(FEAT, np.round(full.coef_[0], 3)))
def P(g, ts):
    m = models[g["meta"]["OverviewPage"]]; return float(m.predict_proba(pd.DataFrame([feats(state(g, ts))], columns=FEAT))[0, 1])
OBJ = {"BARON_NASHOR": "baron", "DRAGON": "dragon", "RIFTHERALD": "herald", "HORDE": "grubs", "ATAKHAN": "atakhan"}
def fights(g):
    K = [e for e in g["_E"] if e["type"] == "CHAMPION_KILL"]; out_ = []; cur = []
    for e in K:
        if cur and e["timestamp"] - cur[-1]["timestamp"] > 20000: out_.append(cur); cur = []
        cur.append(e)
    if cur: out_.append(cur)
    res = []
    names = {p["pid"]: f'{p["name"]} ({p["champ"]})' for p in g.get("players", [])}
    for f in out_:
        t0, t1 = f[0]["timestamp"] - 5000, f[-1]["timestamp"]
        bk = sum(1 for e in f if e.get("victimId", 0) > 5); rk = len(f) - bk
        wteam = 100 if bk > rk else 200 if rk > bk else None
        objs, after = [], t1 + 60000
        for e in g["_E"]:
            if t1 - 5000 <= e["timestamp"] <= t1 + 90000:
                if e["type"] == "ELITE_MONSTER_KILL" and e.get("killerTeamId") == wteam:
                    objs.append((OBJ.get(e["monsterType"], e["monsterType"]) if e.get("monsterSubType") != "ELDER_DRAGON" else "elder", round(e["timestamp"] / 60000, 2))); after = max(after, e["timestamp"] + 5000)
                if e["type"] == "BUILDING_KILL" and wteam and e.get("teamId") != wteam:
                    objs.append((e.get("buildingType", "").replace("_BUILDING", "").lower(), round(e["timestamp"] / 60000, 2))); after = max(after, e["timestamp"] + 5000)
        ended = after >= g["end_ts"]
        pb = P(g, t0); pa = (1.0 if g["winner"] == 100 else 0.0) if ended else P(g, after)
        sb, sa = state(g, t0), state(g, min(after, g["end_ts"] - 1000))
        part = {}
        for e in f:
            for pid in [e.get("killerId")] + e.get("assistingParticipantIds", []):
                if pid: part.setdefault(pid, [0, 0]); part[pid][0 if pid == e.get("killerId") else 1] += 1
        res.append(dict(start=round(t0 / 60000 + 5 / 60, 2), end=round(t1 / 60000, 2), kills_blue=bk, kills_red=rk, winner_side=wteam,
                        p_blue_before=round(100 * pb, 1), p_blue_after=round(100 * pa, 1), swing_blue=round(100 * (pa - pb), 1), ended_game=ended,
                        gold_blue_before=round(1000 * sb["gd"]), gold_blue_after=round(1000 * sa["gd"]), objectives=objs,
                        first_kill_by=names.get(f[0].get("killerId"), f[0].get("killerId")), first_victim=names.get(f[0].get("victimId"), f[0].get("victimId")),
                        kills_assists={names.get(k, k): v for k, v in sorted(part.items(), key=lambda kv: -sum(kv[1]))},
                        state_before={k: round(v, 2) for k, v in sb.items()}))
    return res
def gstr(g):
    pl = g.get("players", []); t = {100: [p for p in pl if p["team"] == 100], 200: [p for p in pl if p["team"] == 200]}
    return {side: ", ".join(f'{p["name"]} {p["champ"]}' for p in v) for side, v in t.items()}
# ---- Faker's Worlds 2024 Sylas and Galio games ----
fk = []
for gid, g in games.items():
    if "2024 Season World Championship" not in g["meta"]["OverviewPage"]: continue
    me = [p for p in g.get("players", []) if p["name"] and p["name"].lower().split()[-1] == "faker" and p["champ"] in ("Sylas", "Galio")]
    if not me: continue
    me = me[0]; side = me["team"]
    fs = fights(g)
    for f in fs:
        sw = f["swing_blue"] if side == 100 else -f["swing_blue"]
        fk.append(dict(game=g["meta"]["GameId"], faker_champ=me["champ"], t1_won=g["winner"] == side, minute=f["start"], t1_win_before=f["p_blue_before"] if side == 100 else round(100 - f["p_blue_before"], 1),
                       t1_win_after=f["p_blue_after"] if side == 100 else round(100 - f["p_blue_after"], 1), swing_for_t1=sw,
                       t1_gold_before=f["gold_blue_before"] * (1 if side == 100 else -1), t1_gold_after=f["gold_blue_after"] * (1 if side == 100 else -1),
                       kills_t1=f["kills_blue"] if side == 100 else f["kills_red"], kills_enemy=f["kills_red"] if side == 100 else f["kills_blue"],
                       faker_k_a=f["kills_assists"].get(f'{me["name"]} ({me["champ"]})', [0, 0]), first_kill_by=f["first_kill_by"], objectives=f["objectives"],
                       ended_game=f["ended_game"], teams=gstr(g)))
FK = pd.DataFrame(fk).sort_values("swing_for_t1", ascending=False); FK.to_csv("c21_faker_2024_sylas_galio_fights.csv", index=False)
out["faker_top_fights"] = FK[FK.faker_k_a.map(sum) > 0].head(8).to_dict("records")
# ---- Worlds 2026 knockouts: biggest flips ----
w26 = []
for gid, g in games.items():
    gm = g["meta"]["GameId"]
    if "2026 Season World Championship/Main Event" not in gm: continue
    ko = any(k in gm for k in ("Quarterfinals", "Semifinals", "Finals"))
    for f in fights(g):
        if f["winner_side"] is None: continue
        ws = f["winner_side"]; pb = f["p_blue_before"] if ws == 100 else 100 - f["p_blue_before"]; pa = f["p_blue_after"] if ws == 100 else 100 - f["p_blue_after"]
        w26.append(dict(game=gm, knockout=ko, minute=f["start"], fight_winner=[p["name"] for p in g.get("players", []) if p["team"] == ws][:1], winner_won_game=g["winner"] == ws,
                        win_before=round(pb, 1), win_after=round(pa, 1), swing=round(pa - pb, 1), flipped=pb < 50 <= pa,
                        gold_before=f["gold_blue_before"] * (1 if ws == 100 else -1), gold_after=f["gold_blue_after"] * (1 if ws == 100 else -1),
                        kills_won=max(f["kills_blue"], f["kills_red"]), kills_lost=min(f["kills_blue"], f["kills_red"]), objectives=f["objectives"],
                        first_kill_by=f["first_kill_by"], kills_assists=f["kills_assists"], ended_game=f["ended_game"], teams=gstr(g)))
W26 = pd.DataFrame(w26).sort_values("swing", ascending=False); W26.to_csv("c21_worlds2026_fights.csv", index=False)
out["worlds2026_knockout_flips"] = W26[W26.knockout & W26.flipped & W26.winner_won_game].head(8).to_dict("records")
out["worlds2026_any_flips_top"] = W26[W26.flipped & W26.winner_won_game & ~W26.knockout].head(5).to_dict("records")
# ---- Worlds knockouts 2021-26: every flip (a fight, not the game-ending one, that took the winners from under 50% to 50%+,
#      and they went on to win the game), title runs, and who was in the most flips ----
ko_rows = []
for gid, g in games.items():
    gm = g["meta"]["GameId"]
    if "World Championship/Main Event" not in gm or not any(k in gm for k in ("Quarterfinals", "Semifinals", "Finals")): continue
    tag = {p["pid"]: p["name"] for p in g.get("players", [])}
    teamname = {side: (g["players"][0 if side == 100 else 5]["name"].split()[0] if g.get("players") else str(side)) for side in (100, 200)}
    lowest = {100: 100.0, 200: 100.0}; flips = []
    for f in fights(g):
        for side in (100, 200):
            pb = f["p_blue_before"] if side == 100 else 100 - f["p_blue_before"]; lowest[side] = min(lowest[side], pb)
        if f["winner_side"] is None or f["ended_game"]: continue
        ws = f["winner_side"]; pb = f["p_blue_before"] if ws == 100 else 100 - f["p_blue_before"]; pa = f["p_blue_after"] if ws == 100 else 100 - f["p_blue_after"]
        if pb < 50 <= pa and g["winner"] == ws: flips.append(dict(minute=f["start"], before=round(pb, 1), after=round(pa, 1), players=[k for k in f["kills_assists"]
                                                                   if isinstance(k, str) and k.split(" (")[0] in [tag[i] for i in tag if (i <= 5) == (ws == 100)]]))
    ko_rows.append(dict(game=gm, year=int(gm[:4]), winner=teamname[g["winner"]], flips=len(flips), flip_list=flips, winner_lowest_win_chance=round(lowest[g["winner"]], 1)))
KO = pd.DataFrame(ko_rows); KO.to_csv("c21_worlds_knockouts_2021_26_flips.csv", index=False)
champ = {}
for y in range(2021, 2027):
    fin = KO[(KO.year == y) & KO.game.str.contains("_Finals_")]
    if len(fin): champ[y] = fin.winner.value_counts().index[0]
runs = {}
for y, tm in champ.items():
    k = KO[(KO.year == y) & (KO.winner == tm)]
    runs[y] = dict(champion=tm, knockout_wins=len(k), wins_with_a_flip=int((k.flips > 0).sum()), wins_from_under_30pct=int((k.winner_lowest_win_chance < 30).sum()),
                   flip_games=k[k.flips > 0].game.tolist())
out["title_runs"] = runs
out["all_knockout_games"] = dict(games=len(KO), won_after_a_flip=int((KO.flips > 0).sum()), winner_was_under_30pct_at_some_point=int((KO.winner_lowest_win_chance < 30).sum()))
cnt = {}
for fl in KO.flip_list:
    for f in fl:
        for pl in f["players"]: cnt[pl] = cnt.get(pl, 0) + 1
out["most_flip_fights_worlds_ko_2021_26"] = sorted(cnt.items(), key=lambda kv: -kv[1])[:12]
json.dump(out, open("c21_clutch_plays.json", "w"), indent=1, default=str)
print(json.dumps({k: v for k, v in out.items() if k not in ("calibration",)}, indent=1, default=str)[:15000])
