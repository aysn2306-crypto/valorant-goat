"""v16 test (29 Nov 2026): compare model variants against v15.3. Usage: python3 scoring/v16_compare.py variant [variant ...]
Each variant is data/csv/draft_scores_<variant>.csv; 'base' is data/csv/draft_scores.csv (v15.3)."""
import os, sys
import pandas as pd

CSV = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "csv")


def load(v):
    f = os.path.join(CSV, "draft_scores.csv" if v == "base" else f"draft_scores_{v}.csv")
    d = pd.read_csv(f, index_col=0).sort_values("score", ascending=False)
    d["rank"] = range(1, len(d) + 1)
    return d


def compare(v, base="base", top=50, show=10):
    b, d = load(base), load(v)
    out = [f"### {v} vs {base}", ""]
    out.append("Top %d: " % show + ", ".join(f"{d['name'].iat[i]} {d.score.iat[i]:.1f}" for i in range(show)))
    out.append("")
    m = b[["name", "role", "rank", "score"]].join(d[["rank", "score"]], rsuffix="_new")
    m["move"] = m["rank"] - m.rank_new
    t = m[(m["rank"] <= top) | (m.rank_new <= top)]
    mv = t[t.move != 0].sort_values("rank_new")
    out.append(f"Moves inside the top {top} (old rank -> new rank): " + (", ".join(f"{r['name']} {int(r['rank'])}->{int(r.rank_new)}" for _, r in mv.iterrows()) or "none"))
    ins = t[(t.rank_new <= top) & (t["rank"] > top)]
    outs = t[(t["rank"] <= top) & (t.rank_new > top)]
    out.append(f"New in the top {top}: " + (", ".join(f"{r['name']} ({int(r['rank'])})" for _, r in ins.iterrows()) or "none")
               + f"; dropped out: " + (", ".join(f"{r['name']} (to {int(r.rank_new)})" for _, r in outs.iterrows()) or "none"))
    big = m[(m["rank"] <= 100)].assign(a=lambda x: x.move.abs()).sort_values("a", ascending=False).head(8)
    out.append("Biggest moves in the old top 100: " + ", ".join(f"{r['name']} {int(r['rank'])}->{int(r.rank_new)}" for _, r in big.iterrows()))
    return "\n".join(out)


if __name__ == "__main__":
    for v in sys.argv[1:]:
        print(compare(v)); print()
