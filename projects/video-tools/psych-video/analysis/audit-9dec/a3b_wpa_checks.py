"""A3b: checks on A3's whole-game WPA. (1) split-half reliability of each measure (players with 20+ Worlds/MSI games
2021-26, odd vs even games, Spearman-Brown), raw and minus the team-mates' average (so team strength can't make a player
look good); (2) fan sanity check: best per role (shrunk toward 0 by method of moments); (3) Worlds 2026 final, every player,
whole game vs first 15 minutes; (4) Chovy's own international games: where the final ranks."""
import json, numpy as np, pandas as pd
W = pd.read_pickle("/tmp/claude-0/audit_wpa.pkl")
W["key"] = W.player.str.lower().str.strip()
for c in ["wpa_game", "wpa_to15", "wpa_after15", "gold15"]:
    W[c + "_vsmates"] = W[c] - W.groupby(["gid", "side"])[c].transform(lambda s: (s.sum() - s) / 4)
W = W.sort_values("game")
out = {}
def rel(col, min_g=20):
    g = W.groupby(["key", "role"]); rs = []
    for (k, r), d in g:
        if len(d) < min_g: continue
        v = d[col].values; rs.append((k, r, v[0::2].mean(), v[1::2].mean()))
    R = pd.DataFrame(rs, columns=["key", "role", "a", "b"])
    # within role: subtract role means so role differences don't inflate reliability
    R["a"] -= R.groupby("role").a.transform("mean"); R["b"] -= R.groupby("role").b.transform("mean")
    r = np.corrcoef(R.a, R.b)[0, 1]; return dict(players=len(R), split_half_r=round(r, 3), full_reliability=round(2 * r / (1 + r), 3))
out["reliability"] = {c: rel(c) for c in ["gold15", "wpa_to15", "wpa_after15", "wpa_game", "gold15_vsmates", "wpa_to15_vsmates", "wpa_after15_vsmates", "wpa_game_vsmates"]}
out["win_link"] = {c: round(float(np.corrcoef(W[c], W.win)[0, 1]), 3) for c in ["gold15", "wpa_to15", "wpa_game", "wpa_game_vsmates"]}
# (2) shrunk per-player means, whole game vs mates
def shrunk(col, min_g=30):
    g = W.groupby(["key", "role"]).agg(n=(col, "size"), m=(col, "mean"), v=(col, "var"), name=("player", lambda s: s.value_counts().index[0])).reset_index()
    g = g[g.n >= min_g].copy(); g["m"] -= g.groupby("role").m.transform("mean")
    noise = (g.v / g.n).mean(); tau2 = max(g.m.var() - noise, 1e-9)
    g["shrunk"] = g.m * tau2 / (tau2 + g.v / g.n); g["true_sd"] = np.sqrt(tau2)
    return g
S = shrunk("wpa_game_vsmates")
out["true_spread_sd_vs_mates"] = round(float(S.true_sd.iloc[0]), 2)
out["top_by_role_whole_game_vs_mates"] = {r: d.sort_values("shrunk", ascending=False).head(5)[["name", "n", "m", "shrunk"]].round(2).values.tolist() for r, d in S.groupby("role")}
S2 = shrunk("gold15_vsmates")
out["top_by_role_gold15_vs_mates"] = {r: d.sort_values("shrunk", ascending=False).head(5)[["name", "n", "m", "shrunk"]].round(0).values.tolist() for r, d in S2.groupby("role")}
# (3) the Worlds 2026 final
F = W[W.game.str.contains("2026 Season World Championship/Main Event_Finals")].copy()
F["g"] = F.game.str[-1]
out["final_by_player_game"] = F.pivot_table(index=["team", "player", "role"], columns="g", values="wpa_game").round(1).reset_index().values.tolist()
out["final_mean_by_player"] = F.groupby(["team", "player", "role"])[["wpa_to15", "wpa_after15", "wpa_game", "wpa_game_vsmates", "gold15"]].mean().round(1).reset_index().values.tolist()
# (4) Chovy and knight, international games: normal vs final
for who in ("chovy", "knight"):
    d = W[W.key == who].copy(); d["final26"] = d.game.str.contains("2026 Season World Championship/Main Event_Finals")
    d["year"] = d.game.str[:4]
    out[who] = dict(games=int(len(d)), normal_whole=round(float(d[~d.final26].wpa_game.mean()), 2), normal_to15=round(float(d[~d.final26].wpa_to15.mean()), 2),
                    normal_after15=round(float(d[~d.final26].wpa_after15.mean()), 2),
                    final_whole=round(float(d[d.final26].wpa_game.mean()), 2), final_to15=round(float(d[d.final26].wpa_to15.mean()), 2), final_after15=round(float(d[d.final26].wpa_after15.mean()), 2),
                    final_games_rank_whole=[int((d.wpa_game < x).sum()) + 1 for x in d[d.final26].wpa_game], by_year=d.groupby("year").wpa_game.agg(["size", "mean"]).round(2).reset_index().values.tolist())
json.dump(out, open("/mnt/project-files/psych-video/analysis/audit-9dec/a3b_wpa_checks.json", "w"), indent=1, default=str)
print(json.dumps(out, indent=1, default=str)[:7000])
