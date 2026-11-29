"""v16 test (viewer comments, 29 Nov 2026): jungle attention and weak side.

There is no public jungle-proximity data for pro games (it needs map positions; Oracle's Elixir and Leaguepedia only
have box scores and gold/CS/XP differences at 10 and 15 minutes). So this measures attention indirectly, the way
plus-minus measures impact: across every major-league and international game in Oracle's Elixir (2014-2026), how
much does a lane's gold (CS, XP) difference at 15 move when a given jungler (or support) is on the team?

For each lane (top, mid, bot, support) and stat, one ridge regression over games:
    lane diff at 15 = laner (career + season) + own jungler's pull on that lane + own support's pull on that lane
                      - the same for the opponents
Jungler and support pulls are career-level, so they are measured from roster changes (Zeus with Oner at T1 and with
other junglers at HLE, Doran with Oner and with other junglers, and so on). A season-level jungler key cannot be told
apart from the laner's own season (they always play together), so none is fitted.

Output: data/csv/v16_lane_adjusted.csv.gz, every OE player-game with the raw diffs and two jungle-neutral copies:
_full (the raw diff minus both junglers' and both supports' measured pull on that lane) and _side (only the junglers'
lean toward or away from that lane is taken out, plus the lane partner and roaming support), plus
data/csv/v16_jungle_pull.csv (each jungler's measured pull on each lane, for checks and the report)."""
import glob, os
import numpy as np
import pandas as pd
from scipy import sparse
from sklearn.linear_model import Ridge

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV = os.path.join(ROOT, "data", "csv")
OE = os.path.join(ROOT, "data", "raw", "oe")
MAJOR = {"LCK", "OGN", "LPL", "LEC", "EU LCS", "LCS", "NA LCS", "LMS", "WLDs", "MSI", "FST", "LTA", "LTA N", "MSC"}
LANES = ["top", "mid", "bot", "sup"]
STATS = ["golddiffat15", "csdiffat15", "xpdiffat15"]
ALPHA = float(os.environ.get("JGL_ALPHA", 0))        # 0 = choose by 5-fold cross-validation
SEASON_SCALE = 0.5                                     # season keys shrink 4x harder than career keys


def load():
    files = sorted(glob.glob(os.path.join(OE, "oe_players_*.csv.gz")))
    o = pd.concat([pd.read_csv(f, low_memory=False) for f in files], ignore_index=True)
    o = o[o.league.isin(MAJOR) & o.playername.notna()].copy()
    o["key"] = o.playername.astype(str).str.lower()
    o = o.drop_duplicates(["gameid", "teamname", "position"])
    n = o.groupby("gameid").size()
    return o[o.gameid.isin(n[n == 10].index)]


def design(o, lane, stat):
    """One row per game: team A = the first team listed. Returns the sparse matrix, target and column names."""
    w = o.pivot_table(index=["gameid", "teamname"], columns="position", values="key", aggfunc="first")
    y = o[o.position == lane].set_index(["gameid", "teamname"])[stat]
    yr = o.groupby("gameid").year.first()
    g = w.reset_index()
    g["y"] = y.reindex(pd.MultiIndex.from_frame(g[["gameid", "teamname"]])).values
    g = g.dropna(subset=["y"] + LANES + ["jng"])
    first = g.groupby("gameid").head(1).set_index("gameid")
    second = g.groupby("gameid").tail(1).set_index("gameid")
    second = second[~second.teamname.isin([])]
    common = first.index.intersection(second.index)
    first, second = first.loc[common], second.loc[common]
    first = first[first.teamname != second.teamname]
    second = second.loc[first.index]
    year = yr.reindex(first.index).values
    blocks = {"laner": (first[lane], second[lane], 1.0), "laner_season": (first[lane] + "|" + year.astype(str),
              second[lane] + "|" + year.astype(str), SEASON_SCALE), "jng": (first.jng, second.jng, 1.0)}
    if lane != "sup":
        blocks["sup"] = (first.sup, second.sup, 1.0)
    else:
        blocks["bot"] = (first.bot, second.bot, 1.0)
    cols, mats = [], []
    for b, (a, c, sc) in blocks.items():
        names = pd.Index(sorted(set(a) | set(c)))
        ia, ic = names.get_indexer(a), names.get_indexer(c)
        n = len(a)
        m = sparse.csr_matrix((np.r_[np.full(n, sc), np.full(n, -sc)], (np.r_[np.arange(n), np.arange(n)], np.r_[ia, ic])),
                              shape=(n, len(names)))
        mats.append(m)
        cols += [(b, k) for k in names]
    X = sparse.hstack(mats).tocsr()
    meta = pd.DataFrame({"gameid": first.index, "teamA": first.teamname.values, "teamB": second.teamname.values,
                         "jA": first.jng.values, "jB": second.jng.values, "year": year,
                         "pA": (first.sup if lane != "sup" else first.bot).values,
                         "pB": (second.sup if lane != "sup" else second.bot).values})
    return X, first.y.values - 0.0, cols, meta


