# Draft 9 cut (3 Dec, ay 04:56 "make the new draft ... I just want to see it in motion"; plus ay 05:03 no nameplate, 05:09
# underdogs from behind, 05:12 model maths on 38, 05:13 B-roll and fade on 40). Lines: draft-v9/scratch-vo/lines-plan9.json
# (+ Los Ratones 34-40 from SCRIPT-9.md, 38/39 rewritten); plan: draft-v9/PLAN-AND-SCRIPT-9.md section 5; references:
# draft-v9/SHOT-REF-TABLE-9.md. Run with PSYCH_VO=draft-v9/vo PSYCH_SEQ=seq_draft9.py plan_psych9.py.
# MS(): footage or a graph still waiting on the PC batch (PC-JOB-REFS-9.md + plan section 7); the stand-in is listed.
import csv as _csv
VO8 = {r["id"]: float(r["seconds"]) for r in _csv.DictReader(open(PV + "/draft-v8/vo/timing.csv"))}


def GX(name, fb):
    if have_g(name + "-clean") or have_g(name): return G(name)
    MISSING_ASSETS.append("graphic " + name); return fb
def MS(what, fb):
    MISSING_ASSETS.append(what); return fb
def X8(key, file, start, rate=1.0, dim=0):
    return dict(type="video", src=f"_local/x8/proxy/{key}/{file}", start=start, rate=rate, dim=dim)
def PF9(folder, file, start, rate=1.0, dim=0):
    """a plan 9 download (footage/plan9, ay's PC batch 3 Dec)"""
    return dict(type="video", src=f"_local/p9f/{folder}/{file}", start=start, rate=rate, dim=dim)
def LAB(name, start=0.0):
    """graph lab rebuild (graphics thread, overnight 3 Dec), same voClock9 slot as the P9 clip it replaces"""
    return dict(type="graphic", src=f"_local/lab/{name}-clean.mp4", start=start)
def P9(name, start=0.0):
    return dict(type="graphic", src=f"_local/p9/{name}-clean.mp4", start=start)
def P9G(name, ids):
    """one plan 9 clip across several lines: it is clocked to the same voice with 0.25 s gaps, so each line plays its share"""
    cum = 0
    for i in ids:
        talk(i, dict(P9(name, cum), span=VO[i] + 0.25), music=False); cum += VO[i] + 0.25
def OLD(name, ids_old, i, k, extra=(), vo=None):
    """a graphics-v3 clip clocked to a voice (draft 8.2's by default): line i plays the part that old line ids_old[k] had"""
    vo = vo or VO8
    cum = sum(vo[x] + 0.25 for x in ids_old[:k])
    return dict(G(name, cum), span=vo[ids_old[k]] + 0.25)
import json as _json, re as _re
_TXT = {x["id"]: x["text"] for x in _json.load(open(PV + "/draft-v9/scratch-vo/lines-plan9.json"))}
def AT(i, word, nth=1):
    """seconds into line i where `word` (nth time) is said, by word share of the line (the scratch voice is even)"""
    ws = [_re.sub(r"[^a-z0-9.']", "", w.lower()) for w in _TXT[i].split()]; c = 0
    for k, w in enumerate(ws):
        if w.strip(".") == word.lower(): c += 1
        if c == nth: return VO[i] * k / len(ws)
    raise KeyError(f"{word} not in line {i}")
def PRE(i, foot, word, graph, nth=1):
    """draft 9.1 (quality gate T4): footage under the opening sentence, then the graph from the sentence with its data,
    started at the same point of its own clock so it stays on the words"""
    t = AT(i, word, nth)
    g = dict(graph); g["start"] = g.get("start", 0) + t
    talk(i, (foot, t), (g, VO[i] - t), music=False)
CHESS = "_local/chess/v7/chess-test-v7-half.mp4"
def CHS(a, b, i):
    """chess v6 from a to b seconds, stretched over line i (stand-in until the chess thread's 34 s v7)"""
    return dict(type="video", src=CHESS, start=a, rate=(b - a) / (VO[i] + 0.25))
