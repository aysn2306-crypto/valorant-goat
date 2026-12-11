# Draft 9.6 cut (5 Dec overnight): ay's 08:12 notes on 9.5b (AY-NOTES-DRAFT9-5.md, T238-T265) + Tier A cuts (ay 10:09).
# New graphics in draft-v9/clips96 (P96). Built from the 9.5 cut:
# Draft 9.5 cut (5 Dec, ay 02:02 + 03:11: SCRIPT-11, the 15-18 min version, scratch voice; knight tag off, hat fixed, no zooms,
# Chovy farm + river; model inputs as game icons; Los Ratones flips). Built from the 9.4 cut, chunk swap only:
# Draft 9.4 cut (5 Dec, ay 00:08 notes: draft-v9/AY-NOTES-DRAFT9-3.md P1-P22). Built from the 9.3 cut, chunk swap only:
# Draft 9.3 cut (4 Dec, ay 09:24 notes: draft-v9/AY-NOTES-DRAFT9-2.md, FIX-PLAN-9-3.md). Built from the 9.2 cut:
# Draft 9.2 cut (4 Dec, ay 01:04 "Just make all the changes"). Script: draft-v9/SCRIPT-10.md, voice draft-v9/vo10 (scratch),
# notes: AY-NOTES-DRAFT9-1.md, AY-NOTES-DRAFT9-1b.md (F1-F6, G1-G24, S1-S7), INTRO-PROPOSAL-9-2.md, KNIGHT-CLIP-ORDER-9-2.md.
# Run with PSYCH_VO=draft-v9/vo10 PSYCH_SEQ=seq_draft92.py plan_psych9.py. New graphics: draft-v9/clips92 (G92/LAB/P9 re-renders).
import csv as _csv, os as _os
# 9.9 overnight: ay's open calls built as switches, none locked in. PSYCH_VAR=all (or a comma list) turns them on:
#  black = 0.6 s of black + silence before six reveals (penguin study), reason = ay's own reason for the video (M12),
#  facts = DRX beat Gen.G 3-1 + Chovy's two MSI titles (council Q3), cs = Chovy style lines toned to the data (council Q2),
#  unit = "per ten big series" at C1 (council gap 2), l40 = line 40 reworded to what Rekkles says (doc, question A)
_VAR = set(_os.environ.get("PSYCH_VAR", "").split(","))
def V(k): return "all" in _VAR or k in _VAR
def BLACK(dur=0.6):
    if V("black"): SEQ.append(dict(kind="card", id="card", shots=[(dict(type="outro", lines=["", ""]), 1.0)], dur=dur, music=False, hold=True))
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
_TXT = {x["id"]: x["text"] for x in _json.load(open(PV + "/draft-v9/scratch-vo/lines-11.json"))}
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
def P97(name, start=0.0):
    """9.7 graphic from draft-v9/clips97"""
    return dict(type="graphic", src=f"_local/p97/{name}-clean.mp4", start=start)
def F97(item, file, start=0.0, rate=1.0):
    """9.7 PC batch download (footage/plan97/D#, ay OK 08:38)"""
    return dict(type="video", src=f"_local/p97f/{item}/{file}", start=start, rate=rate)
def P97G(name, ids, cut=None):
    cum = 0
    for i in ids:
        if cut and cut[0] == i:
            t = AT(i, cut[2]); talk(i, (dict(P97(name, cum), span=t), t), (cut[1], VO[i] - t))
        else:
            talk(i, dict(P97(name, cum), span=VO[i] + 0.25))
        cum += VO[i] + 0.25

def P98(name, start=0.0):
    """9.8 graphic from draft-v9/clips98 (pro-frame rebuilds, rendered one at a time)"""
    if not os.path.exists(f"{PV}/draft-v9/clips98/{name}-clean.mp4"): MISSING_ASSETS.append("9.8 graphic " + name)
    return dict(type="graphic", src=f"_local/p98/{name}-clean.mp4", start=start)
def F98(item, file, start=0.0, rate=1.0):
    """9.8 footage (footage/plan98)"""
    if not os.path.exists(f"{PV}/footage/plan98/{item}/{file}"): MISSING_ASSETS.append("9.8 footage " + item + "/" + file)
    return dict(type="video", src=f"_local/p98f/{item}/{file}", start=start, rate=rate)
