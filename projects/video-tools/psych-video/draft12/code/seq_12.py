# DRAFT 12 (10 Dec evening, coordinator 18:00 + ay 17:58 "can you try figure that out yourself"): PSYCH_VAR cuts,bed,s11,s12.
# s12 = the fix list (fix-audit-10dec/FIX-LIST-FOR-AY.md A1-A15 + draft11/script-screen-check) and ay's delegated calls:
#  Faker/Bin clutch plays back (C1r, C2n-C3w), LR players' clutch split back (LRF5, non-LEC), DRX Elo odds graph on 28r,
#  taper-study clause cut from C7n. Graphs re-rendered into draft-v9/clips12 (-d12). Voice: /home/user/work/vo12 (vo11 + 5 lines).
#  Leave s12 out of PSYCH_VAR to get draft 11 back exactly.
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
P8 = "prop8" in _VAR
P9D = "dec9" in _VAR  # ay 9 Dec: all approved (Y10 third column, TC back, CL1 clutch stat, downloads) -> vfinal/SCRIPT-FINAL-9DEC.md  # ay 8 Dec proposal (vfinal/SCRIPT-PROPOSAL-8DEC.md): new clip lead-ins + the 1:41-2:45 reorder; only once ay says yes
CUT = "cuts" in _VAR  # never switched on by "all": only once ay confirms
# draft 11 (ay 10 Dec 11:28 "sure", not final: ay checks by watching): the Strengthen thread's keep/cut list.
# PSYCH_VAR s11 applies it; add back_<id> (e.g. back_PR2, back_TC) to put one piece back with no other change.
S11 = "s11" in _VAR
def GONE(k): return S11 and f"back_{k}" not in _VAR
def P99F(item, file, start=0.0, rate=1.0):
    """final footage (footage/plan99, PC batch 7 Dec)"""
    if not os.path.exists(f"{PV}/footage/plan99/{item}/{file}"): MISSING_ASSETS.append("final footage " + item + "/" + file)
    return dict(type="video", src=f"_local/p99f/{item}/{file}", start=start, rate=rate)
def SUBS(lines, off=0.0):
    return [dict(t0=max(0.0, a - off), t1=b - off + 0.3, text=t) for a, b, t in lines]
def SND(vol=None, tail=None, talking=False, adur=None):
    """9.9 sound (psych-video/sound/transitions/SOUND-TRANSITIONS.md, measured on 25 reference handovers): the clip just
    added gets its level matched to ay's voice (talking 0 LU, casters +2 LU), a longer audio tail fade where it ran into
    ay's first word, and, with PSYCH_VAR bed (ay's call), the music bed keeps running under a talking clip"""
    it = SEQ[-1]
    if vol is not None: it["vol"] = vol
    if tail is not None: it["tail"] = tail
    if talking and V("bed"): it["bed"] = True
    if adur is not None: it["adur"] = adur  # d12.1: clip sound stops here (s into the clip), picture runs on to its end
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
S12 = "s12" in _VAR
_LJ = (PV + "/draft-v9/scratch-vo/lines-12.json") if S12 else (PV + "/draft-v9/scratch-vo/lines-11.json")
_TXT = {x["id"]: x["text"] for x in _json.load(open(_LJ))}
_W12 = _json.load(open(PV + "/draft-v9/scratch-vo/words-12.json")) if S12 else {}
def AW(i, word, nth=1):
    """draft 12: seconds into line i where `word` starts, from the forced alignment of the scratch take (words-12.json)"""
    c = 0
    for w, a, b in _W12[i]:
        if _re.sub(r"[^a-z0-9']", "", w.lower()) == word.lower():
            c += 1
            if c == nth: return a
    raise KeyError(f"{word} not in {i}")
def P12(name, start=0.0):
    """draft 12 graphic from draft-v9/clips12 (re-rendered 10 Dec: data within 0.5 s, no sub-lines, %)"""
    if not os.path.exists(f"{PV}/draft-v9/clips12/{name}-d12-clean.mp4"): MISSING_ASSETS.append("draft 12 graphic " + name)
    return dict(type="graphic", src=f"_local/p12/{name}-d12-clean.mp4", start=start)
def QS(name, old98, start=0.0):
    """draft 12 re-render (s12) or the draft 11 clips98 clip"""
    return P12(name, start) if S12 else P98(old98, start)
def Q(name, old, start=0.0):
    """the draft 12 re-render of a graphic when s12 is on, else the draft 11 clip"""
    return P12(name, start) if S12 else old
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

# ===== Draft 10 (9 Dec night, ay 14:51 notes AA1-AA16 + 19:30 "make a new draft with every single change"): script
# vfinal/SCRIPT-NEW-9DEC.md (lines in /home/user/work/s10/new_lines.json, voiced into draft-v9/vo11), graphics G10-*
# (clips98, refs in quality-bar/REF-REGISTRY.csv), new footage footage/plan9dec (unpacked to /home/user/work/p9d).
# Music: PSYCH_XFADE=1 (no BLACK dropouts, songs change only at chapter starts, as a 1.5 s crossfade).
def P10(name, start=0.0):
    return P98(name, start)
