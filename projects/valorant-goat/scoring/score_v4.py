"""Algorithm v4: every starter keeps the whole trophy, leaders are judged on leading, less weight on mechanics.

    python -m scoring.score_v4 --manual DIR --extra-dir DIR --out DIR

--manual DIR holds igl_history.csv, igl_by_event.csv, fan_trophy_votes.csv and event_perceived.csv (each row with its source).
--extra-dir DIR is the folder made by data/pull_extra.py (Esports World Cup, First Strike).
Settings: config/weights_v4.yaml. The v3 model (scoring/score.py) is untouched and still rebuilds the old result.
"""
import argparse, collections, math, pathlib, re, warnings
import glicko2
import numpy as np
import pandas as pd
import yaml

from scoring.score import CSV, ROOT, load_stats, place_range, shrink, wavg, zscore_within

INTL = ["champions", "masters"]
FIRST_STRIKE = "first_strike_2020"


REGIONS = [("china", "china"), ("emea|europe|turkey|cis", "emea"), ("north america", "na"), ("brazil", "brazil"),
           ("latam|latin america", "latam"), ("south america", "latam"), ("korea|east asia", "korea"), ("japan", "japan"),
           ("sea |asia-pacific", "sea"), ("americas", "americas"), ("pacific", "pacific")]


def region_of(name):
    return next((r for pat, r in REGIONS if re.search(pat, str(name).lower())), None)


def by_place(table, place):
    for key, value in table.items():
        lo, hi = (int(x) for x in str(key).split("-")) if "-" in str(key) else (int(key), int(key))
        if lo <= place <= hi:
            return value
    return 0.0


def scale(s):
    """Middle player 50, best player 100. Keeps the real gaps between players (percentiles do not)."""
    mid, top = s.median(), s.max()
    return (50 + 50 * (s - mid) / (top - mid)).clip(lower=0)


def norm(name):
    return re.sub(r"\W", "", str(name).lower())


def load_matches(events, extra_dir):
    m = [pd.read_csv(CSV / "matches.csv")]
    if extra_dir:
        m.append(pd.read_csv(extra_dir / "matches.csv"))
    m = pd.concat(m, ignore_index=True)
    m = m[m.event_id.isin(events.event_id) & m.winner.isin([1, 2])].drop_duplicates("match_id")
    for i, n in (("t1_id", "t1"), ("t2_id", "t2")):
        m[i] = [str(int(v)) if v == v else "n:" + norm(name) for v, name in zip(m[i], m[n])]
    m["year"] = m.event_id.map(events.set_index("event_id").year)
    m["tier"] = m.event_id.map(events.set_index("event_id").tier)
    m["event_name"] = m.event_id.map(events.set_index("event_id").name)
    m["playoff"] = m.stage.astype(str).str.contains("playoff|bracket|knockout", case=False)
    return m.sort_values("date", kind="stable").reset_index(drop=True)


def attach_team_ids(st, placements, matches):
    """vlr.gg stage tables carry a short tag, matches carry a team id. Join them through the players' team names."""
    ids = {}
    for r in matches.itertuples():
        ids[(r.event_id, norm(r.t1))], ids[(r.event_id, norm(r.t2))] = r.t1_id, r.t2_id
    x = st[["event_id", "player_id", "team_tag"]].drop_duplicates().merge(
        placements[["event_id", "player_id", "team"]].drop_duplicates(), on=["event_id", "player_id"])
    x["tid"] = [ids.get((e, norm(t))) for e, t in zip(x.event_id, x.team)]
    x = x.dropna(subset=["tid"])
    x["year"] = x.event_id.map(st.drop_duplicates("event_id").set_index("event_id").year)
    # A player page can list both teams of a shared place, so one event alone can tie. Break ties with the whole
    # season, and give each team to one tag only.
    n = x.groupby(["event_id", "team_tag", "tid"]).agg(n=("player_id", "nunique"), year=("year", "first")).reset_index()
    n["season"] = n.groupby(["year", "team_tag", "tid"]).n.transform("sum")
    exact, taken = {}, set()
    for r in n.sort_values(["n", "season"], ascending=False, kind="stable").itertuples():
        if (r.event_id, r.team_tag) not in exact and (r.event_id, r.tid) not in taken:
            exact[(r.event_id, r.team_tag)] = r.tid
            taken.add((r.event_id, r.tid))
    same_year = x.groupby(["year", "team_tag"]).tid.agg(lambda s: s.value_counts().index[0]).to_dict()
    ever = x.groupby("team_tag").tid.agg(lambda s: s.value_counts().index[0]).to_dict()
    playing = collections.defaultdict(set)
    for r in matches.itertuples():
        playing[r.event_id] |= {r.t1_id, r.t2_id}

    def find(e, y, tag):
        if (e, tag) in exact:
            return exact[(e, tag)]
        guess = same_year.get((y, tag)) or ever.get(tag)
        return guess if guess in playing[e] and (e, guess) not in taken else None
    return [find(e, y, t) for e, y, t in zip(st.event_id, st.year, st.team_tag)]


