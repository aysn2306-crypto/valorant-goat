# Draft 9.6 cut (5 Dec overnight): ay's 08:12 notes on 9.5b (AY-NOTES-DRAFT9-5.md, T238-T265) + Tier A cuts (ay 10:09).
# New graphics in draft-v9/clips96 (P96). Built from the 9.5 cut:
# Draft 9.5 cut (5 Dec, ay 02:02 + 03:11: SCRIPT-11, the 15-18 min version, scratch voice; knight tag off, hat fixed, no zooms,
# Chovy farm + river; model inputs as game icons; Los Ratones flips). Built from the 9.4 cut, chunk swap only:
# Draft 9.4 cut (5 Dec, ay 00:08 notes: draft-v9/AY-NOTES-DRAFT9-3.md P1-P22). Built from the 9.3 cut, chunk swap only:
# Draft 9.3 cut (4 Dec, ay 09:24 notes: draft-v9/AY-NOTES-DRAFT9-2.md, FIX-PLAN-9-3.md). Built from the 9.2 cut:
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
CHESS = "_local/chess/v10/chess-test-v10-hatfix-half.mp4"  # ay 02:02: no BLG name tag, hat covers the head (PC Blender 5 Dec, 24.1-34 s re-rendered)
_CHESS94 = "_local/chess/v9-tag/chess-test-v9-knight-tag-half.mp4"  # ay 9.3 P2: steady one-line "BLG knight", in-game style, no health bar (PC 5 Dec)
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
def P95G(name, ids, cut=None):
    """one 9.5 clip across several lines (clocked with 0.25 s gaps); cut=(id, visual, word): footage takes over from that word"""
    cum = 0
    for i in ids:
        if cut and cut[0] == i:
            t = AT(i, cut[2]); talk(i, (dict(P95(name, cum), span=t), t), (cut[1], VO[i] - t))
        else:
            talk(i, dict(P95(name, cum), span=VO[i] + 0.25))
        cum += VO[i] + 0.25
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
def P94(name, start=0.0):
    """9.4 graphic from draft-v9/clips94"""
    return dict(type="graphic", src=f"_local/p94/{name}-clean.mp4", start=start)
def P95(name, start=0.0):
    """9.5 graphic from draft-v9/clips95"""
    return dict(type="graphic", src=f"_local/p95/{name}-clean.mp4", start=start)
def P96(name, start=0.0):
    """9.6 graphic from draft-v9/clips96"""
    return dict(type="graphic", src=f"_local/p96/{name}-clean.mp4", start=start)
def P96G(name, ids, cut=None):
    cum = 0
    for i in ids:
        if cut and cut[0] == i:
            t = AT(i, cut[2]); talk(i, (dict(P96(name, cum), span=t), t), (cut[1], VO[i] - t))
        else:
            talk(i, dict(P96(name, cum), span=VO[i] + 0.25))
        cum += VO[i] + 0.25
def P93(name, start=0.0):
    """9.3 graphic from draft-v9/clips93"""
    return dict(type="graphic", src=f"_local/p93/{name}-clean.mp4", start=start)
TAIL = 0.5  # ay 9.2 N3: speaking clips run ~0.5 s past the last word
_kclip0, _pclip0 = kclip, pclip
_rclip0 = rclip
def rclip(s, e, tag=None, fade=0):  # ay 9.2 N3 / R-C: documentary speakers too run ~0.5 s past the last word
    _e = ts(e) + TAIL; _rclip0(s, f"{int(_e // 60)}:{_e % 60:.2f}", tag=tag, fade=fade)
def kclip(src, pieces, bg=None, tag=None):
    pieces = [(a, b + TAIL) for a, b in pieces[:-1]] + [(pieces[-1][0], pieces[-1][1] + TAIL)] if False else pieces[:-1] + [(pieces[-1][0], pieces[-1][1] + TAIL)]
    _kclip0(src, pieces, bg=bg, tag=tag)
LANE = "_local/lg/clips-2009/chovy2_lane-spacing-zoomed.mp4"

# Intro (ay 23:48 + INTRO-PROPOSAL-9-2: Faker vs Chovy since 2018, silhouettes then the reveal, Worlds row; Chovy only)
P96G("G92-O-intro-board", ["O1", "O2", "O3", "O4"], cut=("O4", PF9("18_chovy_syndra_free_farm", "chovy_syndra_wave_W26F_G1_15m50-16m15.mp4", 3.75), "so"))  # 9.6 council F4: the biggest series = Worlds 2026 final (G1 Syndra), not the 2025 LCK clip; 3.75-11.5 s is unused elsewhere

