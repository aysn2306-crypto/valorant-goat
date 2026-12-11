"""C14 (plan 9, item 6): a draft-only win model, tested on games it never saw, then run on DRX vs EDG game 5 (Worlds 2022
quarterfinal) and T1 vs DK game 4 (LCK 2025 playoffs round 2). Plus Ezreal's blindability (matchup spread, noise removed).
Picks: Leaguepedia (lastpick/raw/picks_*.csv, 2017-2026, roles from PicksByRoleOrder). No bans in our pull.
Features, PAST GAMES ONLY (nothing from the game itself or later):
  champion form = each champion's results in that role above Elo's expectation, fading with a 180-day half-life,
                  shrunk toward 0 (15 game-equivalents), summed over the 5 roles, blue minus red;
  lane matchups = how each champion has done against the champion opposite in the same role, above Elo, 365-day
                  half-life, shrunk (8), summed over the 5 lanes.
Model: logistic, fit 2018-2024, tested on 2025-2026. 'Draft only' = these two numbers + the blue-side edge, no team
strength, so its number reads 'if the two teams were equal, what does the draft alone say'."""
import sys, glob, json, numpy as np, pandas as pd
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v2"); import base
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import log_loss, roc_auc_score
G = base.games()
P = pd.concat([pd.read_csv(f, dtype=str) for f in glob.glob(base.R + "/picks_*.csv")]).drop_duplicates("GameId")
P = P.merge(G[["GameId", "t", "y1", "e1", "year", "MatchId", "n"]], on="GameId").sort_values("t").reset_index(drop=True)
RO = ["Top", "Jungle", "Mid", "Bot", "Support"]
def roles(s):
    l = [c.strip() for c in str(s).split(",")]; return l if len(l) == 5 else None
P["b"] = P.Team1PicksByRoleOrder.map(roles); P["r"] = P.Team2PicksByRoleOrder.map(roles)
P = P[P.b.notna() & P.r.notna()].reset_index(drop=True)
LN2 = np.log(2); form, mu = {}, {}
def get(d, k, t, hl):
    if k not in d: return 0.0, 0.0
    s, c, t0 = d[k]; f = np.exp(-LN2 * (t - t0).days / hl); return s * f, c * f
def add(d, k, t, hl, x):
    s, c = get(d, k, t, hl); d[k] = (s + x, c + 1, t)
xc, xm, det = [], [], []
for g in P.itertuples():
    fb = [get(form, (RO[i], g.b[i]), g.t, 180) for i in range(5)]; fr = [get(form, (RO[i], g.r[i]), g.t, 180) for i in range(5)]
    mb = [get(mu, (RO[i], g.b[i], g.r[i]), g.t, 365) for i in range(5)]
    cf = [s / (c + 15) for s, c in fb]; cr = [s / (c + 15) for s, c in fr]; mm = [s / (c + 8) for s, c in mb]
    xc.append(sum(cf) - sum(cr)); xm.append(sum(mm)); det.append(dict(blue_form=cf, red_form=cr, matchups=mm))
    res = g.y1 - g.e1
    for i in range(5):
        add(form, (RO[i], g.b[i]), g.t, 180, res); add(form, (RO[i], g.r[i]), g.t, 180, -res)
        add(mu, (RO[i], g.b[i], g.r[i]), g.t, 365, res); add(mu, (RO[i], g.r[i], g.b[i]), g.t, 365, -res)
P["xc"], P["xm"] = xc, xm; P["elo"] = np.log(P.e1 / (1 - P.e1))
tr, te = P[(P.year >= 2018) & (P.year <= 2024)], P[P.year >= 2025]
SP = {"blue_side_only": [], "draft_only": ["xc", "xm"], "elo_only": ["elo"], "elo_plus_draft": ["elo", "xc", "xm"]}
res, mods = {"train_games": int(len(tr)), "test_games_2025_26": int(len(te))}, {}
for k, cols in SP.items():
    if cols: m = LogisticRegression(C=1e6, max_iter=5000).fit(tr[cols], tr.y1); p = m.predict_proba(te[cols])[:, 1]; mods[k] = m
    else: p = np.full(len(te), tr.y1.mean())
    res[k] = dict(accuracy=round(100 * float(((p > .5) == te.y1).mean()), 1), log_loss=round(log_loss(te.y1, p), 4),
                  auc=None if not cols else round(roc_auc_score(te.y1, p), 3))
    if cols: res[k]["coef"] = dict(zip(cols, np.round(mods[k].coef_[0], 3)))
# bootstrap: does the draft add anything on top of Elo on unseen games?
pe = mods["elo_only"].predict_proba(te[["elo"]])[:, 1]; pd_ = mods["elo_plus_draft"].predict_proba(te[["elo", "xc", "xm"]])[:, 1]
pdo = mods["draft_only"].predict_proba(te[["xc", "xm"]])[:, 1]; p0 = np.full(len(te), tr.y1.mean())
y = te.y1.values; rng = np.random.default_rng(14); ll = lambda yy, pp: -np.mean(yy * np.log(pp) + (1 - yy) * np.log(1 - pp))
bs1, bs2 = [], []
for _ in range(1000):
    i = rng.integers(0, len(y), len(y)); bs1.append(ll(y[i], pe[i]) - ll(y[i], pd_[i])); bs2.append(ll(y[i], p0[i]) - ll(y[i], pdo[i]))
