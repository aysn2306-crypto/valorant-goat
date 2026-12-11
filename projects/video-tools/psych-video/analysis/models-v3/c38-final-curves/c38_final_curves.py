"""C38 (9 Dec night): per-minute win chance and whole-game credit (A3 method, unchanged) for Gen.G vs BLG games at Worlds 2026, for the P1n explainer and P2n graph."""
"""A3 (audit 9 Dec, ay: "a lot of the stats stop at 15 minutes ... gold difference at 15 doesn't do justice to the lane or
the game"): a WHOLE-GAME win probability added (WPA) per player, from Riot's per-minute timelines, tested against the
15-minute measures the script uses now.
Win chance: c21's model (same features), cross-fitted by event (each event scored by a model that never saw it).
Credit, minute by minute (the change in win chance is split exactly, like baseball's WPA gives the batter + and the
pitcher -):
  - resources: the change in each ROLE PAIR's gold and XP difference (blue top vs red top, ...) -> + to the player who
    gained, - to the player opposite (the model's gold/XP terms are linear, so the five pairs add up exactly);
  - fights: each kill's model value -> killer half, assisters share half (killer all if solo); victim gets the minus;
  - structures: towers/inhibitors -> the destroying participants (none = team);
  - epic monsters, soul, time effects -> team (credited to nobody, as c10 did).
Validation: (1) split-half reliability per player (odd vs even games, Spearman-Brown) for whole-game WPA vs the
15-minute versions (lane WPA at 15, gold lead at 15); (2) fan sanity check: top players by role; (3) the Worlds 2026 final."""
import sys, json, pickle, numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/audit-9dec"); import a0_load as L
G = L.load_games(); D = L.frame_table(G); F = L.FEAT
KEEP={k for k,g in G.items() if "2026 Season World Championship" in g["meta"]["OverviewPage"] and g.get("players") and any("Chovy" in p["name"] for p in g["players"]) and any("knight" in p["name"].lower() for p in g["players"])}
print("final-ish games", len(KEEP))
CURV={}
coef = {}
for ev in [e for e in D.event.unique() if "2026 Season World Championship" in e]:
    m = LogisticRegression(C=1.0, max_iter=5000).fit(D[D.event != ev][F], D[D.event != ev].blue_win)
    coef[ev] = (dict(zip(F, m.coef_[0])), float(m.intercept_[0]))