# 1. Did Chovy choke? (order: KNIGHT-CLIP-ORDER-9-2 + ay 00:02)
talk("1", X8("I01_KNIGHT_TROPHY", "I01_KNIGHT_TROPHY_12630.mp4", 49), X8("I01_KNIGHT_TROPHY", "I01_KNIGHT_TROPHY_12630.mp4", 37))
kclip("K1", [(72.5, 92.5)], tag=("knight", "on stream, a day or two after the final"))
talk("1b", FP("KPOV", 300))
talk("2", P95("G92-2-chovy-vs-mid"))
pclip(PF9("09_faker_lie_detector", "EWC_SettleInParis_ep2_1m45-2m10.mp4", 2.0), 12.9, tag=("Faker", "lie detector test with Chovy, Esports World Cup 2026"))  # ay T239: ends on the TRUTH thumbs-up, last frame before the cut at 14.95 s
kclip("K1", [(301.7, 305.45)], tag=("knight", "on stream, a day or two after the final"))  # ay T241: "His laning is the best in the LCK / the most consistent" (speech 302.2-305.6, next word 306.2)
talk("LN1", P96("G97-LN1-lane-board"))  # ay T238/T243: laning model, not CS alone
talk("2b", P92("G92-2b-final-cs"))
talk("2c", P96("G97-2c-lane-final"))  # ay T244: the same numbers in the final
kclip("K1", [(10.6, 15.45)])  # ay T242: knight "When I am playing against him I feel he doesn't eat waves" (speech 10.8-15.6, next 16.2)
kclip("K1", [(104.0, 114.5)])
# 9.5: 4n/5n/6n (lane model at 15) cut; 18n + 18n2 one line, the roam clip on "freedom to roam"
_fr = AT("18n", "freedom")
talk("18n", (FP("KPOV", 300 + 40), _fr), (PF9("18_knight_tf_roam", "knight_tf_ult_roam_top_G4_2h51m15-2h51m40.mp4", 4.0), VO["18n"] - _fr))  # PC batch 5 Dec: knight TF ult roam top, Worlds 2026 final G4 (caster ~13 s "Knight shows up with the ulti")
# 18n3 game 4 head-to-head panel cut (ay 9.3 P1)
_c = 0
for _i in ["T1", "T1b", "T1c", "T1d"]:
    talk(_i, dict(type="video", src=CHESS, start=_c, rate=1.0)); _c += VO[_i] + 0.25
