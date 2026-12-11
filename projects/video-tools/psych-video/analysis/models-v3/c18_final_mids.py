"""C18: knight vs Chovy in each game of the Worlds 2026 final (Oracle's Elixir): champions, gold/CS/XP vs each other
at 10 and 15, kill participation, damage share, deaths, KDA. Backs (or not) [18] "knight's TF had all the agency" and
[15b] (game 3 Annie). No per-minute or position data in the cloud, so roams can't be counted directly."""
import sys, numpy as np, pandas as pd
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v2"); import base
O = base.oe()
for c in ("csdiffat10", "xpdiffat15", "golddiffat10", "kills", "deaths", "assists", "damagetochampions"): O[c] = pd.to_numeric(O[c], errors="coerce")
F = O[(O.year == 2026) & (O.league == "WLDs") & (O.date >= "2026-11-14") & (O.date < "2026-11-15")].copy()
F["teamkills"] = F.groupby(["gameid", "teamname"]).kills.transform("sum")
F["kp"] = (F.kills + F.assists) / F.teamkills
mids = F[F.playername.str.lower().isin(["chovy", "knight"])].copy()
mids["gameno"] = mids.game.astype(int)
cols = ["gameno", "playername", "teamname", "golddiffat10", "golddiffat15", "csdiffat10", "csdiffat15", "xpdiffat15", "kills", "deaths", "assists", "kp", "damageshare", "damagetochampions", "result", "gamelength"]
T = mids[cols].sort_values(["gameno", "playername"]); T["kp"] = (100 * T.kp).round(1); T["damageshare"] = (100 * T.damageshare).round(1)
T.to_csv("c18_final_chovy_knight_by_game.csv", index=False); print(T.to_string(index=False))
