"""C32 (7 Dec, ay on 9.9 F3): is the late game score right? Compare the c25 score with ay's idea (win rate in 30+ min games)
and an 'at par' version (MachineLoLing 2025: only games that were even at 15). Pro play, Leaguepedia + Oracle's Elixir, 2017-26."""
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v2"); import n0_playergames as n0
P = n0.load()
P = P[(P.year >= 2017) & P.exp.between(0.01, 0.99)].copy()
P["wae"] = P.win - P.exp
K = 150
def score(D, name):
    S = D.groupby(["Role", "Champion"]).agg(n=("wae", "size"), raw=("wae", "mean")).reset_index()
    S[name] = 100 * S.raw * S.n / (S.n + K); return S[["Role", "Champion", "n", name]].rename(columns={"n": "n_" + name})
L = P.gamelength / 60 if P.gamelength.max() > 200 else P.gamelength
P["mins"] = L
print("games with length:", P.mins.notna().mean().round(3), "median min", P.mins.median())
A = score(P, "all_games")
B = score(P[P.mins >= 30], "over30")           # ay's idea, raw
C = score(P[P.team_gd15.abs() <= 750], "par15")  # even at 15
D = score(P[(P.team_gd15.abs() <= 750) & (P.mins >= 30)], "par15_over30")
c25 = pd.read_csv("/mnt/project-files/psych-video/analysis/models-v3/c25_champion_late_scores.csv")[["Role", "Champion", "late_pts", "early_gd", "n"]].rename(columns={"n": "n_c25"})
M = A.merge(B, on=["Role", "Champion"], how="left").merge(C, on=["Role", "Champion"], how="left").merge(D, on=["Role", "Champion"], how="left").merge(c25, on=["Role", "Champion"], how="left")
M = M[M.n_all_games >= 150]
M.round(2).to_csv("/mnt/project-files/psych-video/analysis/models-v3/c32-late-score/c32_compare.csv", index=False)
fans_late = ["Kayle", "Kassadin", "Vayne", "Jinx", "Aphelios", "Smolder", "Azir", "Ryze", "Viktor", "Veigar", "Senna", "Sona", "Kog'Maw", "Jax", "Gangplank", "Zeri", "Twitch", "Cassiopeia", "Corki", "Ezreal"]
fans_early = ["Draven", "Lee Sin", "Renekton", "Elise", "Lucian", "Pantheon", "Jayce", "LeBlanc", "Nidalee", "Kalista", "Rek'Sai", "Olaf", "Xin Zhao", "Leona", "Rumble", "Kindred"]
cols = ["Role", "Champion", "n_all_games", "late_pts", "over30", "n_over30", "par15", "par15_over30", "early_gd"]
for nm, f in (("FAN LATE", fans_late), ("FAN EARLY", fans_early)):
    X = M[M.Champion.isin(f)].sort_values("n_all_games", ascending=False).drop_duplicates("Champion")
    print(nm); print(X[cols].round(1).to_string(index=False))
    print("means:", X[["late_pts", "over30", "par15", "par15_over30"]].mean().round(2).to_dict())
for c in ["late_pts", "over30", "par15", "par15_over30"]:
    print(c, "TOP:", M.sort_values(c, ascending=False).head(8).apply(lambda r: f"{r.Champion}({r.Role[0]}) {r[c]:.1f}", axis=1).tolist())
    print(c, "BOTTOM:", M.sort_values(c).head(8).apply(lambda r: f"{r.Champion}({r.Role[0]}) {r[c]:.1f}", axis=1).tolist())
print(M[M.Champion.isin(["Nautilus", "Rumble"])][cols].round(1).to_string(index=False))
