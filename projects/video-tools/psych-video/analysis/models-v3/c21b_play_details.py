"""C21b (ay 3 Dec 06:36-06:48): details for the plays picked from c21. Reuses c21's data, win-chance model and fight finder.
1) Ranges: each picked fight's win chance before and after, refitted on 40 bootstrap resamples of games (never seeing the
   event the game is from), so every number has a 90% range. 2) Minute-by-minute win-chance curves for graphs.
3) Series context (score before the game, who won the series). 4) A stricter flip: one fight (not the one that ended the
   game) that took the eventual winners from 40% or less to 60% or more."""
import sys, runpy, io, contextlib, json, numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
with contextlib.redirect_stdout(io.StringIO()): ns = runpy.run_path("c21_clutch_plays.py")
games, D, FEAT, feats, state, fights, P = ns["games"], ns["D"], ns["FEAT"], ns["feats"], ns["state"], ns["fights"], ns["P"]
KO = ns["KO"]; GS = ns["GS"]
by_gm = {g["meta"]["GameId"]: g for g in games.values()}
PICK = [  # (GameId, team tag of interest, fight start minute, label)
    ("2024 Season World Championship/Main Event_Finals_1_4", "T1", 13.51, "Faker Sylas G4: T1 win the 13.5 min fight (Gumayusi first kill), tower, dragon, herald"),
    ("2024 Season World Championship/Main Event_Finals_1_4", "T1", 16.08, "Faker Sylas G4: BLG win 3-0 at 16 min"),
    ("2024 Season World Championship/Main Event_Finals_1_4", "T1", 20.30, "Faker Sylas G4: mid fight 2-0 (Faker kills knight), mid inner tower, Baron 21.1"),
    ("2024 Season World Championship/Main Event_Finals_1_4", "T1", 23.01, "Faker Sylas G4: 3-for-1 at BLG bot inner (Faker kills Bin, dies), tower"),
    ("2024 Season World Championship/Main Event_Finals_1_5", "T1", 6.45, "Faker Galio G5: Faker first kill, three grubs"),
    ("2024 Season World Championship/Main Event_Finals_1_5", "T1", 28.85, "Faker Galio G5: 5-for-2 fight, Baron 30.0"),
    ("2026 Season World Championship/Main Event_Semifinals_1_3", "GEN", 30.36, "Worlds 2026 SF GEN-IG G3: Ruler 3 kills, 3-0, tower, Baron"),
    ("2026 Season World Championship/Main Event_Semifinals_2_2", "T1", 21.13, "Worlds 2026 SF T1-BLG G2: Peyz 3 kills, 4-for-2, tower, dragon"),
    ("2026 Season World Championship/Main Event_Semifinals_2_3", "BLG", 26.80, "Worlds 2026 SF T1-BLG G3: Viper Ezreal pick, dragon, Baron"),
    ("2026 Season World Championship/Main Event_Finals_1_1", "GEN", 28.94, "Worlds 2026 Final G1: GEN 4-0, tower, Baron"),
    ("2026 Season World Championship/Main Event_Finals_1_3", "BLG", 23.35, "Worlds 2026 Final G3: Bin 2 kills, 3-for-1, dragon"),
]
def side_of(g, tag): return [p["team"] for p in g["players"] if p["name"] and p["name"].split()[0].lower() == tag.lower()][0]
rng = np.random.default_rng(0); B = 40; boot = {}
gids_by_event = D.groupby("event").gid.unique()
for ev in {by_gm[gm]["meta"]["OverviewPage"] for gm, *_ in PICK}:
    tr = D[D.event != ev]; ug = tr.gid.unique(); idx = tr.groupby("gid").indices; ms = []
    for b in range(B):
        pick = rng.choice(ug, len(ug)); rows = np.concatenate([idx[x] for x in pick]); t = tr.iloc[rows]
        ms.append(LogisticRegression(C=1.0, max_iter=5000).fit(t[FEAT], t.blue_win))
    boot[ev] = ms
def P_range(g, ts, side):
    x = pd.DataFrame([feats(state(g, ts))], columns=FEAT); v = np.array([m.predict_proba(x)[0, 1] for m in boot[g["meta"]["OverviewPage"]]])
    v = v if side == 100 else 1 - v; return [round(100 * float(np.percentile(v, q)), 1) for q in (5, 50, 95)]