def F10(item, file, start=0.0, rate=1.0):
    """9 Dec downloads (footage/plan9dec, ay OK 14:53 and 16:33)"""
    if not os.path.exists(f"/home/user/work/p9d/{item}/{file}"): MISSING_ASSETS.append("plan9dec " + item + "/" + file)
    return dict(type="video", src=f"_local/p9d/{item}/{file}", start=start, rate=rate)
_WAVE = PF9("18_chovy_syndra_free_farm", "chovy_syndra_wave_W26F_G1_15m50-16m15.mp4", 0.0)
_RIVER = PF9("18_chovy_syndra_free_farm", "chovy_river_walk_W26F_G1_8m57-9m04.mp4", 0.0)
_D6 = "D6_lifts_knight_first_then_team_VOD3h30m39-3h31m45.mp4"

# intro (as watched)
if S12:  # A10: the intro board re-rendered without the line under its title
    _cum = 0
    for _i in ["O1", "O2", "O3"]:
        talk(_i, dict(P12("G92-O-intro-board", _cum), span=VO[_i] + 0.25)); _cum += VO[_i] + 0.25
else:
    P98G("G92-O-intro-board-c2", ["O1", "O2", "O3"])
# BB1 (ay 10 Dec): from "comments" the real YouTube comments calling Chovy a choker pile up (G11), then Chovy's kill from "fair" as before
_oc, _of = AT("O4", "comments"), AT("O4", "fair")
_ocum = VO["O1"] + VO["O2"] + VO["O3"] + 0.75
if S12:  # A5 (ay: no HLE vs DK gameplay in the intro): the comments stay up through "is it even fair to call him that?",
    # then Gen.G's green room before the final (Gen.G's own behind-the-scenes, 1:05) on "To find out ... the biggest series of his life"
    _fd = AW("O4", "find") - 0.1
    talk("O4", (dict(QS("G92-O-intro-board", "G92-O-intro-board-c2", _ocum), span=_oc), _oc), (P98("G11-O4-comments-c1", _oc), _fd - _oc), (F10("BTS", "BTS_a_greenroom_1m05-2m45.mp4", 0.0), VO["O4"] - _fd))
else:
    talk("O4", (dict(P98("G92-O-intro-board-c2", _ocum), span=_oc), _oc), (P98("G11-O4-comments-c1", _oc), _of - _oc), (F97("D3", "D3_B_chovy_kills_showmaker_SoloCarry_1m49.1-1m54.5.mp4"), VO["O4"] - _of))

# 1. Was knight right about Chovy?
talk("1", (F97("D6", _D6, 0.0), 7.5), (F97("D6", _D6, 20.0), VO["1"] - 7.5))
kclip("K1", [(82.0, 89.9)], tag=("knight", "on stream, a day or two after the final"))
SND(0.95 if S12 else 1.25, talking=True)  # draft 12: checker SOUND.md had it 2.35 LU over ay (-9.0 vs -11.35 LUFS), now 0 LU. AA sound check: knight sat 5.6-7.2 dB under ay's voice (+4.3 dB)
# AA1: knight's point said plainly; his stream picture has burned-in subtitles, so Chovy's own farming and walking instead
_kb = AT("K1r", "move")
# QA T1 fix: the wave shot is 17cm's; K1r opens on the zoom onto Chovy farming alone (same final, game 1), settled zoom ends 16.6 s
_MZ = PF9("18_chovy_syndra_free_farm", "chovy_syndra_17c_mapzoom.mp4", 7.1)
# BB2 (ay 10 Dec "what's on screen is really bad"): farm/shove = Chovy farming alone (zoom, settled) until "But";
# "move around the map to help them" = Chovy walking bot as Annie (V14, final G3); "knight thinks ... worse" = Gen.G's fight without him (V14b)
_k1b, _k1k = 6.5, 10.9  # measured pauses on the scratch take: "But" 6.64, "and knight thinks" 10.98
_V14C = "V14c_REVIEW_Chovy_Annie_POV_ArmadylLOL_G3_clock18m45-20m05_POV18m30-19m50.mp4"  # joined from footage/plan99/V14 zip parts
if S12:  # A1 + ay 10 Dec 17:57 (T505): full frame, no crop zoom, one unbroken piece per idea (draft12/PLAN-12.md, K1r-SHOTLIST-frames.jpg)
    _kb = AW("K1r", "but")
    talk("K1r", (dict(_WAVE, start=12.0, tag=("ArmadylLOL", "Chovy's POV, Worlds 2026 final, game 1")), _kb),
         (dict(F10("V14", _V14C, 21.5), tag=("ArmadylLOL", "Chovy's POV, final, game 3")), VO["K1r"] - _kb))  # T483/T505: ay's own words "walking through the river" to his team: 21.5-30.4 s = Annie walks through the bot river past the dragon pit and reaches her team in bot lane (no camera cut, scdet)
else:
  talk("K1r", (_MZ, _k1b), (P99F("V14", "V14_Chovy_Annie_low_mana_bot_W26final_G3_clock18m54-19m04_VOD2h18m30-2h18m40.mp4", 0.0), _k1k - _k1b), (P99F("V14", "V14b_GenG_fight_without_Chovy_G3_clock19m08-19m26_VOD2h18m43.5-2h19m01.5.mp4", 1.0), VO["K1r"] - _k1k))
