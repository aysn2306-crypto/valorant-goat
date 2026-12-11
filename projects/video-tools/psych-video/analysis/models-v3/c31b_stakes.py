"""C31b: add series stakes. Series leverage of a game = P(win series | win this game) - P(win series | lose it), with each
remaining game a coin flip (Bo5: 0-0 = 0.375... 2-2 = 1.0). Series swing = the play's win-chance swing x leverage, i.e. how
much that 2-minute window moved the team's chance of winning the series (a final: the trophy)."""
import json, pandas as pd, re, sys
from functools import lru_cache
R = pd.read_csv("c31_swings_ctx.csv").drop(columns=["round"]); SB = pd.DataFrame(json.load(open("/mnt/project-files/psych-video/analysis/models-v3/c31_data/scoreboard.json"))); SB["N"] = SB["N GameInMatch"].astype(int)
@lru_cache(None)
def W(a, b, n):
    if a >= n: return 1.0
    if b >= n: return 0.0
    return 0.5 * W(a + 1, b, n) + 0.5 * W(a, b + 1, n)
FINALS = set()  # MSI Bracket Round 4_1 = upper final, 4_2 = lower final; the grand final is "Finals_1"
RND = lambda g: "grand final" if "_Finals_" in g else "upper final" if "Round 4_1" in g else "lower final" if "Round 4_2" in g else "semifinal" if "Semi" in g else "quarterfinal" if "Quarter" in g else "bracket"
def lev(r):
    s = SB[SB.GameId == r.game].iloc[0]; allg = SB[SB.MatchId == s.MatchId]; n = int(allg.WinTeam.value_counts().max())
    a, b = map(int, r.series_before.split("-")); l = W(a + 1, b, n) - W(a, b + 1, n)
    final = bool(re.search(r"_Finals_", r.game)) or s.MatchId in FINALS
    return pd.Series(dict(best_of=2 * n - 1, leverage=round(l, 3), series_swing=round(r.swing120 * l, 1), final=final, round=RND(r.game)))
R = pd.concat([R, R.apply(lev, axis=1)], axis=1); R.to_csv(sys.argv[1], index=False)
W_ = R[R.won_game].copy()
pd.set_option("display.width", 320)
cols = ["game", "team", "opponent", "start", "p_before", "p_after", "swing120", "swing60", "series_before", "stakes", "final", "leverage", "series_swing", "won_series"]
print("BY SERIES SWING (winner side):"); print(W_.sort_values("series_swing", ascending=False).head(20)[cols].to_string())
print("\nFINALS ONLY:"); print(W_[W_.final].sort_values("swing120", ascending=False).head(15)[cols].to_string())
print("\nFROM <=15% (winner side):"); print(W_[W_.p_before <= 15].sort_values("swing120", ascending=False).head(15)[cols].to_string())
