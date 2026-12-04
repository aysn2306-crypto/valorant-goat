# Draft 9.2 cut (4 Dec, ay 01:04 "Just make all the changes"). Script: draft-v9/SCRIPT-10.md, voice draft-v9/vo10 (scratch),
# notes: AY-NOTES-DRAFT9-1.md, AY-NOTES-DRAFT9-1b.md (F1-F6, G1-G24, S1-S7), INTRO-PROPOSAL-9-2.md, KNIGHT-CLIP-ORDER-9-2.md.
# Run with PSYCH_VO=draft-v9/vo10 PSYCH_SEQ=seq_draft92.py plan_psych9.py. New graphics: draft-v9/clips92 (G92/LAB/P9 re-renders).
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
_TXT = {x["id"]: x["text"] for x in _json.load(open(PV + "/draft-v9/scratch-vo/lines-10.json"))}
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
def P92(name, start=0.0):
    """9.2 graphic (G92 new, or a LAB/P9 clip re-rendered for 9.2) from draft-v9/clips92"""
    return dict(type="graphic", src=f"_local/p92/{name}-clean.mp4", start=start)
def P92G(name, ids, cut=None):
    """one 9.2 clip across several lines (clocked with 0.25 s gaps); cut=(id, visual, word): footage takes over from that word"""
    cum = 0
    for i in ids:
        if cut and cut[0] == i:
            t = AT(i, cut[2]); talk(i, (dict(P92(name, cum), span=t), t), (cut[1], VO[i] - t))
        else:
            talk(i, dict(P92(name, cum), span=VO[i] + 0.25))
        cum += VO[i] + 0.25
def C92(name, dim=0):
    """HD press photo (never a video frame) from draft-v9/cards92"""
    return dict(type="image", src=f"_local/c92/{name}", dim=dim)
LANE = "_local/lg/clips-2009/chovy2_lane-spacing-zoomed.mp4"

# Intro (ay 23:48 + INTRO-PROPOSAL-9-2: Faker vs Chovy since 2018, silhouettes then the reveal, Worlds row; Chovy only)
P92G("G92-O-intro-board", ["O1", "O2", "O3", "O4"], cut=("O4", X8("I06_CHOVY_CASS_T1_G4", "I06_CHOVY_CASS_T1_G4_0.mp4", 47), "so"))

# 1. Did Chovy choke? (order: KNIGHT-CLIP-ORDER-9-2 + ay 00:02)
talk("1", X8("I01_KNIGHT_TROPHY", "I01_KNIGHT_TROPHY_12630.mp4", 49), X8("I01_KNIGHT_TROPHY", "I01_KNIGHT_TROPHY_12630.mp4", 37))
kclip("K1", [(72.5, 92.5)], tag=("knight", "on stream, a day or two after the final"))
talk("1b", FP("KPOV", 300))
talk("2", P92("G92-2-chovy-vs-mid"))
pclip(PF9("09_faker_lie_detector", "EWC_SettleInParis_ep2_1m45-2m10.mp4", 2.0), 12.6, tag=("Faker", "lie detector test with Chovy, Esports World Cup 2026"))
talk("2b", P92("G92-2b-final-cs"))
kclip("K1", [(104.0, 114.5)])
PRE("4n", FP("KPOV", 600), "gold", P92("LAB-4n-lane-model"))  # gate T4
_cum = 0
for _i in ["5n", "6n"]:  # re-rendered for 9.2 (card numbers no longer spill out)
    talk(_i, dict(P92("P9-5n-lane-slope", _cum), span=VO[_i] + 0.25)); _cum += VO[_i] + 0.25
talk("18n", FP("KPOV", 300 + 40))
talk("18n2", MS("footage: 18n2 TF ultimate moment from the final (F26 VOD, PC batch)", FP("KPOV", 1000)))
PRE("18n3", FP("KPOV", 1500), "cost", LAB("LAB-18n3-game4"))
_c = 0
for _i in ["T1", "T1b", "T1c", "T1d"]:
    talk(_i, dict(type="video", src=CHESS, start=_c, rate=1.0)); _c += VO[_i] + 0.25
