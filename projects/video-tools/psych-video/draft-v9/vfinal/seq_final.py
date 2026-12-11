# FINAL cut (7 Dec, ay 15:53 "can we just finish this video?"). Built from 9.9R (seq_draft99.py, all switches on).
# Always on: knight "I feel so bad for him" at 1:00 (W1), 2n, A064a casters after 17c, V8 clip for the 8m photo,
#  DRX: Deft play with casters (V16) between m51a/m51b, the game 5 Elder fight (E5 over C31 + casters),
#  Los Ratones: LRF3n + ay's Baron line W2 (G910 graph), Baus + Caedrel inside line 35, Rekkles after 40r,
#  taper line C4sn with the taper graphic (G910). Music ducked under talking clips (planner "ducks").
# PSYCH_VAR cuts (ONLY once ay confirms, STRUCTURE-9-9R.md #1/#2/#3/#5/#6): knight 1:59 + K2 cut, 8c0n, Two Chovys out,
#  F3-F5 out and F1-F2 open the clutch chapter, C2n-C3w out.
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
#  unit = "per ten big series" at C1 (council gap 2), l40 = line 40 reworded to what Rekkles says (doc, question A),
#  bed = the music keeps running under talking clips (sound study rule 4; ay's call)
_VAR = set(_os.environ.get("PSYCH_VAR", "").split(","))
def V(k): return "all" in _VAR or k in _VAR
P8 = "prop8" in _VAR  # ay 8 Dec proposal (vfinal/SCRIPT-PROPOSAL-8DEC.md): new clip lead-ins + the 1:41-2:45 reorder; only once ay says yes
CUT = "cuts" in _VAR  # never switched on by "all": only once ay confirms
def P99F(item, file, start=0.0, rate=1.0):
    """final footage (footage/plan99, PC batch 7 Dec)"""
    if not os.path.exists(f"{PV}/footage/plan99/{item}/{file}"): MISSING_ASSETS.append("final footage " + item + "/" + file)
    return dict(type="video", src=f"_local/p99f/{item}/{file}", start=start, rate=rate)
def SUBS(lines, off=0.0):
    return [dict(t0=max(0.0, a - off), t1=b - off + 0.3, text=t) for a, b, t in lines]
def SND(vol=None, tail=None, talking=False):
    """9.9 sound (psych-video/sound/transitions/SOUND-TRANSITIONS.md, measured on 25 reference handovers): the clip just
    added gets its level matched to ay's voice (talking 0 LU, casters +2 LU), a longer audio tail fade where it ran into
    ay's first word, and, with PSYCH_VAR bed (ay's call), the music bed keeps running under a talking clip"""
    it = SEQ[-1]
    if vol is not None: it["vol"] = vol
    if tail is not None: it["tail"] = tail
    if talking and V("bed"): it["bed"] = True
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

_HOLD_S = 0.7  # Y14 (ay 8 Dec 07:47): "a little pause, but it's a little bit too long" (was 1.0 s, ay V26)
_AE = {}
def anim_end(src, t0):
    """Y13 (ay 8 Dec): first moment at or after t0 where the graphic stops moving (0.4 s with no change), so a hold never
    plays a long silent animation and never cuts one off mid-way. None if it never settles."""
    import subprocess, re as _r
    k, rest = src[len("_local/"):].split("/", 1); f = os.path.join(LINKS[k], rest)
    if f not in _AE:
        o = subprocess.run(["ffmpeg", "-hide_banner", "-i", f, "-vf", "freezedetect=n=0.0015:d=0.4", "-an", "-f", "null", "-"], capture_output=True, text=True).stderr
        st = [float(x) for x in _r.findall(r"freeze_start: ([0-9.]+)", o)]; en = [float(x) for x in _r.findall(r"freeze_end: ([0-9.]+)", o)]
        _AE[f] = [(a, en[i] if i < len(en) else 1e9) for i, a in enumerate(st)]
    for a, b in _AE[f]:
        if b > t0 + 0.05: return max(a, t0)
    return None
