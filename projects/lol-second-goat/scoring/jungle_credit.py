"""v16 test (30 Nov 2026, ay asked why Keria and the bot laners fell): credit the helper.

The side-only jungle fix (scoring/jungle_side.py, JGL16=side) takes the measured help from a lane partner or roaming
support off the lane numbers of the player who got it, but gives it to nobody. Gumayusi loses Keria's +326 gold at 15
and Keria gets nothing for it. This adds the help back to the player who gave it:

    support, each game: + his measured pull on top, mid and bot (minus the opposing support's), each converted into
                          support-lane units (pull / that lane's spread * the support lane's spread)
    bot laner, each game: + his measured pull on his support's lane (minus the opposing bot laner's), converted the
                          same way

so what one player loses in standard deviations of his lane, the helper gains in standard deviations of his.
Reads data/csv/v16_lane_adjusted.csv.gz, v16_partner_pull.csv and v16_jungle_pull.csv (for each lane's spread) and adds
golddiffat15_credit, csdiffat15_credit, xpdiffat15_credit columns (JGL16=credit in scoring/score.py)."""
import os
import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV = os.path.join(ROOT, "data", "csv")
STATS = ["golddiffat15", "csdiffat15", "xpdiffat15"]


def main():
    f = os.path.join(CSV, "v16_lane_adjusted.csv.gz")
    a = pd.read_csv(f)
    a["key"] = a.playername.astype(str).str.lower()
    pp = pd.read_csv(os.path.join(CSV, "v16_partner_pull.csv"))
    sd = pd.read_csv(os.path.join(CSV, "v16_jungle_pull.csv")).groupby(["lane", "stat"]).sd.first()
    w = a.pivot_table(index=["gameid", "teamname"], columns="position", values="key", aggfunc="first")
    opp = a.groupby("gameid").teamname.agg(lambda t: list(dict.fromkeys(t)))
    pair = {(g, t[0]): t[1] for g, t in opp.items() if len(t) == 2}
    pair.update({(g, t[1]): t[0] for g, t in opp.items() if len(t) == 2})
    for stat in STATS:
        a[stat + "_credit"] = a[stat + "_side"]
        p = {lane: pp[(pp.lane == lane) & (pp.stat == stat)].set_index("partner").pull for lane in ["top", "mid", "bot", "sup"]}
        give = {}
        for (g, t), row in w.iterrows():
            o = pair.get((g, t))
            if o is None or (g, o) not in w.index:
                continue
            ro = w.loc[(g, o)]
            cs = sum((p[l].get(row.get("sup"), 0.0) - p[l].get(ro.get("sup"), 0.0)) * sd[("sup", stat)] / sd[(l, stat)]
                     for l in ["top", "mid", "bot"])
            cb = (p["sup"].get(row.get("bot"), 0.0) - p["sup"].get(ro.get("bot"), 0.0)) * sd[("bot", stat)] / sd[("sup", stat)]
            give[(g, t, "sup")], give[(g, t, "bot")] = cs, cb
        k = list(zip(a.gameid, a.teamname, a.position))
        a[stat + "_credit"] = a[stat + "_side"] + pd.Series(k).map(give).fillna(0.0).values
    a.drop(columns="key").to_csv(f, index=False)
    s = a[a.position == "sup"].groupby("key").golddiffat15_credit.mean() - a[a.position == "sup"].groupby("key").golddiffat15_side.mean()
    print("support credit, gold at 15 (top 8):", s.sort_values().tail(8).round(0).to_dict())


if __name__ == "__main__":
    main()