SEQ.append(dict(kind="card", id="card", shots=[(dict(type="video", src=CHESS, start=_c, rate=1.0), 1.0)], dur=max(0.1, 33.8 - _c), music=True))
pclip(PF9("17_knight_gold_card_over_wall_kills_chovy", "knight_goldcard_chovy_ZOOM_3h04m32-3h04m40.mp4", 0.0), 8.0, tag=("knight", "game 4 of the Worlds 2026 final"))  # F1: card over the wall by the wolves, zoomed, normal speed
talk("T2", P9("P9-T2-roaming-mid"))
talk("K0", FP("K1", 60))
kclip("K1", [(11.0, 32.0)])
PRE("19n", F(7300), "died", P92("LAB-19n-final"))
talk("20n", FP("K2", 200))
kclip("K2", [(216.6, 227.2)], tag=("knight", "solo stream after the final"))
talk("17a", (C92("chovy_w24_desk.jpg"), 0.4), (F(10060), 0.6))  # Chovy in lane, final game 4  # S2: autopilot bit back
talk("17b", G("L11-cones-study", 4.0))  # gate T4: skip the empty opening
talk("17c", dict(type="video", src=LANE, start=0, rate=0.97))
PRE("M2", L("49_geng_msi2024_final_win_chovy"), "i", P92("G92-M2-selfish"))  # S3: selfish test
_k, _s = AT("21n", "korea"), AT("21n", "skill")
talk("21n", (dict(P92("LAB-21n-changed"), span=_k), _k), (L("47_lck2024s_final_g5_hle_vs_geng", 30), _s - _k), (P92("LAB-21n-changed", _s), VO["21n"] - _s))  # G1: no graph korea->skill
talk("8c0", dict(P9("LG-last-video-elo", 6), tag=("Mr Poppins", "from my last video", 210)))  # G3: tag off the graph
_t8 = AT("8d", "two")
talk("8d", (F(3250), _t8), (dict(P92("G92-8d-all-players", _t8), span=VO["8d"] + 0.25 - _t8), VO["8d"] - _t8))  # gate T4
talk("8e", dict(P92("G92-8d-all-players", VO["8d"] + 0.25), span=VO["8e"] + 0.25))  # G4: one graph of every player
talk("8m", dict(C92("chovy_w26_sf.jpg", 0.55), tag=("Chovy", "to Chaofun, after losing to KT at Worlds 2025"), quote=["“I tend to get anxious when we lack late-game value or when the game is not going our way.", "This anxiety gets to me, I think, and I start making misplays.”"]))  # F4: no gameplay under a quote (interview/page still needed)
MISSING_ASSETS.append("source: 8m Chovy quote as the Chaofun interview clip or the article page (F4), PC job; photo card stands in")
PRE("8n", FP("KT25", 2300), "out", P92("LAB-8n-mids-gap"))  # gate T4  # G6
talk("S1a", (L("51_spare_geng_msi2024_trophy_lift"), 0.2), (L("43_geng_msi2025_trophy_lift"), 0.2), (L("12_broll_geng_barclays_walk"), 0.6))  # S1
talk("M4", dict(type="video", src="_local/x6/chovy_lck2026/CHOVY_LCK2026_PO_walkout_2732-2742.mp4", start=0.0, rate=0.8))
PRE("V0n", MS("footage: V0n Chovy walking off stage (PC batch)", F(10300, 0.7)), "overall", P92("G92-V0n-verdict"))  # ay 03:27-03:28: verdict closes the Chovy segment over 70th of 203

# 2. Regions
talk("R1", FP("W23", 1260))
talk("R2", P9("P9-R2-elo-regions"))
talk("R3", P92("P9-R3-regions"))  # G8 flags
talk("R4", P92("G92-R4-regions-home", 0.4))  # gate T4  # G8 every region at home
_cum = 0
for _i in ["R5", "R6"]:
    talk(_i, dict(P92("P9-R5-t1-geng-worlds", _cum), span=VO[_i] + 0.25)); _cum += VO[_i] + 0.25
talk("R6a", LAB("LAB-R6a-worlds-rank"))
talk("R6b", (PAGE("faker-promo-comment", FP("W23", 1700)), 0.7), (X8("I02_FAKER_KARINA_SPOT", "I02_FAKER_KARINA_SPOT_full.mp4", 3), 0.3))

