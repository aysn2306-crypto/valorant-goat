"""N7b: extra checks for Zeus, Kiin, Bin. Year-round consistency (raw gold at 15 in normal games, month-to-month swing
beyond noise), Zeus vs Kiin peak gap in big games with its own team check, and behind-in-big-games plays with CIs
(damage share, kill participation, death share vs his own behind-in-normal games)."""
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v2"); import base, n0_playergames as n0
P = n0.load(); P["big"] = (P.playoff | P.intl).astype(int)
TK = P.groupby(["GameId", "Team"]).kills.transform("sum"); TD = P.groupby(["GameId", "Team"]).deaths.transform("sum")
P["kp"] = (P.kills + P.assists) / TK.replace(0, np.nan); P["dsh"] = P.deaths / TD.replace(0, np.nan)
out = {}
def diff(a, b):
    a, b = a.dropna(), b.dropna()
    if len(a) < 5 or len(b) < 5: return None
    d = a.mean() - b.mean(); se = np.sqrt(a.var() / len(a) + b.var() / len(b)); return [round(100 * d, 1), round(100 * 1.96 * se, 1), len(a), len(b)]
for p in ("Zeus", "Kiin", "Bin (Chen Ze-Bin)"):
    d = P[(P.player == p) & (P.Role == "Top")]; n = d[(d.big == 0) & d.golddiffat15.notna()]; b = d[(d.big == 1) & d.golddiffat15.notna()]
    # month-to-month swing in normal games beyond sampling noise (games keyed by year-month of the OE game)
    n = n.assign(ym=n.year.astype(str) + "-" + n.OverviewPage.astype(str))
    g = n.groupby("ym").golddiffat15.agg(["mean", "var", "count"]); g = g[g["count"] >= 8]
    swing = float(np.sqrt(max(0, g["mean"].var() - (g["var"] / g["count"]).mean())))
    beh_b = d[(d.big == 1) & (d.team_gd15 <= -1000)]; beh_n = d[(d.big == 0) & (d.team_gd15 <= -1000)]
    lw_b = (b.golddiffat15 >= 1000); lw_n = (n.golddiffat15 >= 1000)
    out[p] = dict(normal_games=len(n), normal_raw_gd15=round(n.golddiffat15.mean()), normal_raw_sd=round(n.golddiffat15.std()),
                  splits_used=len(g), split_to_split_swing_beyond_noise=round(swing), big_raw_gd15=round(b.golddiffat15.mean()),
                  lane_win_1000_big_pct=round(100 * lw_b.mean(), 1), lane_win_1000_big_ci=round(196 * np.sqrt(lw_b.mean() * (1 - lw_b.mean()) / len(lw_b)), 1),
                  behind_dmg_share_big_minus_normal=diff(beh_b.damageshare, beh_n.damageshare), behind_kp_big_minus_normal=diff(beh_b.kp, beh_n.kp),
                  behind_death_share_big_minus_normal=diff(beh_b.dsh, beh_n.dsh))
# Kiin's big-game drop in 1000+ lane wins: is it his teammates too? (other four roles, same games, big vs normal)
for p in ("Zeus", "Kiin"):
    g_ids = P[(P.player == p)][["GameId", "Team", "big"]]
    mates = P.merge(g_ids, on=["GameId", "Team", "big"]); mates = mates[(mates.player != p) & mates.golddiffat15.notna()]
    out[p]["teammates_lane_win_1000_normal_pct"] = round(100 * (mates[mates.big == 0].golddiffat15 >= 1000).mean(), 1)
    out[p]["teammates_lane_win_1000_big_pct"] = round(100 * (mates[mates.big == 1].golddiffat15 >= 1000).mean(), 1)
json.dump(out, open("n7b_extra.json", "w"), indent=1, default=str); print(json.dumps(out, indent=1))