def WR(i, parts):
    """riddle text clause by clause, each on screen from the word it starts on (word share of the line)"""
    n = sum(len(p.split()) for p in parts); out, c = [], 0
    for k, p in enumerate(parts):
        t0 = VO[i] * c / n; c += len(p.split()); t1 = VO[i] * c / n if k < len(parts) - 1 else VO[i] + 0.25
        out.append((t0, t1, p))
    return out
LRT = ["35", "36", "37", "38", "39", "40"]

# opening
talk("O1", WORDS(WR("O1", ["WHAT DO YOU CALL A MID LANER", "WHO'S BEEN THE BEST LANER IN KOREA FOR FIVE YEARS,", "WON MSI TWICE,", "AND STILL HASN'T WON WORLDS?"]), bg=F(12520, 0.7), size=84))
talk("O2", MS("footage: O2 real 'Chovy choked' comment cards (lowmoch 25:03 ref + comments, PC batch)", F(12530, 0.8)))
talk("O3", LAB("LAB-O3-games-wall"), music=False)  # graph lab: the wall of games fills on "went"
talk("O4", (FP("W23", 1200), 0.35), (X8("I05_DRX_EDG_G2_END", "I05_DRX_EDG_G2_LAST3MIN_5645-5952.mp4", 120), 0.3), (X8("I04_FAKER_RENGAR_NA_BOOTCAMP", "I04_FAKER_RENGAR_NA_BOOTCAMP_0.mp4", 60), 0.35))

# 1. Chovy
talk("1", X8("I01_KNIGHT_TROPHY", "I01_KNIGHT_TROPHY_12630.mp4", 49), X8("I01_KNIGHT_TROPHY", "I01_KNIGHT_TROPHY_12630.mp4", 37))
kclip("K1", [(302.0, 306.5)], tag=("knight", "on stream, a day or two after the final"))  # K-best
talk("2", (dict(type="video", src="_local/lg/clips-2009/chovy2_lane-spacing-zoomed.mp4", start=3), 5.0), (G("L02-chovy-cs-compare", 5.0), VO["2"] - 5.0))
PRE("3n", F(3250), "out", P9("P9-3n-lanes-lost"))  # 9.1 council 4a1: the claim is lanes lost by 1,000+, not the final's gold bars
talk("4n", LAB("LAB-4n-lane-model"), music=False)  # graph lab: gold opens alone on "calls" (audit Q8)
P9G("P9-5n-lane-slope", ["5n", "6n"])
kclip("K1", [(104.0, 114.5)])  # K-pressure
talk("18n", FP("KPOV", 300))
talk("18n2", MS("footage: 18n2 TF ultimate moment from the final (F26 VOD, PC batch)", FP("KPOV", 1000)))
PRE("18n3", FP("KPOV", 1500), "cost", LAB("LAB-18n3-game4"))
_c = 0
for _i in ["T1", "T1b", "T1c", "T1d"]:  # chess v7 is clocked to this scratch voice (CHESS-BEATS-9.md), so it plays straight through
    talk(_i, dict(type="video", src=CHESS, start=_c, rate=1.0), music=False); _c += VO[_i] + 0.25
