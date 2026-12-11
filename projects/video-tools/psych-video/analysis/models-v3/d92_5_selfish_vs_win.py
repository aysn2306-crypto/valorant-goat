import sys, glob, numpy as np, pandas as pd
import statsmodels.formula.api as smf
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v2"); import base
OE = "/mnt/project-files/psych-video/analysis/oracles-elixir-full/"
cols = ["gameid", "position", "result", "csat15", "goldat15", "killsat15", "assistsat15", "opp_killsat15"]
oe = pd.concat([pd.read_csv(f, usecols=cols) for f in sorted(glob.glob(OE + "oe_at15_202*.csv.gz"))])
mid = oe[oe.position == "mid"].rename(columns={c: "m_" + c for c in ["csat15", "goldat15", "killsat15", "assistsat15"]})
team = oe[oe.position == "team"][["gameid", "result", "csat15", "goldat15", "killsat15", "opp_killsat15"]].rename(columns={"csat15": "t_cs", "goldat15": "t_gold", "killsat15": "t_k", "opp_killsat15": "o_k"})
pg = pd.read_pickle(base.CACHE + "/playergames.pkl"); pg["player"] = base.canon(pg.player)
pg = pg[(pg.Role == "Mid") & (pg.year >= 2022) & pg.gameid.notna()][["GameId", "gameid", "player", "Team", "win", "exp", "team_gd15", "year", "playoff", "intl"]]
d = pg.merge(mid.drop(columns=["position", "opp_killsat15"]), left_on=["gameid", "win"], right_on=["gameid", "result"]).merge(team, on=["gameid", "result"])
d["cs_share15"] = d.m_csat15 / d.t_cs; d["gold_share15"] = d.m_goldat15 / d.t_gold
d["kp15"] = (d.m_killsat15 + d.m_assistsat15) / d.t_k.replace(0, np.nan); d["kdiff15"] = d.t_k - d.o_k
R = pd.read_pickle(base.CACHE + "/c7_rated.pkl"); R["player"] = base.canon(R.player)
R["cspm"] = R.CS / (R.gamelength / 60)
d = d.merge(R[["GameId", "player", "cspm", "gold_share", "kp", "dshare"]], on=["GameId", "player"], how="left")
d["lexp"] = np.log(d.exp / (1 - d.exp)); d["gd15k"] = d.team_gd15 / 1000
SELF = {"cs_share15": ("CS share at 15", +1), "gold_share15": ("gold share at 15", +1), "kp15": ("kill participation at 15 (lower = more selfish)", -1),
        "cspm": ("CS per minute, whole game", +1), "gold_share": ("gold share, whole game", +1), "kp": ("kill participation, whole game (lower = more selfish)", -1), "dshare": ("damage share, whole game", +1)}
for k in SELF:  # vs his own normal that year, in SD units, signed so + = more selfish
    g = d.groupby(["player", "year"])[k]; d[k + "_z"] = SELF[k][1] * (d[k] - g.transform("mean")) / g.transform("std")
def fit(sub, k, state=True):
    s = sub.dropna(subset=[k + "_z", "lexp", "gd15k", "kdiff15"])
    f = f"win ~ lexp + {k}_z" + (" + gd15k + kdiff15" if state else "")
    m = smf.logit(f, s).fit(disp=0)
    b, (lo, hi) = m.params[k + "_z"], m.conf_int().loc[k + "_z"]
    pbar = m.predict(s); w = (pbar * (1 - pbar)).mean() * 100     # average marginal effect, points per 1 SD
    return dict(games=len(s), pts_per_sd=round(b * w, 1), lo=round(lo * w, 1), hi=round(hi * w, 1), p=round(m.pvalues[k + "_z"], 3))
rows = []
ch = d[(d.player == "Chovy") & (d.Team == "Gen.G")]
for k, (lab, _) in SELF.items():
    for who, sub in (("Chovy (Gen.G 2022-26)", ch), ("every mid 2022-26", d)):
        for st in (False, True):
            r = fit(sub, k, st); r.update(stat=lab, who=who, held="Elo + 15-min state" if st else "Elo only"); rows.append(r)
T = pd.DataFrame(rows)[["stat", "who", "held", "games", "pts_per_sd", "lo", "hi", "p"]]
print(T.to_string(index=False)); T.to_csv("/mnt/project-files/psych-video/analysis/models-v3/d92_5_selfish_vs_win.csv", index=False)
# simple thirds for Chovy on CS share at 15
ch = ch.dropna(subset=["cs_share15_z"]).copy(); ch["third"] = pd.qcut(ch.cs_share15_z, 3, labels=["least selfish", "middle", "most selfish"])
print(ch.groupby("third", observed=True).agg(games=("win", "size"), won=("win", "mean"), elo=("exp", "mean"), gd15=("team_gd15", "mean"), cs_share=("cs_share15", "mean")).round(3))