# BB3 (ay 10 Dec): drafting = the final's game 4 draft (as before), strategy = Gen.G's coach reviewing game 2 with the players
# (Gen.G's own final behind-the-scenes, 7:27), mentality/habits = the players in their green room (1:17), pressure = Chovy, head in hands, after the last game (11:45)
# times measured on the scratch take's pauses (word share was ~1 s late): "Chovy" ends 4.79-5.07, "strategy." 7.25-7.9, "mentality" 8.6, "pressure" 10.3
# "the way knight talks about Chovy" = Chovy at his PC going over the last fight with staff (behind-the-scenes 11:55)
_mc, _ms, _mm, _mp = 5.07, 7.25, 8.6, 10.3
if S12:  # A8 re-voice ("pro play") + checker CUE (draft booth was 1.5 s before "drafting"): each shot on its word, forced alignment
    _mc, _ms, _mm, _mp = AW("M12", "than"), AW("M12", "strategy"), AW("M12", "mentality") - 0.06, AW("M12", "pressure") - 0.1
talk("M12", (F10("BTS", "BTS_c_after_loss_10m50-12m55.mp4", 66.0), _mc), (F10("DR4", "DR4b_W26_final_G4_draft_booth_5m30-6m45.mp4", 30.0), _ms - _mc), (F10("BTS", "BTS_d3_review_after_G2_7m24-8m05.mp4", 3.0), _mm - _ms), (F10("BTS", "BTS_a_greenroom_1m05-2m45.mp4", 12.0), _mp - _mm), (F10("BTS", "BTS_c_after_loss_10m50-12m55.mp4", 55.0), VO["M12"] - _mp))
# chess + knight's Twisted Fate (s11: moved to straight after the map positions, PS/SF, where "kept moving to help his team" links)
def _chess():
    global _c
    _fr = AT("18n", "freedom")
    if not GONE("18n"):  # s11 cut: knight POV lead-in
        talk("18n", (FP("KPOV", 300 + 40), _fr), (PF9("18_knight_tf_roam", "knight_tf_ult_roam_top_G4_2h51m15-2h51m40.mp4", 4.0), VO["18n"] - _fr))
    _c = 0
    for _i in ["T1", "T1b", "T1c", "T1dn"]:
        talk(_i, dict(type="video", src=CHESS, start=_c, rate=1.0)); _c += VO[_i] + 0.25
    SEQ.append(dict(kind="card", id="card", shots=[(dict(type="video", src=CHESS, start=_c, rate=1.0), 1.0)], dur=max(0.1, 33.8 - _c), music=True, hold=True))
    _gc, _gcd = "knight_goldcard_chovy_g4_3h04m20-3h04m46.mp4", (9.2 if S12 else 8.95)  # A12: +0.25 s tail (no camera cut before 21.5 s, scdet)
    pclip(PF9("17_knight_gold_card_over_wall_kills_chovy", _gc, 12.0), _gcd, tag=("knight", "game 4 of the Worlds 2026 final")); SND(0.48, tail=0.15 if S12 else 0.3, adur=(21.04 - 12.0) if S12 else None)  # d12.1 (Scribe word times): "run." ends 20.74, "Bin" starts 21.08, so the sound stops at 21.04 and the picture runs to 21.2
    talk("T2n", QS("P9-T2-roaming-mid", "P9-T2-roaming-mid-c1"))  # draft 12: "one point eight percent" (checker NUMBER: voice said two, graph -1.8)
    _sh = AT("T2b", "shoving")
    talk("T2b", (PF9("18_knight_tf_roam", "knight_tf_ult_into_fight_G4_3h13m50-3h14m12.mp4", 0.0), _sh), (FP("KPOV", 1000), VO["T2b"] - _sh))
talk("P1n", Q("G10-P1n-winline", P10("G10-P1n-winline-c2"))); HOLD(Q("G10-P1n-winline", P10("G10-P1n-winline-c2")), VO["P1n"] + 0.25)
talk("P2n", Q("G10-P2n-wpa-bars", P10("G10-P2n-wpa-bars-c2"))); HOLD(Q("G10-P2n-wpa-bars", P10("G10-P2n-wpa-bars-c2")), VO["P2n"] + 0.25)
kclip("K1", [(104.0, 114.1)]); SND(1.71 if S12 else 2.4, talking=True)  # draft 12: was 2.95 LU over ay (-8.4 LUFS), now 0 LU  # "I feel no pressure": +4.6 dB was still 3 dB under ay (screen check 20:54), now +7.6 dB
if not GONE("PR2"):  # s11 cut: knight vs Chovy board
    talk("PR2", P10("G10-PR2-board-c1")); HOLD(P10("G10-PR2-board-c1"), VO["PR2"] + 0.25)