res["draft_adds_to_elo_logloss_gain"] = dict(gain=round(float(np.mean(bs1)), 4), ci=[round(float(np.percentile(bs1, q)), 4) for q in (2.5, 97.5)])
res["draft_only_vs_coinflip_logloss_gain"] = dict(gain=round(float(np.mean(bs2)), 4), ci=[round(float(np.percentile(bs2, q)), 4) for q in (2.5, 97.5)])
# calibration of draft-only on test games (how often a 60% draft wins)
cb = pd.DataFrame({"p": pdo, "y": y}); cb["bin"] = pd.cut(cb.p, [0, .4, .45, .5, .55, .6, 1])
res["draft_only_calibration"] = cb.groupby("bin", observed=True).agg(games=("y", "size"), predicted=("p", "mean"), actual=("y", "mean")).round(3).reset_index().astype({"bin": str}).to_dict("records")
res["draft_only_share_of_test_games_above_60_or_below_40"] = round(100 * float(((pdo > .6) | (pdo < .4)).mean()), 1)
# the two games (models refit on every game before 2025 is fine: both games are before or inside the train years;
# DRX-EDG 2022 is inside training, so also refit on games strictly before each game for a clean read)
def clean_read(gid):
    g = P[P.GameId == gid].iloc[0]; prior = P[(P.t < g.t) & (P.year >= 2018)]
    m = LogisticRegression(C=1e6, max_iter=5000).fit(prior[["xc", "xm"]], prior.y1); pb = m.predict_proba(pd.DataFrame([g[["xc", "xm"]]]))[0, 1]
    me = LogisticRegression(C=1e6, max_iter=5000).fit(prior[["elo"]], prior.y1); md = LogisticRegression(C=1e6, max_iter=5000).fit(prior[["elo", "xc", "xm"]], prior.y1)
    pe_ = me.predict_proba(pd.DataFrame([g[["elo"]]]))[0, 1]; ped = md.predict_proba(pd.DataFrame([g[["elo", "xc", "xm"]]]))[0, 1]
    d = det[g.name]
    return dict(game=gid, blue=g.Team1, red=g.Team2, winner="blue" if g.y1 == 1 else "red", blue_picks=g.b, red_picks=g.r,
                draft_only_blue_win_pct=round(100 * pb, 1), elo_only_blue_pct=round(100 * pe_, 1), elo_plus_draft_blue_pct=round(100 * ped, 1),
                lane_matchups_blue_view=[round(100 * x, 1) for x in d["matchups"]], champion_form_blue=[round(100 * x, 1) for x in d["blue_form"]],
                champion_form_red=[round(100 * x, 1) for x in d["red_form"]], games_used_to_fit=int(len(prior)))
res["DRX_EDG_worlds2022_QF_G5"] = clean_read("2022 Season World Championship/Main Event_Quarterfinals_4_5")
res["T1_DK_LCK2025_playoffs_R2_G4"] = clean_read("LCK/2025 Season/Season Playoffs_Round 2_3_4")
# percentile of those draft numbers among all test-period drafts
allp = mods["draft_only"].predict_proba(P[["xc", "xm"]])[:, 1]
for k in ("DRX_EDG_worlds2022_QF_G5", "T1_DK_LCK2025_playoffs_R2_G4"):
    v = res[k]["draft_only_blue_win_pct"] / 100; res[k]["pct_of_all_drafts_more_lopsided"] = round(100 * float((np.abs(allp - .5) > abs(v - .5)).mean()), 1)
# ---- Ezreal blindability: matchup spread with the sampling noise taken out ----
rows = []
for g in P[P.year >= 2017].itertuples():
    for i in range(5):
        rows.append((RO[i], g.b[i], g.r[i], g.y1, g.e1)); rows.append((RO[i], g.r[i], g.b[i], 1 - g.y1, 1 - g.e1))
Mx = pd.DataFrame(rows, columns=["role", "champ", "opp", "win", "exp"])
mx = Mx.groupby(["role", "champ", "opp"]).agg(n=("win", "size"), w=("win", "mean"), e=("exp", "mean")).reset_index()
mx = mx[mx.n >= 5]; mx["r"] = mx.w - mx.e; mx["noise"] = mx.e * (1 - mx.e) / mx.n
sp = []
for (ro, ch), d in mx.groupby(["role", "champ"]):
    if len(d) < 8: continue
    mean = np.average(d.r, weights=d.n); obs = np.average((d.r - mean) ** 2, weights=d.n); noise = np.average(d.noise, weights=d.n)
    sp.append(dict(role=ro, champ=ch, matchups=len(d), games=int(d.n.sum()), raw_spread=round(float(np.sqrt(obs)), 3),
                   true_spread=round(float(np.sqrt(max(0, obs - noise))), 3)))
SPD = pd.DataFrame(sp); bot = SPD[SPD.role == "Bot"].sort_values("true_spread").reset_index(drop=True)
bot.to_csv("c14_graph_bot_champion_spread.csv", index=False)
ez = bot[bot.champ == "Ezreal"].iloc[0]
res["ezreal_blindability"] = dict(true_spread=float(ez.true_spread), raw_spread=float(ez.raw_spread), games=int(ez.games), matchups=int(ez.matchups),
                                  rank_lowest_spread_first=int(ez.name + 1), bot_champions=int(len(bot)),
                                  bot_lowest5=bot.head(5)[["champ", "true_spread", "games"]].to_dict("records"),
                                  bot_highest5=bot.tail(5)[["champ", "true_spread", "games"]].to_dict("records"),
                                  note="low spread = does about the same into every matchup = safe to pick early (blind)")
json.dump(res, open("c14_draft_model.json", "w"), indent=1, default=str)
print(json.dumps(res, indent=1, default=str))
