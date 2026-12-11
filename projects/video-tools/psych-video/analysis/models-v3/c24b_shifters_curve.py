"""C24b (draft 9.5): Los Ratones vs Shifters, LEC 2026 Versus week 2: Los Ratones' win chance every minute (c24's model), for the flip graph."""
import json
src = open("c24_los_ratones_flips.py").read()
exec(src[:src.index("rows, credit = [], {}")])
gid, g = next((k, v) for k, v in LR.items() if v["meta"]["GameId"] == "LEC/2026 Season/Versus Season_Week 2_14_1")
side = lr_side(g)
tss = [m * 30000 for m in range(1, int(g["end_ts"] // 30000) + 1)] + [g["end_ts"] - 1]
p = pmany(g, tss); p = p if side == 100 else 1 - p
out = dict(game=g["meta"]["GameId"], opponent="Shifters", side=side, minutes=[round(t / 60000, 2) for t in tss], lr_win=[round(100 * float(x), 1) for x in p])
json.dump(out, open("c24b_shifters_curve.json", "w"), indent=0)
print(min(out["lr_win"]), out["lr_win"][::6])
