"""M7 Momentum, two proper nulls.
(1) 'Stomp' check under the learning null from m3 (random-effects model): after winning the previous game in under
    27 minutes, does a team win the next more than a model that has learned from that stomp expects?
(2) Exact permutation (Wald-Wolfowitz runs idea, conditional on the final score and the stopping rule, which also
    removes the Miller-Sanjurjo small-sample bias): under 'no momentum', every order of the games before the last one
    is equally likely. Count 'repeats' (same winner as the game before) and compare with the exact null.
(3) 5-game losing streak in 100 games at 50%: exact chance by dynamic programming (script line m58)."""
import sys, json, numpy as np, pandas as pd
from itertools import permutations
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v2"); import base
S = base.series(); S = S[S.need >= 2].reset_index(drop=True)
D = pd.read_csv("series_games_with_learning_null.csv.gz")
D["len"] = np.concatenate([np.array(s.lens, dtype=float) for s in S.itertuples()])
D["prev_len"] = D.groupby("sid")["len"].shift(1)
A = D[D.prev != 0].copy(); flip = A.prev == -1
A.loc[flip, "y"] = 1 - A.loc[flip, "y"]; A.loc[flip, "p_learn"] = 1 - A.loc[flip, "p_learn"]; A.loc[flip, "p_elo"] = 1 - A.loc[flip, "p_elo"]
rng = np.random.default_rng(11); out = {}
def cmp(d):
    o, a = d.y.values, d.p_learn.values
    bs = [np.mean((o - a)[i]) for i in [rng.integers(0, len(o), len(o)) for _ in range(2000)]]
    return dict(games=len(d), actual=round(100 * o.mean(), 1), learning_null=round(100 * a.mean(), 1),
                above=round(100 * (o - a).mean(), 1), ci=[round(100 * x, 1) for x in np.percentile(bs, [2.5, 97.5])])
out["after_any_win"] = cmp(A)
out["after_a_stomp_win_under_27min"] = cmp(A[A.prev_len < 27])
out["after_a_long_win_35min_plus"] = cmp(A[A.prev_len >= 35])
out["best_of_fives_only_after_win"] = cmp(A[A.need == 3])
# (2) exact conditional permutation null
obs = exp = var = 0.0; nser = 0
cache = {}
for s in S.itertuples():
    seq = s.seq; n = len(seq)
    if n < 3: continue
    head = tuple(seq[:-1]); last = seq[-1]
    key = (tuple(sorted(head)), last)
    if key not in cache:
        perms = set(permutations(head))
        # valid orders: nobody reaches the needed wins before the last game
        need = s.need; vals = []
        for pm in perms:
            full = list(pm) + [last]; a = b = 0; ok = True
            for i, x in enumerate(full[:-1]):
                a += x; b += 1 - x
                if a >= need or b >= need: ok = False; break
            if ok: vals.append(sum(full[i] == full[i - 1] for i in range(1, n)))
        cache[key] = (np.mean(vals), np.var(vals)) if vals else None
    if cache[key] is None: continue
    m_, v_ = cache[key]
    obs += sum(seq[i] == seq[i - 1] for i in range(1, n)); exp += m_; var += v_; nser += 1
out["runs_test_exact"] = dict(series=nser, repeats_observed=int(obs), repeats_expected_no_momentum=round(exp, 1),
                              z=round((obs - exp) / np.sqrt(var), 2),
                              plain="more repeats than expected = momentum; fewer = teams bounce back")
# (2b) time-reversal test for the stomp effect: strength is symmetric in time, momentum only points forward.
# forward = stomp-won game k, won game k+1; backward = stomp-won game k+1, had won game k. Only pairs where game k+1
# is not the last game (so the stopping rule doesn't pick the stronger team), split by side in the other game.
fw, bw = [], []
for s in S.itertuples():
    q, bl, ln = s.seq, s.blue_a, s.lens; n = len(q)
    for k in range(n - 2):          # pair (k, k+1), with k+1 <= n-2 (not the last game)
        if ln[k] < 27:              # stomp in game k
            win = q[k]; other_blue = bl[k + 1] if win == 1 else 1 - bl[k + 1]
            fw.append((int(q[k + 1] == win), other_blue))
        if ln[k + 1] < 27:          # stomp in game k+1
            win = q[k + 1]; other_blue = bl[k] if win == 1 else 1 - bl[k]
            bw.append((int(q[k] == win), other_blue))
fw, bw = np.array(fw), np.array(bw)
tr = {}
for lab, a in (("forward_stomp_then_next", fw), ("backward_stomp_then_previous", bw)):
    tr[lab] = dict(pairs=len(a), won_pct=round(100 * a[:, 0].mean(), 1),
                   on_blue=round(100 * a[a[:, 1] == 1, 0].mean(), 1), on_red=round(100 * a[a[:, 1] == 0, 0].mean(), 1))
out["stomp_time_reversal"] = tr
# (3) streak maths
def p_run(n, k, p=0.5):
    # chance of at least one run of k losses in n games
    st = np.zeros(k); st[0] = 1.0; hit = 0.0
    for _ in range(n):
        new = np.zeros(k); new[0] = st.sum() * (1 - p)       # a win resets the run
        for j in range(k - 1): new[j + 1] += st[j] * p
        hit += st[k - 1] * p; st = new
    return hit
out["chance_5_loss_streak_in_100_at_50pct"] = round(100 * p_run(100, 5), 1)
out["chance_5_loss_streak_in_50_at_50pct"] = round(100 * p_run(50, 5), 1)
out["chance_7_loss_streak_in_100_at_50pct"] = round(100 * p_run(100, 7), 1)
json.dump(out, open("m7_momentum.json", "w"), indent=1)
print(json.dumps(out, indent=1))
