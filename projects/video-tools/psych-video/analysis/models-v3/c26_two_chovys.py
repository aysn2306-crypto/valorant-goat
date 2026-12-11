"""C26 (ay V13 on 9.8): old Chovy (CS robot, 2024 to March 2026) vs new Chovy (plays around the team, after his April 2026
interview). Same table as every psych number (n0 player-games: Leaguepedia + Oracle's Elixir at 15 + Elo).
Style: gold lead at 15 vs his lane opponent, CS lead at 15, kill participation, share of team damage, deaths a game.
Result: wins above Elo per 100 games (win - Elo expectation), with a bootstrap 95% range for new minus old."""
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v2"); import n0_playergames as n0
P = n0.load(); c = P[P.player.str.lower() == "chovy"].copy(); c["t"] = pd.to_datetime(c["t"])
cut = pd.Timestamp("2026-04-01", tz=c.t.dt.tz)
c = c[c.year >= 2024]; c["ver"] = np.where(c.t >= cut, "new", "old")
c["kp"] = (c.kills + c.assists) / c.team_kills.replace(0, np.nan); c["wae"] = 100 * (c.win - c.exp)
out = {}
for v, g in c.groupby("ver"):
    out[v] = dict(games=int(len(g)), first=str(g.t.min())[:10], last=str(g.t.max())[:10], win_pct=round(100 * g.win.mean(), 1), elo_pct=round(100 * g.exp.mean(), 1),
                  wins_above_elo_per100=round(g.wae.mean(), 1), gold15=round(g.golddiffat15.mean()), cs15=round(g.csdiffat15.mean(), 1),
                  kp_pct=round(100 * g.kp.mean(), 1), dmg_share_pct=round(100 * g.damageshare.mean(), 1), deaths=round(g.deaths.mean(), 2), intl_games=int(g.intl.sum()))
rng = np.random.default_rng(26); a = c[c.ver == "old"].wae.values; b = c[c.ver == "new"].wae.values
d = [rng.choice(b, len(b)).mean() - rng.choice(a, len(a)).mean() for _ in range(4000)]
out["new_minus_old_wins_above_elo_per100"] = dict(diff=round(b.mean() - a.mean(), 1), ci95=[round(float(x), 1) for x in np.percentile(d, [2.5, 97.5])])
json.dump(out, open("c26_two_chovys.json", "w"), indent=1); print(json.dumps(out, indent=1))