def frame_at(src, t):
    """a still of a graphic at t seconds (scratch freeze folder)"""
    import subprocess
    k, rest = src[len("_local/"):].split("/", 1)
    name = _re.sub(r"\W", "_", rest) + f"_{t:.2f}.png"; dst = os.path.join(FREEZE, name)
    if not os.path.exists(dst):
        os.makedirs(FREEZE, exist_ok=True)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", f"{t:.3f}", "-i", os.path.join(LINKS[k], rest), "-frames:v", "1", "-update", "1", dst], check=True)
    return "_local/freeze/" + name
def HOLD(v, used, min_hold=None):
    """9.9 (ay V26) + Y13/Y14 (ay 8 Dec): after a graph change the graph sits a short moment. Plays the graphic on from where
    its line ended only until the running animation finishes (never the rest of the file), then holds that frame."""
    min_hold = _HOLD_S if min_hold is None else min_hold
    t0 = v.get("start", 0) + used; L = media_len(v["src"])
    ae = anim_end(v["src"], t0)
    stop = min(L - 0.05, ae) if ae is not None else L - 0.05
    rest = stop - t0
    if rest > 0.1: SEQ.append(dict(kind="card", id="card", shots=[(dict(v, start=t0), 1.0)], dur=rest, music=True, hold=True))
    still = frame_at(v["src"], max(t0, stop)) if ae is not None else last_frame(v["src"])
    SEQ.append(dict(kind="card", id="card", shots=[(dict(type="image", src=still), 1.0)], dur=min_hold, music=True, hold=True))

# ===== Draft 9.8 (6 Dec, ay 11:01 notes on 9.7: AY-NOTES-DRAFT9-7.md P1-P34; 11:12 pro references only). Voice draft-v9/vo11 (scratch).
P98G("G92-O-intro-board-c2", ["O1", "O2", "O3", "O4"], cut=("O4", F97("D3", "D3_B_chovy_kills_showmaker_SoloCarry_1m49.1-1m54.5.mp4"), "fair"))

# 1. Did Chovy choke?
_D6 = "D6_lifts_knight_first_then_team_VOD3h30m39-3h31m45.mp4"  # 9.9 (ay V4): BLG lifting the trophy back, as in 9.7; no knight stream crop
talk("1", (F97("D6", _D6, 0.0), 7.5), (F97("D6", _D6, 20.0), VO["1"] - 7.5))
kclip("K1", [(82.0, 89.9)], tag=("knight", "on stream, a day or two after the final"))  # Y7 (ay 8 Dec): ends on "I feel so bad for him" (speech ends 89.9; kclip adds the 0.5 s TAIL = 90.4, subtitle gone, before "pro play" at 90.8)  # P1: knight's own stream clip, no Chovy footage under it
SND(0.76, talking=True)
if V("reason"): talk("M12", F97("D6", _D6, 30.0))  # ay reason (ledger A058), over the BLG trophy-lift footage (K1 picture has burned-in subtitles)
talk("2n", P98("G92-2-chovy-vs-mid-c1"))  # W: compared with the average LCK mid  # P2: no Faker clause or Faker clip
_lw = 4.1  # P4: Annie clip waits on PC download D9; 9.7 shots stand in
MISSING_ASSETS.append("D9 Chovy Annie clip for 2x")
talk("2xr" if V("cs") else "2x", (PF9("18_chovy_syndra_free_farm", "chovy_syndra_wave_W26F_G1_15m50-16m15.mp4", 0.0), _lw), (PF9("18_chovy_syndra_free_farm", "chovy_river_walk_W26F_G1_8m57-9m04.mp4", 0.0), VO["2xr" if V("cs") else "2x"] - _lw))
if P8:  # Y11: farm proof first, then knight's "no pressure" clip leads into the pressure stat (damage at 14), then his POV
    talk("PR", P98("G98-PR-final-pressure-c2"))
    talk("CS1n", P98("G98-CS1-mid-cs-c2"))
    kclip("K1", [(104.0, 114.1)]); SND(talking=True)
    talk("LP1", P98("G911-LP1-lane-damage-c1")); HOLD(P98("G911-LP1-lane-damage-c1"), VO["LP1"] + 0.25)
else:
    kclip("K1", [(104.0, 114.1)]); SND(talking=True)  # sound: gap into PR was 0.88 s, end 0.4 s sooner
    talk("PR", P98("G98-PR-final-pressure-c2"))
    if not CUT: kclip("K1", [(10.6, 15.45)]); SND(0.54, talking=True)
    talk("CS1r" if V("cs") else "CS1", P98("G98-CS1-mid-cs-c2"))  # P5: GAMES PLAYED under the numbers