def run_ratings(matches):
    """Glicko-2 rating of every team before each match (nothing from the future)."""
    teams, before = collections.defaultdict(glicko2.Player), []
    for r in matches.itertuples():
        a, b = teams[r.t1_id], teams[r.t2_id]
        before.append((a.rating, b.rating))
        s = 1.0 if r.winner == 1 else 0.0
        ra, da, rb, db = a.rating, a.rd, b.rating, b.rd
        a.update_player([rb], [db], [s])
        b.update_player([ra], [da], [1 - s])
    matches["r1"], matches["r2"] = zip(*before)
    return matches


def win_chance(a, b):
    return 1 / (1 + 10 ** ((b - a) / 400))


def winners(matches, placements, events):
    """event_id -> team that won: the grand final's winner, else the team our players' pages list 1st."""
    p = placements[(placements.placement == "1st") & ~placements.stage.astype(str).str.contains("regular season|group|league play", case=False)]
    out = p.groupby("event_id").team.agg(lambda s: s.value_counts().index[0]).to_dict()
    f = matches[matches.phase.astype(str).str.contains("grand final", case=False)].drop_duplicates("event_id", keep="last")
    out.update({r.event_id: (r.t1 if r.winner == 1 else r.t2) for r in f.itertuples()})
    return out


def title_values(events, matches, placements, manual, cfg):
    """Value of each trophy next to an average Masters: how hard the run was, how fans rate it, how big it is seen to be."""
    c = cfg["trophies"]
    win = winners(matches, placements, events)
    rows = []
    for e in events.itertuples():
        g = matches[matches.event_id == e.event_id]
        team = norm(win.get(e.event_id, ""))
        beat = [r.r2 for r in g.itertuples() if norm(r.t1) == team and r.winner == 1] + \
               [r.r1 for r in g.itertuples() if norm(r.t2) == team and r.winner == 2]
        rows.append({"event_id": e.event_id, "event": e.name, "year": e.year, "tier": e.tier, "winner": win.get(e.event_id), "opponents": beat})
    v = pd.DataFrame(rows)
    # the same measuring stick for every title: an average Champions or Masters team, against the winner's real opponents
    field = matches[matches.tier.isin(INTL)]
    stick = float(pd.concat([field.r1, field.r2]).mean())
    v["run_chance"] = [math.prod(win_chance(stick, o) for o in opp) if opp else np.nan for opp in v.opponents]
    v["series_won"] = v.opponents.map(len)
    hard = -np.log(v.run_chance)
    v["difficulty"] = hard / hard[v.tier == "masters"].mean()
    v["difficulty"] = v.difficulty.fillna(v.groupby("tier").difficulty.transform("mean"))

    votes = pd.read_csv(manual / "fan_trophy_votes.csv").groupby("trophy").value_in_masters.median()
    kind = np.where(v.event.str.contains("LOCK//IN"), "lockin", np.where(v.tier.isin(INTL + ["ewc"]), v.tier, "regional"))
    v["fans"] = [1.0 if k == "masters" else votes[k] for k in kind]

    seen = pd.read_csv(manual / "event_perceived.csv").set_index("event_id")
    is_masters = seen.index.isin(v[v.tier == "masters"].event_id)
    parts = {}
    for col, w in (("peak_viewers", "viewers"), ("prize_usd", "prize")):
        parts[w] = v.event_id.map(seen[col] / seen.loc[is_masters, col].mean())
    a, b = c["perceived_mix"]["viewers"], c["perceived_mix"]["prize"]
    v["perceived"] = (parts["viewers"] * a + parts["prize"] * b).fillna(parts["viewers"]).fillna(c["regional_perceived"])
    m = c["mix"]
    v["value"] = (m["difficulty"] * v.difficulty + m["fans"] * v.fans + m["perceived"] * v.perceived) / sum(m.values())
    v["points"] = v.value / v[v.tier == "masters"].value.mean() * c["points_per_masters"]
    return v.drop(columns="opponents")


