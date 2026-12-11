# ay 5 Dec (9.3 note P5): selfish graph on the WHOLE game, not 15 minutes. Chovy's Gen.G games in thirds by his share of
# Gen.G's gold over the whole game (and CS per minute), each vs his own normal that year; expected wins from Elo only.
exec(open("/mnt/project-files/psych-video/analysis/models-v3/d92_5_selfish_vs_win.py").read().split("rows = []")[0])
import json
ch = d[(d.player == "Chovy") & (d.Team == "Gen.G")].copy()
out = {}
for k in ("gold_share", "cspm", "dshare", "kp"):
    c = ch.dropna(subset=[k + "_z"]).copy()
    c["third"] = pd.qcut(c[k + "_z"], 3, labels=["least selfish", "middle", "most selfish"])
    g = c.groupby("third", observed=True).agg(games=("win", "size"), won=("win", "sum"), expected=("exp", "sum"), mean=(k, "mean"))
    g["expected"] = g.expected.round(1); g["diff"] = (g.won - g.expected).round(1); g["mean"] = g["mean"].round(3)
    print(SELF[k][0]); print(g)
    out[k] = {"label": SELF[k][0], "rows": g.reset_index().to_dict("records")}
    # same split for every mid, as a check of the direction (big carries take more gold when they win)
    a = d.dropna(subset=[k + "_z"]).copy(); a["third"] = pd.qcut(a[k + "_z"], 3, labels=["least", "middle", "most"])
    ga = a.groupby("third", observed=True).agg(games=("win", "size"), won=("win", "sum"), expected=("exp", "sum")); ga["diff_per100"] = ((ga.won - ga.expected) / ga.games * 100).round(1)
    print("every mid:", ga.diff_per100.to_dict())
    out[k]["every_mid_per100"] = ga.diff_per100.to_dict()
json.dump(out, open("/mnt/project-files/psych-video/analysis/models-v3/d94_selfish_wholegame.json", "w"), indent=1, default=str)
