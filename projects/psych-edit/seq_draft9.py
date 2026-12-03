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
def P9(name, start=0.0):
    return dict(type="graphic", src=f"_local/p9/{name}-clean.mp4", start=start)
def P9G(name, ids):
    """one plan 9 clip across several lines: it is clocked to the same voice with 0.25 s gaps, so each line plays its share"""
    cum = 0
    for i in ids:
        talk(i, dict(P9(name, cum), span=VO[i] + 0.25), music=False); cum += VO[i] + 0.25
def OLD(name, ids_old, i, k, extra=()):
    """a graphics-v3 clip clocked to draft 8.2's voice: line i plays the part that old line ids_old[k] had"""
    cum = sum(VO8[x] + 0.25 for x in ids_old[:k])
    return dict(G(name, cum), span=VO8[ids_old[k]] + 0.25)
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
talk("O3", G("L03-games-counter"), music=False)
talk("O4", (FP("W23", 1200), 0.35), (X8("I05_DRX_EDG_G2_END", "I05_DRX_EDG_G2_LAST3MIN_5645-5952.mp4", 45), 0.3), (X8("I04_FAKER_RENGAR_NA_BOOTCAMP", "I04_FAKER_RENGAR_NA_BOOTCAMP_0.mp4", 160), 0.35))

# 1. Chovy
talk("1", X8("I01_KNIGHT_TROPHY", "I01_KNIGHT_TROPHY_12630.mp4", 49), X8("I01_KNIGHT_TROPHY", "I01_KNIGHT_TROPHY_12630.mp4", 37))
kclip("K1", [(302.0, 306.5)], tag=("knight", "on stream, a day or two after the final"))  # K-best
talk("2", (dict(type="video", src="_local/lg/clips-2009/chovy2_lane-spacing-zoomed.mp4", start=3), 5.0), (G("L02-chovy-cs-compare", 5.0), VO["2"] - 5.0))
talk("3n", dict(G("L06-07-lane-gold-15", 22.165 - VO8["6"]), span=VO8["6"] + 0.25), music=False)  # the 8.2 lane gold graph (same claim)
talk("4n", P9("P9-4n-lane-model"), music=False)
P9G("P9-5n-lane-slope", ["5n", "6n"])
kclip("K1", [(104.0, 114.5)])  # K-pressure
talk("18n", FP("KPOV", 300))
talk("18n2", MS("footage: 18n2 TF ultimate moment from the final (F26 VOD, PC batch)", FP("KPOV", 1000)))
talk("18n3", P9("P9-18n3-game4-board"), music=False)
_c = 0
for _i in ["T1", "T1b", "T1c", "T1d"]:  # chess v7 is clocked to this scratch voice (CHESS-BEATS-9.md), so it plays straight through
    talk(_i, dict(type="video", src=CHESS, start=_c, rate=1.0), music=False); _c += VO[_i] + 0.25
SEQ.append(dict(kind="card", id="card", shots=[(dict(type="video", src=CHESS, start=_c, rate=1.0), 1.0)], dur=max(0.1, 33.8 - _c), music=False))  # to the lens hit at 33.8 s
kclip("KPOV", [(1578.5, 1588.5)], tag=("knight", "game 4 of the Worlds 2026 final, his own POV"))
MISSING_ASSETS.append("footage: knight's gold card onto Chovy's Akali WITH casters (F26 VOD about 3:11:30-3:15:30, game clock 26:15-26:30) + 6pek-style map zoom edit; stand-in is knight's POV")
talk("T2", P9("P9-T2-roaming-mid"), music=False)
talk("K0", FP("K1", 60))
kclip("K1", [(72.5, 92.5)])  # K-style
talk("19n", P9("P9-19n-series-board"), music=False)
talk("20n", FP("K2", 200))
kclip("K2", [(216.6, 227.2)], tag=("knight", "solo stream after the final"))
talk("21n", MS("graph: 21n Chovy abroad vs home by year (ref WyY g06 in the PC batch)", F(10300)))
talk("8c0", dict(P9("LG-last-video-elo", 2.5), tag=("Mr Poppins", "from my last video")), music=False)  # ay 06:48: brief Elo explanation before its first use
talk("8c", G("L08c-chovy-75-series"), music=False)
talk("8d", P9("P9-8d-above-expected-line"), music=False)
talk("8m", dict(FP("KT25", 2290), tag=("Chovy", "to Chaofun, after losing to KT at Worlds 2025"), quote=["“I tend to get anxious when we lack late-game value or when the game is not going our way.", "This anxiety gets to me, I think, and I start making misplays.”"]), music=False)
talk("8n", P9("P9-8n-mids-gap"), music=False)
talk("V0n", MS("footage: V0n Chovy walking off stage (PC batch)", F(12530, 0.7)))
talk("8b", L("51_spare_geng_msi2024_trophy_lift"), L("43_geng_msi2025_trophy_lift"))
talk("M1", (dict(type="video", src="_local/lg/clips-2009/chovy2_lane-spacing-zoomed.mp4", start=0), 0.5), (F(12520, 0.7), 0.38), (MS("footage: Faker praising Chovy's laning in the T1 lie detector test video (ay 06:48; PC batch #9)", FP("W23", 1200)), 0.12))
talk("M1b", F(12600, 0.8))
MISSING_ASSETS.append("footage: M1-M2 Chovy winning trades in lane, then leaving a wave (PC batch)")
talk("M2", X8("I06_CHOVY_CASS_T1_G4", "I06_CHOVY_CASS_T1_G4_0.mp4", 30))
talk("M4", dict(type="video", src="_local/x6/chovy_lck2026/CHOVY_LCK2026_PO_walkout_2732-2742.mp4", start=0.0, rate=0.8))