SEQ.append(dict(kind="card", id="card", shots=[(dict(type="video", src=CHESS, start=_c, rate=1.0), 1.0)], dur=max(0.1, 33.8 - _c), music=True))
_gc13 = "knight_goldcard_chovy_ZOOM13_3h04m32-3h04m40.mp4"
_gc = _gc13 if os.path.exists(PV + "/footage/plan9/17_knight_gold_card_over_wall_kills_chovy/" + _gc13) else "knight_goldcard_chovy_ZOOM_3h04m32-3h04m40.mp4"
if _gc != _gc13: MISSING_ASSETS.append("gold card at 1.3x zoom (ay N2): on ay's PC, 9.2 zoom stands in")
_run = "knight_goldcard_chovy_ZOOM13_ends-on-run_3h04m32-3h04m40.95.mp4"  # ay 9.3 P3: caster says "nowhere left to run"; PC cut 0.25 s after "run", 0.15 s fade
if os.path.exists(PV + "/footage/plan9/17_knight_gold_card_over_wall_kills_chovy/" + _run): _gc, _gcd = _run, 8.95
else: _gcd = 8.0; MISSING_ASSETS.append("gold card clip ending on 'run' (ay 9.3 P3): on ay's PC, waiting for the transfer")
pclip(PF9("17_knight_gold_card_over_wall_kills_chovy", _gc, 0.0), _gcd, tag=("knight", "game 4 of the Worlds 2026 final"))  # F1: card over the wall by the wolves, zoomed, normal speed
talk("T2", P95("P9-T2-roaming-mid"))
_sh, _kn = AT("T2b", "shoving"), AT("T2b", "knight")  # ay 9.3 P10: roaming graph -> chess trade-off -> knight's waves point
talk("T2b", (PF9("18_knight_tf_roam", "knight_tf_ult_into_fight_G4_3h13m50-3h14m12.mp4", 0.0), _sh), (PF9("18_chovy_syndra_free_farm", "chovy_syndra_wave_W26F_G1_15m50-16m15.mp4", 0.0), _kn - _sh), (FP("KPOV", 1000), VO["T2b"] - _kn))  # QA T1: no shot used twice
# K0, knight clip 11-32 and 19n cut (ay N4)
kclip("K2", [(216.6, 227.2)], tag=("knight", "solo stream after the final"))
talk("20b", P95("G93-20b-quote-april"))  # 9.5: 17a joined into 20b  # Chovy in lane, final game 4  # S2: autopilot bit back
talk("17b", P95("G93-17b-cones-v2"))  # ay 9.3 P4: run starts on "dribble", one cone knocked over on the focused side  # ay N7: both start together  # gate T4: skip the empty opening
# ay 02:02: no zoom; plain Chovy farming a wave, then walking the river on "rotate to his team" (PC 5 Dec, ArmadylLOL POV)
_ro = AT("17c", "rotate")
talk("17c", (PF9("18_chovy_syndra_free_farm", "chovy_syndra_wave_W26F_G1_15m50-16m15.mp4", 11.5), _ro), (PF9("18_chovy_syndra_free_farm", "chovy_river_walk_W26F_G1_8m57-9m04.mp4", 0.0), VO["17c"] - _ro))
talk("M2", P96("G97-M2-selfish-cs"))  # ay T247: CS share in the first 15 min, game state held  # ay 9.3 P5: whole game, not 15 min  # ay N9: plain thirds
talk("21n", P96("G93-21n-mids-abroad"))  # ay T245: JojoPyun flash fixed  # ay N10: every mid abroad vs home
# 9.4 order (ay 5 Dec 00:19): quote -> drop vs teammates -> Elo -> best of fives swarm ends the segment; V0n (70th of 203) cut
talk("8m", dict(C92("chovy_w26_sf.jpg", 0.55)))  # 9.4: the setup over the photo, then his own answer (F4 option A)
pclip(PF9("23_chovy_chaofun", "chovy_anxiety_answer_1m12.6-1m28.97.mp4", 2.4), 13.97, tag=("Chovy", "to Chaofun, after losing to KT at Worlds 2025"))  # Weibo 5228516205399842; answer 1:15.51-1:28.47 (Whisper, PC), ends +0.5 s
SEQ[-1]["subs"] = [dict(t0=0.5, t1=6.8, text="When we're behind on value, or when the game isn't going our way,"), dict(t0=6.8, t1=13.5, text="I get more anxious, and I tend to force things.")]
talk("8m2", P93("G93-8m2-measure"))  # ay N14: the measure on screen first
talk("8n", P96("G97-8n-drop-three"))  # ay T246: Chovy + 2 max  # ay N13/N14: straight to the graph, own drop vs teammates
# S1a and M4 kept exactly as in 9.2 until ay decides (ledger A046/A239: ay's own ideas; cutting them was only a proposal, N17)
# 9.5: S1a and M4 cut (SCRIPT-11)
talk("8c0", dict(P9("LG-last-video-elo", max(0.0, 21.5 - VO["8c0"] - 0.25))))  # ay N11/N12: no tag, end on the settled frame
_t8 = AT("8d", "two")
talk("8d", dict(P95("G92-8d-all-players"), span=VO["8d"] + 0.25))  # 9.5: re-clocked to the shorter 8d/8e
talk("8e", dict(P95("G92-8d-all-players", VO["8d"] + 0.25), span=VO["8e"] + 0.25))  # ends the Chovy segment (ay 5 Dec 00:19)

# 2. Regions
_rj = AT("R1", "just", 2)  # 9.5: R2 joined into R1; the Elo-by-region graph from "just counting wins"
talk("R1", (dict(P96("G93-R1-regions-q"), span=_rj), _rj), (P9("P9-R2-elo-regions"), VO["R1"] - _rj))
talk("R3", P92("P9-R3-regions"))  # G8 flags
talk("R5", dict(P92("P9-R5-t1-geng-worlds"), span=VO["R5"] + 0.25))  # 9.5: R4 (home/away) and R6 cut
talk("R6a", P95("LAB-R6a-worlds-rank"))
talk("R6c", P93("G93-R6c-nuguri"))  # ay N19/N21: the peaking theory, Nuguri on stream
talk("R6b", X8("I02_FAKER_KARINA_SPOT", "I02_FAKER_KARINA_SPOT_full.mp4", 3))  # ay N20: the advert full screen

