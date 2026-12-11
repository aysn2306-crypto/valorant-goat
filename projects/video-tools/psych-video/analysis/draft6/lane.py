"""Draft 6 (ay 2 Dec: deeper than KDA). Lane numbers at 15 min vs the player opposite, plus damage share,
from Oracle's Elixir (games to 17 Nov 2026). Worlds 2026 final vs the rest of Worlds 2026 vs the 2026 season."""
import pandas as pd
OE = "/mnt/project-files/lol-second-goat/research/data/oracles-elixir/oe_players_2021_2026.csv.gz"
d = pd.read_csv(OE, low_memory=False); d["date"] = pd.to_datetime(d.date, errors="coerce")
d = d[d.year == 2026]
w = d[d.league == "WLDs"]
final_day = w.date.max().normalize()
fin_ids = w[w.date >= final_day - pd.Timedelta(days=0)].gameid.unique()
# the final = the last series between Gen.G and BLG at Worlds
gb = w[w.teamname.str.contains("Gen.G|Bilibili", regex=True)]
g_ids = gb.groupby("gameid").teamname.nunique(); g_ids = g_ids[g_ids == 2].index
last = w[w.gameid.isin(g_ids)].sort_values("date"); fdate = last.date.max().normalize()
fin = set(last[last.date >= fdate].gameid)
print("final games", len(fin), fdate.date())
cols = ["golddiffat15", "csdiffat15", "xpdiffat15", "damageshare", "kills", "deaths", "assists"]
rows = []
for name in ["Chovy", "Canyon", "Kiin", "Ruler", "Duro", "Knight", "Bin", "Viper", "Beichuan", "ON"]:
    p = d[d.playername.str.lower() == name.lower()]
    if p.empty: continue
    pw = p[p.league == "WLDs"]
    for lab, s in [("season", p[~p.gameid.isin(fin)]), ("worlds_before_final", pw[~pw.gameid.isin(fin)]), ("final", p[p.gameid.isin(fin)])]:
        r = s[cols].mean().round(3).to_dict(); r.update(player=name, part=lab, games=len(s), team=p.teamname.mode().iloc[0]); rows.append(r)
R = pd.DataFrame(rows)[["player", "team", "part", "games"] + cols]
print(R.to_string(index=False)); R.to_csv("/mnt/project-files/psych-video/analysis/draft6/lane_final.csv", index=False)