def P98G(name, ids, cut=None):
    cum = 0
    for i in ids:
        if cut and cut[0] == i:
            t = AT(i, cut[2]); talk(i, (dict(P98(name, cum), span=t), t), (cut[1], VO[i] - t))
        else:
            talk(i, dict(P98(name, cum), span=VO[i] + 0.25))
        cum += VO[i] + 0.25

def HOLD(v, used, min_hold=1.0):
    """9.9 (ay V26): after a graph change the graph sits at least 1 s, even when the narrator has stopped. Plays the rest of
    the graphic from where its line ended, then holds its last frame for min_hold seconds (silent card, music on)."""
    rest = media_len(v["src"]) - v.get("start", 0) - used
    if rest > 0.1: SEQ.append(dict(kind="card", id="card", shots=[(dict(v, start=v.get("start", 0) + used), 1.0)], dur=rest, music=True, hold=True))
    SEQ.append(dict(kind="card", id="card", shots=[(dict(type="image", src=last_frame(v["src"])), 1.0)], dur=min_hold, music=True, hold=True))

# ===== Draft 9.8 (6 Dec, ay 11:01 notes on 9.7: AY-NOTES-DRAFT9-7.md P1-P34; 11:12 pro references only). Voice draft-v9/vo11 (scratch).
P98G("G92-O-intro-board-c2", ["O1", "O2", "O3", "O4"], cut=("O4", F97("D3", "D3_B_chovy_kills_showmaker_SoloCarry_1m49.1-1m54.5.mp4"), "fair"))

# 1. Did Chovy choke?
_D6 = "D6_lifts_knight_first_then_team_VOD3h30m39-3h31m45.mp4"  # 9.9 (ay V4): BLG lifting the trophy back, as in 9.7; no knight stream crop
talk("1", (F97("D6", _D6, 0.0), 7.5), (F97("D6", _D6, 20.0), VO["1"] - 7.5))
kclip("K1", [(301.7, 305.45)], tag=("knight", "on stream, a day or two after the final"))  # P1: knight's own stream clip, no Chovy footage under it
if V("reason"): talk("M12", F97("D6", _D6, 30.0))  # ay reason (ledger A058), over the BLG trophy-lift footage (K1 picture has burned-in subtitles)
talk("2", P98("G92-2-chovy-vs-mid-c1"))  # P2: no Faker clause or Faker clip
_lw = 4.1  # P4: Annie clip waits on PC download D9; 9.7 shots stand in
MISSING_ASSETS.append("D9 Chovy Annie clip for 2x")
talk("2xr" if V("cs") else "2x", (PF9("18_chovy_syndra_free_farm", "chovy_syndra_wave_W26F_G1_15m50-16m15.mp4", 0.0), _lw), (PF9("18_chovy_syndra_free_farm", "chovy_river_walk_W26F_G1_8m57-9m04.mp4", 0.0), VO["2xr" if V("cs") else "2x"] - _lw))
kclip("K1", [(104.0, 114.5)])
talk("PR", P98("G98-PR-final-pressure-c2"))
kclip("K1", [(10.6, 15.45)])
talk("CS1r" if V("cs") else "CS1", P98("G98-CS1-mid-cs-c2"))  # P5: GAMES PLAYED under the numbers
_fr = AT("18n", "freedom")
talk("18n", (FP("KPOV", 300 + 40), _fr), (PF9("18_knight_tf_roam", "knight_tf_ult_roam_top_G4_2h51m15-2h51m40.mp4", 4.0), VO["18n"] - _fr))
_c = 0
for _i in ["T1", "T1b", "T1c", "T1d"]:
    talk(_i, dict(type="video", src=CHESS, start=_c, rate=1.0)); _c += VO[_i] + 0.25
