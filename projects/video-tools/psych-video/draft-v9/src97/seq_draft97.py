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

# ===== Draft 9.7 (6 Dec, ay 07:25 "make all changes": AY-NOTES-DRAFT9-6.md N1-N57 + Y3). Voice draft-v9/vo11 (scratch).
# Intro (N1 damage a minute instead of CS; N2 no gameplay: the board stays up, Chovy B-roll waits on the PC download D3)
P97G("G92-O-intro-board", ["O1", "O2", "O3", "O4"], cut=("O4", F97("D3", "D3_B_chovy_kills_showmaker_SoloCarry_1m49.1-1m54.5.mp4"), "fair"))  # N2: Chovy B-roll after the board (Solo Carry montage, its logo top right)

# 1. Did Chovy choke? (N9 order: laning praise first, muscle-memory clip near the end)
_D6 = "D6_lifts_knight_first_then_team_VOD3h30m39-3h31m45.mp4"  # N3 (PC batch D6): knight's solo lift first (casters call it), then Bin's
talk("1", (F97("D6", _D6, 0.0), 7.5), (F97("D6", _D6, 20.0), VO["1"] - 7.5))
kclip("K1", [(301.7, 305.45)], bg=F97("D3", "D3_A_chovy_kills_faker_SoloCarry_0m52.5-0m57.8.mp4"), tag=("knight", "on stream, a day or two after the final"))  # N5: knight's praise over Chovy highlights (Solo Carry montage, logo top right)
talk("2", P97("G92-2-chovy-vs-mid"))
pclip(PF9("09_faker_lie_detector", "EWC_SettleInParis_ep2_1m45-2m10.mp4", 2.0), 12.9, tag=("Faker", "lie detector test with Chovy, Esports World Cup 2026"))
_lw = 4.1  # N8: Chovy leaves his wave, then walks to his team (river walk moved here from 17c; no shot used twice)
talk("2x", (PF9("18_chovy_syndra_free_farm", "chovy_syndra_wave_W26F_G1_15m50-16m15.mp4", 0.0), _lw), (PF9("18_chovy_syndra_free_farm", "chovy_river_walk_W26F_G1_8m57-9m04.mp4", 0.0), VO["2x"] - _lw))
kclip("K1", [(104.0, 114.5)])  # "no pressure" (knight), then the data
talk("PR", P97("G98-PR-final-pressure-c1"))  # N10: normal pressure vs the final against knight; Y3: the waves clip right after this board
kclip("K1", [(10.6, 15.45)])  # N13: "doesn't eat waves", then the CS graph
talk("CS1", P97("G98-CS1-mid-cs"))  # N13/N14
_fr = AT("18n", "freedom")
talk("18n", (FP("KPOV", 300 + 40), _fr), (PF9("18_knight_tf_roam", "knight_tf_ult_roam_top_G4_2h51m15-2h51m40.mp4", 4.0), VO["18n"] - _fr))
_c = 0
for _i in ["T1", "T1b", "T1c", "T1d"]:
    talk(_i, dict(type="video", src=CHESS, start=_c, rate=1.0)); _c += VO[_i] + 0.25