talk("PS", dict(QS("G10-PS-positions", "G10-PS-positions-c2"), span=VO["PS"] + 0.25))
_sw, _bw = AT("SF", "swept"), AT("SF", "blg")
_sfo = VO["PS"] + 0.25
talk("SF", (dict(QS("G10-PS-positions", "G10-PS-positions-c2", _sfo), span=_sw), _sw), (F10("SF1", "SF1_GEN_3-0_IG_W26_semi_G3_end_Chovy_VOD2h11m08.0-2h11m50.5.mp4", 13.0), _bw - _sw), (F10("LOL", "07_close_win_final_g2_blg_vs_geng_end.mp4", 2.0), VO["SF"] - _bw))  # MISMATCHES-DRAFT10: "against them it didn't work" = BLG ending Gen.G in game 2 of the final (was the BLG trophy lift from line 1)
if S11 and "back_order" not in _VAR: _chess()
_bk, _bl2, _btp, _bwh = AT("BL", "koi"), AT("BL", "later"), AT("BL", "top"), AT("BL", "while")
talk("BL", (F10("BL1", "BL1_MKOI_beat_BLG_W26_Swiss_R1_nexus_VOD0h44m54.0-0h45m19.5.mp4", max(0.0, 19.0 - _bk)), _bl2), (F10("BL2", "BL2_TES_beat_BLG_W26_Swiss_G3_nexus_VOD2h09m44.0-2h10m30.8.mp4", 26.0 - (_btp - _bl2)), _bwh - _bl2), (F10("SF1", "SF1_GEN_3-0_IG_W26_semi_G3_end_Chovy_VOD2h11m08.0-2h11m50.5.mp4", 29.5), VO["BL"] - _bwh))  # MISMATCHES: "Gen.G only dropped one game" = Gen.G walking off under GEN VICTORY 3-0 (was IG players)
talk("8c0k", QS("G10-8c0k-elo-bars", "G10-8c0k-elo-bars-c4")); HOLD(QS("G10-8c0k-elo-bars", "G10-8c0k-elo-bars-c4"), VO["8c0k"] + 0.25)
if not GONE("PSY"):  # s11 cut: the 2010 study
    talk("PSY", P10("G10-PSY-study-c1")); HOLD(P10("G10-PSY-study-c1"), VO["PSY"] + 0.25)
if not S11 or "back_order" in _VAR: _chess()
if not GONE("20b"):  # s11 cut (optional on the list): the April quote
    talk("20b", P95("G93-20b-quote-april"))
# AA11: the two Chovys sit here, no knight clip before them; TC3 = ay's own words
if not GONE("TC"):  # s11 cut: old vs new Chovy (BB11), incl. ay's metamorphosis line
    P98G("G99-TC-two-chovys-c3", ["TC1", "TC2", "TC3"])
    HOLD(P98("G99-TC-two-chovys-c3"), VO["TC1"] + VO["TC2"] + VO["TC3"] + 0.75)
# AA8/AA9: autopilot kept as one line over Chovy's wave; golf graphic and the casters clip cut
if not GONE("17cm"):  # s11 cut: autopilot
    talk("17cm", PF9("18_chovy_syndra_free_farm", "chovy_syndra_wave_W26F_G1_15m50-16m15.mp4", 7.75))
talk("8m", P99F("V8", "V8_GEN_vs_KT_W25_semis_end_GenG_headset_VOD5h03m09.0-5h03m20.2.mp4", 0.0))
pclip(PF9("23_chovy_chaofun", "chovy_anxiety_answer_1m12.6-1m28.97.mp4", 2.4), 13.97, tag=("Chovy", "to Chaofun, after losing to KT at Worlds 2025")); SND(0.90, talking=True)
SEQ[-1]["subs"] = [dict(t0=0.5, t1=6.8, text="When we're behind on value, or when the game isn't going our way,"), dict(t0=6.8, t1=13.5, text="I get more anxious, and I tend to force things.")]
talk("8n", QS("G97-8n-drop-three", "G97-8n-drop-three-c2"))
HOLD(QS("G97-8n-drop-three", "G97-8n-drop-three-c2"), VO["8n"] + 0.25)
# 8d / 8en / E1r over the one live graph; E1r keeps its place on the graph's clock (8en is a re-voice of 8e)
_g8 = "G92-8d-all-players-c8"  # draft 10: clocked to the 8en voice
talk("8d", dict(QS("G92-8d-all-players", _g8, 0.0), span=VO["8d"] + 0.25))
talk("8en", dict(QS("G92-8d-all-players", _g8, VO["8d"] + 0.25), span=VO["8en"] + 0.25))
_e1 = VO["8d"] + VO["8en"] + 0.5
talk("E1r", dict(QS("G92-8d-all-players", _g8, _e1), span=VO["E1r"] + 0.25))
HOLD(QS("G92-8d-all-players", _g8, _e1), VO["E1r"] + 0.25)

# 2. Regions
_rj = AT("R1", "just", 2)
talk("R1", (dict(P98("G93-R1-regions-q-c1"), span=_rj), _rj), (Q("P9-R2-elo-regions", P9("P9-R2-elo-regions")), VO["R1"] - _rj)); SEQ[-1]["newtrack"] = True
talk("R3n", QS("P9-R3n-regions-old", "P9-R3n-regions-old-c1")); HOLD(QS("P9-R3n-regions-old", "P9-R3n-regions-old-c1"), VO["R3n"] + 0.25)
talk("R5n", QS("P9-R5n-t1-geng-old", "P9-R5n-t1-geng-old-c3")); HOLD(QS("P9-R5n-t1-geng-old", "P9-R5n-t1-geng-old-c3"), VO["R5n"] + 0.25)
talk("R6a", Q("LAB-R6a-worlds-rank", P95("LAB-R6a-worlds-rank")))
# AA16: T1 winning Worlds vs losing at home, Karina only on the joke
_th, _it = AT("R6b", "than"), AT("R6b", "it")
# BB17 (ay 10 Dec): "domestically" = T1 knocked out at home (HLE 3-1 T1, LCK 2026 playoffs lower final, game 4 end: Nexus falls, VICTORY), held until "Faker's"
_th, _fk = 3.38, 6.45  # measured on the scratch take (silence after "Worlds" ends 3.38; 1 s pause added after "domestically." so the loss is held; "Faker's" at 6.45)
talk("R6b", (F10("T1W", "T1W_T1_lift_Worlds24_trophy_VOD6h29m17.0-6h29m44.6.mp4", 22.6 - _th), _th), (F10("T1L2", "T1L2s_HLE_beat_T1_LCK26_lowerfinal_G4_end.mp4", 21.5), _fk - _th), (X8("I02_FAKER_KARINA_SPOT", "I02_FAKER_KARINA_SPOT_full.mp4", 2.3), VO["R6b"] - _fk))