SEQ.append(dict(kind="card", id="card", shots=[(dict(type="video", src=CHESS, start=_c, rate=1.0), 1.0)], dur=max(0.1, 33.8 - _c), music=True))
_gc, _gcd = "knight_goldcard_chovy_g4_3h04m20-3h04m46.mp4", 8.95  # 9.9 (ay V6): normal zoom, same 3h04m32-3h04m40.95 span
pclip(PF9("17_knight_gold_card_over_wall_kills_chovy", _gc, 12.0), _gcd, tag=("knight", "game 4 of the Worlds 2026 final"))
talk("T2", P98("P9-T2-roaming-mid-c1"))  # P7: ROAMING MIDS / NORMAL MIDS with champion icons
_sh = AT("T2b", "shoving")
talk("T2b", (PF9("18_knight_tf_roam", "knight_tf_ult_into_fight_G4_3h13m50-3h14m12.mp4", 0.0), _sh), (FP("KPOV", 1000), VO["T2b"] - _sh))
kclip("K2", [(216.6, 227.2)], tag=("knight", "solo stream after the final"))
talk("20b", P95("G93-20b-quote-april"))
talk("17b", P97("G98-17b-golf")); HOLD(P97("G98-17b-golf"), VO["17b"] + 0.25)  # 9.9 V26: DISTRACTED lands at the cut
talk("17c", PF9("18_chovy_syndra_free_farm", "chovy_syndra_wave_W26F_G1_15m50-16m15.mp4", 7.75))
# P3/P9: the 4:44 knight clip (K1 72.5-89.75) is cut
talk("1b", FP("KPOV", 300))
# P10: M2 (selfish CS) cut
talk("8m", dict(C92("chovy_w26_sf.jpg", 0.55)))
pclip(PF9("23_chovy_chaofun", "chovy_anxiety_answer_1m12.6-1m28.97.mp4", 2.4), 13.97, tag=("Chovy", "to Chaofun, after losing to KT at Worlds 2025"))
SEQ[-1]["subs"] = [dict(t0=0.5, t1=6.8, text="When we're behind on value, or when the game isn't going our way,"), dict(t0=6.8, t1=13.5, text="I get more anxious, and I tend to force things.")]
talk("8n", P98("G97-8n-drop-three-c2"))  # P11/P12: no flash, mid-lane icon in the AVERAGE MID circle
HOLD(P98("G97-8n-drop-three-c2"), VO["8n"] + 0.25)  # 9.9 V26: "10 SERIES" note lands at the cut
talk("8c0", dict(P9("LG-last-video-elo", max(0.0, 21.5 - VO["8c0"] - 0.25))))
HOLD(P9("LG-last-video-elo", max(0.0, 21.5 - VO["8c0"] - 0.25)), VO["8c0"] + 0.25)  # 9.9 V26: +2/-2 land at the cut
# 9.9 sweep: 8d, 8e and E1 play over one live graph (c7: dims on "GOAT" and "next to Faker"); E1 was a frozen frame for 12 s
BLACK()
P98G("G92-8d-all-players-c7", ["8d", "8e", "E1r" if V("facts") else "E1"])  # V10/V11/V12 kept: re-voiced 8d, faces in the gap on "here", ends on the graph
HOLD(P98("G92-8d-all-players-c7"), VO["8d"] + VO["8e"] + VO["E1r" if V("facts") else "E1"] + 0.75)
# V13: M1n/BLn (metamorphosis) replaced: knight on the two Chovys (K1 261-278: "mid can't get influenced by teammates ...
#  his playstyle changed so much"), then old vs new Chovy (models-v3/c26_two_chovys.json) and ay's own closing words (TC3)
kclip("K1", [(260.8, 278.05)])  # ends before the camera cut at 278.61
P98G("G99-TC-two-chovys-c3", ["TC1", "TC2", "TC3"])
HOLD(P98("G99-TC-two-chovys-c3"), VO["TC1"] + VO["TC2"] + VO["TC3"] + 0.75)  # 9.9 sweep: question lands on "comments", hold 1 s

# 2. Regions
_rj = AT("R1", "just", 2)
BLACK()
talk("R1", (dict(P98("G93-R1-regions-q-c1"), span=_rj), _rj), (P9("P9-R2-elo-regions"), VO["R1"] - _rj))
talk("R3", P98("P9-R3-regions-c2"))  # 9.9 sweep: dim on "blind spot", Korea / the West light
HOLD(P98("P9-R3-regions-c2"), VO["R3"] + 0.25)  # the West lights near the end: 1 s hold (V26)
talk("R5", dict(P92("P9-R5-t1-geng-worlds"), span=VO["R5"] + 0.25))
talk("R6a", P95("LAB-R6a-worlds-rank"))
# 9.9 V15: R6c theory cut; straight into ay's Karina line
talk("R6b", X8("I02_FAKER_KARINA_SPOT", "I02_FAKER_KARINA_SPOT_full.mp4", 2.3))  # ends before the advert cuts at 7.34 s

