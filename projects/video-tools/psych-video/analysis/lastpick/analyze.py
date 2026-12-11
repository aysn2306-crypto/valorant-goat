"""Last-pick study (ay 1 Dec 19:58): does a comfort last pick or a low-played / counter last pick actually help?
Methods (all from raw/ pulled by pull.py + Oracle's Elixir):
  1. Elo expected win for every game (team strength removed), result = wins above expected.
  2. Lane result: the last-picker's gold and CS lead at 15 min vs the player opposite (Oracle's Elixir),
     compared with that player's own average that season (player skill removed).
  3. Matchup edge: how this champion did into that champion in the same role across all OTHER pro games
     (leave-one-out, shrunk toward 0), and each champion's "spread" (how much its matchups swing).
  4. Experience as a curve: prior pro games on the champion.
  5. Pressure: does experience matter more in game 4/5 of playoffs and internationals than in a regular game?
  Every estimate gets a 95% interval (bootstrap or regression standard errors).
Writes results.json, lastpicks_full.csv, REPORT numbers printed."""
import glob, json, math, re, sys
import numpy as np, pandas as pd
import statsmodels.formula.api as smf

BASE = "/mnt/project-files/psych-video/analysis/lastpick"
OE = "/mnt/project-files/lol-second-goat/research/data/oracles-elixir"
rng = np.random.default_rng(7)

def load(kind):
    fs = sorted(glob.glob(f"{BASE}/raw/{kind}_*.csv"))
    return pd.concat([pd.read_csv(f, dtype=str) for f in fs], ignore_index=True)

G = load("games").drop_duplicates("GameId")
P = load("players").drop_duplicates(["GameId", "Link"])
PB = load("picks").drop_duplicates("GameId")
G["t"] = pd.to_datetime(G["DateTime UTC"]); G = G.sort_values("t").reset_index(drop=True)
P["t"] = pd.to_datetime(P["DateTime UTC"])

# ---------- 1. Elo ----------
K, HOME_REVERT = 28, 0.25
elo, last_year = {}, {}
pre1, pre2 = [], []
for r in G.itertuples():
    a, b = r.Team1, r.Team2
    y = r.t.year
    for tm in (a, b):
        if tm not in elo: elo[tm] = 1500.0
        if last_year.get(tm, y) != y: elo[tm] = 1500 + (elo[tm] - 1500) * (1 - HOME_REVERT)
        last_year[tm] = y
    ea = 1 / (1 + 10 ** ((elo[b] - elo[a]) / 400))
    pre1.append(elo[a]); pre2.append(elo[b])
    sa = 1.0 if r.WinTeam == a else 0.0 if r.WinTeam == b else None
    if sa is None: continue
    elo[a] += K * (sa - ea); elo[b] -= K * (sa - ea)
G["elo1"], G["elo2"] = pre1, pre2
# Elo calibration check (Brier) on 2017+
g17 = G[(G.t.dt.year >= 2017) & G.WinTeam.isin([0]) == False]
p1 = 1 / (1 + 10 ** ((g17.elo2 - g17.elo1) / 400)); w1 = (g17.WinTeam == g17.Team1).astype(float)
brier = float(((p1 - w1) ** 2).mean())

# ---------- player experience on each champion (prior pro games in our data) ----------
P = P.sort_values("t")
P["prior_on_champ"] = P.groupby(["Link", "Champion"]).cumcount()
P["prior_total"] = P.groupby("Link").cumcount()
# rank of this champion in the player's pool before the game is expensive; top-3 flag via expanding counts
P["key"] = P.Link + "|" + P.Champion

# ---------- last pick per game ----------
def split(s): return [x.strip() for x in str(s).split(",")] if isinstance(s, str) else []
rows = []
Pg = {k: v for k, v in P.groupby("GameId")}
Gi = G.set_index("GameId")
for r in PB.itertuples():
    champ = r.Team2Pick5
    if not isinstance(champ, str) or r.GameId not in Pg or r.GameId not in Gi.index: continue
    gp = Pg[r.GameId]; hit = gp[gp.Champion == champ]
    if len(hit) != 1: continue
    me = hit.iloc[0]
    opp = gp[(gp.Team != me.Team) & (gp.Role == me.Role)]
    if len(opp) != 1: continue
    opp = opp.iloc[0]
    g = Gi.loc[r.GameId]
    my_elo, op_elo = (g.elo1, g.elo2) if g.Team1 == me.Team else (g.elo2, g.elo1)
    page = str(g.OverviewPage)
    intl = ("World Championship" in page) or ("Mid-Season" in page)
    playoffs = intl or bool(re.search(r"Playoffs|Regional Finals|Finals|Qualifier", page))
    rows.append(dict(GameId=r.GameId, t=g.t, page=page, n=int(float(g["N GameInMatch"] or 1)), team=me.Team, player=me.Link,
                     role=me.Role, champ=champ, opp_player=opp.Link, opp_champ=opp.Champion,
                     prior_on_champ=int(me.prior_on_champ), prior_total=int(me.prior_total),
                     exp_win=1 / (1 + 10 ** ((op_elo - my_elo) / 400)), win=int(me.PlayerWin == "Yes"),
                     big=int(playoffs and int(float(g["N GameInMatch"] or 1)) >= 4), intl=int(intl)))