_fr = AT("18n", "freedom")
talk("18n", (FP("KPOV", 300 + 40), _fr), (PF9("18_knight_tf_roam", "knight_tf_ult_roam_top_G4_2h51m15-2h51m40.mp4", 4.0), VO["18n"] - _fr))
_c = 0
for _i in ["T1", "T1b", "T1c", "T1dn" if P8 else "T1d"]:
    talk(_i, dict(type="video", src=CHESS, start=_c, rate=1.0)); _c += VO[_i] + 0.25
SEQ.append(dict(kind="card", id="card", shots=[(dict(type="video", src=CHESS, start=_c, rate=1.0), 1.0)], dur=max(0.1, 33.8 - _c), music=True))
_gc, _gcd = "knight_goldcard_chovy_g4_3h04m20-3h04m46.mp4", 8.95  # 9.9 (ay V6): normal zoom, same 3h04m32-3h04m40.95 span
pclip(PF9("17_knight_gold_card_over_wall_kills_chovy", _gc, 12.0), _gcd, tag=("knight", "game 4 of the Worlds 2026 final")); SND(0.48, tail=0.3)  # casters +8.1 LU -> +2
talk("T2", P98("P9-T2-roaming-mid-c1"))  # P7: ROAMING MIDS / NORMAL MIDS with champion icons
_sh = AT("T2b", "shoving")
talk("T2b", (PF9("18_knight_tf_roam", "knight_tf_ult_into_fight_G4_3h13m50-3h14m12.mp4", 0.0), _sh), (FP("KPOV", 1000), VO["T2b"] - _sh))
if not CUT: kclip("K2", [(216.6, 227.2)], tag=("knight", "solo stream after the final")); SND(0.20, tail=0.3, talking=True)  # +12.8 LU, the biggest jump
talk("20b", P95("G93-20b-quote-april"))
talk("17b", P97("G98-17b-golf")); HOLD(P97("G98-17b-golf"), VO["17b"] + 0.25)  # 9.9 V26: DISTRACTED lands at the cut
talk("17cn" if P8 else "17c", PF9("18_chovy_syndra_free_farm", "chovy_syndra_wave_W26F_G1_15m50-16m15.mp4", 7.75))
_A64 = "A064a_G1_casters_every_wave_dropped_VOD27m37.6-27m49.75.mp4"  # ay asked 5+ times: the casters on Chovy's dropped waves
pclip(P99F("A064", _A64, 0.0), 12.15, tag=("Casters", "Worlds 2026 final, game 1")); SND(0.74, tail=0.3, talking=True)
SEQ[-1]["subs"] = SUBS([(0.0, 5.6, "Every wave that has been dropped has been a small but substantial advantage that Knight has gained."), (5.6, 11.8, "He nearly has a full level over Chovy. He is 20 CS ahead. He is a 1K gold lead.")])
# P3/P9: the 4:44 knight clip (K1 72.5-89.75) is cut
talk("1b", FP("KPOV", 300))
# P10: M2 (selfish CS) cut
talk("8m", P99F("V8", "V8_GEN_vs_KT_W25_semis_end_GenG_headset_VOD5h03m09.0-5h03m20.2.mp4", 0.0))  # W: the real end of the KT series, muted, not the still photo
pclip(PF9("23_chovy_chaofun", "chovy_anxiety_answer_1m12.6-1m28.97.mp4", 2.4), 13.97, tag=("Chovy", "to Chaofun, after losing to KT at Worlds 2025")); SND(0.90, talking=True)
SEQ[-1]["subs"] = [dict(t0=0.5, t1=6.8, text="When we're behind on value, or when the game isn't going our way,"), dict(t0=6.8, t1=13.5, text="I get more anxious, and I tend to force things.")]
talk("8n", P98("G97-8n-drop-three-c2"))  # P11/P12: no flash, mid-lane icon in the AVERAGE MID circle
HOLD(P98("G97-8n-drop-three-c2"), VO["8n"] + 0.25)  # 9.9 V26: "10 SERIES" note lands at the cut
_8c = "8c0n" if CUT else "8c0"
talk(_8c, dict(P9("LG-last-video-elo", max(0.0, 21.5 - VO[_8c] - 0.25))))
HOLD(P9("LG-last-video-elo", max(0.0, 21.5 - VO[_8c] - 0.25)), VO[_8c] + 0.25)  # 9.9 V26: +2/-2 land at the cut
# 9.9 sweep: 8d, 8e and E1 play over one live graph (c7: dims on "GOAT" and "next to Faker"); E1 was a frozen frame for 12 s
BLACK()
P98G("G92-8d-all-players-c7", ["8d", "8e", "E1r" if V("facts") else "E1"])  # V10/V11/V12 kept: re-voiced 8d, faces in the gap on "here", ends on the graph
HOLD(P98("G92-8d-all-players-c7"), VO["8d"] + VO["8e"] + VO["E1r" if V("facts") else "E1"] + 0.75)
# V13: M1n/BLn (metamorphosis) replaced: knight on the two Chovys (K1 261-278: "mid can't get influenced by teammates ...
#  his playstyle changed so much"), then old vs new Chovy (models-v3/c26_two_chovys.json) and ay's own closing words (TC3)
if not CUT:
  kclip("K1", [(260.8, 278.05)]); SND(0.62, talking=True)  # ends before the camera cut at 278.61
  P98G("G99-TC-two-chovys-c3", ["TC1", "TC2", "TC3"])
  HOLD(P98("G99-TC-two-chovys-c3"), VO["TC1"] + VO["TC2"] + VO["TC3"] + 0.75)  # 9.9 sweep: question lands on "comments", hold 1 s