SEQ.append(dict(kind="card", id="card", shots=[(dict(type="video", src=CHESS, start=_c, rate=1.0), 1.0)], dur=max(0.1, 33.8 - _c), music=True))
_gc13 = "knight_goldcard_chovy_ZOOM13_3h04m32-3h04m40.mp4"
_gc = _gc13 if os.path.exists(PV + "/footage/plan9/17_knight_gold_card_over_wall_kills_chovy/" + _gc13) else "knight_goldcard_chovy_ZOOM_3h04m32-3h04m40.mp4"
_run = "knight_goldcard_chovy_ZOOM13_ends-on-run_3h04m32-3h04m40.95.mp4"
if os.path.exists(PV + "/footage/plan9/17_knight_gold_card_over_wall_kills_chovy/" + _run): _gc, _gcd = _run, 8.95
else: _gcd = 8.0; MISSING_ASSETS.append("gold card clip ending on 'run'")
pclip(PF9("17_knight_gold_card_over_wall_kills_chovy", _gc, 0.0), _gcd, tag=("knight", "game 4 of the Worlds 2026 final"))
talk("T2", P95("P9-T2-roaming-mid"))
_sh = AT("T2b", "shoving")  # the wave clip went to 2x: knight's own POV shoving waves from "shoving"
talk("T2b", (PF9("18_knight_tf_roam", "knight_tf_ult_into_fight_G4_3h13m50-3h14m12.mp4", 0.0), _sh), (FP("KPOV", 1000), VO["T2b"] - _sh))
kclip("K2", [(216.6, 227.2)], tag=("knight", "solo stream after the final"))
talk("20b", P95("G93-20b-quote-april"))
talk("17b", P97("G98-17b-golf"))  # N16/N17: golf putting (Beilock 2002) instead of football dribbling
talk("17c", PF9("18_chovy_syndra_free_farm", "chovy_syndra_wave_W26F_G1_15m50-16m15.mp4", 7.75))  # plain Chovy farming (river walk now in 2x)
kclip("K1", [(72.5, 89.75)], tag=("knight", "on stream, a day or two after the final"))  # N4/N9: ends on "I feel so bad for him looking him do that" (speech ends 89.73, next line 90.88)
talk("1b", FP("KPOV", 300))
talk("M2", P96("G97-M2-selfish-cs"))
# N20: 21n cut; N23: 8m2 cut
talk("8m", dict(C92("chovy_w26_sf.jpg", 0.55)))
pclip(PF9("23_chovy_chaofun", "chovy_anxiety_answer_1m12.6-1m28.97.mp4", 2.4), 13.97, tag=("Chovy", "to Chaofun, after losing to KT at Worlds 2025"))
SEQ[-1]["subs"] = [dict(t0=0.5, t1=6.8, text="When we're behind on value, or when the game isn't going our way,"), dict(t0=6.8, t1=13.5, text="I get more anxious, and I tend to force things.")]
talk("8n", P97("G97-8n-drop-three"))  # N21: no "all 21 losses" box
talk("8c0", dict(P9("LG-last-video-elo", max(0.0, 21.5 - VO["8c0"] - 0.25))))
talk("8d", dict(P97("G92-8d-all-players"), span=VO["8d"] + 0.25))  # N22: the players near Faker at the end
talk("8e", dict(P97("G92-8d-all-players", VO["8d"] + 0.25), span=VO["8e"] + 0.25))
_e1 = VO["E1"] - 5.75
talk("E1", (dict(C92("chovy_w26_sf.jpg", 0.35)), _e1), (F97("D3", "D3_C_chovy_soloq_triple_to_quadra_SoloCarry_7m40.3-7m46.3.mp4"), 5.75))  # N18 new ending line; his photo, then a Chovy highlight

# 2. Regions (unchanged)
_rj = AT("R1", "just", 2)
talk("R1", (dict(P96("G93-R1-regions-q"), span=_rj), _rj), (P9("P9-R2-elo-regions"), VO["R1"] - _rj))
talk("R3", P92("P9-R3-regions"))
talk("R5", dict(P92("P9-R5-t1-geng-worlds"), span=VO["R5"] + 0.25))
talk("R6a", P95("LAB-R6a-worlds-rank"))
talk("R6c", P93("G93-R6c-nuguri"))
talk("R6b", X8("I02_FAKER_KARINA_SPOT", "I02_FAKER_KARINA_SPOT_full.mp4", 3))

# 3. Comebacks
talk("25", RF("1:43"), RF("2:10"), RF("28:30"))
_DF = "deft_m51_lolpanda_credit.mp4"  # N27: only the TP and the Nexus to 1 HP (TP part at 1.75x of the original, Nexus at 1x), cut before the inhib respawn
talk("m51", (PF9("16_deft_nexus_1hp_inhib_respawn", _DF, 0.0, rate=0.48), 4.0 / 0.48), (PF9("16_deft_nexus_1hp_inhib_respawn", _DF, 4.0), VO["m51"] - 4.0 / 0.48))
PRE("m54n", X8("I05_DRX_EDG_G2_END", "I05_DRX_EDG_G2_LAST3MIN_5645-5952.mp4", 120), "it's", P97("G98-m54n-zero-two"))  # N28: counts, no model
talk("28", RF("36:55"))
rclip("37:35", "37:53.61", tag=("T1", "before the 2022 final"))
_pw = AT("29", "when")  # N32: first half only, no repeat of the 0-2 graph
talk("29", (dict(P97("LAB-29-penalty-cite-c1"), span=_pw), _pw), (P97("G98-30-penalty-goal", _pw), VO["29"] - _pw))  # N30: the real paper page, only the sentence highlighted; N31: goal + ball rebuilt from Vox HAuwPue57Vs 2:48
talk("32", RF("46:50"))
rclip("47:03.5", "47:24.26", tag=("Ssong", "DRX coach, 2022"))
talk("32b", RF("50:59.9"))
# N33: U1 cut
talk("34", FP("TRL", 66.7), FP("LRH", 2190))
talk("38b", P97("G94-38b-ratones-race-c1"))  # N34 + no ambient gameplay under the voice (rule 6 Dec)
talk("LRF1", P97("G95-LRF1-model-icons-c2"))  # N36
talk("LRF2", P95("G95-LRF2-flip-minutes"))
talk("LRF3", P97("G97-LRF3-flip-kinds"))  # N37
talk("LRF4", P97("G95-LRF4-shifters-c1"))  # N38/N39: graph only
pclip(F97("D4", "D4_LR_vs_SHFT_baron_ace_VOD38m05-39m01_game32m33-33m28.mp4", 30.0), 20.5, tag=("LEC", "Los Ratones vs Shifters, 2026"))  # N38: the real Baron (33:07) + 3-0 fight to the ace (33:21), with casters
P97G("G98-35-ratones-run-c3", ["35", "37", "38r", "39", "40"])  # N40-N43: one graph, first four losses, then the next six, then win chance
SEQ.append(dict(kind="clip", id="clip", src="LRV", pieces=[(2558 + (VO["40"] + 0.25) * 0.5, 2558 + (VO["40"] + 0.25) * 0.5 + 8.0)], bg=None, tag=None, music=False, fadeOut=3.0, vol=0.5))