def pick_alpha(X, y):
    rng = np.random.default_rng(16)
    fold = rng.integers(0, 5, X.shape[0])
    best = None
    for a in [3, 10, 30, 100, 300]:
        err = 0.0
        for k in range(5):
            tr, te = fold != k, fold == k
            m = Ridge(alpha=a, fit_intercept=False, solver="sparse_cg", max_iter=3000).fit(X[tr], y[tr])
            err += ((m.predict(X[te]) - y[te]) ** 2).sum()
        if best is None or err < best[1]:
            best = (a, err)
    return best[0]


def main():
    o = load()
    print("games:", o.gameid.nunique(), "player rows:", len(o))
    pulls, adj, fits, parts = [], [], {}, []
    for lane in LANES:
        for stat in STATS:
            X, y, cols, meta = design(o, lane, stat)
            a = ALPHA or pick_alpha(X, y)
            m = Ridge(alpha=a, fit_intercept=False, solver="sparse_cg", max_iter=3000).fit(X, y)
            coef = pd.Series(m.coef_, index=pd.MultiIndex.from_tuples(cols))
            j = coef.loc["jng"]
            p = coef.loc["sup"] if lane != "sup" else coef.loc["bot"]
            r2 = 1 - ((y - m.predict(X)) ** 2).sum() / ((y - y.mean()) ** 2).sum()
            print(f"{lane:4s} {stat:13s} alpha {a:5.0f}  games {len(y):6d}  R2 {r2:.3f}  jungler pull SD {j.std():.1f}  "
                  f"partner pull SD {p.std():.1f}  raw SD {y.std():.1f}")
            pulls.append(j.rename("pull").reset_index().rename(columns={"index": "jungler"}).assign(lane=lane, stat=stat, alpha=a, sd=y.std()))
            fits[(lane, stat)] = (j, p, meta)
            parts.append(p.rename("pull").reset_index().rename(columns={"index": "partner"}).assign(lane=lane, stat=stat))
    P = pd.concat(pulls, ignore_index=True)
    # the jungler's lean: his pull on a lane minus his average pull over the four lanes (in standard deviations of each
    # lane's numbers), so a jungler who helps everyone equally has no lean and only where he spends his time is taken out
    P["pull_sd"] = P.pull / P.sd
    P["lean"] = P.pull - P.sd * P.groupby(["jungler", "stat"]).pull_sd.transform("mean")
    P.to_csv(os.path.join(CSV, "v16_jungle_pull.csv"), index=False)
    pd.concat(parts, ignore_index=True).to_csv(os.path.join(CSV, "v16_partner_pull.csv"), index=False)   # support on each lane (ADC on the support)
    lean = P.set_index(["lane", "stat", "jungler"]).lean
    for (lane, stat), (j, p, meta) in fits.items():
        part = meta.pA.map(p).fillna(0).values - meta.pB.map(p).fillna(0).values
        # FULL: every bit of help from both junglers and both supports (or the ADC, for a support) on this lane
        full = meta.jA.map(j).fillna(0).values - meta.jB.map(j).fillna(0).values + part
        # SIDE: only the junglers' lean toward or away from this lane, plus the lane partner / roaming support
        lj = lean.sort_index().loc[(lane, stat)]
        side = meta.jA.map(lj).fillna(0).values - meta.jB.map(lj).fillna(0).values + part
        for kind, v in [("full", full), ("side", side)]:
            adj.append(pd.DataFrame({"gameid": np.r_[meta.gameid, meta.gameid], "teamname": np.r_[meta.teamA, meta.teamB],
                                     "position": lane, "stat": stat + "_" + kind, "pull": np.r_[v, -v]}))
    A = pd.concat(adj, ignore_index=True).pivot_table(index=["gameid", "teamname", "position"], columns="stat", values="pull").reset_index()
    out = o.merge(A, on=["gameid", "teamname", "position"], how="left")
    for s in STATS:
        for kind in ["full", "side"]:
            out[f"{s}_{kind}"] = out[s] - out[f"{s}_{kind}"].fillna(0)
    keep = ["gameid", "league", "year", "date", "game", "playername", "teamname", "position"] + STATS + [f"{s}_{k}" for s in STATS for k in ["full", "side"]]
    out[keep].to_csv(os.path.join(CSV, "v16_lane_adjusted.csv.gz"), index=False)
    print("written", len(out))


if __name__ == "__main__":
    main()