# 2. Regions
talk("R1", FP("W23", 1260))
talk("R2", G("LE1-elo-explainer"), music=False)
talk("R3", P9("P9-R3-regions"), music=False)
talk("R4", G("LS3-host-spikes"), music=False)
P9G("P9-R5-t1-geng-worlds", ["R5", "R6"])
talk("R6a", G("LP3b-worlds-rank"), music=False)  # ay 06:48: the rank-into-Worlds graphic ay liked (draft 6 n25)
talk("R6b", (PAGE("faker-promo-comment", FP("W23", 1200)), 0.7), (X8("I02_FAKER_KARINA_SPOT", "I02_FAKER_KARINA_SPOT_full.mp4", 3), 0.3))  # ay 05:25: Karina back, end of peaking

# 3. Nothing to lose
talk("25", RF("1:43"), RF("2:10"))
talk("26", RF("28:30"))
talk("m51", X8("I05_DRX_EDG_G2_END", "I05_DRX_EDG_G2_LAST3MIN_5645-5952.mp4", 38))
MISSING_ASSETS.append("footage: m51 Deft TP re-cut, inhibitor respawn and Nexus on 1 HP shown")
talk("m54n", dict(G("Lm54-55-tilt-bars", 0), span=VO8["m54"] + 0.25), music=False)
talk("28", RF("37:30"))
rclip("37:35", "37:52", tag=("T1", "before the 2022 final"))
talk("29", G("L29-jordet-cite"), G("L30-penalty-goal"), music=False)
talk("28b", G("L28b-drx-odds"), music=False)
talk("32", RF("46:50"))
rclip("47:03.5", "47:16.9", tag=("Ssong", "DRX coach, 2022"))
talk("32b", RF("51:05"))
talk("U1", G("LU1-underdog-counter"), music=False)
talk("U2", P9("P9-U2-underdog-behind"), music=False)
talk("34", FP("TRL", 67), FP("LRH", 2190))
for k, i in enumerate(["35", "36", "37"]):
    talk(i, OLD("L35-40-los-ratones", LRT, i, k), music=False)
talk("38", P9("P9-38-model-maths"), music=False)
talk("39", OLD("L35-40-los-ratones", LRT, "39", 4), music=False)
talk("40", (OLD("L35-40-los-ratones", LRT, "40", 5), 0.5), (FP("LRV", 2558), 0.5))  # ay 05:13: B-roll from "So the team that kept coming back"
SEQ.append(dict(kind="clip", id="clip", src="LRV", pieces=[(2558 + (VO["40"] + 0.25) * 0.5, 2558 + (VO["40"] + 0.25) * 0.5 + 3.0)], bg=None, tag=None, music=False, fadeOut=2.5, vol=0.5))
MISSING_ASSETS.append("footage: Los Ratones after losing to Vitality on the last day (bowing out / handshakes), for 40 and the fade; stand-in is the end of the game")

