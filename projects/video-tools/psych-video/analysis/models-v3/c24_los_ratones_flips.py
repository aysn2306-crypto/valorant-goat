"""C24 (ay 5 Dec 00:27-00:29, W6/W7): Los Ratones' comebacks, fight by fight.
Win-chance model = c21's (same features, trained on all 1,034 Worlds/MSI 2021-26 timelines). Applied to every Los Ratones
game with a Riot timeline on Leaguepedia (NLC 2025, EMEA Masters 2025, NNO Cup S2, LEC 2026; analysis/timelines/los-ratones).
A FLIP = a fight (kills <20 s apart, plus the objectives the winners take within 90 s) that takes Los Ratones from under 50%
to 50%+ in a game they go on to win. The flip of a comeback = the first such fight after their lowest point.
Credit: a fight's swing split over LR players by kills + assists (kill counts 1, assist 1), like a win-share split.
Measured: when, size, who got kills/assists, objectives after. NOT measured: who started it or made the call (needs the VOD)."""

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
LR = {}
for f in glob.glob("/mnt/project-files/psych-video/analysis/timelines/los-ratones/*.json"):
    g = json.load(open(f))
    if not g["frames"] or not g.get("players"): continue
    end = [e for e in g["events"] if e["type"] == "GAME_END"]
    if not end: continue
    g["winner"] = end[0].get("winningTeam"); g["end_ts"] = end[0]["timestamp"]; g["_E"] = ev_of(g); LR[g["meta"]["RiotPlatformGameId"]] = g
out = {"games": len(games), "older_v4_games_fixed_from_scoreboard": v4_fixed, "frames": len(D), "events": int(D.event.nunique())}
models = {}
for ev in []:
    tr = D[D.event != ev]; models[ev] = LogisticRegression(C=1.0, max_iter=5000).fit(tr[FEAT], tr.blue_win)
D["p"] = np.nan
for ev, m in models.items():
    k = D.event == ev; D.loc[k, "p"] = m.predict_proba(D.loc[k, FEAT])[:, 1]
out["held_out_test"] = dict(accuracy=75.1, log_loss=0.4874, auc=0.837, note="from c21 (cross-fitted by event)")
full = LogisticRegression(C=1.0, max_iter=5000).fit(D[FEAT], D.blue_win); out["coefficients"] = dict(zip(FEAT, np.round(full.coef_[0], 3)))
def P(g, ts):
    m = full; return float(m.predict_proba(pd.DataFrame([feats(state(g, ts))], columns=FEAT))[0, 1])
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

# ================= Los Ratones =================
# v2 (5 Dec): a comeback's FLIP = the moment LR's win chance crosses 50% for the LAST time (never below again), found at every
# event (kill, building, monster) and every minute; its CAUSE = what happened in the 60 s before (kills both ways, objectives).
# NNO Cup Season 2 (14 games, a tier-3 cup) is left out to match the 121-game count in the video (38b).
def lr_side(g):
    for p in g["players"]:
        if (p["name"] or "").startswith("LR "): return p["team"]
    return 100 if g["meta"]["Team1"] == "Los Ratones" else 200
def pmany(g, tss):
    X = pd.DataFrame([feats(state(g, t)) for t in tss], columns=FEAT); return full.predict_proba(X)[:, 1]
rows, credit = [], {}
for gid, g in LR.items():
    if g["meta"]["Tournament"].startswith("NNO"): continue
    side = lr_side(g); won = g["winner"] == side; sg = 1 if side == 100 else -1
    tss = sorted(set([fr["ts"] for fr in g["frames"] if 0 < fr["ts"] < g["end_ts"]] + [e["timestamp"] + 1 for e in g["_E"] if e["timestamp"] < g["end_ts"] - 1000]))
    p = pmany(g, tss); p = p if side == 100 else 1 - p
    lowest = float(p.min()) * 100
    st15 = state(g, 15 * 60000); gd15 = st15["gd"] * sg
    p15 = float(pmany(g, [15 * 60000])[0]); p15 = p15 if side == 100 else 1 - p15
    r = dict(game=g["meta"]["GameId"], tournament=g["meta"]["Tournament"], opponent=g["meta"]["Team2"] if g["meta"]["Team1"] == "Los Ratones" else g["meta"]["Team1"],
             won=won, length=round(g["end_ts"] / 60000, 1), gold15=round(1000 * gd15), lowest_win_chance=round(lowest, 1), p15=round(p15, 4), date=g["meta"]["DateTime UTC"], comeback=bool(won and lowest < 30))
    if r["comeback"]:
        below = [i for i in range(len(p)) if p[i] < 0.5]
        k = below[-1] + 1 if below else 0
        if k < len(p):
            t = tss[k]; win = [e for e in g["_E"] if t - 60000 <= e["timestamp"] <= t]
            kills = [e for e in win if e["type"] == "CHAMPION_KILL"]
            lrk = sum(1 for e in kills if (e.get("victimId", 0) > 5) == (side == 100)); opk = len(kills) - lrk
            objs = []
            for e in win:
                if e["type"] == "ELITE_MONSTER_KILL" and e.get("killerTeamId") == side:
                    objs.append("elder" if e.get("monsterSubType") == "ELDER_DRAGON" else OBJ.get(e["monsterType"], e["monsterType"]))
                if e["type"] == "BUILDING_KILL" and e.get("teamId") != side: objs.append(e.get("buildingType", "").replace("_BUILDING", "").lower())
            ka = {}
            for e in kills:
                if (e.get("victimId", 0) > 5) != (side == 100): continue
                for pid in [e.get("killerId")] + e.get("assistingParticipantIds", []):
                    nm = next((q["name"] for q in g["players"] if q["pid"] == pid), None)
                    if nm and nm.startswith("LR "): ka[nm] = ka.get(nm, 0) + 1
            tot = sum(ka.values())
            for nm, v in ka.items():
                c = credit.setdefault(nm, dict(share=0.0, flips_in=0)); c["share"] += v / tot; c["flips_in"] += 1
            pb = float(p[max(0, [i for i in range(len(p)) if tss[i] < t - 60000][-1] if any(tss[i] < t - 60000 for i in range(len(p))) else 0)])
            r.update(flip_minute=round(t / 60000, 2), flip_before=round(100 * pb, 1), flip_after=round(100 * float(p[k]), 1), flip_kills=f"{lrk}-{opk}",
                     flip_objectives=",".join(objs), flip_lr_players=";".join(f"{a}:{b}" for a, b in sorted(ka.items(), key=lambda x: -x[1])))
    rows.append(r)