# 3. Comebacks
talk("25", RF("1:43"), RF("2:10"), RF("28:30"))  # 9.5: 26 joined into 25
talk("m51", PF9("16_deft_nexus_1hp_inhib_respawn", "deft_m51_lolpanda_credit.mp4", 0.0))  # ay N22 / R-F: LOL PANDA's clip, credit top right; TP 0:05-0:19 at 3.5x, then Nexus 1 HP, inhib respawn, Deft dies ~15 s
PRE("m54n", X8("I05_DRX_EDG_G2_END", "I05_DRX_EDG_G2_LAST3MIN_5645-5952.mp4", 120), "it's", P95("G92-m54n-zero-two"))  # gate T4  # G10 counts
talk("28", RF("36:55"))  # gate T1: no overlap with the T1 clip at 37:35
rclip("37:35", "37:53.61", tag=("T1", "before the 2022 final"))  # Whisper (PC): the 3-0 predictions end 37:53.61
_pw, _pt = AT("29", "when"), AT("29", "teams")  # 9.5: 29b joined into 29; the 2-0 half of the zero-two graph from "teams" (old 29b: "Teams" at 4.65 s)
talk("29", (dict(P95("LAB-29-penalty-cite"), span=_pw), _pw), (G("L30-penalty-goal"), _pt - _pw), (P95("G92-m54n-zero-two", VO["m54n"] + 0.25 + 4.65), VO["29"] - _pt))
talk("32", RF("46:50"))
rclip("47:03.5", "47:24.26", tag=("Ssong", "DRX coach, 2022"))  # ay 9.3 P12: Whisper (PC): last "fighting" of "3, 2, 1, fighting" ends 47:24.26
talk("32b", RF("50:59.9"))  # gate C1: end before the cuts at 3069.60 / 3070.53 s
talk("U1", L("07_close_win_final_g2_blg_vs_geng_end"))  # G13: graph removed
# 9.5: U2 cut, U1 is one sentence now
talk("34", FP("TRL", 66.7), FP("LRH", 2190))  # gate C1: end before the cut at 73.56 s
PRE("38b", FP("LRG2", 600), "tracked", P96("G94-38b-ratones-race"))  # ay T249/T251
# 9.5 (ay W6/W7): the flips, measured with the win-chance model (c24), model inputs as game icons (ay 03:11)
PRE("LRF1", FP("LRG2", 1200), "built", P96("G95-LRF1-model-icons"))  # ay T252: one dragon
talk("LRF2", P95("G95-LRF2-flip-minutes"))
talk("LRF3", P96("G97-LRF3-flip-kinds"))  # ay T263: every big game first, then Los Ratones
_nv = AT("LRF4", "never")
talk("LRF4", (dict(P95("G95-LRF4-shifters"), span=_nv + 1.0), _nv + 1.0), (PF9("10_baus_gragas", "LR_SHFT_W2D3_38m33-43m03.mp4", 100), VO["LRF4"] - _nv - 1.0))
# 9.6 Tier A (ay 10:09): LRF5 "who's in the flips" cut
# ay 4 Dec 11:48-11:54: RESTORE the approved 9.1 Los Ratones game-by-game bars (L35-40, gold/red/green above and below the axis,
# team logos). 9.2 swapped it for G92-35-ratones-run by misreading G15 ("dots on a line" was the LAB-38 S-curve) and G16
# ("15:10 graph" was P9-39-ahead-big only). Same in-points as 9.1, clocked to the 9.1 voice it was rendered to.
VO91 = {r["id"]: float(r["seconds"]) for r in _csv.DictReader(open(PV + "/draft-v9/vo/timing.csv"))}
LRT = ["35", "36", "37", "38", "39", "40"]
_g35 = OLD("L35-40-los-ratones", LRT, "35", 0, vo=VO91); _g35.pop("span", None); _g35["start"] += 1.6
_th = AT("35", "then")  # 9.5: 36 joined into 35; 37 and 38 cut (the flips replace them)
_g36 = OLD("L35-40-los-ratones", LRT, "36", 1, vo=VO91); _g36.pop("span", None)
talk("35", (FP("LRH", 1500), 1.6), (dict(_g35, span=_th - 1.6), _th - 1.6), (_g36, VO["35"] - _th), music=False)
# ay T254: restore the LEC part: behind in gold in 10 of 11 games (old 37, the 9.1 bars), then the win chances added up (LAB-38: "2" at 35.0 s)
talk("37", OLD("L35-40-los-ratones", LRT, "37", 2, vo=VO91), music=False)
talk("38r", dict(P96("LAB-38-model-maths-c1", max(0.0, 35.0 - AT("38r", "two"))), span=VO["38r"] + 0.25), music=False)
talk("39", OLD("L35-40-los-ratones", LRT, "39", 4, vo=VO91), music=False)  # restored 9.1 bars (G16 removed only the -5 points graph after them)
talk("40", (dict(OLD("L35-40-los-ratones", LRT, "40", 5, vo=VO91), span=0.5 * (VO91["40"] + 0.25)), 0.5), (PF9("08_LRV_after", "LR_voicecomms_last_game_facecams_26m30-27m11.mp4", 20), 0.5))
SEQ.append(dict(kind="clip", id="clip", src="LRV", pieces=[(2558 + (VO["40"] + 0.25) * 0.5, 2558 + (VO["40"] + 0.25) * 0.5 + 8.0)], bg=None, tag=None, music=False, fadeOut=3.0, vol=0.5))  # F3: longer, fade