# 3. Comebacks (as watched, except Deft's play now on the official clip)
if S12:  # checker: "fourth seed" sat over an unnamed caster. Now: the question over DRX fans + the 0-0 board (doc 1:43),
    # "In 2022 ... nobody expected anything" over the doc's own card (6th in the summer split, last chance the regional finals, "the odds weren't looking good"),
    # "because Deft hadn't been past a quarter final" over Deft's name card (doc 3:37)
    _2in, _2bc = AW("25", "in") - 0.05, AW("25", "deft") - 0.1  # checker d12 #12: Deft card was 1.2 s early on "because"; now on "Deft" (the doc card holds through 1:40.5, "the odds weren't looking good")
    talk("25", (RF("1:43"), _2in), (RF("1:31"), _2bc - _2in), (dict(RF("3:37.0"), rate=0.9), VO["25"] - _2bc)); SEQ[-1]["newtrack"] = True
else:
    talk("25", RF("1:43"), RF("2:10"), RF("28:30")); SEQ[-1]["newtrack"] = True
_D10L = "D10_Deft_TP_EDG_base_W22_QF_G2_live_20.8-51.4s.mp4"
_D10R = "D10_Deft_TP_EDG_base_replay_and_reactions_56.9-87.0s.mp4"
if S12:  # A2: the play is shown once. Lead-in over the doc (the DRX v EDG draft and DRX at their desks, Deft close-up, 22:38),
    # "Deft teleports into EDG's base" = the replay of the TP landing only (slowed), then the casters clip shows the push live
    _dt = AW("m51n2", "deft") - 0.05
    talk("m51n2", (RF("22:38.5"), _dt), (F10("D10", _D10R, 0.0, rate=3.3 / (VO["m51n2"] - _dt)), VO["m51n2"] - _dt))
else:
    talk("m51n2", F10("D10", _D10L, 0.0))  # BB18 (ay 10 Dec): lead-in in ay's style
pclip(P99F("V16", "V16_Deft_live_base_push_inhib_respawn_DRX_EDG_W22QF_G2_VOD47m42.95-47m57.0.mp4", 0.0), 14.0 if S12 else 13.9,  # A12: +0.1 s (the file ends at 14.05 s)
      tag=("Casters", "Worlds 2022 quarter final, game 2")); SND(0.72, tail=0.15 if S12 else 0.4, talking=True)
if S12:  # A2: no second showing of the push; Deft, head in his hands, after the inhibitor came back (replay 22-27 s)
    talk("m51b2", F10("D10", _D10R, 22.0, rate=5.0 / (VO["m51b2"] + 0.25)))
else:
    talk("m51b2", F10("D10", _D10R, 14.0))  # BB18
# MISMATCHES: the graph's title IS the first sentence, so it starts on the first word (was 5 s of an unnamed analyst desk); graph clock starts where "it's" was
_tm = AT("m54n", "it's")
if S12:  # A6: no title over an empty graph. EDG's bench after going 2-0 up until just before "seven hundred",
    # then the graph cut in 0.5 s before its 742 lands (its clock runs 1 s behind this take, so it starts 1 s further on)
    _t7 = AW("m54n", "seven") - 0.35
    talk("m54n", (F10("D10", _D10R, 27.0, rate=3.0 / _t7), _t7), (P98("G98-m54n-zero-two-c1", _t7 + 1.0), VO["m54n"] - _t7))
else:
    talk("m54n", (F10("D10", _D10R, 22.0), _tm - 2.4), (dict(P98("G98-m54n-zero-two-c1", 0.0), rate=0.03), 2.4), (P98("G98-m54n-zero-two-c1", _tm), VO["m54n"] - _tm))  # QA T4: DRX after losing game 2 first, title held 2.4 s (limit 3); HOLD(P98("G98-m54n-zero-two-c1", _tm), VO["m54n"] + 0.25 - _tm)
if S12:  # A9 + ay's call (5): "knocked out Chovy's Gen.G three one" over DRX 2-1 -> 3-1 Gen.G and Deft smiling (doc 33:59),
    # "in the final, T1 had all the expectation" over the DRX Elo odds graph (T1 68%, DRX 32%: graphics-v3 L28b, draft 7 note 17)
    _ra = AW("28r", "and") - 0.05
    talk("28r", (RF("33:59"), _ra), (P12("G12-L28b-drx-odds"), VO["28r"] - _ra))  # d12 quick variant: bars fill at once, no sub-line, no "1 in 3" tag (A103)
else:
    talk("28r", RF("36:55"))