L = pd.DataFrame(rows)
L = L[L.t.dt.year >= 2017].copy()

# ---------- 2. lane result from Oracle's Elixir ----------
oe = pd.concat([pd.read_csv(f, compression="gzip", low_memory=False) for f in sorted(glob.glob(f"{OE}/*.csv.gz"))])
oe = oe[oe.position.isin(["top", "jng", "mid", "bot", "sup"])]
oe["name"] = oe.playername.astype(str).str.lower().str.strip()
oe["day"] = pd.to_datetime(oe.date, errors="coerce").dt.strftime("%Y-%m-%d")
oe["g"] = pd.to_numeric(oe.game, errors="coerce")
oe["season"] = pd.to_datetime(oe.date, errors="coerce").dt.year
pav = oe.groupby(["name", "season"]).agg(gd15_avg=("golddiffat15", "mean"), cs15_avg=("csdiffat15", "mean"), n_season=("golddiffat15", "count")).reset_index()
oe_k = oe.drop_duplicates(["name", "day", "g"]).set_index(["name", "day", "g"])[["golddiffat15", "csdiffat15", "season"]]
def nm(link): return re.sub(r"\s*\(.*\)$", "", str(link)).lower().strip()
gd, cs, se = [], [], []
for r in L.itertuples():
    found = None
    for dd in (0, -1, 1):
        day = (r.t + pd.Timedelta(days=dd)).strftime("%Y-%m-%d")
        k = (nm(r.player), day, float(r.n))
        if k in oe_k.index: found = oe_k.loc[k]; break
    if found is None: gd.append(np.nan); cs.append(np.nan); se.append(np.nan); continue
    if isinstance(found, pd.DataFrame): found = found.iloc[0]
    gd.append(found.golddiffat15); cs.append(found.csdiffat15); se.append(found.season)
L["gd15"], L["cs15"], L["season"] = gd, cs, se
L["name"] = L.player.map(nm)
L = L.merge(pav, on=["name", "season"], how="left")
L["gd15_vs_own"] = L.gd15 - L.gd15_avg
L["cs15_vs_own"] = L.cs15 - L.cs15_avg

# ---------- 3. matchup edge (leave-one-out, shrunk) and champion spread ----------
lane = P.merge(P[["GameId", "Team", "Role", "Champion", "PlayerWin"]], on=["GameId", "Role"], suffixes=("", "_o"))
lane = lane[lane.Team != lane.Team_o]
lane["w"] = (lane.PlayerWin == "Yes").astype(int)
mu = lane.groupby(["Role", "Champion", "Champion_o"]).w.agg(["sum", "count"]).reset_index()
PRIOR = 10  # shrink each matchup toward 50% with 10 pseudo-games
key = {(a, b, c): (s, n) for a, b, c, s, n in mu.itertuples(index=False)}
def edge(role, c, o, own_win):
    s, n = key.get((role, c, o), (0, 0)); s -= own_win; n -= 1  # leave this game out
    n = max(n, 0); s = max(s, 0)
    return (s + PRIOR * 0.5) / (n + PRIOR) - 0.5, n
eds = [edge(r.role, r.champ, r.opp_champ, r.win) for r in L.itertuples()]
L["matchup_edge"] = [e for e, _ in eds]; L["matchup_n"] = [n for _, n in eds]
# spread: weighted SD of shrunk matchup win rates for each champion/role (matchups with 5+ games)
mu["wr"] = (mu["sum"] + PRIOR * 0.5) / (mu["count"] + PRIOR)
sp = mu[mu["count"] >= 5].groupby(["Role", "Champion"]).apply(
    lambda d: pd.Series({"spread": float(np.sqrt(np.average((d.wr - np.average(d.wr, weights=d["count"])) ** 2, weights=d["count"]))),
                         "n_matchups": len(d), "games": int(d["count"].sum())}), include_groups=False).reset_index()
sp = sp[sp.n_matchups >= 5]
L = L.merge(sp.rename(columns={"Role": "role", "Champion": "champ"})[["role", "champ", "spread"]], on=["role", "champ"], how="left")

# ---------- 4/5. models ----------
L["comfort"] = (L.prior_on_champ >= 10).astype(int)
L["new"] = (L.prior_on_champ <= 2).astype(int)
L["log_exp"] = np.log1p(L.prior_on_champ)
L["logit_exp_win"] = np.log(L.exp_win / (1 - L.exp_win))
res = {"n_lastpicks": len(L), "n_big": int(L.big.sum()), "elo_brier_2017on": brier,
       "n_with_gd15": int(L.gd15.notna().sum())}