# 2. Regions
_rj = AT("R1", "just", 2)
BLACK()
talk("R1", (dict(P98("G93-R1-regions-q-c1"), span=_rj), _rj), (P9("P9-R2-elo-regions"), VO["R1"] - _rj)); SEQ[-1]["newtrack"] = True  # overnight: the music changes with the chapter
talk("R3", P98("P9-R3-regions-c2"))  # 9.9 sweep: dim on "blind spot", Korea / the West light
HOLD(P98("P9-R3-regions-c2"), VO["R3"] + 0.25)  # the West lights near the end: 1 s hold (V26)
talk("R5", dict(P92("P9-R5-t1-geng-worlds"), span=VO["R5"] + 0.25))
talk("R6a", P95("LAB-R6a-worlds-rank"))
# 9.9 V15: R6c theory cut; straight into ay's Karina line
talk("R6b", X8("I02_FAKER_KARINA_SPOT", "I02_FAKER_KARINA_SPOT_full.mp4", 2.3))  # ends before the advert cuts at 7.34 s

# 3. Comebacks
BLACK()
talk("25", RF("1:43"), RF("2:10"), RF("28:30")); SEQ[-1]["newtrack"] = True  # overnight: the music changes with the chapter
_DF = "deft_m51_lolpanda_credit.mp4"  # P16: Deft's own POV waits on PC download D10; 9.7 clip stands in
talk("m51n" if P8 else "m51a", PF9("16_deft_nexus_1hp_inhib_respawn", _DF, 0.0, rate=0.48))
pclip(P99F("V16", "V16_Deft_live_base_push_inhib_respawn_DRX_EDG_W22QF_G2_VOD47m42.95-47m57.0.mp4", 0.0), 13.9, tag=("Casters", "Worlds 2022 quarter final, game 2")); SND(0.72, tail=0.4, talking=True)
talk("m51b", PF9("16_deft_nexus_1hp_inhib_respawn", _DF, 4.0))
PRE("m54n", X8("I05_DRX_EDG_G2_END", "I05_DRX_EDG_G2_LAST3MIN_5645-5952.mp4", 120), "it's", P98("G98-m54n-zero-two-c1"))  # P17: 7.7%
_tm = AT("m54n", "it's"); HOLD(P98("G98-m54n-zero-two-c1", _tm), VO["m54n"] + 0.25 - _tm)  # 9.9 V26: 7.7% lands at the cut
talk("28r" if V("facts") else "28", RF("36:55"))
rclip("37:35", "37:53.61", tag=("T1", "before the 2022 final")); SND(tail=0.3)  # ay's voice was on the doc's last sound
_pw = AT("29", "when")
talk("29", (dict(P98("LAB-29-penalty-cite-c3"), span=_pw), _pw), (P97("G98-30-penalty-goal", _pw), VO["29"] - _pw))
HOLD(P97("G98-30-penalty-goal", _pw), VO["29"] + 0.25 - _pw)  # 9.9 V26: 62% lands at the cut
talk("32", RF("46:50"))
rclip("47:03.5", "47:24.26", tag=("Ssong", "DRX coach, 2022")); SND(tail=0.3)
_C31 = "C31_half.mp4"  # DRX vs T1, Worlds 2022 final game 5, game clock 40:45; camera cut at 15.5 s
if "elder" in _VAR:  # overnight idea 1 (test, ay to say yes): DRX win-chance panel over the fight, casters run on to the mid inhibitor (84%)
    _C31 = "C31_winchance.mp4"