# 4. Draft mind games
talk("D1", X8("I12_T1_HLE_G2_HL", "I12_T1_HLE_G2_HL_full.mp4", 36), X8("I12_T1_HLE_G2_HL", "I12_T1_HLE_G2_HL_full.mp4", 130), PF9("14_keria_blitz", "T1_HLE_G2_HL_keria_hook_4m08-4m30.mp4", 0)); SEQ[-1]["newtrack"] = True  # 9.5: D1b joined
PRE("D2n", X8("I12_T1_HLE_G2_HL", "I12_T1_HLE_G2_HL_full.mp4", 80), "counted", P96("G97-D2n-surprise-two"))  # ay T258: 2-month rule only + Viper Vel'Koz; council F6: no 2023 Peyz-on-Gen.G footage  # 9.5: strict rule (coordinator 5 Dec); D3n cut
talk("43", GX("L43-draft-head", F(3300)))
# 9.6 Tier A (ay 10:09): H1 blindable explainer cut; the MachineLoLing credit stays as a tag on the comfort graph (P4)
_h2 = AT("H2", "first")
talk("H2", (X8("I05_DRX_EDG_G5_DRAFT", "I05_DRX_EDG_G5_DRAFT_120.mp4", 150), _h2), (dict(P96("G94-H2-comfort-line", _h2), tag=("MachineLoLing", "comfort and blind picks, on YouTube", 900)), VO["H2"] - _h2))  # ay T259: "negligible" gone  # ay 9.3 P16: a line, not bars; draft footage until the first point lands (gate T4)
_hk, _hg = AT("H3", "Khan's"), AT("H3", "Kingen's")  # PC batch 5 Dec: each example on screen as it's named (ON's Shen held: that MSI game 5 was Ashe, ay asked)
_hk = 0.0  # 9.5: ON's Shen gone, so no cards; Khan's clip from the start
talk("H3", (PF9("20_khan_lucian", "khan_lucian_fight_W19QF_SKTvSPY_G1_35m55-36m18.mp4", 7.0), _hg - _hk), (PF9("21_kingen_aatrox", "kingen_aatrox_worldender_fight_W22F_G4_live_29m31-29m55.mp4", 4.0), VO["H3"] - _hg))
# 9.5: EX1n, EX2n, 53n cut
talk("53w", P96("G97-53w-stay-switch"))  # ay T260: staying vs switching
talk("B1", (X8("I07_BAUS_VI_LR_KC_HL", "I07_BAUS_VI_LR_KC_HL_full.mp4", 25), 0.35), (PF9("10_baus_gragas", "LR_SHFT_W2D3_38m33-43m03.mp4", 208), 0.65))

# 5. Fearless
talk("F1", G("L49g-fearless-grid", v=2))
talk("F2", LAB("LAB-F2-deciders"))
_fz = AT("F3", "like")
talk("F3", (dict(P96("LAB-F3-scaling"), span=_fz), _fz), (PF9("22_zeus_mundo", "zeus_mundo_nexus_push_MSI26F_G5_45m50-46m14.mp4", 4.0), VO["F3"] - _fz))  # PC batch 5 Dec: Zeus Mundo pushing the nexus turrets, MSI 2026 final G5