def boot_diff(d, col, grp_a, grp_b, B=2000):
    a = d[grp_a][col].dropna().values; b = d[grp_b][col].dropna().values
    if len(a) < 5 or len(b) < 5: return None
    bs = [rng.choice(a, len(a)).mean() - rng.choice(b, len(b)).mean() for _ in range(B)]
    return dict(a=float(a.mean()), b=float(b.mean()), n_a=len(a), n_b=len(b), diff=float(a.mean() - b.mean()),
                lo=float(np.percentile(bs, 2.5)), hi=float(np.percentile(bs, 97.5)))

for scope, d in (("all", L), ("big_g4_g5", L[L.big == 1])):
    d = d.copy(); d["wae"] = d.win - d.exp_win
    out = {}
    out["raw_winrate_comfort_vs_new"] = boot_diff(d, "win", d.comfort == 1, d.new == 1)
    out["wins_above_expected_comfort_vs_new"] = boot_diff(d, "wae", d.comfort == 1, d.new == 1)
    out["gd15_vs_own_comfort_vs_new"] = boot_diff(d, "gd15_vs_own", d.comfort == 1, d.new == 1)
    out["cs15_vs_own_comfort_vs_new"] = boot_diff(d, "cs15_vs_own", d.comfort == 1, d.new == 1)
    hi_sp = d.spread >= d.spread.quantile(0.75); lo_sp = d.spread <= d.spread.quantile(0.25)
    out["gd15_vs_own_highspread_vs_lowspread"] = boot_diff(d, "gd15_vs_own", hi_sp, lo_sp)
    out["wae_highspread_vs_lowspread"] = boot_diff(d, "wae", hi_sp, lo_sp)
    pos_edge = d.matchup_edge >= 0.05; neg_edge = d.matchup_edge <= -0.05
    out["gd15_vs_own_counter_vs_countered"] = boot_diff(d, "gd15_vs_own", pos_edge, neg_edge)
    out["wae_counter_vs_countered"] = boot_diff(d, "wae", pos_edge, neg_edge)
    # regressions
    try:
        m = smf.logit("win ~ logit_exp_win + log_exp + matchup_edge", data=d.dropna(subset=["matchup_edge"])).fit(disp=0)
        out["logit_win"] = {k: dict(coef=float(m.params[k]), lo=float(m.conf_int().loc[k, 0]), hi=float(m.conf_int().loc[k, 1]), p=float(m.pvalues[k])) for k in m.params.index}
        m2 = smf.ols("gd15_vs_own ~ log_exp + matchup_edge + logit_exp_win + C(role)", data=d.dropna(subset=["gd15_vs_own", "matchup_edge"])).fit(cov_type="HC1")
        out["ols_gd15"] = {k: dict(coef=float(m2.params[k]), lo=float(m2.conf_int().loc[k, 0]), hi=float(m2.conf_int().loc[k, 1]), p=float(m2.pvalues[k])) for k in ["log_exp", "matchup_edge", "logit_exp_win"]}
        out["ols_gd15_n"] = int(m2.nobs)
    except Exception as e:
        out["model_error"] = str(e)
    # experience curve (bins)
    bins = [-1, 0, 2, 5, 10, 20, 40, 1000]; labels = ["0", "1-2", "3-5", "6-10", "11-20", "21-40", "41+"]
    d["exp_bin"] = pd.cut(d.prior_on_champ, bins=bins, labels=labels)
    cur = d.groupby("exp_bin", observed=False).agg(n=("win", "size"), winrate=("win", "mean"), wae=("wae", "mean"), gd15_vs_own=("gd15_vs_own", "mean")).reset_index()
    out["curve"] = cur.astype({"exp_bin": str}).to_dict("records")
    res[scope] = out
# pressure interaction
try:
    d = L.dropna(subset=["gd15_vs_own"]).copy()
    m3 = smf.ols("gd15_vs_own ~ log_exp * big + matchup_edge + logit_exp_win + C(role)", data=d.dropna(subset=["matchup_edge"])).fit(cov_type="HC1")
    res["pressure_interaction_gd15"] = {k: dict(coef=float(m3.params[k]), lo=float(m3.conf_int().loc[k, 0]), hi=float(m3.conf_int().loc[k, 1]), p=float(m3.pvalues[k])) for k in ["log_exp", "big", "log_exp:big"]}
    m4 = smf.logit("win ~ logit_exp_win + log_exp * big + matchup_edge", data=L.dropna(subset=["matchup_edge"])).fit(disp=0)
    res["pressure_interaction_win"] = {k: dict(coef=float(m4.params[k]), lo=float(m4.conf_int().loc[k, 0]), hi=float(m4.conf_int().loc[k, 1]), p=float(m4.pvalues[k])) for k in ["log_exp", "big", "log_exp:big"]}
except Exception as e:
    res["interaction_error"] = str(e)
sp.sort_values("spread", ascending=False).to_csv(f"{BASE}/champion_spread.csv", index=False)
L.to_csv(f"{BASE}/lastpicks_full.csv", index=False)
json.dump(res, open(f"{BASE}/results.json", "w"), indent=1, default=str)
print(json.dumps(res, indent=1, default=str)[:6000])
