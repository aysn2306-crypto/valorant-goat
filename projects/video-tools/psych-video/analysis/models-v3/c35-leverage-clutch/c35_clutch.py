"""C35 (ay 9 Dec, approved Y12): Leverage Index + Clutch (FanGraphs method) for League, with empirical-Bayes shrinkage.
Every champion kill in every Worlds/MSI/First Stand knockout game with a Riot timeline (2014-26).
- Win chance: c31 model (cross-fitted, each tournament scored by a model that never saw it).
- Value of a kill (WPA): the killing team's win chance just after minus just before. Killer 50%, assists share 50%
  (killer 100% if solo); the victim loses the full amount.
- Leverage Index of a moment = game LI x series LI. Game LI = how much one kill would move win chance in that exact
  state (half the gap between one more kill for either side), divided by the average over all kills. Series LI =
  how much winning this game changes the chance of winning the series (game 5 = 1), divided by its average.
- Clutch (FanGraphs) = WPA / pLI - WPA/LI: what a player added, scaled to his average pressure, minus what he added
  with every moment counted equally. Positive = his good moments came when the pressure was highest.
- Shrinkage: per-game clutch, method-of-moments prior across players, each player pulled toward 0 by n/(n+k)."""
import pickle, json, re, numpy as np, pandas as pd, sys
from functools import lru_cache
exec(open("/home/user/work/c35/fns.py").read())
B = pickle.load(open("/home/user/work/c35/base.pkl", "rb")); models, games = B["models"], B["games"]
SB = pd.DataFrame(json.load(open("/home/user/work/c35/scoreboard.json")))
KO = re.compile(r"Playoff|Knockout|Bracket|Quarter|Semi|Final", re.I)
@lru_cache(None)
def W(a, b, n):
    if a >= n: return 1.0
    if b >= n: return 0.0
    return 0.5 * W(a + 1, b, n) + 0.5 * W(a, b + 1, n)
def series_lev(gm):
    s = SB[SB.GameId == gm]
    if s.empty: return None
    s = s.iloc[0]; allg = SB[SB.MatchId == s.MatchId].copy(); allg["N"] = allg["N GameInMatch"].astype(int)
    n = int(allg.WinTeam.value_counts().max()); k = int(s["N GameInMatch"])
    prev = allg[allg.N < k]; a = int((prev.WinTeam == s.Team1).sum()); b = int((prev.WinTeam == s.Team2).sum())
    return W(a + 1, b, n) - W(a, b + 1, n), 2 * n - 1, s
norm = lambda nm: (nm.split(" ", 1)[1] if " " in nm else nm) if nm else None
rows = []
for gid, g in games.items():
    gm = g["meta"]["GameId"]
    if not KO.search(gm) or not g.get("players"): continue
    sl = series_lev(gm)
    if sl is None: continue
    slev, bo, srow = sl
    m = models[g["meta"]["OverviewPage"]]
    names = {p["pid"]: norm(p["name"]) for p in g["players"] if p.get("name")}
    kills = [e for e in g["_E"] if e["type"] == "CHAMPION_KILL" and e["timestamp"] < g["end_ts"] - 1000]
    if not kills: continue
    X = []
    for e in kills:
        s0 = state(g, e["timestamp"] - 1); s1 = state(g, e["timestamp"] + 1)
        up = dict(s0, kd=s0["kd"] + 1); dn = dict(s0, kd=s0["kd"] - 1)
        X += [feats(s0), feats(s1), feats(up), feats(dn)]
    P = m.predict_proba(pd.DataFrame(X, columns=FEAT))[:, 1].reshape(-1, 4)
    for e, (p0, p1, pu, pd_) in zip(kills, P):
        kid, vid = e.get("killerId", 0), e.get("victimId", 0)
        kteam = 100 if 6 <= vid <= 10 else 200
        gain = (p1 - p0) if kteam == 100 else (p0 - p1)
        li_game = (pu - pd_) / 2
        part = [kid] + e.get("assistingParticipantIds", []) if 1 <= kid <= 10 else e.get("assistingParticipantIds", [])
        cred = {}
        if part:
            if 1 <= kid <= 10 and len(part) == 1: cred[kid] = gain
            else:
                if 1 <= kid <= 10: cred[kid] = 0.5 * gain
                ast = [a for a in part if a != kid]
                for a in ast: cred[a] = cred.get(a, 0) + (0.5 if 1 <= kid <= 10 else 1.0) * gain / len(ast)
        cred[vid] = cred.get(vid, 0) - gain
        for pid, c in cred.items():
            if pid in names: rows.append(dict(gid=gid, game=gm, player=names[pid], pid=pid, wpa=c, p0=float(p0), li_game=li_game, li_series=slev, t=e["timestamp"] / 60000))
