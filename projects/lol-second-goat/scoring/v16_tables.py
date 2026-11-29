"""v16 test (29 Nov 2026): tables for the v16 report. Usage: python3 scoring/v16_tables.py OUTDIR FINAL_VARIANT
Writes OUTDIR/top50-v15.3.csv, OUTDIR/top50-v16.csv (with the v15.3 rank next to each player), OUTDIR/variants.md."""
import os, sys
import pandas as pd

CSV = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "csv")
PARTS = ["c_trophies", "c_big_stage_clutch", "c_skill", "c_impact", "c_longevity", "c_intangibles"]
NICE = {"c_trophies": "trophies", "c_big_stage_clutch": "big games", "c_skill": "skill", "c_impact": "team impact",
        "c_longevity": "longevity", "c_intangibles": "recognition"}
VARIANTS = [("v16_split_both", "1. Splits: every league-year worth the same (titles only)"),
            ("v16_split_down", "1. Splits: only shrink years with extra titles"),
            ("v16_hon_both", "1. Splits: honours (All-Pro, MVP) per league-year"),
            ("v16_fix1", "1. Splits: titles and honours together"),
            ("v16_sup", "2. Supports: support-only season rating"),
            ("v16_sup_champ", "2. Supports: support-only rating + same-champion comparison"),
            ("v16_champ_all", "2+. Same-champion comparison for every role (extra test)"),
            ("v16_jgl_side", "3. Jungle attention: only the jungler's lean (and bot partner) taken out"),
            ("v16_jgl_full", "3. Jungle attention: all jungle and support help taken out"),
            ("v16_msi_measured", "5. MSI and First Stand at measured difficulty"),
            ("v16_measured", "5. Every trophy at measured difficulty")]


def load(v):
    d = pd.read_csv(os.path.join(CSV, "draft_scores.csv" if v == "base" else f"draft_scores_{v}.csv"), index_col=0)
    d = d.sort_values("score", ascending=False)
    d["rank"] = range(1, len(d) + 1)
    return d


def top50(d, base=None):
    t = d.head(50)
    out = pd.DataFrame({"rank": t["rank"], "player": t["name"], "role": t.role, "score": t.score.round(1),
                        "pct_of_faker": (t.score / d.score.iloc[0] * 100).round(0).astype(int),
                        "worlds": t.worlds_titles, "msi": t.msi_titles, "league_titles": t.domestic_titles})
    for c in PARTS:
        out[NICE[c]] = t[c].round(0).astype(int)
    if base is not None:
        out.insert(1, "v15.3_rank", base["rank"].reindex(t.index).astype("Int64").values)
    return out


def main(outdir, final):
    os.makedirs(outdir, exist_ok=True)
    b = load("base")
    top50(b).to_csv(os.path.join(outdir, "top50-v15.3.csv"), index=False)
    f = load(final)
    top50(f, b).to_csv(os.path.join(outdir, "top50-v16.csv"), index=False)
    L = ["| Test | #2 lead over #3 | Top 10 | Moves in the top 50 |", "|---|---|---|---|"]
    rows = [("base", "v15.3 (live)")] + [v for v in VARIANTS if os.path.exists(os.path.join(CSV, f"draft_scores_{v[0]}.csv"))] + [(final, "v16 candidate (all chosen fixes together)")]
    for v, label in rows:
        d = load(v)
        top = ", ".join(d["name"].head(10))
        lead = f"{d['name'].iat[1]} +{d.score.iat[1] - d.score.iat[2]:.1f}"
        m = b[["rank"]].join(d[["rank"]], rsuffix="_n")
        m = m[(m["rank"] <= 50) | (m.rank_n <= 50)]
        moved = int((m["rank"] != m.rank_n).sum())
        ins = [d.loc[i, "name"] for i in m.index if m.at[i, "rank"] > 50 and m.at[i, "rank_n"] <= 50]
        outs = [d.loc[i, "name"] for i in m.index if m.at[i, "rank"] <= 50 and m.at[i, "rank_n"] > 50]
        extra = (f"; in: {', '.join(ins)}" if ins else "") + (f"; out: {', '.join(outs)}" if outs else "")
        L.append(f"| {label} | {lead} | {top} | {moved} players move{extra} |")
    open(os.path.join(outdir, "variants.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