_e5end = 70.5 if "elder" in _VAR else 30.7  # never on with "all"
_E5 = "E5n" if P8 else "E5"
talk(_E5, P99F("C31", _C31, 15.5 - VO[_E5] - 0.25))  # the picture ends on the camera cut; Elder + Deft's double kill land on the words
pclip(P99F("C31", _C31, 15.5), _e5end - 15.5, tag=("Casters", "Worlds 2022 final, game 5")); SND(0.75, tail=0.5, talking=True)
if P8: talk("E5b", P99F("C31", _C31, 68.0))  # "eighty four" over the mid inhibitor (game 41:53)
talk("32b", RF("50:59.9"))
BLACK()
talk("34", FP("TRL", 66.7), FP("LRH", 2190))
talk("38b", P98("G99-38b-ratones-race-nolec-c2"))  # 9.9 V18: LEC games out, re-voiced
talk("LRF1", P98("G95-LRF1-model-icons-c5"))  # V19: ay's wording, Atakhan line
# V20: LRF2 flip-time cut
P98G("G910-LRF3-flip-kinds-baron-c2", ["LRF3n", "W2"])
HOLD(P98("G910-LRF3-flip-kinds-baron-c2"), VO["LRF3n"] + VO["W2"] + 0.5)  # V26: the Baron column sits 1 s  # W2: ay's Baron line, the Baron column lights on "Baron"
# V21: LRF4 + the Shifters clip cut (recommended; ay to confirm)
_n35a = len(_TXT["35a"].split()) if "35a" in _TXT else 23
_t35b = VO["35"] * _n35a / len(_TXT["35"].split())  # where "Then they won" sat on the strip graph's clock
if P8: talk("35an", (dict(P98("D6-35-ratones-strip98-c1", 0.0), span=_t35b), _t35b), (dict(P98("D6-35-ratones-strip98-c1", _t35b), rate=0.03), VO["35an"] - _t35b))  # strip stops on the four losses; Baus line over it
else: talk("35a", dict(P98("D6-35-ratones-strip98-c1", 0.0), span=_t35b))
SEQ.append(dict(kind="card", id="card", shots=[(dict(P98("D6-35-ratones-strip98-c1", _t35b), rate=0.03), 1.0)], dur=_HOLD_S, music=True, hold=True))  # Y14 0.7 s (was V26: 1 s) on the four losses before Baus
pclip(P99F("LR", "LR1_baus_21m17.7-21m35.6.mp4", 0.0), 17.94, tag=("Baus", "Los Ratones top laner")); SND(0.67, tail=0.3, talking=True)
SEQ[-1]["subs"] = SUBS([(0.0, 5.84, "Like, my entire year before, I had a mindset of we're going to enjoy it, we're going to have fun."), (6.56, 11.44, "And then, when I came into LEC and I felt, myself, I wanted to be more serious,"), (11.8, 17.44, "that might have, like, broke the balance a little bit and we got super serious.")])
pclip(P99F("LR", "LR2_caedrel_35m38.8-35m42.6.mp4", 0.0), 3.6, tag=("Caedrel", "Los Ratones owner")); SND(0.68, tail=0.3, talking=True)
SEQ[-1]["subs"] = SUBS([(0.08, 3.26, "The mindset has shifted to we've got nothing to lose.")])
talk("35b", dict(P98("D6-35-ratones-strip98-c1", _t35b), span=VO["35"] + 0.25 - _t35b))
_c = VO["35"] + 0.25
# Y5 (ay 8 Dec 07:47): 38r ends after its first sentence ("won 5, expected 2" out); the strip skips its "about 2 / 5 / 1 in 30" labels
talk("37", dict(P98("D6-35-ratones-strip98-c1", _c), span=VO["37"] + 0.25)); _c += VO["37"] + 0.25
talk("38s", dict(P98("D6-35-ratones-strip98-c1", _c), span=VO["38s"] + 0.25)); _c += VO["38r"] + 0.25 + 0.3  # labels gone by here
for _i in ["39", "40r" if V("l40") else "40"]:
    talk(_i, dict(P98("D6-35-ratones-strip98-c1", _c), span=VO[_i] + 0.25)); _c += VO[_i] + 0.25
