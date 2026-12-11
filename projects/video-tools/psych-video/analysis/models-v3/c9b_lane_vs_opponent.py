"""C9b: was -6.4 a game fair given WHO Chovy laned against? Opponent-adjusted lane win probability added.
Every mid lane in 2025-2026 (before the Worlds 2026 final): lane WPA (c9 multi-stat model, Shapley credit) =
his lane strength minus the opposite mid's lane strength (+ noise), fitted by ridge least squares, like the GOAT model's
plus-minus. Then: what the model expected Chovy's lane to be against knight, vs what happened."""
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v2"); import base
LG = pd.read_pickle(base.CACHE + "/c9_lane_wpa.pkl")
FIN = "2026 Season World Championship/Main Event_Finals_1"; CH, KN = "Chovy", "knight (Zhuo Ding)"
M = LG[(LG.position == "mid") & LG.year.isin([2025, 2026]) & (LG.MatchId != FIN) & LG.opp_player.notna()].copy()
M = M[M.t < LG[LG.MatchId == FIN].t.min()]
players = pd.Index(sorted(set(M.player) | set(M.opp_player)))
ix = pd.Series(range(len(players)), index=players)
A = np.zeros((len(M), len(players))); A[np.arange(len(M)), ix[M.player].values] = 1; A[np.arange(len(M)), ix[M.opp_player].values] -= 1
y = M.wpa2.values
def fit(A, y, lam=20.0):
    return np.linalg.solve(A.T @ A + lam * np.eye(A.shape[1]), A.T @ y)
s = pd.Series(fit(A, y), index=players)
games = pd.Series(np.abs(A).sum(0), index=players)
exp_ck = s[CH] - s[KN]
act = LG[(LG.MatchId == FIN) & (LG.player == CH)].wpa2.mean()
rng = np.random.default_rng(9); bs = []
for _ in range(300):
    i = rng.integers(0, len(M), len(M)); sb = pd.Series(fit(A[i], y[i]), index=players); bs.append(sb[CH] - sb[KN])
top = pd.DataFrame({"lane_strength": s, "games": games})[games >= 60].sort_values("lane_strength", ascending=False)
top.round(2).to_csv("c9b_graph_mid_lane_strength_2025_26.csv")
out = {"mid_games": int(len(M)), "ridge_lambda": 20, "chovy_strength": round(float(s[CH]), 2), "knight_strength": round(float(s[KN]), 2),
       "rank_chovy": int(list(top.index).index(CH) + 1), "rank_knight": int(list(top.index).index(KN) + 1), "mids_60_games": int(len(top)),
       "expected_chovy_vs_knight_per_game": round(float(exp_ck), 2), "expected_ci": [round(float(np.percentile(bs, 2.5)), 2), round(float(np.percentile(bs, 97.5)), 2)],
       "actual_final_per_game": round(float(act), 2), "below_expected": round(float(act - exp_ck), 2), "top8": top.head(8).round(2).reset_index().to_dict("records")}
json.dump(out, open("c9b_lane_vs_opponent.json", "w"), indent=1)
print(json.dumps(out, indent=1))