rclip("37:35", "37:53.61", tag=("T1", "before the 2022 final")); SND(tail=0.3)
if S12: SEQ[-1]["lastvol"] = 1.86  # d12.1: the T1 player's "I expect to win 3-0" (9:28.2) sat 5.9 LU under ay's voice (sound check, Earshot LUFS at the words); +5.4 dB, doc peak there -10.9 dBFS
if not GONE("29"):  # s11 cut: penalty "score to win" (BB19: it backs T1, not DRX)
    _pw = AT("29", "when")
    talk("29", (dict(P98("LAB-29-penalty-cite-c3"), span=_pw), _pw), (P97("G98-30-penalty-goal", _pw), VO["29"] - _pw))
    HOLD(P97("G98-30-penalty-goal", _pw), VO["29"] + 0.25 - _pw)
talk("32", RF("46:50"))
rclip("47:03.5", "47:24.61" if S12 else "47:24.26", tag=("Ssong", "DRX coach, 2022")); SND(tail=0.15 if S12 else 0.3)  # A12: 0.5 s after "let's go DRX" (camera cut at 47:25.84, scdet)
# 8 Dec proposal E5 (approved 9 Dec): DRX's win chance over the real Elder fight. Draft 10 panel (G10-E5-elder-winchance):
# holds 39.1% (game 40:00) under "thirty nine", follows the model after the Elder, and E5b lands on game 42:00 = 84.4%
_C31 = "C31_w10.mp4"  # G10-E5 picture + C31_half sound
if GONE("E5n"):  # s11: "biggest two minutes" claim dropped (BB21); E5n2 re-voice, panel holds 39.1% to 10.0 s so "thirty nine" (3.2 s) lands on it
    talk("E5n2", F10("C31", _C31, 5.2))
else:
    talk("E5n", F10("C31", _C31, 15.5 - VO["E5n"] - 0.25))
pclip(F10("C31", _C31, 15.5), (31.0 if S12 else 30.7) - 15.5, tag=("Casters", "Worlds 2022 final, game 5")); SND(0.75, tail=0.15 if S12 else 0.5, talking=True, adur=(30.75 - 15.5) if S12 else None)  # A12: +0.3 s. d12.1 (Scribe): "hold on." ends 30.34, "Canyon" starts 30.80, so the sound stops at 30.75
talk("E5b", F10("C31", _C31, 75.3 - VO["E5b"] - 0.25))
talk("32b", RF("50:59.9"))
if S12:  # A9: no unlabelled gameplay under "fans saying they didn't deserve it": the Los Ratones trailer's own team shots
    _3c = AW("34", "caedrel's") - 0.05
    _t34 = VO["34"] - _3c  # QA C1 (d12): the trailer is a fast montage; this piece starts just after the 90.52 cut and ends at ~99.66 inside the 1.32 s VICTORY stage-bow shot (98.36-99.68), so no source cut falls in its last 1.2 s
    talk("34", (FP("TRL", 67.0), _3c), (FP("TRL", 90.53), _t34))
else:
    talk("34", FP("TRL", 66.7), FP("LRH", 2190))
talk("38b", QS("G99-38b-ratones-race-nolec", "G99-38b-ratones-race-nolec-c2"))  # A6 + A14 "51 GAMES BEHIND"
talk("LRF1", QS("G95-LRF1-model-icons", "G95-LRF1-model-icons-c5"))
P98G("G910-LRF3-flip-kinds-baron-c2", ["LRF3n", "W2"])
HOLD(P98("G910-LRF3-flip-kinds-baron-c2"), VO["LRF3n"] + VO["W2"] + 0.5)
if S12:  # ay's call (4): the Los Ratones players' own clutch split (W7/T480), on the same 31 non-LEC comeback flips as 38b and LRF3n
    talk("LRF5", P12("G12-LRF5-flip-credit-nolec")); HOLD(P12("G12-LRF5-flip-credit-nolec"), VO["LRF5"] + 0.25)