SEQ.append(dict(kind="card", id="card", shots=[(dict(type="video", src=CHESS, start=_c, rate=1.0), 1.0)], dur=max(0.1, 33.8 - _c), music=False))  # to the lens hit at 33.8 s
pclip(PF9("07_F26_game4_goldcard", "F26_G4_goldcard_clock26m06-27m41_3m12m20-3m13m55.mp4", 12.0), 16.0, tag=("knight", "game 4 of the Worlds 2026 final"))  # plan 9 #7: the gold card fight to Chovy's death, casters on
talk("T2", P9("P9-T2-roaming-mid"), music=False)
talk("K0", FP("K1", 60))
kclip("K1", [(72.5, 92.5)])  # K-style
PRE("19n", F(7300), "died", LAB("LAB-19n-final"))
talk("20n", FP("K2", 200))
kclip("K2", [(216.6, 227.2)], tag=("knight", "solo stream after the final"))
talk("21n", LAB("LAB-21n-changed"), music=False)  # graph lab, ref WyY g06
talk("8c0", dict(P9("LG-last-video-elo", 6), tag=("Mr Poppins", "from my last video", 900)), music=False)  # ay 06:48: brief Elo explanation before its first use
talk("8c", LAB("LAB-8c-every-series"), music=False)  # graph lab (was L08c, revert by restoring this line from git)
talk("8d", P9("P9-8d-above-expected-line"), music=False)
talk("8m", dict(FP("KT25", 2290), tag=("Chovy", "to Chaofun, after losing to KT at Worlds 2025"), quote=["“I tend to get anxious when we lack late-game value or when the game is not going our way.", "This anxiety gets to me, I think, and I start making misplays.”"]), music=False)
PRE("8n", FP("KT25", 2300), "then", LAB("LAB-8n-mids-gap"))
talk("V0n", MS("footage: V0n Chovy walking off stage (PC batch)", F(10300, 0.7)))
talk("8b", L("51_spare_geng_msi2024_trophy_lift"), L("43_geng_msi2025_trophy_lift"))
talk("M1", (dict(type="video", src="_local/lg/clips-2009/chovy2_lane-spacing-zoomed.mp4", start=9), 0.4), (F(3600, 0.7), 0.45), (F(3700, 0.7), 0.15))
pclip(PF9("09_faker_lie_detector", "EWC_SettleInParis_ep2_1m45-2m10.mp4", 2.0), 12.6, tag=("Faker", "lie detector test with Chovy, Esports World Cup 2026"))  # plan 9 #9, ay 06:48
talk("M1b", F(12600, 0.8))
MISSING_ASSETS.append("footage: M1-M2 Chovy winning trades in lane, then leaving a wave (PC batch)")
_m2 = AT("M2", "in"); talk("M2", (X8("I06_CHOVY_CASS_T1_G4", "I06_CHOVY_CASS_T1_G4_0.mp4", 47), _m2), (LAB("LAB-M2-record"), VO["M2"] - _m2), music=False)  # 9.1 stills: from 30 s showed Faker, 47 s is Chovy on the draft cam  # graph lab record counter, its frame 0 is "In the games"  # council 9 6.1 (ay OK 09:43): 81 vs 71 on screen
talk("M4", dict(type="video", src="_local/x6/chovy_lck2026/CHOVY_LCK2026_PO_walkout_2732-2742.mp4", start=0.0, rate=0.8))

# 2. Regions
talk("R1", FP("W23", 1260))
talk("R2", P9("P9-R2-elo-regions"), music=False)  # 9.1 council 4a5: LCK vs LEC, not the final's two teams
talk("R3", P9("P9-R3-regions"), music=False)
talk("R4", G("LS3-host-spikes"), music=False)
P9G("P9-R5-t1-geng-worlds", ["R5", "R6"])
talk("R6a", LAB("LAB-R6a-worlds-rank"), music=False)  # same graphic ay liked (LP3b), re-clocked to this voice by the graph lab; old: PRE('R6a', FP('W23', 2150), 'by', dict(G('LP3b-worlds-rank'), rate=0.75))  # ay 06:48: the rank-into-Worlds graphic ay liked (draft 6 n25)
talk("R6b", (PAGE("faker-promo-comment", FP("W23", 1700)), 0.7), (X8("I02_FAKER_KARINA_SPOT", "I02_FAKER_KARINA_SPOT_full.mp4", 3), 0.3))  # ay 05:25: Karina back, end of peaking