# 4. Draft mind games
talk("D1", X8("I12_T1_HLE_G2_HL", "I12_T1_HLE_G2_HL_full.mp4", 36), X8("I12_T1_HLE_G2_HL", "I12_T1_HLE_G2_HL_full.mp4", 130))
talk("D1b", MS("footage: D1b 5v5 draft frame then Keria's hooks (PC batch)", X8("I12_T1_HLE_G2_HL", "I12_T1_HLE_G2_HL_full.mp4", 200)))
talk("D2n", P9("P9-D2n-surprise-def"), music=False)
talk("D3n", P9("P9-D3n-surprise-slope"), music=False)
talk("43", GX("L43-draft-head", F(3300)), music=False)
_pre = VO["H1"] - 17.685  # ay 05:25: credit MachineLoLing first, over his own video with our tag; then the board (clocked to the old H1 line)
talk("H1", (dict(X8("I16_MACHINE_BLINDABILITY", "I16_MACHINE_BLINDABILITY_full.mp4", 52), tag=("MachineLoLing", "\"What is Blindability?\" on YouTube")), _pre), (P9("P9-H1-blindable-def"), VO["H1"] - _pre), music=False)
talk("H2", P9("P9-H2-late-picks"), music=False)
talk("EX1n", X8("I05_DRX_EDG_G5_DRAFT", "I05_DRX_EDG_G5_DRAFT_120.mp4", 312))
talk("EX2n", X8("I20_ONER_SYLAS_T1_DK_G4", "I20_ONER_SYLAS_T1_DK_G4_12525.mp4", 395))
talk("53n", X8("I20_ONER_SYLAS_T1_DK_G4", "I20_ONER_SYLAS_T1_DK_G4_12525.mp4", 1405))
talk("53w", MS("graphic: study source scroll, Kahneman & Tversky 1982 investor regret (Jxmy source-scroll style; ay 06:48 why players go comfort)", F(12520, 0.7)), music=False)
talk("B1", (X8("I07_BAUS_VI_LR_KC_HL", "I07_BAUS_VI_LR_KC_HL_full.mp4", 0), 0.35), (MS("footage: Baus Gragas top vs Shifters, LEC 2026 Versus wk 2 (26 Jan), 36:31 first kill in the 5-0 (PC batch #10)", FP("LRV", 2558)), 0.65), music=False)

# 5. Fearless
talk("F1", G("L49g-fearless-grid", v=2), music=False)
talk("F2", P9("P9-F2n-deciders"), music=False)  # ay 05:25: deciders, not games 2-4 (models 14b)
talk("F3", (P9("P9-F3n-scaling"), 0.62), (MS("footage: Zeus last-pick Mundo, game 5 of the MSI 2026 final (HLE vs BLG), PC batch", F(3300)), 0.38), music=False)

# 6. Clutch
talk("C1", G("L18-clutch-list", v=1), music=False)
# ay 06:40 + 06:48: answer C1 with measured clutch plays (PLAN9-DATA section 16)
talk("C2n", MS("graphic: minute-by-minute win-chance model explainer (inputs, 75% accuracy), Jxmy/MachineLoLing style", G("LE1-elo-explainer")), music=False)
talk("C2o", (MS("footage: Worlds 2024 final game 5, T1 vs BLG, Faker Galio fight 28:51 to Baron 30:00 (PC batch #11)", X8("I14_T1_LIFT_2024", "I14_T1_LIFT_2024_full.mp4", 5)), 0.7), (MS("graphic: T1 win chance 61% to 91% line", F(12520, 0.7)), 0.3), music=False)
talk("C3n", MS("footage: Worlds 2026 semifinal game 3, BLG vs T1, Viper catch on Faker 26:48, Bin opens 27:43, Baron 28:17 (PC batch #12) + win-chance 39% to 70% graphic", FP("W23", 1320)))
talk("C3w", MS("footage: same semifinal Baron 28:17 then BLG lifting the trophy", X8("I01_KNIGHT_TROPHY", "I01_KNIGHT_TROPHY_12630.mp4", 0)))
# C2 cut (ay 06:40)
talk("C4", X8("I04_FAKER_RENGAR_NA_BOOTCAMP", "I04_FAKER_RENGAR_NA_BOOTCAMP_0.mp4", 160), X8("I04_FAKER_RENGAR_NA_BOOTCAMP", "I04_FAKER_RENGAR_NA_BOOTCAMP_0.mp4", 330))
# ay 06:41: Faker beat finishes (C4, C6) before the 369 beat (C5, C6b)
talk("C6", P9("P9-C6-worlds-swarm"), music=False)
talk("C5", MS("footage + source: 369 playing Valorant before Worlds 2026 (ay's idea; quote/clip not found from the cloud)", FP("W23", 1320)))
talk("C6b", P9("P9-C6b-worlds-swarm-369"), music=False)

# ending
talk("68", RF("50:24"))
rclip("50:29", "50:45", tag=("Deft", "DRX AD carry"))
SEQ.append(dict(kind="card", id="card", shots=[(dict(type="outro", lines=["", "Not endorsed by Riot Games. League of Legends footage \u00a9 Riot Games."]), 1.0)], dur=3.0, music=False))  # ay 05:25: no recap or sign-off (ay records a personal outro later); the Riot line stays (standing rule)