R = pd.DataFrame(rows)
MODE = sys.argv[2] if len(sys.argv) > 2 else "both"
if len(sys.argv) > 3: R = R[(R.p0 >= float(sys.argv[3])) & (R.p0 <= 1 - float(sys.argv[3]))].copy()
R["LI"] = ((R.li_game / R.li_game.mean()) if MODE in ("both", "game") else 1.0) * ((R.li_series / R.li_series.mean()) if MODE in ("both", "series") else 1.0)
print("events", len(R), "games", R.gid.nunique(), "LI pctiles", R.LI.quantile([.1, .5, .9, .99]).round(2).tolist())
def agg(d):
    pli = d.LI.mean(); wpa = d.wpa.sum(); wpali = (d.wpa / d.LI).sum()
    return pd.Series(dict(games=d.gid.nunique(), events=len(d), pLI=pli, WPA=wpa, WPA_LI=wpali, clutch=wpa / pli - wpali))
A = R.groupby("player").apply(agg)
A["clutch_pg"] = 100 * A.clutch / A.games          # win-chance points per game
# per-game clutch for the sampling variance
PG = R.groupby(["player", "gid"]).apply(lambda d: 0).reset_index()[["player", "gid"]]
pli = R.groupby("player").LI.mean()
R["c_ev"] = R.wpa / R.player.map(pli) - R.wpa / R.LI
G = R.groupby(["player", "gid"]).c_ev.sum().mul(100).reset_index()
within = G.groupby("player").c_ev.var().dropna()
MIN = int(sys.argv[1]) if len(sys.argv) > 1 else 20
Q = A[A.games >= MIN].copy()
s2 = within.reindex(Q.index).mean()          # per-game sampling variance
obs_var = Q.clutch_pg.var(); mean_samp = (s2 / Q.games).mean()
tau2 = max(obs_var - mean_samp, 1e-9); k = s2 / tau2; mu = 0.0
Q["shrunk_pg"] = Q.clutch_pg * Q.games / (Q.games + k)
Q["se"] = np.sqrt(1 / (Q.games / s2 + 1 / tau2))
print(f"players with {MIN}+ KO games: {len(Q)}; per-game sd within {np.sqrt(s2):.2f} pts; true-clutch sd {np.sqrt(tau2):.2f} pts; k = {k:.0f} games; reliability at 50 games {50/(50+k):.2f}")
Q = Q.sort_values("shrunk_pg", ascending=False)
pd.set_option("display.width", 250)
print(Q.head(25).round(3).to_string()); print(Q.tail(10).round(3).to_string())
for nm in ["Faker", "Chovy", "Bin", "knight", "Knight", "Deft", "Ruler", "Keria", "Rookie", "Uzi", "Caps", "Zeus", "Peanut", "Canyon", "ShowMaker", "Viper", "Kingen"]:
    if nm in Q.index: print(nm, int((Q.index.get_loc(nm)) + 1), "of", len(Q), Q.loc[nm, ["games", "clutch_pg", "shrunk_pg", "se"]].round(2).to_dict())
Q.to_csv("c35_clutch_players.csv"); R.to_csv("c35_events.csv.gz", index=False)
json.dump(dict(events=len(R), games=int(R.gid.nunique()), min_games=MIN, players=len(Q), sd_within=float(np.sqrt(s2)), sd_true=float(np.sqrt(tau2)), k=float(k)), open("c35_summary.json", "w"), indent=1)
