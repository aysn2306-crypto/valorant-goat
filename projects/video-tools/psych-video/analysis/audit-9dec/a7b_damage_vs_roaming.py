"""A7b: does lane damage stop the enemy mid from roaming? (LP1b: "Pressure in lane really comes down to damage ... So knight
could leave his lane whenever he wanted".) Every mid game in a7_mid_rows.csv (Worlds/MSI 2022-26): champion-adjusted damage
at 14 vs the OPPOSING mid's share of minutes 3-14 away from mid lane (a6 positions), and vs his own lane result."""
import json, numpy as np, pandas as pd
M = pd.read_csv("/mnt/project-files/psych-video/analysis/audit-9dec/a7_mid_rows.csv"); P = pd.read_csv("/mnt/project-files/psych-video/analysis/audit-9dec/a6_mid_positions.csv")
W = pd.read_pickle("/tmp/claude-0/audit_wpa.pkl"); W = W[W.role == "Mid"]
for d in (M, P, W): d["k"] = d.player.str.lower()
X = M.merge(P[["gid", "k", "lane_away"]], on=["gid", "k"]).merge(W[["gid", "k", "gold15", "wpa_to15"]], on=["gid", "k"])
X = X.merge(X[["gid", "k", "lane_away"]].rename(columns={"k": "ok", "lane_away": "opp_lane_away"}), on="gid"); X = X[X.k != X.ok]
out = {"mid_games": int(len(X)), "corr_damage14_over_expected_with": {c: round(float(np.corrcoef(X.dmg14_over, X[c])[0, 1]), 3) for c in ["opp_lane_away", "gold15", "wpa_to15", "win"]}}
X["q"] = pd.qcut(X.dmg14_over, 4, labels=["lowest", "low", "high", "highest"])
out["opp_roam_share_by_damage_quarter"] = X.groupby("q", observed=True).opp_lane_away.mean().round(3).to_dict()
json.dump(out, open("/mnt/project-files/psych-video/analysis/audit-9dec/a7b_damage_vs_roaming.json", "w"), indent=1); print(json.dumps(out, indent=1))