pclip(P99F("LR", "LR3_rekkles_56m36.1-56m45.4.mp4", 0.0), 9.3, tag=("Rekkles", "Los Ratones support")); SND(0.46, tail=0.3, talking=True)
SEQ[-1]["subs"] = SUBS([(0.3, 6.42, "So after we beat SK and we're going into the Vitality day, we were aware that we were going to make it even if we lose."), (7.14, 8.94, "We played that game a little bit loose.")])  # P21: the 9.6 graph back, only the 5-of-6 fix
SEQ.append(dict(kind="clip", id="clip", src="LRV", pieces=[(2558 + (VO["40r" if V("l40") else "40"] + 0.25) * 0.5, 2558 + (VO["40r" if V("l40") else "40"] + 0.25) * 0.5 + 8.0)], bg=None, tag=None, music=False, fadeOut=3.0, vol=1.0))  # sound: was 0.5 (-7.7 LU under ay)

# 4. Fearless (with cuts: F1-F2 open the clutch chapter, F3-F5 out)
def _F12():
    talk("F1", G("L49g-fearless-grid", v=2)); SEQ[-1]["newtrack"] = True
    talk("F2", P98("LAB-F2-deciders-c1"))  # P22: re-voiced (mindset line), graph re-clocked
    HOLD(P98("LAB-F2-deciders-c1"), VO["F2"] + 0.25)  # 9.9 V26: gold highlight lands at the cut
if not CUT:
  BLACK(); _F12()
  _fz = AT("F3", "like", 3)  # 9.9 V23: "like Zeus's last pick Mundo"
  talk("F3", (dict(P98("G99-F3b-late-score-c3"), span=_fz), _fz), (PF9("22_zeus_mundo", "zeus_mundo_nexus_push_MSI26F_G5_45m50-46m14.mp4", 4.0), VO["F3"] - _fz))  # 9.9 V23: fair late score (win above gold at 15), portraits on a scale (MachineLoLing frames)
  talk("F4", dict(P98("G99-F4-fearless-upsets-c1"), span=VO["F4"] + 0.25))  # P25: grander upsets graph
  talk("F5", dict(P98("G98-F4-fearless-favs-c3", VO["F4"] + 0.25), span=VO["F5"] + 0.25))  # 9.9: re-render, one-frame header flicker at 878 in c2

# 5. Clutch
_C1 = "C1r" if V("unit") else "C1"
_cf, _ct = AT(_C1, "faker", 2), AT(_C1, "this")
BLACK()
if CUT:
  # Y6 (ay 8 Dec 07:47): "just cut that out", the fearless part is gone
  talk("C1n", P98("G98-C1-clutch-circles-c2")); SEQ[-1]["newtrack"] = True  # one graph for the whole line, then straight to "so what makes Faker so clutch?"
else:
 talk(_C1, (dict(P98("G98-C1-clutch-circles-c2"), span=_cf), _cf), (PF9("11_faker_galio_2024", "W24F_G5_44m09-46m04.mp4", 70), _ct - _cf), (PF9("12_blg_t1_sf_g3", "W26SF_G3_clock26m35-28m30_1m57m31-1m59m26.mp4", 0.0), VO[_C1] - _ct))
if not CUT:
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
talk("C4sn", P98("G910-C4s-taper-field-c2"))
HOLD(P98("G910-C4s-taper-field-c2"), VO["C4sn"] + 0.25)  # V26: BETTER THAN 76% sits 1 s  # W4: the real taper numbers (Bosquet 2007), athlete moves up the field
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
