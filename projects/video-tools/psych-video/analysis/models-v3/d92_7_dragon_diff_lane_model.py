"""D92-7 (ay G14): lane model with dragon DIFFERENCE at 15 instead of first dragon, and why bot gold counts more than mid.
Oracle's Elixir has no dragon counts at 15 (only game totals), so this uses Riot's own timelines for every Worlds and MSI
game 2021-26 (analysis/timelines/compact, 1,034 games): gold and XP of each player at the 15:00 frame, kills, and
dragons/grubs/first dragon from the event log. Elo from models-v2 (games.pkl: Team1 = blue)."""
import glob, json, numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_predict, GroupKFold
from sklearn.metrics import log_loss
C = "/mnt/project-files/psych-video/analysis/timelines/compact"
GS = pd.read_pickle("/tmp/claude-0/models-v2-cache/games.pkl").set_index("GameId")
rows = []
for f in sorted(glob.glob(C + "/*.json")):
    g = json.load(open(f)); gm = g["meta"]["GameId"]
    if gm not in GS.index or len(g["frames"]) < 16: continue
    r = GS.loc[gm]; bw = int(r["y1"])
    fr = min(g["frames"], key=lambda x: abs(x["ts"] - 900000))
    if abs(fr["ts"] - 900000) > 30000: continue
    gold, xp = fr["gold"], fr["xp"]
    d = {f"g_{p}": (gold[i] - gold[i + 5]) / 1000 for i, p in enumerate(["top", "jng", "mid", "bot", "sup"])}
    d["xp_team"] = (sum(xp[:5]) - sum(xp[5:])) / 1000
    dr = {100: 0, 200: 0}; kills = {100: 0, 200: 0}; grubs = {100: 0, 200: 0}; first = None
    for e in g["events"]:
        if e["timestamp"] > 900000: continue
        if e["type"] == "ELITE_MONSTER_KILL" and e.get("killerTeamId") in (100, 200):
            if e["monsterType"] == "DRAGON":
                dr[e["killerTeamId"]] += 1; first = first or e["killerTeamId"]
            if e["monsterType"] == "HORDE": grubs[e["killerTeamId"]] += 1
        if e["type"] == "CHAMPION_KILL":
            k = e.get("killerId", 0)
            if 1 <= k <= 5: kills[100] += 1
            elif 6 <= k <= 10: kills[200] += 1
            else:
                v = e.get("victimId", 0); kills[200 if 1 <= v <= 5 else 100] += 1
    d.update(gm=gm, ev=g["meta"]["OverviewPage"], drag_b=dr[100], drag_r=dr[200], drag_diff=dr[100] - dr[200], fd=1 if first == 100 else (0 if first == 200 else 0.5),
             kdiff=kills[100] - kills[200], grubs=grubs[100] - grubs[200], elo=(float(r["elo1"]) - float(r["elo2"])) / 100, win=bw)
    rows.append(d)
D = pd.DataFrame(rows); D["g_team"] = D[[c for c in D if c.startswith("g_") and c != "g_team"]].sum(axis=1)
print(len(D), "games")
# mirror each game (red view) so the model has no side bias in the lane weights
M = D.copy(); num = [c for c in D if c not in ("gm", "ev", "win", "drag_b", "drag_r", "fd")]
M[num] = -M[num]; M["fd"] = 1 - D.fd; M["win"] = 1 - D.win; M["drag_b"], M["drag_r"] = D.drag_r, D.drag_b
A = pd.concat([D.assign(side=1), M.assign(side=0)], ignore_index=True)
LANES = ["g_top", "g_jng", "g_mid", "g_bot", "g_sup"]
SPECS = {"first dragon": LANES + ["xp_team", "kdiff", "grubs", "fd", "elo"],
         "dragon difference at 15": LANES + ["xp_team", "kdiff", "grubs", "drag_diff", "elo"],
         "both": LANES + ["xp_team", "kdiff", "grubs", "fd", "drag_diff", "elo"],
         "no dragon": LANES + ["xp_team", "kdiff", "grubs", "elo"]}
gk = GroupKFold(10); out = {"games": len(D)}
for name, cols in SPECS.items():
    m = LogisticRegression(C=1e6, max_iter=5000)
    p = cross_val_predict(m, A[cols], A.win, groups=A.gm, cv=gk, method="predict_proba")[:, 1]
    fit = m.fit(A[cols], A.win); co = dict(zip(cols, np.round(fit.coef_[0], 3)))
    out[name] = dict(held_out_accuracy=round(float(((p > .5) == A.win).mean()) * 100, 1), held_out_log_loss=round(log_loss(A.win, p), 4), coefficients=co)
    print(name, out[name])
# simple table: win% by dragon difference at 15 (blue view and red view pooled), with gold lead and Elo
A["dd"] = A.drag_diff.clip(-2, 2)
T = A.groupby("dd").agg(teams=("win", "size"), won=("win", "mean"), gold_lead=("g_team", "mean"), elo_edge=("elo", "mean")).round(3)
T["won"] *= 100; T["gold_lead"] *= 1000; print(T)
out["by_dragon_difference"] = T.reset_index().round(1).to_dict("records")
# same gold: with gold held, value of one dragon up at 15 in win points (average marginal effect)
m = LogisticRegression(C=1e6, max_iter=5000).fit(A[SPECS["dragon difference at 15"]], A.win)
pp = m.predict_proba(A[SPECS["dragon difference at 15"]])[:, 1]; ame = lambda b: round(float(b * (pp * (1 - pp)).mean() * 100), 1)
cf = dict(zip(SPECS["dragon difference at 15"], m.coef_[0]))
out["win_points"] = {"one_dragon_up_at_15": ame(cf["drag_diff"]), "1000_gold_bot": ame(cf["g_bot"]), "1000_gold_mid": ame(cf["g_mid"]), "1000_gold_top": ame(cf["g_top"]), "1000_gold_jng": ame(cf["g_jng"]), "1000_gold_sup": ame(cf["g_sup"])}
print(out["win_points"])
# why bot gold counts more: does bot lead go with dragons?
out["corr_with_dragon_diff_at15"] = {l: round(float(np.corrcoef(D[l], D.drag_diff)[0, 1]), 3) for l in LANES}
print(out["corr_with_dragon_diff_at15"])
json.dump(out, open("/mnt/project-files/psych-video/analysis/models-v3/d92_7_dragon_diff_lane_model.json", "w"), indent=1)
T.reset_index().to_csv("/mnt/project-files/psych-video/analysis/models-v3/d92_7_graph_win_by_dragon_diff_at15.csv", index=False)