# 3. Comebacks
talk("25", RF("1:43"), RF("2:10"))
talk("26", RF("28:30"))
talk("m51", PF9("16_deft_nexus_1hp_inhib_respawn", "deft_tp_nexus_1hp_inhib_respawn_replay.mp4", max(0.0, 41.0 - VO["m51"] - 0.5)))  # F2
PRE("m54n", X8("I05_DRX_EDG_G2_END", "I05_DRX_EDG_G2_LAST3MIN_5645-5952.mp4", 120), "it's", P92("G92-m54n-zero-two"))  # gate T4  # G10 counts
talk("28", RF("36:55"))  # gate T1: no overlap with the T1 clip at 37:35
rclip("37:35", "37:52", tag=("T1", "before the 2022 final"))
talk("29", (LAB("LAB-29-penalty-cite"), 11.3), (G("L30-penalty-goal"), VO["29"] - 11.3))
talk("29b", P92("G92-m54n-zero-two", VO["m54n"] + 0.25))  # G10 football angle
talk("32", RF("46:50"))
rclip("47:03.5", "47:16.9", tag=("Ssong", "DRX coach, 2022"))
talk("32b", RF("51:02.0"))
talk("U1", L("07_close_win_final_g2_blg_vs_geng_end"))  # G13: graph removed
PRE("U2", F(7400), "in", P92("G92-U2-one-in-five"))  # gate T4  # G13: real numbers
talk("34", FP("TRL", 67), FP("LRH", 2190))
_cum = 0
for _i in ["35", "36", "37"]:  # G15: game by game, no dots on a line
    talk(_i, dict(P92("G92-35-ratones-run", _cum), span=VO[_i] + 0.25)); _cum += VO[_i] + 0.25
talk("38", P92("LAB-38-model-maths"))  # G14 + G15 dots per game
PRE("38b", FP("LRG2", 600), "that's", P92("G92-38b-ratones-ever"))  # gate T4  # G15 new segment
talk("39", FP("LRV", 900))  # G16: 15:10 graph removed; the Vitality game
talk("40", (FP("LRV", 2500), 0.5), (PF9("08_LRV_after", "LR_voicecomms_last_game_facecams_26m30-27m11.mp4", 20), 0.5))
SEQ.append(dict(kind="clip", id="clip", src="LRV", pieces=[(2558 + (VO["40"] + 0.25) * 0.5, 2558 + (VO["40"] + 0.25) * 0.5 + 8.0)], bg=None, tag=None, music=False, fadeOut=3.0, vol=0.5))  # F3: longer, fade

# 4. Draft mind games
talk("D1", X8("I12_T1_HLE_G2_HL", "I12_T1_HLE_G2_HL_full.mp4", 36), X8("I12_T1_HLE_G2_HL", "I12_T1_HLE_G2_HL_full.mp4", 130)); SEQ[-1]["newtrack"] = True  # F3: new track on the fade
talk("D1b", PF9("14_keria_blitz", "T1_HLE_G2_HL_keria_hook_4m08-4m30.mp4", 0))
PRE("D2n", FP("W23", 2600), "for", P92("LAB-D2n-surprise-def"))
talk("D3n", P92("G92-D3n-surprise-dots"))  # G17 same league
talk("43", GX("L43-draft-head", F(3300)))
_pre = VO["H1"] - 17.685
talk("H1", (dict(X8("I16_MACHINE_BLINDABILITY", "I16_MACHINE_BLINDABILITY_full.mp4", 70), tag=("MachineLoLing", "\"What is Blindability?\" on YouTube", 900)), _pre), (LAB("LAB-H1-blindable", _pre), VO["H1"] - _pre))
PRE("H2", X8("I05_DRX_EDG_G5_DRAFT", "I05_DRX_EDG_G5_DRAFT_120.mp4", 150), "comfort", P92("G92-H2-comfort-xy"), nth=2)  # G18/G19 plain X/Y
talk("H3", P92("G92-H3-pick-cards"))  # G20 examples
talk("EX1n", X8("I05_DRX_EDG_G5_DRAFT", "I05_DRX_EDG_G5_DRAFT_120.mp4", 312))
talk("EX2n", X8("I20_ONER_SYLAS_T1_DK_G4", "I20_ONER_SYLAS_T1_DK_G4_12525.mp4", 395))
talk("53n", X8("I20_ONER_SYLAS_T1_DK_G4", "I20_ONER_SYLAS_T1_DK_G4_12525.mp4", 1405))
talk("53w", LAB("LAB-53w-regret"))
talk("B1", (X8("I07_BAUS_VI_LR_KC_HL", "I07_BAUS_VI_LR_KC_HL_full.mp4", 25), 0.35), (PF9("10_baus_gragas", "LR_SHFT_W2D3_38m33-43m03.mp4", 208), 0.65))