# 3. Comebacks
BLACK()
talk("25", RF("1:43"), RF("2:10"), RF("28:30"))
_DF = "deft_m51_lolpanda_credit.mp4"  # P16: Deft's own POV waits on PC download D10; 9.7 clip stands in
MISSING_ASSETS.append("D10 Deft POV TP + Nexus 1 HP")
talk("m51", (PF9("16_deft_nexus_1hp_inhib_respawn", _DF, 0.0, rate=0.48), 4.0 / 0.48), (PF9("16_deft_nexus_1hp_inhib_respawn", _DF, 4.0), VO["m51"] - 4.0 / 0.48))
PRE("m54n", X8("I05_DRX_EDG_G2_END", "I05_DRX_EDG_G2_LAST3MIN_5645-5952.mp4", 120), "it's", P98("G98-m54n-zero-two-c1"))  # P17: 7.7%
_tm = AT("m54n", "it's"); HOLD(P98("G98-m54n-zero-two-c1", _tm), VO["m54n"] + 0.25 - _tm)  # 9.9 V26: 7.7% lands at the cut
talk("28r" if V("facts") else "28", RF("36:55"))
rclip("37:35", "37:53.61", tag=("T1", "before the 2022 final"))
_pw = AT("29", "when")
talk("29", (dict(P98("LAB-29-penalty-cite-c3"), span=_pw), _pw), (P97("G98-30-penalty-goal", _pw), VO["29"] - _pw))
HOLD(P97("G98-30-penalty-goal", _pw), VO["29"] + 0.25 - _pw)  # 9.9 V26: 62% lands at the cut
talk("32", RF("46:50"))
rclip("47:03.5", "47:24.26", tag=("Ssong", "DRX coach, 2022"))
talk("32b", RF("50:59.9"))
BLACK()
talk("34", FP("TRL", 66.7), FP("LRH", 2190))
talk("38b", P98("G99-38b-ratones-race-nolec-c2"))  # 9.9 V18: LEC games out, re-voiced
talk("LRF1", P98("G95-LRF1-model-icons-c5"))  # V19: ay's wording, Atakhan line
# V20: LRF2 flip-time cut
talk("LRF3", P98("G97-LRF3-flip-kinds-nolec-c2"))  # no-LEC counts
# V21: LRF4 + the Shifters clip cut (recommended; ay to confirm)
P98G("D6-35-ratones-strip98-c1", ["35", "37", "38r", "39", "40r" if V("l40") else "40"])  # P21: the 9.6 graph back, only the 5-of-6 fix
SEQ.append(dict(kind="clip", id="clip", src="LRV", pieces=[(2558 + (VO["40r" if V("l40") else "40"] + 0.25) * 0.5, 2558 + (VO["40r" if V("l40") else "40"] + 0.25) * 0.5 + 8.0)], bg=None, tag=None, music=False, fadeOut=3.0, vol=0.5))

# 4. Fearless
BLACK()
talk("F1", G("L49g-fearless-grid", v=2)); SEQ[-1]["newtrack"] = True
talk("F2", P98("LAB-F2-deciders-c1"))  # P22: re-voiced (mindset line), graph re-clocked
HOLD(P98("LAB-F2-deciders-c1"), VO["F2"] + 0.25)  # 9.9 V26: gold highlight lands at the cut
_fz = AT("F3", "like", 3)  # 9.9 V23: "like Zeus's last pick Mundo"
talk("F3", (dict(P98("G99-F3b-late-score-c3"), span=_fz), _fz), (PF9("22_zeus_mundo", "zeus_mundo_nexus_push_MSI26F_G5_45m50-46m14.mp4", 4.0), VO["F3"] - _fz))  # 9.9 V23: fair late score (win above gold at 15), portraits on a scale (MachineLoLing frames)
talk("F4", dict(P98("G99-F4-fearless-upsets-c1"), span=VO["F4"] + 0.25))  # P25: grander upsets graph
talk("F5", dict(P98("G98-F4-fearless-favs-c3", VO["F4"] + 0.25), span=VO["F5"] + 0.25))  # 9.9: re-render, one-frame header flicker at 878 in c2