sig = lambda z: 1 / (1 + np.exp(-z))
ROLE = ["Top", "Jungle", "Mid", "Bot", "Support"]
rows = []
for gid, g in [(k,G[k]) for k in KEEP]:
    if not g.get("players") or len(g["players"]) != 10: continue
    ev = g["meta"]["OverviewPage"]; b, b0 = coef[ev]
    pl = {p["pid"]: p for p in g["players"]}
    fr = [f for f in g["frames"] if f["ts"] < g["end_ts"]]
    if len(fr) < 16: continue
    E = g["_E"]; credit = np.zeros(11); team = {100: 0.0, 200: 0.0}; c15 = None; gold15 = None
    prev_z = None; prev_s = None
    for k, f in enumerate(fr):
        s = L.state(g, f["ts"]); x = dict(zip(F, L.feats(s))); z = b0 + sum(b[c] * x[c] for c in F)
        if prev_z is not None:
            t0, t1 = prev_s["t"], s["t"]; dwp = sig(z) - sig(prev_z); dz = z - prev_z
            slope = dwp / dz if abs(dz) > 1e-9 else sig(z) * (1 - sig(z))
            g0, g1 = fr[k - 1]["gold"], f["gold"]; x0, x1 = fr[k - 1]["xp"], f["xp"]
            parts = {}
            for r in range(5):   # role pair r: participant r+1 (blue) vs r+6 (red)
                d0 = (g0[r] - g0[r + 5]) / 1000; d1 = (g1[r] - g1[r + 5]) / 1000; e0 = (x0[r] - x0[r + 5]) / 1000; e1 = (x1[r] - x1[r + 5]) / 1000
                parts[r] = (b["gd"] * (d1 - d0) + b["gd_late"] * (d1 * t1 - d0 * t0) / 30 + b["xpd"] * (e1 - e0) + b["xpd_late"] * (e1 * t1 - e0 * t0) / 30)
            pdz = np.zeros(11); expl = 0.0; team_dz = 0.0      # blue-view dz per player; team bucket (blue view)
            for r in range(5):
                pdz[r + 1] += parts[r]; pdz[r + 6] += parts[r]; expl += parts[r]
            for e in E:
                if e["timestamp"] <= fr[k - 1]["ts"] or e["timestamp"] > f["ts"]: continue
                if e["type"] == "CHAMPION_KILL" and 1 <= e.get("victimId", 0) <= 10:
                    v = e["victimId"]; val = b["kd"] * (1 if v > 5 else -1); expl += val
                    side_blue = v > 5                      # killing side is blue if the victim is red
                    kil = [q for q in [e.get("killerId", 0)] if 1 <= q <= 10 and (q <= 5) == side_blue]
                    ast = [q for q in (e.get("assistingParticipantIds") or []) if 1 <= q <= 10 and (q <= 5) == side_blue]
                    sh = {}
                    if kil: sh[kil[0]] = 0.5 if ast else 1.0
                    for q in ast: sh[q] = sh.get(q, 0) + (0.5 if kil else 1.0) / len(ast)
                    if sh:
                        for q, w in sh.items(): pdz[q] += val * w
                    else: team_dz += val
                    pdz[v] += val                          # victim: the minus, from his own side's view
                elif e["type"] == "BUILDING_KILL" and e.get("buildingType") in ("TOWER_BUILDING", "INHIBITOR_BUILDING"):
                    dest_blue = e.get("teamId") == 200
                    val = (1 if dest_blue else -1) * (b["td"] if e["buildingType"] == "TOWER_BUILDING" else b["inh"]); expl += val
                    who = [q for q in [e.get("killerId", 0)] + list(e.get("assistingParticipantIds") or []) if 1 <= q <= 10 and (q <= 5) == dest_blue]
                    if who:
                        for q in set(who): pdz[q] += val / len(set(who))
                    else: team_dz += val
            team_dz += dz - expl                           # epic monsters, soul, inhibitor-down timer, time effects
            for q in range(1, 11):
                credit[q] += (pdz[q] if q <= 5 else -pdz[q]) * slope * 100
            CURV.setdefault(gid, []).append(dict(t=t1, p_blue=float(sig(z)), credit={pl[q]["name"]: float(credit[q]) for q in range(1, 11)}))
            team[100] += team_dz * slope * 100; team[200] -= team_dz * slope * 100
        if abs(f["ts"] / 60000 - 15) < 0.51 and c15 is None:
            c15 = credit.copy(); gold15 = [(f["gold"][r] - f["gold"][r + 5]) if r < 5 else 0 for r in range(5)]
        prev_z, prev_s = z, s
    if c15 is None: continue
    for q in range(1, 11):
        p = pl[q]; r = (q - 1) % 5; nm = p["name"].split(" ", 1)[-1]
        rows.append(dict(gid=gid, event=ev, game=g["meta"]["GameId"], team=p["name"].split(" ", 1)[0], player=nm, key=nm.lower(), role=ROLE[r], side=p["team"],
                         win=int(g["winner"] == p["team"]), wpa_game=credit[q], wpa_to15=c15[q], wpa_after15=credit[q] - c15[q],
                         gold15=(gold15[r] if q <= 5 else -gold15[r]), champ=p.get("champ")))

json.dump({gid: dict(meta=G[gid]["meta"], blue=[p["name"] for p in G[gid]["players"] if p["team"]==100], winner=G[gid]["winner"], curve=CURV[gid]) for gid in CURV}, open("c38_final_curves.json","w"))
for gid in CURV: print(gid, G[gid]["meta"].get("GameId"), len(CURV[gid]))
