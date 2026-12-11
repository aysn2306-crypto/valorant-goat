"""C8b ([8b] "titles almost as hard as Worlds, like MSI"): how hard was each Worlds and MSI title to win?
Same idea as the League video's hardest-titles chart (lol-second-goat/research/data/hardest_worlds_own_elo.csv): for the
champion, the chance of winning every best-of-five it played at the event, from its Elo before each series, multiplied
together. 'Coin flips' = how many fair coin flips in a row that is as rare as (-log2 of the chance).
Elo = the shared psych-video Elo (K 28, 25% pull each year), so the numbers differ a little from the League video's."""
import sys, numpy as np, pandas as pd
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v2"); import base
S = base.series(); S = S[S.intl & (S.need == 3)].copy()
S["event"] = np.where(S.page.str.contains("World Championship"), "Worlds", np.where(S.page.str.contains("Mid-Season"), "MSI", "other"))
S = S[S.event != "other"]; S["year"] = S.t.dt.year
rows = []
for (ev, y), g in S.groupby(["event", "year"]):
    fin = g[g.final].sort_values("t")
    if fin.empty: continue
    f = fin.iloc[-1]; champ = f.a if f.wa > f.wb else f.b
    mine = g[(g.a == champ) | (g.b == champ)].sort_values("t")
    ch = [r.pa_series if r.a == champ else 1 - r.pa_series for r in mine.itertuples()]
    won = [(r.wa > r.wb) if r.a == champ else (r.wb > r.wa) for r in mine.itertuples()]
    if not all(won): ch = [c for c, w in zip(ch, won) if w]  # double-elimination losses don't count against the title path
    p = float(np.prod(ch))
    rows.append(dict(event=ev, year=y, champion=champ, bo5s_won=len(ch), chance_pct=round(100 * p, 1), coin_flips=round(-np.log2(p), 2), each_series=[round(c, 2) for c in ch]))
R = pd.DataFrame(rows).sort_values("coin_flips", ascending=False).reset_index(drop=True); R.index += 1
R.to_csv("c8b_title_hardness_worlds_msi.csv", index_label="rank_hardest"); print(R.to_string())
w = R[R.event == "Worlds"].coin_flips; print("Worlds median coin flips", w.median(), "MSI median", R[R.event == "MSI"].coin_flips.median())
