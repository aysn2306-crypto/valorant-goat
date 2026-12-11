"""C27 (ay 5 Dec 08:12, T263): what usually flips a BIG game, across every team, before the Los Ratones flips.
Same model, same flip rule and same 'kind' classes as c24 (whose setup this file runs): Worlds + MSI knockout games 2021-26
(GameId has Playoffs/Knockout/Bracket/Quarter/Semi/Final). A comeback = the winner's lowest win chance was under 30%.
FLIP = the last time the winner's chance crosses 50%; CAUSE = what happened in the 60 s before it."""
import re, json, pandas as pd
src = open("c24_los_ratones_flips.py").read().split("# ================= Los Ratones")[0]
exec(src)
KO = re.compile(r"Playoff|Knockout|Bracket|Quarter|Semi|Final", re.I)
rows = []
for gid, g in games.items():
    gm = g["meta"]["GameId"]
    if not KO.search(gm): continue
    side = g["winner"]
    tss = sorted(set([fr["ts"] for fr in g["frames"] if 0 < fr["ts"] < g["end_ts"]] + [e["timestamp"] + 1 for e in g["_E"] if e["timestamp"] < g["end_ts"] - 1000]))
    X = pd.DataFrame([feats(state(g, t)) for t in tss], columns=FEAT); p = full.predict_proba(X)[:, 1]
    p = p if side == 100 else 1 - p
    r = dict(game=gm, lowest=round(100 * float(p.min()), 1), comeback=bool(p.min() < 0.3))
    if r["comeback"]:
        below = [i for i in range(len(p)) if p[i] < 0.5]; k = below[-1] + 1 if below else 0
        if k < len(p):
            t = tss[k]; win = [e for e in g["_E"] if t - 60000 <= e["timestamp"] <= t]
            kills = [e for e in win if e["type"] == "CHAMPION_KILL"]
            wk = sum(1 for e in kills if (e.get("victimId", 0) > 5) == (side == 100)); ok = len(kills) - wk
            objs = []
            for e in win:
                if e["type"] == "ELITE_MONSTER_KILL" and e.get("killerTeamId") == side:
                    objs.append("elder" if e.get("monsterSubType") == "ELDER_DRAGON" else OBJ.get(e["monsterType"], e["monsterType"]))
                if e["type"] == "BUILDING_KILL" and e.get("teamId") != side: objs.append(e.get("buildingType", "").replace("_BUILDING", "").lower())
            r.update(flip_minute=round(t / 60000, 2), flip_kills=f"{wk}-{ok}", flip_objectives=",".join(objs))
    rows.append(r)
def kind(row):
    o = row.flip_objectives if isinstance(row.flip_objectives, str) else ""; lk = int(str(row.flip_kills).split("-")[0])
    if "baron" in o: return "baron"
    if "elder" in o: return "elder"
    if "dragon" in o: return "dragon"
    if "atakhan" in o: return "atakhan"
    if lk >= 2: return "teamfight (2+ kills), no epic monster"
    if lk == 1: return "pick-off (1 kill)"
    return "objective/towers without a kill" if o else "no event (slow climb)"
R = pd.DataFrame(rows); R.to_csv("c27_big_game_flips.csv", index=False)
fl = R[R.comeback & R.flip_minute.notna()]
res = dict(knockout_games=len(R), comebacks_from_under_30=int(R.comeback.sum()), flips=len(fl),
           flip_minute_median=round(float(fl.flip_minute.median()), 1),
           flip_minute_hist=fl.flip_minute.apply(lambda m: f"{int(m // 5 * 5)}-{int(m // 5 * 5 + 5)}").value_counts().sort_index().to_dict(),
           flip_kind=fl.apply(kind, axis=1).value_counts().to_dict())
json.dump(res, open("c27_big_game_flips.json", "w"), indent=1); print(json.dumps(res, indent=1))