# 5. Clutch
_C1 = "C1r" if V("unit") else "C1"
_cf, _ct = AT(_C1, "faker", 2), AT(_C1, "this")
BLACK()
talk(_C1, (dict(P98("G98-C1-clutch-circles-c2"), span=_cf), _cf), (PF9("11_faker_galio_2024", "W24F_G5_44m09-46m04.mp4", 70), _ct - _cf), (PF9("12_blg_t1_sf_g3", "W26SF_G3_clock26m35-28m30_1m57m31-1m59m26.mp4", 0.0), VO[_C1] - _ct))
# P27: C1w cut
talk("C2n", PF9("11_faker_galio_2024", "W24F_G5_21m59-22m29.mp4", 0.0))
_g1, _g2 = AT("C2o", "then"), AT("C2o", "took")
talk("C2o", (dict(P98("G96-C2o-flip-panel-c1"), span=_g1), _g1), (F97("D2", "D2_live_official_VOD44m41-45m05.mp4", 2.0), _g2 - _g1), (P98("G96-C2o-flip-panel-c1", _g2), VO["C2o"] - _g2))  # P28: no flash
_SF = "W26SF_G3_clock26m35-28m30_1m57m31-1m59m26.mp4"
_tsf, _tv, _tn, _tt = AT("C3n", "in", 2), AT("C3n", "viper's"), AT("C3n", "next"), AT("C3n", "this", 3)
talk("C3n", (PF9("12_blg_t1_sf_g3", _SF, 40.0), _tsf), (dict(P98("G96-C3n-flip-panel-c1", 0.0), span=_tv - _tsf), _tv - _tsf), (PF9("12_blg_t1_sf_g3", _SF, 11), _tn - _tv), (PF9("12_blg_t1_sf_g3", _SF, 63), _tt - _tn), (P98("G96-C3n-flip-panel-c1", _tt), VO["C3n"] - _tt))  # P29
HOLD(P98("G96-C3n-flip-panel-c1", _tt), VO["C3n"] + 0.25 - _tt)  # 9.9 V26: the panel finishes and sits 1 s (was cut off at 17:16)
talk("C3w", PF9("12_blg_t1_sf_g3", _SF, 99))
_th = AT("C4", "this") + 1.0  # 9.9 V26: the "?" sits 1 s before the Rengar footage
talk("C4", (P98("G99-C4q-faker-clutch-q"), _th), (X8("I04_FAKER_RENGAR_NA_BOOTCAMP", "I04_FAKER_RENGAR_NA_BOOTCAMP_0.mp4", 180), VO["C4"] - _th))  # P31: question graphic, Rengar from "This year"
talk("C4s", P97("G98-C4s-taper"))  # P32 rebuild waits on the study numbers (D13)
talk("C6", dict(P98("P9-C6-worlds-swarm-c1"), span=VO["C6"] + 0.25))  # P33: same swarm turns into ages, Faker to the oldest spot
talk("C5", PF9("24_369_valorant", "c5b_369_pov_webcam_fullheight.mp4", 0.0))
talk("C6b", P94("G94-C6b-tops-improved"))
talk("C7", X8("I04_FAKER_RENGAR_NA_BOOTCAMP", "I04_FAKER_RENGAR_NA_BOOTCAMP_0.mp4", 60))

# ending (P34: Deft's "I'm not a machine" then a slow fade to black)
talk("68", RF("50:24"))
rclip("50:29", "50:44.5", tag=("Deft", "DRX AD carry"))  # ends on "I'm not a machine", before the casters
SEQ.append(dict(kind="card", id="card", shots=[(dict(type="video", src="_local/risev/RISE_full.mp4", start=ts("50:44.9"), rate=0.03), 1.0)], dur=2.5, music=False, fadeOut=2.5))  # P34: the last picture held and faded to black in silence
SEQ.append(dict(kind="card", id="card", shots=[(dict(type="outro", lines=["", "Not endorsed by Riot Games. League of Legends footage © Riot Games."]), 1.0)], dur=3.0, music=False))

for _s in SEQ:
    if _s.get("kind") == "talk": _s["music"] = True