# 4. Fearless (Y3: Draft mind games cut and saved for another video; Fearless takes its place)
talk("F1", G("L49g-fearless-grid", v=2)); SEQ[-1]["newtrack"] = True
talk("F2", LAB("LAB-F2-deciders"))
_fz = AT("F3", "like")
talk("F3", (dict(P97("G98-F3-scaling-c1"), span=_fz), _fz), (PF9("22_zeus_mundo", "zeus_mundo_nexus_push_MSI26F_G5_45m50-46m14.mp4", 4.0), VO["F3"] - _fz))  # N46 rebuild
P97G("G98-F4-fearless-favs-c2", ["F4", "F5"])  # N48

# 5. Clutch
_cf, _ct = AT("C1", "faker", 2), AT("C1", "this")  # N49: the League video's clutch graph with Bin and Faker circled, then the two series
talk("C1", (dict(P97("G98-C1-clutch-circles"), span=_cf), _cf), (PF9("11_faker_galio_2024", "W24F_G5_44m09-46m04.mp4", 70), _ct - _cf), (PF9("12_blg_t1_sf_g3", "W26SF_G3_clock26m35-28m30_1m57m31-1m59m26.mp4", 0.0), VO["C1"] - _ct))
talk("C1w", G("L18-clutch-list-c1", 10.5, v=1))
talk("C2n", PF9("11_faker_galio_2024", "W24F_G5_21m59-22m29.mp4", 0.0))  # N50: game five on screen (Faker on Galio kills ON at ~10 s)
_g1, _g2 = AT("C2o", "then"), AT("C2o", "took")  # N51: Faker's flash onto knight + taunt, official broadcast (flash ~3 s into the clip)
talk("C2o", (dict(P97("G96-C2o-flip-panel"), span=_g1), _g1), (F97("D2", "D2_live_official_VOD44m41-45m05.mp4", 2.0), _g2 - _g1), (P97("G96-C2o-flip-panel", _g2), VO["C2o"] - _g2))
_tv, _tn, _tt = AT("C3n", "viper's"), AT("C3n", "next"), AT("C3n", "this", 3)
_SF = "W26SF_G3_clock26m35-28m30_1m57m31-1m59m26.mp4"
talk("C3n", (dict(P97("G96-C3n-flip-panel"), span=_tv), _tv), (PF9("12_blg_t1_sf_g3", _SF, 11), _tn - _tv), (PF9("12_blg_t1_sf_g3", _SF, 63), _tt - _tn), (P97("G96-C3n-flip-panel", _tt), VO["C3n"] - _tt))  # N52
talk("C3w", PF9("12_blg_t1_sf_g3", _SF, 99))
talk("C4", X8("I04_FAKER_RENGAR_NA_BOOTCAMP", "I04_FAKER_RENGAR_NA_BOOTCAMP_0.mp4", 180), X8("I04_FAKER_RENGAR_NA_BOOTCAMP", "I04_FAKER_RENGAR_NA_BOOTCAMP_0.mp4", 330))
talk("C4s", P97("G98-C4s-taper"))  # N53: taper study (Bosquet 2007)
_to = AT("C6", "oldest")
talk("C6", (dict(P97("P9-C6-worlds-swarm"), span=_to), _to), (P97("G98-C6-mid-ages"), VO["C6"] - _to))  # N54
talk("C5", PF9("24_369_valorant", "c5b_369_pov_webcam_fullheight.mp4", 0.0))
# N55: the myinstants Vine boom (PC batch D1) mixed into vo11/C5.mp3 at 6.6 s, where 369's webcam pops in
talk("C6b", P94("G94-C6b-tops-improved"))
talk("C7", X8("I04_FAKER_RENGAR_NA_BOOTCAMP", "I04_FAKER_RENGAR_NA_BOOTCAMP_0.mp4", 60))

# ending (N56: Deft ends on "I'm not a machine", before the next line and the cut at 50:45.71)
talk("68", RF("50:24"))
rclip("50:29", "50:44.5", tag=("Deft", "DRX AD carry"))
SEQ.append(dict(kind="card", id="card", shots=[(dict(type="outro", lines=["", "Not endorsed by Riot Games. League of Legends footage © Riot Games."]), 1.0)], dur=3.0, music=False))

for _s in SEQ:
    if _s.get("kind") == "talk": _s["music"] = True
