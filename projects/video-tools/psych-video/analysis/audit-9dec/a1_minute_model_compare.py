"""A1 (audit 9 Dec): is the script's minute-by-minute win-chance model (c21: one logistic regression, 1,034 Worlds/MSI
games 2021-26) as good as it can be, and is "picks the winner three times in four" the right way to describe it?
Every model is tested leave-one-event-out (each event's games are scored by a model that never saw that event), as c21.
Models: (a) c21 as is; (b) gold + XP only (the 'base stats' baseline); (c) c21's features with every coefficient allowed
to change with the game minute (features x phase dummies: 0-10, 10-20, 20-30, 30+); (d) gradient boosting
(HistGradientBoosting, sklearn), the family Riot/AWS use on the broadcast (xgboost).
Scores: log loss and Brier (lower is better), accuracy, and calibration error (ECE: mean gap between predicted and actual
win rate, 10 bins) overall and by phase. Also the sign check: what each model says a Baron is worth."""
import sys, json, numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import log_loss, brier_score_loss
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/audit-9dec"); import a0_load as L
D = pd.read_pickle("/tmp/claude-0/audit_frames.pkl")
F = L.FEAT
D["phase"] = pd.cut(D.t, [0, 10, 20, 30, 200], labels=["0-10", "10-20", "20-30", "30+"]).astype(str)
for ph in ["10-20", "20-30", "30+"]:
    for f in F: D[f"{f}__{ph}"] = D[f] * (D.phase == ph)
FX = F + [f"{f}__{ph}" for ph in ["10-20", "20-30", "30+"] for f in F]
specs = {
    "a_c21_logistic": (F, lambda: LogisticRegression(C=1.0, max_iter=5000)),
    "b_gold_xp_only": (["gd", "gd_late", "xpd", "xpd_late"], lambda: LogisticRegression(C=1.0, max_iter=5000)),
    "c_logistic_by_phase": (FX, lambda: LogisticRegression(C=1.0, max_iter=8000)),
    "d_gradient_boosting": (F + ["t"], lambda: HistGradientBoostingClassifier(max_iter=300, learning_rate=0.05, max_leaf_nodes=15, min_samples_leaf=80, l2_regularization=1.0)),
}
def ece(y, p, bins=10):
    b = np.clip((p * bins).astype(int), 0, bins - 1); e = 0
    for k in range(bins):
        m = b == k
        if m.any(): e += m.mean() * abs(p[m].mean() - y[m].mean())
    return e
out = {}
for name, (cols, mk) in specs.items():
    p = np.full(len(D), np.nan)
    for ev in D.event.unique():
        tr, te = D.event != ev, D.event == ev
        m = mk().fit(D.loc[tr, cols], D.loc[tr, "blue_win"]); p[te.values] = m.predict_proba(D.loc[te, cols])[:, 1]
    D["p_" + name] = p; y = D.blue_win.values
    r = dict(log_loss=round(log_loss(y, p), 4), brier=round(brier_score_loss(y, p), 4), accuracy=round(100 * ((p > .5) == y).mean(), 1), ece_pts=round(100 * ece(y, p), 2))
    r["by_phase"] = {ph: dict(frames=int((D.phase == ph).sum()), accuracy=round(100 * (((p > .5) == y)[(D.phase == ph).values]).mean(), 1),
                              log_loss=round(log_loss(y[(D.phase == ph).values], p[(D.phase == ph).values]), 4),
                              ece_pts=round(100 * ece(y[(D.phase == ph).values], p[(D.phase == ph).values]), 2)) for ph in ["0-10", "10-20", "20-30", "30+"]}
    out[name] = r; print(name, {k: v for k, v in r.items() if k != "by_phase"})
# what is a Baron worth? same game state, blue takes Baron at 25 min with a 2k lead (gold from Baron already in the lead)
full = LogisticRegression(C=1.0, max_iter=5000).fit(D[F], D.blue_win)
out["c21_coefficients_refit_all"] = dict(zip(F, np.round(full.coef_[0], 3)))
def at(**kw):
    s = dict(t=25, gd=2.0, xpd=1.5, kd=3, td=2, inh=0, inh_down=0, drag=1, soul=0, elder=0, baron=0, grubs=1, herald=0, atak=0); s.update(kw)
    return pd.DataFrame([L.feats(s)], columns=F)
base_ = at(); bar = at(baron=1, gd=3.5, td=3)
out["sanity_baron_25min"] = {"c21: 2k up, no baron": round(float(full.predict_proba(base_)[0, 1]), 3),
                             "c21: after baron (+1.5k gold, +1 tower, buff on)": round(float(full.predict_proba(bar)[0, 1]), 3),
                             "c21: same gold, buff on vs off": [round(float(full.predict_proba(at(baron=1))[0, 1]), 3), round(float(full.predict_proba(at(baron=0))[0, 1]), 3)]}
gb = HistGradientBoostingClassifier(max_iter=300, learning_rate=0.05, max_leaf_nodes=15, min_samples_leaf=80, l2_regularization=1.0).fit(D[F + ["t"]], D.blue_win)
def atg(**kw): x = at(**kw); x["t"] = 25; return x
out["sanity_baron_25min_boosting"] = {"2k up, no baron": round(float(gb.predict_proba(atg())[0, 1]), 3), "after baron": round(float(gb.predict_proba(atg(baron=1, gd=3.5, td=3))[0, 1]), 3),
                                      "same gold, buff on vs off": [round(float(gb.predict_proba(atg(baron=1))[0, 1]), 3), round(float(gb.predict_proba(atg(baron=0))[0, 1]), 3)]}
D[["gid", "event", "t", "blue_win"] + [c for c in D.columns if c.startswith("p_")]].to_pickle("/tmp/claude-0/audit_frames_preds.pkl")
json.dump(out, open("/mnt/project-files/psych-video/analysis/audit-9dec/a1_minute_model_compare.json", "w"), indent=1)
print(json.dumps({k: v for k, v in out.items() if k.startswith("sanity") or k.startswith("c21_coef")}, indent=1))
for n in specs: print(n, out[n]["by_phase"])