def leader_flags(st, manual, matches):
    """Share of the calling each player did at each event.

    igl_history.csv holds dated spells. igl_by_event.csv names (or leaves blank) the leader of a team at one event
    and wins over the spells: a blank or disputed row means nobody gets the credit."""
    h = pd.read_csv(manual / "igl_history.csv")
    spans = collections.defaultdict(list)
    for r in h.itertuples():
        spans[(r.player.lower(), r.team_tag)].append((r.from_date, r.to_date, float(r.share)))
    flags = [max((s for a, b, s in spans.get((str(p).lower(), t), []) if a <= str(d)[:10] <= b), default=0.0)
             for p, t, d in zip(st.player, st.team_tag, st.date)]
    ids = {}
    for m in matches.itertuples():
        ids[(m.event_id, norm(m.t1))], ids[(m.event_id, norm(m.t2))] = m.t1_id, m.t2_id
    named = {}
    for r in pd.read_csv(manual / "igl_by_event.csv", dtype={"vlr_player_id": str}).itertuples():
        named[(r.event_id, ids.get((r.event_id, norm(r.team))))] = r.vlr_player_id if r.sure in ("event", "stint") else None
    return [float(named[(e, t)] == p) if (e, t) in named else f
            for e, t, p, f in zip(st.event_id, st.tid, st.player_id, flags)]


def season_strength(matches):
    """Strength of each team in each season: a region level plus the team's own level inside it.

    The region level is learned only from matches between regions, so beating a weak home league does not
    make a team look like a world contender."""
    out = {}
    m = matches.assign(region=matches.event_name.map(region_of))
    for y, g in m.groupby("year"):
        home = pd.concat([g[["t1_id", "region"]].set_axis(["t", "r"], axis=1), g[["t2_id", "region"]].set_axis(["t", "r"], axis=1)]).dropna()
        home = home.groupby("t").r.agg(lambda s: s.value_counts().index[0]).to_dict()
        teams = sorted(set(g.t1_id) | set(g.t2_id))
        regs = sorted(set(home.values()))
        ix = {t: i for i, t in enumerate(teams)}
        jx = {r: len(teams) + i for i, r in enumerate(regs)}
        X = np.zeros((len(g), len(teams) + len(regs)))
        for k, r in enumerate(g.itertuples()):
            for t, sign in ((r.t1_id, 1), (r.t2_id, -1)):
                X[k, ix[t]] += sign
                if t in home:
                    X[k, jx[home[t]]] += sign
        pull = np.diag([2.0] * len(teams) + [0.5] * len(regs))
        b = np.linalg.solve(X.T @ X + pull, X.T @ np.where(g.winner == 1, 1.0, -1.0))
        for t, i in ix.items():
            out[(y, t)] = (b[i] + (b[jx[home[t]]] if t in home else 0.0), int(np.abs(X[:, i]).sum()))
    return out


def team_impact(st, matches, ridge):
    """Plus-minus: one career number per player, from who won when he played, with teammates and opponents held equal."""
    r = st.dropna(subset=["tid"]).groupby(["event_id", "tid", "player_id"]).rnd.sum().reset_index()
    r["w"] = r.rnd / r.groupby(["event_id", "tid"]).rnd.transform("sum") * 5
    rosters = {k: list(zip(g.player_id, g.w)) for k, g in r.groupby(["event_id", "tid"])}
    ix = {p: i for i, p in enumerate(sorted(r.player_id.unique()))}
    A, y = [], []
    for m in matches.itertuples():
        a, b = rosters.get((m.event_id, m.t1_id)), rosters.get((m.event_id, m.t2_id))
        if not a or not b:
            continue
        row = np.zeros(len(ix))
        for p, w in a:
            row[ix[p]] += w
        for p, w in b:
            row[ix[p]] -= w
        A.append(row)
        y.append(1.0 if m.winner == 1 else -1.0)
    A, y = np.array(A), np.array(y)
    beta = np.linalg.solve(A.T @ A + ridge * np.eye(len(ix)), A.T @ y)
    return pd.Series(beta, index=list(ix)), len(y)