_n35a = len(_TXT["35a"].split()) if "35a" in _TXT else 23
_t35b = VO["35"] * _n35a / len(_TXT["35"].split())
talk("35an", (dict(QS("D6-35-ratones-strip98", "D6-35-ratones-strip98-c1", 0.0), span=_t35b), _t35b), (dict(QS("D6-35-ratones-strip98", "D6-35-ratones-strip98-c1", _t35b), rate=0.03), VO["35an"] - _t35b))
SEQ.append(dict(kind="card", id="card", shots=[(dict(QS("D6-35-ratones-strip98", "D6-35-ratones-strip98-c1", _t35b), rate=0.03), 1.0)], dur=_HOLD_S, music=True, hold=True))
pclip(P99F("LR", "LR1_baus_21m17.7-21m35.6.mp4", 0.0), 17.94, tag=("Baus", "Los Ratones top laner")); SND(0.67, tail=0.3, talking=True)
SEQ[-1]["subs"] = SUBS([(0.0, 5.84, "Like, my entire year before, I had a mindset of we're going to enjoy it, we're going to have fun."), (6.56, 11.44, "And then, when I came into LEC and I felt, myself, I wanted to be more serious,"), (11.8, 17.44, "that might have, like, broke the balance a little bit and we got super serious.")])
talk("BRn", dict(QS("D6-35-ratones-strip98", "D6-35-ratones-strip98-c1", _t35b), rate=0.03))  # BB22 (ay 10 Dec): bridge from Baus "super serious" to Caedrel "nothing to lose"
pclip(P99F("LR", "LR2_caedrel_35m38.8-35m42.6.mp4", 0.0), 3.6, tag=("Caedrel", "Los Ratones owner")); SND(0.68, tail=0.3, talking=True)
SEQ[-1]["subs"] = SUBS([(0.08, 3.26, "The mindset has shifted to we've got nothing to lose.")])
talk("35b", dict(QS("D6-35-ratones-strip98", "D6-35-ratones-strip98-c1", _t35b), span=VO["35"] + 0.25 - _t35b))
_c = VO["35"] + 0.25
talk("37", dict(QS("D6-35-ratones-strip98", "D6-35-ratones-strip98-c1", _c), span=VO["37"] + 0.25)); _c += VO["37"] + 0.25
talk("38s", dict(QS("D6-35-ratones-strip98", "D6-35-ratones-strip98-c1", _c), span=VO["38s"] + 0.25)); _c += VO["38r"] + 0.25 + 0.3
# AA: 39's stat sentence is out (39n); the strip keeps its own clock so 40r lands where it did
talk("39n", dict(QS("D6-35-ratones-strip98", "D6-35-ratones-strip98-c1", _c), span=VO["39n"] + 0.25)); _c += VO["39"] + 0.25
talk("40r", dict(QS("D6-35-ratones-strip98", "D6-35-ratones-strip98-c1", _c), span=VO["40r"] + 0.25)); _c += VO["40r"] + 0.25
# BB23 (ay 10 Dec): Rekkles clip removed
SEQ[-1]["subs"] = SUBS([(0.3, 6.42, "So after we beat SK and we're going into the Vitality day, we were aware that we were going to make it even if we lose."), (7.14, 8.94, "We played that game a little bit loose.")])
SEQ.append(dict(kind="clip", id="clip", src="LRV", pieces=[(2558 + (VO["40r"] + 0.25) * 0.5, 2558 + (VO["40r"] + 0.25) * 0.5 + 8.0)], bg=None, tag=None, music=False, fadeOut=3.0, vol=1.0))

# 4. What makes players clutch
if S12:  # ay's call (1): the Faker and Bin clutch plays come back (9.9 order, C1r with "per ten big series" and the bridge question).
    # C1 graph re-rendered: the cut-off "ERIES WON ABOVE EXPECTED" line written inside the frame (A11), "7TH · 248 BIG SERIES" on Faker
    _cf, _ct = AW("C1r", "faker", 2), AW("C1r", "this")
    talk("C1r", (dict(P12("G98-C1-clutch-circles"), span=_cf), _cf), (PF9("11_faker_galio_2024", "W24F_G5_44m09-46m04.mp4", 70), _ct - _cf), (PF9("12_blg_t1_sf_g3", "W26SF_G3_clock26m35-28m30_1m57m31-1m59m26.mp4", 0.0), VO["C1r"] - _ct)); SEQ[-1]["newtrack"] = True
    talk("C2n", PF9("11_faker_galio_2024", "W24F_G5_21m59-22m29.mp4", 0.0))
    _g1, _g2 = AT("C2o", "then"), AT("C2o", "took")
    talk("C2o", (dict(P12("G96-C2o-flip-panel"), span=_g1), _g1), (F97("D2", "D2_live_official_VOD44m41-45m05.mp4", 2.0), _g2 - _g1), (P12("G96-C2o-flip-panel", _g2), VO["C2o"] - _g2))
    _SF = "W26SF_G3_clock26m35-28m30_1m57m31-1m59m26.mp4"
    _tsf, _tv, _tn, _tt = AT("C3n", "in", 2), AT("C3n", "viper's"), AT("C3n", "next"), AT("C3n", "this", 3)
    if V("drk"):  # d12.2 (11 Dec, footage-eyes finding, tools-research/TOOLS-AUDIT-11DEC.md): the dragon kill (game 27:23, clip 47.0 s)
        # played under "look away, T1 fans", 10 s before "BLG took the dragon" and before Faker's death (26:48). Now every piece runs in
        # game order with no repeat of C1r's 0-4.57 s: the lead-up to the catch (clip 4.75-11.0) under the opening, the panel from "But",
        # the catch from 11.0 (Faker dies 13.0) to just before "BLG", the drake from 46.18 so the kill banner lands on "took", and
        # the fight from "and" on the same clock as before (Bin kills Peyz at clip 68.0)
        _tb, _tbl, _ta = AW("C3n", "but"), AW("C3n", "blg") - 0.15, AW("C3n", "and")
        talk("C3n", (PF9("12_blg_t1_sf_g3", _SF, 11.0 - _tb), _tb), (dict(P12("G96-C3n-flip-panel", 0.0), span=_tv - _tb), _tv - _tb), (PF9("12_blg_t1_sf_g3", _SF, 11), _tbl - _tv), (PF9("12_blg_t1_sf_g3", _SF, 47.0 - (AW("C3n", "took") - _tbl)), _ta - _tbl), (PF9("12_blg_t1_sf_g3", _SF, 63 + (_ta - _tn)), _tt - _ta), (P12("G96-C3n-flip-panel", _tt), VO["C3n"] - _tt))
    else:
        talk("C3n", (PF9("12_blg_t1_sf_g3", _SF, 40.0), _tsf), (dict(P12("G96-C3n-flip-panel", 0.0), span=_tv - _tsf), _tv - _tsf), (PF9("12_blg_t1_sf_g3", _SF, 11), _tn - _tv), (PF9("12_blg_t1_sf_g3", _SF, 63), _tt - _tn), (P12("G96-C3n-flip-panel", _tt), VO["C3n"] - _tt))
    HOLD(P12("G96-C3n-flip-panel", _tt), VO["C3n"] + 0.25 - _tt)
    # d12.2 (switch drk): the Baron kill (clip 102.0, banner "Blue team has slain Baron Nashor!") landed under "winning one fight",
    # 3 s before "into Baron". Start at 96.25 (after the camera move at 95.9-96.1) so the kill lands on "straight into Baron"
    talk("C3w", PF9("12_blg_t1_sf_g3", _SF, 96.25 if V("drk") else 99))