# 3. Nothing to lose
talk("25", RF("1:43"), RF("2:10"))
talk("26", RF("28:30"))
talk("m51", X8("I05_DRX_EDG_G2_END", "I05_DRX_EDG_G2_LAST3MIN_5645-5952.mp4", 38))
MISSING_ASSETS.append("footage: m51 Deft TP re-cut, inhibitor respawn and Nexus on 1 HP shown")
talk("m54n", dict(G("Lm54-55-tilt-bars", 0), span=VO8["m54"] + 0.25), music=False)
talk("28", RF("37:30"))
rclip("37:35", "37:52", tag=("T1", "before the 2022 final"))
talk("29", (LAB("LAB-29-penalty-cite"), 11.3), (G("L30-penalty-goal"), VO["29"] - 11.3), music=False)  # graph lab cite runs to "when"
talk("28b", G("L28b-drx-odds"), music=False)
talk("32", RF("46:50"))
rclip("47:03.5", "47:16.9", tag=("Ssong", "DRX coach, 2022"))
talk("32b", RF("51:02.0"))  # 9.1 stills: 51:04.4 ended dark
talk("U1", LAB("LAB-U1-underdog-dots"), music=False)  # graph lab (was LU1)
talk("U2", LAB("LAB-U2-one-in-five"), music=False)  # graph lab: ahead vs behind, then 1 in 5
talk("34", FP("TRL", 67), FP("LRH", 2190))
_g35 = OLD("L35-40-los-ratones", LRT, "35", 0, vo=VO); _g35.pop("span", None); _g35["start"] += 1.6
talk("35", (FP("LRH", 1500), 1.6), (_g35, VO["35"] - 1.6), music=False)  # 9.1 gate T4: Los Ratones footage before the strip fills
for k, i in enumerate(["36", "37"], start=1):
    talk(i, OLD("L35-40-los-ratones", LRT, i, k, vo=VO), music=False)
talk("38", LAB("LAB-38-model-maths"), music=False)  # graph lab: no empty opening (council 6.5)
talk("39", (dict(OLD("L35-40-los-ratones", LRT, "39", 4, vo=VO), span=0.55 * (VO["39"] + 0.25)), 0.55), (P9("P9-39-ahead-big", 0.55 * (VO["39"] + 0.25)), 0.45), music=False)  # 9.1 council 4a6: the -5 points on screen
talk("40", (dict(OLD("L35-40-los-ratones", LRT, "40", 5, vo=VO), span=0.5 * (VO["40"] + 0.25)), 0.5), (PF9("08_LRV_after", "LR_voicecomms_last_game_facecams_26m30-27m11.mp4", 20), 0.5))  # ay 05:13: B-roll from "So the team that kept coming back"
SEQ.append(dict(kind="clip", id="clip", src="LRV", pieces=[(2558 + (VO["40"] + 0.25) * 0.5, 2558 + (VO["40"] + 0.25) * 0.5 + 3.0)], bg=None, tag=None, music=False, fadeOut=2.5, vol=0.5))

# 4. Draft mind games
talk("D1", X8("I12_T1_HLE_G2_HL", "I12_T1_HLE_G2_HL_full.mp4", 36), X8("I12_T1_HLE_G2_HL", "I12_T1_HLE_G2_HL_full.mp4", 130))
talk("D1b", PF9("14_keria_blitz", "T1_HLE_G2_HL_keria_hook_4m08-4m30.mp4", 0))
PRE("D2n", FP("W23", 2600), "for", LAB("LAB-D2n-surprise-def"))
talk("D3n", P9("P9-D3n-surprise-slope"), music=False)
talk("43", GX("L43-draft-head", F(3300)), music=False)
_pre = VO["H1"] - 17.685  # ay 05:25: credit MachineLoLing first, over his own video with our tag; then the board (clocked to the old H1 line)
talk("H1", (dict(X8("I16_MACHINE_BLINDABILITY", "I16_MACHINE_BLINDABILITY_full.mp4", 70), tag=("MachineLoLing", "\"What is Blindability?\" on YouTube", 900)), _pre), (LAB("LAB-H1-blindable", _pre), VO["H1"] - _pre), music=False)
PRE("H2", X8("I05_DRX_EDG_G5_DRAFT", "I05_DRX_EDG_G5_DRAFT_120.mp4", 150), "if", LAB("LAB-H2-late-picks"))
talk("EX1n", X8("I05_DRX_EDG_G5_DRAFT", "I05_DRX_EDG_G5_DRAFT_120.mp4", 312))
talk("EX2n", X8("I20_ONER_SYLAS_T1_DK_G4", "I20_ONER_SYLAS_T1_DK_G4_12525.mp4", 395))
talk("53n", X8("I20_ONER_SYLAS_T1_DK_G4", "I20_ONER_SYLAS_T1_DK_G4_12525.mp4", 1405))
talk("53w", LAB("LAB-53w-regret"), music=False)  # graph lab, Kahneman and Tversky regret
talk("B1", (X8("I07_BAUS_VI_LR_KC_HL", "I07_BAUS_VI_LR_KC_HL_full.mp4", 25), 0.35), (PF9("10_baus_gragas", "LR_SHFT_W2D3_38m33-43m03.mp4", 208), 0.65), music=False)

