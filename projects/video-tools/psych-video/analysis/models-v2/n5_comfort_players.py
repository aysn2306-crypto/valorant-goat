"""N5 (ay note 34, the player graph): who wins more on comfort picks and who on new or experimental picks?
New = the player's first 5 pro games on that champion (0-4 earlier games), comfort = 10+ earlier games. 2017-2026,
every pick, merged player names. Two measures per player, each new minus comfort:
  wins above what Elo expected (team strength removed), and lane gold at 15 vs the lane model (opponent removed).
Empirical-Bayes shrinkage (small samples pulled to the average), and split-half reliability: is 'good on new picks'
a real thing about a player, or luck?"""
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v2"); import base, n0_playergames as n0
rng = np.random.default_rng(345)
P = n0.load(); P = P[P.year >= 2017].copy()
P["grp"] = np.select([P.prior_champ <= 4, P.prior_champ >= 10], ["new", "comfort"], "mid")
P = P[P.grp != "mid"]; P["wae"] = P.win - P.exp
out = {}
def table(col, scale, min_new, min_comf):
    d = P[P[col].notna()]
    g = d.groupby(["player", "grp"])[col].agg(["mean", "var", "count"]).unstack()
    g = g[(g[("count", "new")] >= min_new) & (g[("count", "comfort")] >= min_comf)]
    eff = g[("mean", "new")] - g[("mean", "comfort")]
    se2 = g[("var", "new")] / g[("count", "new")] + g[("var", "comfort")] / g[("count", "comfort")]
    w = 1 / se2; mu = (w * eff).sum() / w.sum(); Q = (w * (eff - mu) ** 2).sum()
    tau2 = max(0.0, (Q - (len(eff) - 1)) / (w.sum() - (w ** 2).sum() / w.sum()))
    post = mu + tau2 / (tau2 + se2) * (eff - mu); psd = np.sqrt(tau2 * se2 / (tau2 + se2))
    dd = d[d.player.isin(eff.index)].sort_values("t").copy(); dd["half"] = dd.groupby(["player", "grp"]).cumcount() % 2
    h = dd.groupby(["player", "half", "grp"])[col].mean().unstack(); h = (h["new"] - h["comfort"]).unstack().dropna()
    r = h[0].corr(h[1]); bs = [h.sample(len(h), replace=True, random_state=int(rng.integers(1e9))).corr().iloc[0, 1] for _ in range(1000)]
    T = pd.DataFrame({"new_games": g[("count", "new")], "comfort_games": g[("count", "comfort")], "new": g[("mean", "new")] * scale, "comfort": g[("mean", "comfort")] * scale,
                      "new_minus_comfort": eff * scale, "lo": (eff - 1.96 * np.sqrt(se2)) * scale, "hi": (eff + 1.96 * np.sqrt(se2)) * scale,
                      "shrunk": post * scale, "shrunk_lo": (post - 1.96 * psd) * scale, "shrunk_hi": (post + 1.96 * psd) * scale})
    s = dict(players=len(T), average_new_minus_comfort=round(mu * scale, 2), luck_sd=round(float(np.sqrt(se2.mean())) * scale, 2), real_sd=round(float(np.sqrt(tau2)) * scale, 2),
             split_half_r=round(r, 3), split_half_ci=[round(float(x), 3) for x in np.percentile(bs, [2.5, 97.5])],
             credible_better_on_new=int((T.shrunk_lo > 0).sum()), credible_worse_on_new=int((T.shrunk_hi < 0).sum()))
    return T, s
role = P.groupby("player").Role.agg(lambda x: x.value_counts().index[0])
T1, s1 = table("wae", 100, 30, 60); out["wins_above_elo"] = s1
T2, s2 = table("lane_res", 1, 30, 60); out["lane_gold"] = s2
T1 = T1.join(role.rename("role")); T2 = T2.join(role.rename("role"))
T1.round(2).sort_values("shrunk").to_csv("n5_comfort_vs_new_wins.csv"); T2.round(1).sort_values("shrunk").to_csv("n5_comfort_vs_new_lane.csv")
NAMES = ["Chovy", "Faker", "knight (Zhuo Ding)", "ShowMaker", "Caps", "Ruler", "Deft", "Bin (Chen Ze-Bin)", "Zeus", "Keria", "Canyon", "Peyz", "Viper (Park Do-hyeon)", "Gumayusi",
         "Kiin", "Oner", "Doran (Choi Hyeon-jun)", "Peanut", "Rookie", "Scout", "TheShy", "Rekkles", "Perkz", "Bdd", "Elk", "JackeyLove", "Meiko", "Xun", "ON", "Tian", "369", "Kanavi",
         "Baus", "Ale", "Jojopyun", "Humanoid", "Hans Sama", "Upset", "BrokenBlade", "Zeka (Kim Geon-woo)", "Lehends", "Duro", "Kingen", "Lucid", "Aiming", "Tarzan", "Yagao", "Xiaohu"]
for lab, T in (("wins", T1), ("lane", T2)):
    out[f"named_{lab}"] = T[T.index.isin(NAMES)].round(1).sort_values("shrunk").reset_index().to_dict("records")
    out[f"top_new_{lab}"] = T.round(1).sort_values("shrunk").tail(8).reset_index().to_dict("records")
    out[f"top_comfort_{lab}"] = T.round(1).sort_values("shrunk").head(8).reset_index().to_dict("records")
# graph file: named players, both measures side by side
G = T2[["new_games", "comfort_games", "new", "comfort", "new_minus_comfort", "shrunk", "shrunk_lo", "shrunk_hi", "role"]].rename(columns=lambda c: "lane_" + c if c != "role" else c)
G = G.join(T1[["new", "comfort", "new_minus_comfort", "shrunk"]].rename(columns=lambda c: "wins_" + c))
G[G.index.isin(NAMES)].round(1).sort_values("lane_shrunk").to_csv("n5_graph_named_players.csv")
json.dump(out, open("n5_comfort_players.json", "w"), indent=1, default=str)
print(json.dumps({k: v for k, v in out.items() if not k.startswith(("named", "top"))}, indent=1))
pd.set_option("display.width", 250)
print(pd.DataFrame(out["named_lane"])[["player", "role", "new_games", "comfort_games", "new", "comfort", "new_minus_comfort", "shrunk", "shrunk_lo", "shrunk_hi"]].to_string())
print(pd.DataFrame(out["named_wins"])[["player", "role", "new_games", "comfort_games", "new", "comfort", "new_minus_comfort", "shrunk", "shrunk_lo", "shrunk_hi"]].to_string())