# 6. Clutch
# council F1: Bin first, Faker seventh (voice). The list is 10.3 s before its NO LINK half; slowed to fit up to "they're",
# then the two series the voice names (2024 final game 5, Worlds 2026 semifinal game 3)
_cp, _cf, _ct = AT("C1", "they're"), AT("C1", "faker", 2), AT("C1", "this")
talk("C1", (dict(G("L18-clutch-list-c1", v=1), span=10.3), _cp), (PF9("11_faker_galio_2024", "W24F_G5_44m09-46m04.mp4", 70), _ct - _cp), (PF9("12_blg_t1_sf_g3", "W26SF_G3_clock26m35-28m30_1m57m31-1m59m26.mp4", 0.0), VO["C1"] - _ct))
talk("C1w", G("L18-clutch-list-c1", 10.5, v=1))  # the NO LINK half
_ts = AT("C2n", "everyone")
_tg = AT("C2n", "galio")  # 9.5: the inputs panel moved to LRF1; Faker's two fights here
talk("C2n", (dict(P95("G95-C2n-faker-fights"), span=_ts), _ts), (PF9("11_faker_galio_2024", "W24F_G4_optional_36m32-36m52.mp4", 0.5), _tg - _ts), (P95("G95-C2n-faker-fights", _tg), VO["C2n"] - _tg))  # ay 05:43: the Sylas play on screen (game 4, 22:56: stolen Rakan ult fight)
_c2o = VO["C2o"]; _c3n = VO["C3n"]
talk("C2o", (P95("G96-C2o-flip-panel"), 0.26), (PF9("11_faker_galio_2024", "W24F_G5_44m09-46m04.mp4", 21), 0.44), (P95("G96-C2o-flip-panel", 0.70 * _c2o), 0.30))
_tv, _tb, _tn = AT("C3n", "viper's"), AT("C3n", "then"), AT("C3n", "in", 2)
_SF = "W26SF_G3_clock26m35-28m30_1m57m31-1m59m26.mp4"
talk("C3n", (dict(P96("G96-C3n-flip-panel"), span=_tv), _tv), (PF9("12_blg_t1_sf_g3", _SF, 11), _tb - _tv), (PF9("12_blg_t1_sf_g3", _SF, 63), _tn - _tb), (P96("G96-C3n-flip-panel", _tn), VO["C3n"] - _tn))  # ay 05:43 + F5: Viper's catch (26:46), then Bin's fight (27:43) on screen
talk("C3w", PF9("12_blg_t1_sf_g3", "W26SF_G3_clock26m35-28m30_1m57m31-1m59m26.mp4", 99))  # 9.5: shorter line
talk("C4", X8("I04_FAKER_RENGAR_NA_BOOTCAMP", "I04_FAKER_RENGAR_NA_BOOTCAMP_0.mp4", 180), X8("I04_FAKER_RENGAR_NA_BOOTCAMP", "I04_FAKER_RENGAR_NA_BOOTCAMP_0.mp4", 330))
talk("C4s", P96("G97-C4s-study"))  # ay T262: the relaxing study (Brooks 2014)
talk("C6", P9("P9-C6-worlds-swarm"))
talk("C5", PF9("24_369_valorant", "c5b_369_pov_webcam_fullheight.mp4", 0.0))  # ay T255: plain gameplay, no zoom, his own webcam top left (POV clip at full height). Boom: real Vine boom waits on ay's PC download  # ay 9.3 P17: VCT Champions 2026 broadcast (zoomed past the player cam), 369 photo pops in top left at 6.6 s with the boom (CC0 Drama Boom 02, mixed into vo10/C5.mp3)
talk("C6b", P94("G94-C6b-tops-improved"))  # ay 9.3 P18/P19: every top laner vs his own normal; 369 vs Bin cut
talk("C7", X8("I04_FAKER_RENGAR_NA_BOOTCAMP", "I04_FAKER_RENGAR_NA_BOOTCAMP_0.mp4", 60))  # S6 close

# ending
talk("68", RF("50:24"))
rclip("50:29", "50:45", tag=("Deft", "DRX AD carry"))
SEQ.append(dict(kind="card", id="card", shots=[(dict(type="outro", lines=["", "Not endorsed by Riot Games. League of Legends footage © Riot Games."]), 1.0)], dur=3.0, music=False))

# G23: music under almost everything; only the clips with their own sound (and the outro card) go without
for _s in SEQ:
    if _s.get("kind") == "talk": _s["music"] = True