# 5. Fearless
talk("F1", G("L49g-fearless-grid", v=2), music=False)
talk("F2", LAB("LAB-F2-deciders"), music=False)  # ay 05:25: deciders, not games 2-4 (models 14b)
_f3a, _f3b = AT("F3", "in"), AT("F3", "zeus's") if "zeus's" in _TXT["F3"].lower() else 0.62 * VO["F3"]
talk("F3", LAB("LAB-F3-scaling"), music=False)  # graph lab, ends on the Zeus Mundo card

# 6. Clutch
talk("C1", G("L18-clutch-list-c1", v=1), music=False)  # 9.1: lights Bin and Faker as C1 names them
talk("C1w", G("L18-clutch-list-c1", VO["C1"] + 0.25, v=1), music=False)  # council 9 6.4 (ay OK 09:43): the score does not carry over
# ay 06:40 + 06:48: answer C1 with measured clutch plays (PLAN9-DATA section 16)
talk("C2n", P9("P9-C2n-minute-model"), music=False)
_c2o = VO["C2o"]; _c3n = VO["C3n"]
talk("C2o", (P9("P9-C2o-swing-galio"), 0.26), (PF9("11_faker_galio_2024", "W24F_G5_44m09-46m04.mp4", 21), 0.44), (P9("P9-C2o-swing-galio", 0.70 * _c2o), 0.30), music=False)
talk("C3n", (P9("P9-C3n-swing-bin"), 0.38), (PF9("12_blg_t1_sf_g3", "W26SF_G3_clock26m35-28m30_1m57m31-1m59m26.mp4", 13), 0.38), (P9("P9-C3n-swing-bin", 0.76 * _c3n), 0.24), music=False)
talk("C3w", (PF9("12_blg_t1_sf_g3", "W26SF_G3_clock26m35-28m30_1m57m31-1m59m26.mp4", 99), 0.5), (X8("I01_KNIGHT_TROPHY", "I01_KNIGHT_TROPHY_12630.mp4", 0), 0.5))
# C2 cut (ay 06:40)
talk("C4", X8("I04_FAKER_RENGAR_NA_BOOTCAMP", "I04_FAKER_RENGAR_NA_BOOTCAMP_0.mp4", 180), X8("I04_FAKER_RENGAR_NA_BOOTCAMP", "I04_FAKER_RENGAR_NA_BOOTCAMP_0.mp4", 330))
# ay 06:41: Faker beat finishes (C4, C6) before the 369 beat (C5, C6b)
talk("C6", P9("P9-C6-worlds-swarm"), music=False)
talk("C5", MS("footage + source: 369 playing Valorant before Worlds 2026 (ay's idea; quote/clip not found from the cloud)", FP("W23", 1900)))
talk("C6b", LAB("LAB-C6b-369-vs-bin"), music=False)  # graph lab: month grid, then 369 vs Bin

# ending
talk("68", RF("50:24"))
rclip("50:29", "50:45", tag=("Deft", "DRX AD carry"))
SEQ.append(dict(kind="card", id="card", shots=[(dict(type="outro", lines=["", "Not endorsed by Riot Games. League of Legends footage \u00a9 Riot Games."]), 1.0)], dur=3.0, music=False))  # ay 05:25: no recap or sign-off (ay records a personal outro later); the Riot line stays (standing rule)