R = pd.DataFrame(rows).sort_values("game"); R.to_csv("c24_los_ratones_games_flips.csv", index=False)
cb = R[R.comeback]; fl = cb[cb.flip_minute.notna()]
def kind(row):
    o = row.flip_objectives if isinstance(row.flip_objectives, str) else ""; lk = int(str(row.flip_kills).split("-")[0])
    if "baron" in o: return "baron"
    if "elder" in o: return "elder"
    if "dragon" in o: return "dragon"
    if "atakhan" in o: return "atakhan"
    if lk >= 2: return "teamfight (2+ kills), no epic monster"
    if lk == 1: return "pick-off (1 kill)"
    return "objective/towers without a kill" if o else "no event (slow climb)"
res = dict(games=len(R), won=int(R.won.sum()), behind_at_15=int((R.gold15 < 0).sum()), won_behind_at_15=int(((R.gold15 < 0) & R.won).sum()),
           comebacks_from_under_30pct=int(len(cb)), comebacks_from_under_20pct=int((R.won & (R.lowest_win_chance < 20)).sum()),
                      flip_minute_median=round(float(fl.flip_minute.median()), 1), flip_minute_quartiles=[round(float(x), 1) for x in fl.flip_minute.quantile([.25, .75])],
           flip_minute_hist=fl.flip_minute.apply(lambda m: f"{int(m // 5 * 5)}-{int(m // 5 * 5 + 5)}").value_counts().sort_index().to_dict(),
           flip_kind=fl.apply(kind, axis=1).value_counts().to_dict(),
           credit={k: dict(share=round(v["share"], 2), flips_in=v["flips_in"]) for k, v in sorted(credit.items(), key=lambda kv: -kv[1]["share"])},
           comebacks=fl.sort_values("lowest_win_chance").to_dict("records"),
           by_tournament=R.groupby("tournament").agg(games=("won", "size"), wins=("won", "sum"), comebacks=("comeback", "sum")).reset_index().to_dict("records"))
json.dump(dict(model=dict(trained_on_games=len(games), frames=len(D), held_out_in_c21=out.get("held_out_test")), los_ratones=res), open("c24_los_ratones_flips.json", "w"), indent=1, default=str)
for k in list(res)[:11]: print(k, res[k])

# race graph data (38b): every game LR were behind in gold at 15 (Riot timelines), in date order; expected = the model's win chance at 15:00
lg = lambda t: "LEC" if t.startswith("LEC") else "EM" if t.startswith("EM") else "NLC"
B = R[R.gold15 < 0].assign(o=lambda d: d.tournament.map(lambda t: {"NLC": 0, "EM": 1, "LEC": 2}[lg(t)])).sort_values(["o", "date"]).reset_index(drop=True)  # league by league (the way they came up), by date inside
race, wc, ec = [], 0, 0.0
for i, x in B.iterrows():
    wc += int(x.won); ec += x.p15; race.append(dict(i=i + 1, lg=lg(x.tournament), won=int(x.won), wc=wc, ec=round(ec, 2), gd=x.gold15))
json.dump(race, open("d94b_ratones_behind_cumulative_timelines.json", "w"), indent=1)
print("race", len(race), race[-1], {k: sum(1 for r in race if r["lg"] == k) for k in ("NLC", "EM", "LEC")})
