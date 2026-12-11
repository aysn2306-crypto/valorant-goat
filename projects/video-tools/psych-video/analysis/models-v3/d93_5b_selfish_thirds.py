# Plain-count version of §5 for ay's 9.2 note N9: Chovy's Gen.G games split into thirds by how selfish he was at 15,
# games won vs games expected from a model that knows team strength (Elo) and the 15-min state but NOT how selfish he was.
exec(open("/mnt/project-files/psych-video/analysis/models-v3/d92_5_selfish_vs_win.py").read().split("rows = []")[0])
import json
ch = d[(d.player == "Chovy") & (d.Team == "Gen.G")].dropna(subset=["lexp", "gd15k", "kdiff15"]).copy()
base_m = smf.logit("win ~ lexp + gd15k + kdiff15", d.dropna(subset=["lexp", "gd15k", "kdiff15"])).fit(disp=0)
ch["xwin"] = base_m.predict(ch)
out = {}
for k, lab in (("cs_share15", "share of the farm at 15"), ("gold_share15", "share of the gold at 15"), ("kp15", "kill participation at 15")):
    c = ch.dropna(subset=[k + "_z"]).copy()
    c["third"] = pd.qcut(c[k + "_z"], 3, labels=["least selfish", "middle", "most selfish"])
    g = c.groupby("third", observed=True).agg(games=("win", "size"), won=("win", "sum"), expected=("xwin", "sum"))
    g["expected"] = g.expected.round(1); g["diff"] = (g.won - g.expected).round(1)
    print(lab); print(g)
    out[k] = {"label": lab, "rows": g.reset_index().to_dict("records")}
json.dump(out, open("/mnt/project-files/psych-video/analysis/models-v3/d93_5b_selfish_thirds.json", "w"), indent=1, default=str)