# 5. Fearless
talk("F1", G("L49g-fearless-grid", v=2))
talk("F2", LAB("LAB-F2-deciders"))
talk("F3", LAB("LAB-F3-scaling"))

# 6. Clutch
talk("C1", G("L18-clutch-list-c1", v=1))
talk("C1w", G("L18-clutch-list-c1", VO["C1"] + 0.25, v=1))
_ts = AT("C2n", "everyone")
talk("C2n", (dict(P9("P9-C2n-minute-model"), span=_ts), _ts), (PF9("11_faker_galio_2024", "W24F_G4_optional_36m32-36m52.mp4", 0.5), VO["C2n"] - _ts))  # ay 05:43: the Sylas play on screen (game 4, 22:56: stolen Rakan ult fight)
_c2o = VO["C2o"]; _c3n = VO["C3n"]
talk("C2o", (P9("P9-C2o-swing-galio"), 0.26), (PF9("11_faker_galio_2024", "W24F_G5_44m09-46m04.mp4", 21), 0.44), (P9("P9-C2o-swing-galio", 0.70 * _c2o), 0.30))
_tv, _tb, _tn = AT("C3n", "viper's"), AT("C3n", "then"), AT("C3n", "in", 2)
_SF = "W26SF_G3_clock26m35-28m30_1m57m31-1m59m26.mp4"
talk("C3n", (dict(P9("P9-C3n-swing-bin"), span=_tv), _tv), (PF9("12_blg_t1_sf_g3", _SF, 11), _tb - _tv), (PF9("12_blg_t1_sf_g3", _SF, 63), _tn - _tb), (P9("P9-C3n-swing-bin", _tn), VO["C3n"] - _tn))  # ay 05:43 + F5: Viper's catch (26:46), then Bin's fight (27:43) on screen
talk("C3w", (PF9("12_blg_t1_sf_g3", "W26SF_G3_clock26m35-28m30_1m57m31-1m59m26.mp4", 99), 0.5), (X8("I01_KNIGHT_TROPHY", "I01_KNIGHT_TROPHY_12630.mp4", 0), 0.5))
talk("C4", X8("I04_FAKER_RENGAR_NA_BOOTCAMP", "I04_FAKER_RENGAR_NA_BOOTCAMP_0.mp4", 180), X8("I04_FAKER_RENGAR_NA_BOOTCAMP", "I04_FAKER_RENGAR_NA_BOOTCAMP_0.mp4", 330))
talk("C6", P9("P9-C6-worlds-swarm"))
talk("C5", MS("footage + source: 369 playing Valorant before Worlds 2026 (ay's idea; quote/clip not found from the cloud)", FP("W23", 1900)))
talk("C6b", P92("LAB-C6b-369-vs-bin"))  # G22 LOST 1-2, S6
talk("C7", X8("I04_FAKER_RENGAR_NA_BOOTCAMP", "I04_FAKER_RENGAR_NA_BOOTCAMP_0.mp4", 60))  # S6 close

# ending
talk("68", RF("50:24"))
rclip("50:29", "50:45", tag=("Deft", "DRX AD carry"))
SEQ.append(dict(kind="card", id="card", shots=[(dict(type="outro", lines=["", "Not endorsed by Riot Games. League of Legends footage © Riot Games."]), 1.0)], dur=3.0, music=False))

# G23: music under almost everything; only the clips with their own sound (and the outro card) go without
for _s in SEQ:
    if _s.get("kind") == "talk": _s["music"] = True
