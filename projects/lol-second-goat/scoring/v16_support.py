"""v16 test (viewer comments, 29 Nov 2026): a support season rating built from support play.

The live season rating uses one stat blend for every role (fitted to All-Pro picks of all roles), z-scored inside the
role: kills per minute and gold diff at 15 carry the most weight, so a support on Pyke or a mage looks better than one
on Rakan, Nautilus or an enchanter. This script tests support-only blends against the voters' support All-Pro picks
(train on splits up to 2021, test on 2022-2026, never used to fit) and writes the chosen weights.

Run: python3 scoring/v16_support.py [CHAMP16=sup to compare stats with games on the same champion]
Writes config/v16_support_weights[_champ].json and data/csv/v16_support_validation[_champ].csv."""
import json, os, sys
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import score, validate

ROOT = score.ROOT
ALL = validate.FEATS
SUPPORT_SET = ["assists_pm", "low_deaths", "kda", "vis_pm", "gd15", "xpd15"]   # no kills, damage or gold share
WIDE_SET = ["kp", "assists_pm", "low_deaths", "kda", "vis_pm", "gd15", "xpd15", "gap"]


def table():
    t, s = pd.read_pickle(os.path.join(ROOT, "data", "raw", "loaded.pkl"))
    s = score.zscores(s, use_rating=False)
    ap, mvp = validate.awards()
    pages = set(ap.OverviewPage)
    c = s[s.Page.isin(pages)].copy()
    c = c[c.G >= 0.4 * c.groupby("Page").G.transform("max")]
    c = c.groupby(["Page", "Link", "role"]).apply(lambda d: d.loc[d.G.idxmax()], include_groups=False).reset_index()
    c = c.merge(ap.rename(columns={"OverviewPage": "Page"}), on=["Page", "Link"], how="left")
    c["pts"] = c.pts.fillna(0)
    c["mvp"] = 0
    c["wr"] = c.W / c.G
    c["z_wr"] = c.groupby("Page").wr.transform(lambda x: (x - x.mean()) / (x.std() or 1))
    for f in ALL:
        c["f_" + f] = c["z_" + f].fillna(0).clip(-4, 4)
    ok = c.groupby("Page").apply(lambda d: (d.pts == 3).sum() >= 4, include_groups=False)
    c = c[c.Page.isin(ok[ok].index)]
    c["year"] = c.First.str[:4].astype(int)
    return c


def main():
    tag = "_champ" if os.environ.get("CHAMP16") else ""
    c = table()
    fw = json.load(open(os.path.join(ROOT, "config", "fitted_season_weights.json")))["weights"]
    sup = c[c.role == "Support"].copy()
    tr, te = sup[sup.year <= 2021].copy(), sup[sup.year >= 2022].copy()
    y = lambda d: (d.pts > 0).astype(int)
    models = {}
    models["live blend (all roles, same stats)"] = {k: fw[k] for k in ALL}
    lr = LogisticRegression(C=0.5, max_iter=3000).fit(tr[["f_" + f for f in ALL]], y(tr))
    models["support fit, all stats"] = dict(zip(ALL, lr.coef_[0]))
    lr2 = LogisticRegression(C=0.5, max_iter=3000).fit(tr[["f_" + f for f in SUPPORT_SET]], y(tr))
    models["support fit, support stats only"] = dict(zip(SUPPORT_SET, lr2.coef_[0]))
    lr3 = LogisticRegression(C=0.5, max_iter=3000).fit(tr[["f_" + f for f in WIDE_SET]], y(tr))
    models["support fit, support stats + kill share + gap"] = dict(zip(WIDE_SET, lr3.coef_[0]))
    models["support stats, equal weights"] = {f: 1.0 for f in SUPPORT_SET}
    rows = []
    for name, w in models.items():
        for label, d in [("train <=2021", tr), ("test 2022-26", te), ("all", sup)]:
            d = d.assign(m=sum(w[k] * d["f_" + k] for k in w))
            rows.append({**validate.evaluate(d, "m"), "model": name, "set": label})
    R = pd.DataFrame(rows)[["model", "set", "role_slots", "first_team_hit", "all_pro_overlap", "spearman", "chance_first_team"]]
    R.to_csv(os.path.join(score.CSV, f"v16_support_validation{tag}.csv"), index=False)
    print(R.round(3).to_string())
    # final weights: support stats only, refit on every year (as validate.py does for the live blend), on the same
    # scale as the live blend so the season rating's spread does not change
    lr_all = LogisticRegression(C=0.5, max_iter=3000).fit(sup[["f_" + f for f in SUPPORT_SET]], y(sup))
    w = dict(zip(SUPPORT_SET, lr_all.coef_[0].round(4)))
    json.dump({"weights": w, "n_support_splits": int(len(sup)),
               "note": "v16 test: logistic fit of support All-Pro picks on support stats only (z inside role, league and year)"
                       + (", every stat compared with games on the same champion" if tag else "")},
              open(os.path.join(ROOT, "config", f"v16_support_weights{tag}.json"), "w"), indent=1)
    print("support weights:", w)
    print("live blend weights:", {k: fw[k] for k in ALL})
    # 30 Nov test (ay asked why Keria fell): the same refit with kill share and gap kept (_wide), or every stat (_all).
    # With the same-champion comparison on, kills and damage no longer favour Pyke or mage picks.
    for name, feats in [("wide", WIDE_SET), ("all", ALL)]:
        lr_x = LogisticRegression(C=0.5, max_iter=3000).fit(sup[["f_" + f for f in feats]], y(sup))
        wx = dict(zip(feats, lr_x.coef_[0].round(4)))
        json.dump({"weights": wx, "n_support_splits": int(len(sup)),
                   "note": f"v16 test: support All-Pro fit on the {name} stat set" + (", same champion" if tag else "")},
                  open(os.path.join(ROOT, "config", f"v16_support_weights{tag}_{name}.json"), "w"), indent=1)
        print(f"support weights ({name}):", wx)


if __name__ == "__main__":
    main()
