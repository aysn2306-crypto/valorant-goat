# ay 5 Dec (9.3 note P16): H2 as a line, not two bars. Veterans (300+ stage games), late picks (7-10) in big games:
# win rate above Elo by how many earlier stage games the player had on that champion.
exec(open("/mnt/project-files/psych-video/analysis/models-v3/d92_10_comfort_simple.py").read().split("out = {")[0])
V = L[L.career >= 300].copy()
V["exp_band"] = pd.cut(V.prior_champ, [-1, 0, 4, 9, 19, 39, 1000], labels=["0", "1-4", "5-9", "10-19", "20-39", "40+"])
g = V.groupby("exp_band", observed=True).agg(picks=("win", "size"), won=("win", "sum"), expected=("exp", "sum"))
g["above_per100"] = ((g.won - g.expected) / g.picks * 100).round(1); g["expected"] = g.expected.round(1)
print(g)
g.reset_index().to_csv("/mnt/project-files/psych-video/analysis/models-v3/d94_comfort_line.csv", index=False)