else:
    talk("C1n", P98("G98-C1-clutch-circles-c2")); SEQ[-1]["newtrack"] = True
# BB24 (ay 10 Dec): Leverage/luck bit removed
_th = AT("C4n", "this") + 1.0
talk("C4n", (P98("G912-C4q-faker-showup-c1"), _th), (X8("I04_FAKER_RENGAR_NA_BOOTCAMP", "I04_FAKER_RENGAR_NA_BOOTCAMP_0.mp4", 180), VO["C4n"] - _th))
talk("C4sn", QS("G910-C4s-taper-field", "G910-C4s-taper-field-c2"))
HOLD(QS("G910-C4s-taper-field", "G910-C4s-taper-field-c2"), VO["C4sn"] + 0.25)
talk("C6", dict(P98("P9-C6-worlds-swarm-c1"), span=VO["C6"] + 0.25))
talk("C5", PF9("24_369_valorant", "c5b_369_pov_webcam_fullheight.mp4", 0.0))
talk("C6b", Q("G94-C6b-tops-improved", P94("G94-C6b-tops-improved")))
talk("RT", QS("G10-RT-rest", "G10-RT-rest-c4")); HOLD(QS("G10-RT-rest", "G10-RT-rest-c4"), VO["RT"] + 0.25)
# MISMATCHES: C7n was 16 s of the same Rengar footage. Now: the rest graph on "time off doesn't seem to matter", Faker's Rengar on "Faker",
# 369's Valorant on "369", the taper result on "taper study"
_cf, _c3, _cw = (0, 0, 0) if S12 else (AT("C7n", "faker"), AT("C7n", "369"), AT("C7n", "which"))
if S12:  # ay's call (6): "which is pretty much what that taper study found" cut, so the taper graph piece goes too.
    # Faker's Rengar from "Faker" to "both" (the Renekton clip is still a download: see WHAT-CHANGED-12), 369's Valorant from "both"
    _cf, _c3 = AW("C7n", "faker"), AW("C7n", "both")
    # d12.1 (switch "ren", T384): Faker's Renekton double kill (footage/plan12/renekton, LOLREC spectator cut, ADC Kalista at 8.0 s,
    # support Renata at 11.0 s = DOUBLE KILL banner) replaces the Rengar clip ay said was wrong. ay remembered "the ADC then the Vayne";
    # this game has no Vayne, so it's flagged as a candidate. 9.6 s in: Renekton chasing Renata, the DOUBLE KILL banner lands at 11.0
    _fk = dict(type="video", src="_local/ren/REN_lolrec_1839-1852.mp4", start=11.4 - (_c3 - _cf), rate=1.0, tag=("Faker", "Renekton double kill, solo queue")) if V("ren") else X8("I04_FAKER_RENGAR_NA_BOOTCAMP", "I04_FAKER_RENGAR_NA_BOOTCAMP_0.mp4", 60)
    talk("C7n", (dict(QS("G10-RT-rest", "G10-RT-rest-c4", VO["RT"]), rate=0.03), _cf), (_fk, _c3 - _cf), (PF9("24_369_valorant", "c5b_369_pov_webcam_fullheight.mp4", 9.0), VO["C7n"] - _c3))
else:
  talk("C7n", (dict(P10("G10-RT-rest-c4", VO["RT"]), rate=0.03), _cf), (X8("I04_FAKER_RENGAR_NA_BOOTCAMP", "I04_FAKER_RENGAR_NA_BOOTCAMP_0.mp4", 60), _c3 - _cf), (PF9("24_369_valorant", "c5b_369_pov_webcam_fullheight.mp4", 9.0), _cw - _c3), (dict(P98("G910-C4s-taper-field-c2", VO["C4sn"]), rate=0.03), VO["C7n"] - _cw))

# ending
talk("68", RF("50:24"))
rclip("50:29", "50:44.5", tag=("Deft", "DRX AD carry"))
SEQ.append(dict(kind="card", id="card", shots=[(dict(type="video", src="_local/risev/RISE_full.mp4", start=ts("50:44.9"), rate=0.03), 1.0)], dur=2.5, music=False, fadeOut=2.5))
SEQ.append(dict(kind="card", id="card", shots=[(dict(type="outro", lines=["", "Not endorsed by Riot Games. League of Legends footage © Riot Games."]), 1.0)], dur=3.0, music=False))

for _s in SEQ:
    if _s.get("kind") == "talk": _s["music"] = True
