"""v16 test (viewer comments, 29 Nov 2026): take champion type out of the box score.

A Pyke support racks up kills and damage, a Rakan or Nautilus support does not, and an enchanter sits in between, so
comparing supports on raw kills, damage and gold rewards champion picks, not play. Here every game is compared with
other games on the same champion in the same role: for each stat, the champion's typical value that year (shrunk
toward its all-years value, which is shrunk toward the role average) is taken out, and the role-year average put back.
Game-level data (Leaguepedia scoreboards + data/csv/game_champions.csv.gz) covers 2016 on; earlier games stay as they are.

Output: data/csv/v16_champ_effects.csv.gz, one row per player-game with the champion's effect on each stat
(the amount to take off), for scoring/score.py (CHAMP16=sup or all)."""
import os
import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV = os.path.join(ROOT, "data", "csv")
K_ALL, K_YEAR = 20, 40          # games of pull toward the role average (all years) and toward the champion's all-years value


def main():
    g = pd.read_csv(os.path.join(CSV, "games_2016on.csv"), low_memory=False)
    c = pd.read_csv(os.path.join(CSV, "game_champions.csv.gz"), usecols=["GameId", "Team", "Role", "Champion"]).drop_duplicates(["GameId", "Team", "Role"])
    g = g.merge(c, on=["GameId", "Team", "Role"], how="left")
    print("champion found for", round(g.Champion.notna().mean() * 100, 1), "% of player-games")
    for col in ["Kills", "Deaths", "Assists", "Gold", "CS", "Dmg", "Vision", "Min"]:
        g[col] = pd.to_numeric(g[col], errors="coerce")
    g.loc[g.Dmg <= 0, "Dmg"] = np.nan
    g.loc[g.Vision <= 0, "Vision"] = np.nan
    g.loc[g.Gold <= 0, "Gold"] = np.nan
    t = g.groupby(["GameId", "Team"]).agg(tk=("Kills", "sum"), tg=("Gold", lambda x: x.sum() if x.notna().all() else np.nan),
                                         td=("Dmg", lambda x: x.sum() if x.notna().all() else np.nan)).reset_index()
    g = g.merge(t, on=["GameId", "Team"], how="left")
    m = g.Min.where(g.Min > 0)
    g["year"] = g.Date.astype(str).str[:4]
    stats = {"K": g.Kills, "D": g.Deaths, "A": g.Assists,
             "kp": (g.Kills + g.Assists) / g.tk.replace(0, np.nan), "dpm": g.Dmg / m, "gold_share": g.Gold / g.tg,
             "kills_pm": g.Kills / m, "assists_pm": g.Assists / m, "deaths_pm": g.Deaths / m,
             "dshare": g.Dmg / g.td, "vis_pm": g.Vision / m}
    out = g[["Page", "Link", "Team", "Role", "GameId", "Champion", "year"]].copy()
    for name, x in stats.items():
        d = pd.DataFrame({"x": x, "role": g.Role, "year": g.year, "champ": g.Champion})
        d["r"] = d.x - d.groupby(["role", "year"]).x.transform("mean")       # role-year centred
        ok = d.r.notna() & d.champ.notna()
        a = d[ok].groupby(["role", "champ"]).r.agg(["sum", "count"])
        c_all = a["sum"] / (a["count"] + K_ALL)                               # champion effect, all years, shrunk to 0
        d["c_all"] = pd.Series(list(zip(d.role, d.champ))).map(c_all).values
        d["r2"] = d.r - d.c_all
        b = d[ok].groupby(["role", "champ", "year"]).r2.agg(["sum", "count"])
        c_yr = b["sum"] / (b["count"] + K_YEAR)                               # that year's meta on top, shrunk harder
        d["c_yr"] = pd.Series(list(zip(d.role, d.champ, d.year))).map(c_yr).values
        out["fx_" + name] = (d.c_all.fillna(0) + d.c_yr.fillna(0)).where(ok, 0.0)
    out.to_csv(os.path.join(CSV, "v16_champ_effects.csv.gz"), index=False)
    sup = out[out.Role == "Support"]
    top = sup.groupby("Champion").agg(n=("GameId", "size"), kills_pm=("fx_kills_pm", "mean"), dshare=("fx_dshare", "mean"),
                                      gold_share=("fx_gold_share", "mean"), kp=("fx_kp", "mean"), vis_pm=("fx_vis_pm", "mean"))
    print(top[top.n >= 300].sort_values("kills_pm").round(3).to_string())


if __name__ == "__main__":
    main()