def final_placements(placements, events, st, extra_stats, min_share):
    p = placements[~placements.stage.astype(str).str.contains(r"showmatch|open qualifier|regular season", case=False)]
    p = p.merge(events[["event_id", "tier"]], on="event_id")
    rng = p.placement.map(place_range)
    p["lo"], p["hi"] = rng.str[0], rng.str[1]
    p = p.dropna(subset=["lo"])
    p["width"] = p.hi - p.lo
    p = p.sort_values(["width", "lo"], kind="stable").drop_duplicates(["player_id", "event_id"])
    maps = pd.concat([d[["event_id", "player_id", "team_tag", "maps"]] for d in (st, extra_stats) if d is not None])
    maps = maps.groupby(["event_id", "player_id", "team_tag"]).maps.sum().reset_index()
    maps["share"] = maps.maps / maps.groupby(["event_id", "team_tag"]).maps.transform("max")
    share = maps.groupby(["event_id", "player_id"]).share.max()
    p["maps_share"] = [share.get((e, i), 0.0) for e, i in zip(p.event_id, p.player_id)]
    return p[p.maps_share >= min_share].copy()


def score(cfg, manual, extra_dir=None):
    events = pd.read_csv(CSV / "events.csv")
    placements = pd.read_csv(CSV / "placements.csv", dtype={"player_id": str})
    extra_stats = None
    if extra_dir:
        ev = pd.read_csv(extra_dir / "events.csv")
        ev = ev[ev.tier.isin(["ewc"] + ([FIRST_STRIKE] if cfg["trophies"]["first_strike"] else []))]
        events = pd.concat([events, ev], ignore_index=True)
        # the player pages also list these events' qualifiers ("1st" in a qualifier is not a title): use the main stage only
        placements = placements[~placements.event_id.isin(ev.event_id)]
        xp = pd.read_csv(extra_dir / "extra_placements_pool.csv", dtype={"player_id": str})
        placements = pd.concat([placements, xp[[c for c in placements.columns if c in xp]]], ignore_index=True)
        extra_stats = pd.read_csv(extra_dir / "stage_stats.csv", dtype={"player_id": str})
    placements = placements[placements.event_id.isin(events.event_id)]
    pool = pd.read_csv(CSV / "players.csv", dtype={"player_id": str}).set_index("player_id").player

    st, _ = load_stats()
    st = zscore_within(st)
    matches = run_ratings(load_matches(events, extra_dir))
    st["date"] = st.event_id.map(matches.groupby("event_id").date.min())
    st["tid"] = attach_team_ids(st, placements, matches)
    st["leader"] = leader_flags(st, manual, matches)
    strength = season_strength(matches)
    impact, n_series = team_impact(st, matches, cfg["team_impact"]["ridge"])
    values = title_values(events, matches, placements, manual, cfg)

    # shares of a title: the whole trophy for every starter, more for whoever stood out or led
    sh = cfg["trophies"]["share"]
    st["w_imp"] = st.rnd * np.where(st.playoff, 2.0, 1.0)
    g = st.dropna(subset=["z_rating"]).groupby(["event_id", "team_tag", "player_id"])
    run = g.apply(lambda e: pd.Series({"z": np.average(e.z_rating, weights=e.w_imp), "n": e.rnd.sum(), "leader": e.leader.max()}),
                  include_groups=False).reset_index()
    gap = (run.z - run.groupby(["event_id", "team_tag"]).z.transform("mean")) * run.n / (run.n + sh["k_rounds"])
    run["share"] = sh["base"] + np.maximum((gap * sh["standout_max"]).clip(0, sh["standout_max"]), run.leader * sh["leader_bonus"])
    share = run.sort_values("n").drop_duplicates(["event_id", "player_id"], keep="last").set_index(["event_id", "player_id"]).share
    mvps = pd.read_csv(manual / "mvps_v4.csv", dtype={"event_id": int})
    mvp = {(r.event_id, r.player.lower()) for r in mvps.itertuples()}

    fp = final_placements(placements, events, st, extra_stats, cfg["trophies"]["min_share_of_maps"])
    fp = fp[fp.player_id.isin(pool.index)].merge(values[["event_id", "points"]], on="event_id")
    t = cfg["trophies"]
    major = fp.tier.isin(INTL + ["ewc"])
    kind = np.where(fp.tier == "champions", "champions", np.where(major, "masters", "regional"))
    tables = [t["place_share"][x] for x in kind]
    fp.loc[kind == "regional", "points"] *= t["regional_weight"]
    # a range such as 5th to 8th earns its worst end
    fp["place_share"] = [by_place(tab, int(h)) for tab, h in zip(tables, fp.hi)]
    fp["share"] = [t["share"]["base"] + t["share"]["standout_max"] if (e, n.lower()) in mvp else float(share.get((e, p), 1.0))
                   for e, p, n in zip(fp.event_id, fp.player_id, fp.player)]
    fp["earned"] = fp.points * fp.place_share * fp.share * fp.year.map(t["recency"])

    # results in Champions and Masters playoffs, per series, against how likely each win was
    big = matches[matches.tier.isin(INTL) & matches.playoff]
    res = collections.defaultdict(list)
    for r in big.itertuples():
        p1 = win_chance(r.r1, r.r2)
        won = r.winner == 1
        res[(r.event_id, r.t1_id)].append((1 if won else -1, won - p1))
        res[(r.event_id, r.t2_id)].append((-1 if won else 1, (not won) - (1 - p1)))

    rows = []
    k = cfg["job"]["k_rounds"]
    for pid, g in st[st.player_id.isin(pool.index)].groupby("player_id"):
        g = g.assign(wr=g.rnd * g.w)
        z = {m: shrink(*wavg(g, "z_" + m, "wr"), k) for m in
             ["rating", "adr", "fkpr2", "fk_share", "clutch_pct", "clutch_p100", "kast", "apr2", "neg_dpr"]}
        b = g[g.playoff & g.tier.isin(INTL)]
        teams = g.dropna(subset=["tid"]).drop_duplicates(["event_id", "tid"])
        series = [s for e, i in zip(teams.event_id, teams.tid) for s in res.get((e, i), [])]
        lead = g[(g.leader > 0) & g.tid.notna()].drop_duplicates(["year", "tid"])
        ls = [strength[(y, i)] for y, i in zip(lead.year, lead.tid) if (y, i) in strength]
        best = -9.0
        day = pd.to_datetime(g.date)
        for d in sorted(day.dropna().unique()):
            best = max(best, shrink(*wavg(g[(day >= d) & (day < d + pd.Timedelta(days=365))], "z_rating", "wr"),
                                    cfg["peak_longevity"]["k_rounds"]))
        n = sum(x[1] for x in ls)
        rows.append({
            "player_id": pid, "player": pool[pid], "rounds": int(g.rnd.sum()), "main_role": g.groupby("role").rnd.sum().idxmax(),
            "first_year": int(g.year.min()), "last_year": int(g.year.max()),
            "leader_share": float((g.leader * g.rnd).sum() / g.rnd.sum()),
            "z_rating": z["rating"], "z_adr": z["adr"], "opening": (z["fkpr2"] + z["fk_share"]) / 2,
            "clutch": 0.6 * z["clutch_pct"] + 0.4 * z["clutch_p100"],
            "team_play": 0.5 * z["kast"] + 0.3 * z["apr2"] + 0.2 * z["neg_dpr"],
            "big_play": shrink(*wavg(b, "z_rating", "rnd"), cfg["big_games"]["k_rounds"]),
            "big_series": len(series), "big_net": sum(s[0] for s in series),
            "big_result": sum(s[0] for s in series) / (len(series) + cfg["big_games"]["k_series"]),
            "impact": impact.get(pid, 0.0), "peak12": best, "intl_events": g[g.tier.isin(INTL)].event_id.nunique(),
            "calling_matches": n,
            "calling_raw": sum(a * b for a, b in ls) / (n + cfg["job"]["calling_k_matches"]) if n else np.nan})
    P = pd.DataFrame(rows).set_index("player_id")
    P["trophy_pts"] = fp.groupby("player_id").earned.sum().reindex(P.index).fillna(0)
    ti = fp[(fp.hi == 1) & fp.tier.isin(INTL)]
    P["intl_titles"] = ti.groupby("player_id").size().reindex(P.index).fillna(0).astype(int)
    P["title_shares"] = ti.groupby("player_id").share.apply(lambda s: ", ".join(f"{x:.2f}" for x in s)).reindex(P.index).fillna("")

    mix = cfg["job"]["mix"]
    # measured gap in raw play between leaders and everyone else goes back to leaders for the rounds they called
    play = mix["rating"] * P.z_rating + mix["adr"] * P.z_adr + mix["opening"] * P.opening + mix["clutch"] * P.clutch + mix["team_play"] * P.team_play
    tax = max(0.0, float(play[P.leader_share == 0].mean() - play[P.leader_share >= 0.5].mean()))
    P["play"] = scale(play + tax * P.leader_share)
    P["calling"] = scale(P.calling_raw.dropna()).reindex(P.index)
    q = P.leader_share * cfg["job"]["leader_calling_share"]
    C = pd.DataFrame(index=P.index)
    C["trophies"] = P.trophy_pts / P.trophy_pts.max() * 100
    C["job"] = P.play * (1 - q) + P.calling.fillna(0) * q
    bg = cfg["big_games"]
    # leaders: the same calling share replaces box-score play here too, with results in big games and with calling in the peak
    C["big_games"] = scale(bg["play"] * (1 - q) * scale(P.big_play) + (bg["results"] + bg["play"] * q) * scale(P.big_result))
    C["team_impact"] = scale(P.impact)
    pk = cfg["peak_longevity"]
    peak = scale(P.peak12) * (1 - q) + P.calling.fillna(0) * q
    C["peak_longevity"] = scale(pk["best_12_months"] * peak + pk["international_events"] * scale(P.intl_events))
    W = pd.Series(cfg["categories"], dtype=float)
    P["overall"] = C[W.index] @ W / W.sum()

    rng, M = np.random.default_rng(7), C[W.index].to_numpy()
    lim, runs = cfg["robustness"]["max_weight_change"], cfg["robustness"]["runs"]
    ranks = np.empty((runs, len(P)))
    for i in range(runs):
        w = W.to_numpy() * rng.uniform(1 - lim, 1 + lim, len(W))
        ranks[i] = (-(M @ w)).argsort().argsort() + 1
    P["first_share"] = (ranks == 1).mean(0)
    P["rank_lo"], P["rank_hi"] = np.percentile(ranks, 5, axis=0), np.percentile(ranks, 95, axis=0)
    out = P.join(C.add_prefix("cat_")).sort_values("overall", ascending=False)
    out.insert(0, "rank", range(1, len(out) + 1))
    info = {"calling_tax": tax, "impact_series": n_series, "team_rows_matched": float(st.tid.notna().mean())}
    return out, values.sort_values("points", ascending=False), fp, info


def main():
    warnings.filterwarnings("ignore", category=FutureWarning)
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--manual", type=pathlib.Path, required=True)
    ap.add_argument("--extra-dir", type=pathlib.Path)
    ap.add_argument("--config", type=pathlib.Path, default=ROOT / "config" / "weights_v4.yaml")
    ap.add_argument("--out", type=pathlib.Path, default=ROOT / "scoring" / "out_v4")
    a = ap.parse_args()
    cfg = yaml.safe_load(a.config.read_text())
    out, values, fp, info = score(cfg, a.manual, a.extra_dir)
    a.out.mkdir(parents=True, exist_ok=True)
    out.round(3).to_csv(a.out / "overall_v4.csv")
    values.round(3).to_csv(a.out / "trophy_values_v4.csv", index=False)
    fp.round(3).to_csv(a.out / "trophy_ledger_v4.csv", index=False)
    print(info)
    print(out.head(25)[["rank", "player", "overall", "intl_titles"]].round(1).to_string(index=False))


if __name__ == "__main__":
    main()