out = {"picked_fights": []}; curves = []
for gm, tag, minute, label in PICK:
    g = by_gm[gm]; side = side_of(g, tag); f = [x for x in fights(g) if abs(x["start"] - minute) < 0.05][0]
    t0 = (f["start"] - 5 / 60) * 60000; t_after = None
    sb = state(g, t0); sg = 1 if side == 100 else -1
    ended = f["ended_game"]
    # after-time used by c21: 60 s after last kill or 5 s after the last objective taken within 90 s
    after = f["end"] * 60000 + 60000
    for o in f["objectives"]: after = max(after, o[1] * 60000 + 5000)
    sa = state(g, min(after, g["end_ts"] - 1000))
    r = dict(label=label, game=gm, team=tag, team_won_game=g["winner"] == side, fight_minute=f["start"], after_minute=round(after / 60000, 2),
             win_before=P_range(g, t0, side), win_after=(P_range(g, after, side) if not ended else "game ended"),
             gold_before=round(sg * 1000 * sb["gd"]), gold_after=round(sg * 1000 * sa["gd"]),
             state_before={k: round(sg * v, 2) for k, v in sb.items() if k not in ("t",) and v}, kills_for=f["kills_blue"] if side == 100 else f["kills_red"],
             kills_against=f["kills_red"] if side == 100 else f["kills_blue"], objectives=f["objectives"], kills_assists=f["kills_assists"], first_kill_by=f["first_kill_by"])
    out["picked_fights"].append(r)
for gm in sorted({p[0] for p in PICK}):
    g = by_gm[gm]; tag = [p[1] for p in PICK if p[0] == gm][0]; side = side_of(g, tag); sg = 1 if side == 100 else -1
    for ts in range(0, int(g["end_ts"]), 15000):
        p = P(g, ts); s = state(g, ts)
        curves.append(dict(game=gm, team=tag, minute=round(ts / 60000, 2), team_win_chance=round(100 * (p if side == 100 else 1 - p), 1), team_gold_lead=round(sg * 1000 * s["gd"])))
pd.DataFrame(curves).to_csv("c21b_graph_win_chance_curves.csv", index=False)
# series context
GSr = GS.reset_index()
ctx = {}
for gm in sorted({p[0] for p in PICK}):
    mid = GSr[GSr.GameId == gm].MatchId.iloc[0]; s = GSr[GSr.MatchId == mid].sort_values("N GameInMatch"); n = int(GSr[GSr.GameId == gm]["N GameInMatch"].iloc[0])
    t1, t2 = s.Team1.iloc[0], s.Team2.iloc[0]; prev = s[s["N GameInMatch"].astype(int) < n]
    ctx[gm] = dict(teams=f"{t1} v {t2}", score_before={t: int((prev.WinTeam == t).sum()) for t in set(s.Team1) | set(s.Team2)}, game_winner=s[s.GameId == gm].WinTeam.iloc[0],
                   series_winner=s.WinTeam.value_counts().index[0], series_score=s.WinTeam.value_counts().to_dict())
out["series_context"] = ctx
# stricter flip for title runs: 40% or less to 60% or more in one fight, not the game-ending fight
strict = []
for r in KO.itertuples():
    strict.append(dict(game=r.game, year=r.year, winner=r.winner, strict_flips=sum(1 for f in r.flip_list if f["before"] <= 40 and f["after"] >= 60)))
S = pd.DataFrame(strict); champ = {y: KO[(KO.year == y) & KO.game.str.contains("_Finals_")].winner.value_counts().index[0] for y in range(2021, 2027)}
out["title_runs_strict"] = {y: dict(champion=c, knockout_wins=int(((S.year == y) & (S.winner == c)).sum()), wins_turned_by_one_fight_40_to_60=int(((S.year == y) & (S.winner == c) & (S.strict_flips > 0)).sum()),
                                   games=S[(S.year == y) & (S.winner == c) & (S.strict_flips > 0)].game.str.split("_", n=1).str[1].tolist()) for y, c in champ.items()}
out["all_knockout_wins_strict"] = dict(games=len(S), turned_by_one_fight_40_to_60=int((S.strict_flips > 0).sum()))
json.dump(out, open("c21b_play_details.json", "w"), indent=1, default=str)
print(json.dumps(out, indent=1, default=str)[:20000])
