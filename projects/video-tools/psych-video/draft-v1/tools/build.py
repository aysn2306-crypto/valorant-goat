"""Psych video, draft 1 (half size, scratch). Builds the whole video from script DRAFT-2.1, the shot list, the
footage already on disk, the 10 graphics, the clip audio we have, and the sound cue list (sound/CUES-v2.json).

    python3 build.py plan      -> work/plan.json + PLAN.md (the timeline, no rendering)
    python3 build.py render    -> renders every shot, the audio mix, and draft-v1/psych-draft1-half.mp4

Scratch parts: ay's lines are a robot voice (ffmpeg flite, offline) so timing and ducking can be heard, and the
music is ay's own League Suno tracks. Every shot that isn't the real footage says so on screen (STAND-IN / TO CUT).
"""
import json, os, re, subprocess, sys, textwrap, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

PV = "/mnt/project-files/psych-video"
LG = "/mnt/project-files/lol-second-goat"
FT = LG + "/footage"
OUT = PV + "/draft-v1"
WORK = sys.argv[2] if len(sys.argv) > 2 else "/tmp/claude-0/-home-user/34a3d96b-fb26-54b6-8d9f-75005aa1ec4b/scratchpad/draft1"
sys.path.insert(0, PV + "/tools")
import animatic  # noqa: E402

W, H, FPS, SR = 960, 540, 30, 48000
WPS = 3.7
FONT = "/usr/share/fonts/opentype/inter/Inter-%s.otf"
def font(s, w="Regular"): return ImageFont.truetype(FONT % w, s)
BONE, INK, ACC, GOLD = (242, 239, 232), (17, 17, 17), (200, 80, 30), (232, 184, 76)
CUES = json.load(open(PV + "/sound/CUES-v2.json"))
for d in ("shots", "png", "stills", "voice", "seg"):
    os.makedirs(f"{WORK}/{d}", exist_ok=True)

# ---------------------------------------------------------------- shot specs
def F(file, inp=0.0, slow=1.0, **k): return dict(t="F", file=file if file.startswith("/") else f"{FT}/{file}", inp=inp, slow=slow, **k)
def RF(ts, **k): return dict(t="RF", ts=ts, **k)          # DRX: The Rise scene frame nearest mm:ss
def KS(i=0, **k): return dict(t="KS", i=i, **k)           # knight stream still (stand-in)
def TR(ts, **k): return dict(t="TR", ts=ts, **k)          # Los Ratones trailer frame
def G(name, off=0.0, v=1, **k): return dict(t="G", file=f"{PV}/graphics-v{v}/clips/{name}.mp4", inp=off, **k)
def WORD(text, bg=None, sub="", **k): return dict(t="WORD", text=text, bg=bg, sub=sub, **k)
def QUOTE(lines, who, bg=None, build=False, **k): return dict(t="QUOTE", lines=lines, who=who, bg=bg, build=build, **k)
def PAGE(title, cite, **k): return dict(t="PAGE", title=title, cite=cite, **k)
def REC(desc, **k): return dict(t="REC", desc=desc, **k)  # ay records this on ay's own account
def SLATE(desc, src, **k): return dict(t="SLATE", desc=desc, src=src, **k)  # official footage still to cut
def CHECK(n, lit=(), **k): return dict(t="CHECK", n=n, lit=list(lit), **k)
def GRID(**k): return dict(t="GRID", **k)
def PAIR(a, b, la, lb, title, **k): return dict(t="PAIR", a=a, b=b, la=la, lb=lb, title=title, **k)
def BLACK(**k): return dict(t="BLACK", **k)
def SLOT(title, body, **k): return dict(t="SLOT", title=title, body=body, **k)

CHOVY_LANE = "/mnt/project-files/lol-second-goat/footage/clips-2009/chovy2_lane-spacing-zoomed.mp4"
CHOVY_KILL = "/mnt/project-files/lol-second-goat/footage/clips-2009/chovy1_solokill-faker-lck.mp4"
KNIGHT_SUB = "his muscle memory forced him to roam"
ST = lambda real: dict(stand=real)  # label: stand-in footage, the real shot is ...

# talk line -> shots (from editing/SHOT-LIST.md; new lines 49a-49i from their SCREEN cues)
MAP = {
 "1": [KS(0, name=("knight", "BLG mid · Worlds 2026 champion"))],
 "2": [G("L02-cs-per-min")],
 "3": [REC("Our post-game screen showing 7.7 CS/min")],
 "4": [F("48_chovy_closeup_mvp_film.mp4", slow=1.5), REC("Our promo series, 2 of 3 wins")],
 "5": [F("27_chovy_alone_in_arena.mp4"), RF("51:06", stand="DRX lifting a fist, 2022"), TR("0:57"), REC("A solo-queue champ select")],
 "6": [SLATE("Real \"Chovy chokes\" posts as quote subtitles over Gen.G footage", "FIND: Reddit / X / YouTube comments, with dates (real posts only)")],
 "7": [KS(1, name=("knight", "BLG mid"))],
 "8": [SLATE("Chovy farming a side wave in an older final", "V, W23: BLG vs GEN, Worlds 2023 QF G4, 15:55-49:35"), F("40_lpl26_al_vs_lgd_tarzan_fight.mp4", **ST("his team fighting without him")), F("15_broll_chovy_back_skylight.mp4", **ST("Chovy arriving late"))],
 "9": [dict(t="HEADLINE", head="Chovy interview", src="INVEN GLOBAL · 23 APR 2026", note="our own card; headline text copied from the article")],
 "10": [SLATE("Chovy leaving lane to join a fight, the same week as the quote", "V, DNS1: GEN vs DNS, LCK 2026 Match 34 G1, 9:55-35:05"), F("40_lpl26_al_vs_lgd_tarzan_fight.mp4", inp=1.0, **ST("the fight"))],
 "11": [PAGE("Choke", "Sian Beilock (2010), the page with the sentence ay reads"), WORD("PARALYSIS BY ANALYSIS", bg=CHOVY_LANE)],
 "12": [F(CHOVY_LANE, inp=3, scribble=True, **ST("Chovy in lane, Worlds 2026 final")), WORD("AUTOPILOT", bg=CHOVY_KILL), F(CHOVY_KILL, inp=2, osub=KNIGHT_SUB, **ST("Chovy in lane, final"))],
 "14": [F("28_chovy_back_gen_screens.mp4", tag="WORLDS 2025", **ST("Gen.G after losing to KT, Worlds 2025 semi G4"))],
 "15": [F(CHOVY_LANE, inp=8, osub=KNIGHT_SUB, **ST("Chovy roaming in the final"))],
 "16": [G("L16-push-or-walk", v=2), G("L16-push-or-walk", off=5.0667, v=2)],
 "17": [F("10_broll_blg_on_stage_crowd.mp4", **ST("knight in lane in the final"))],
 "18": [G("L18-clutch-list")],
 "19": [F("10_broll_blg_on_stage_crowd.mp4", inp=4)],
 "20": [WORD("AUTOPILOT", bg=FT + "/05_broll_stage_trophy_pregame4.mp4"), F("05_broll_stage_trophy_pregame4.mp4", inp=6)],
 "21": [PAGE("Beres et al.", "Study of 210 competitive gamers: the page with the sentence ay reads"), WORD("210 GAMERS", bg=FT + "/11_broll_blg_desk_laughing.mp4")],
 "22": [REC("Our promo screen again (callback)"), REC("The duo in ay's own lobby (no staged chat)")],
 "23": [F("48_chovy_closeup_mvp_film.mp4", slow=1.6)],
 "24": [RF("8:32", stand="DRX play-in footage (tease)")],
 "25": [WORD("KOREA'S 4TH SEED", bg=("RF", "1:43"), sub="DRX · WORLDS 2022"), RF("2:10", stand="DRX in the regional final")],
 "26": [RF("28:34", over="2013 → 2022"), SLATE("Deft in his KT jersey, Worlds 2018", "V, KTIG1: KT vs IG, Worlds 2018 QF G1")],
 "27": [RF("28:40", slowzoom=True)],
 "28": [RF("37:30", stand="T1's pre-final interview room")],
 "29": [PAGE("Galily et al. (2018)", "Frontiers in Psychology, 1,930 NBA playoff games: the sentence ay reads")],
 "30": [G("L30-31-galily")],
 "31": [G("L30-31-galily", off="cont")],
 "32": [RF("49:40", stand="DRX win a fight in the final")],
 "34": [RF("46:50", name=("Ssong", "DRX coach, 2022"))],
 "35": [RF("51:20", stand="Deft on stage after game 5 (not the lift)")],
 "36": [TR("0:09"), WORD("0-4", bg=("TR", "0:25"), sub="LOS RATONES · FIRST LEC EVENT")],
 "38": [REC("A fresh-account or post-promo-loss game, 10 s")],
 "39": [REC("Champ select: hovering a champion (tease for chapter 3)")],
 "40": [REC("Champ select: locking in a champion ay has never played"), REC("Our 0/6 scoreboard (no other names visible)")],
 "41": [PAGE("Winrate.gg", "Study of 95 million ranked games: the sentence ay reads"), G("L41-winrate-countin")],
 "42": [G("L41-42-new-champ-bars-icons", v=2)],
 "43": [G("L43-pros-first-time")],
 "44": [WORD("NOT REALLY", bg=("RF", "14:42"), sub="")],
 "45": [KS(0)],
 "46": [WORD("AUTOPILOT", bg=FT + "/11_broll_blg_desk_laughing.mp4"), SLATE("A pro's hands on the keyboard (official close-up)", "FIND")],
 "47": [SLATE("Game 2 draft screen, the Orianna pick", "V, F26 51:55-1:05:05"), F("05_broll_stage_trophy_pregame4.mp4", inp=12, **ST("the game 2 draft"))],
 "49": [RF("47:52", stand="the DRX coach in the booth")],
 "49a": [SLATE("MachineLoLing's pick-order graph, credited on screen", "MachineLoLing, \"The math behind who should pick first\", 19:13-20:13")],
 "49b": [G("L49b-last-pick-slot", v=2)],
 "49c": [G("L49c-716-last-picks", v=2), G("L49c-716-last-picks", off=4.0, v=2), G("L49c-716-last-picks", off=8.0, v=2)],
 "49d": [G("L49d-comfort-vs-barely", v=2)],
 "49e": [G("L49e-f-game5-drafts", v=2), G("L49e-f-game5-drafts", off=3.85, v=2)],
 "49f": [G("L49e-f-game5-drafts", off=7.3, v=2)],
 "49g": [G("L49g-fearless-grid", v=2)],
 "49h": [G("L49h-keria-pool", v=2)],
 "49i": [WORD("AUTOPILOT", bg=CHOVY_LANE), REC("Champ select: a counter pick hovering")],
 "50": [RF("20:20", tag="QUARTER-FINAL vs EDG")],
 "51": [RF("21:30", slowzoom=True, over="0-2")],
 "52": [WORD("MOMENTUM", bg=FT + "/46_worlds2025_final_g5_t1_vs_kt.mp4"), F("02_victory_crowd_knight_walk.mp4", osub="\"We were about to pee our pants\"")],
 "53": [G("L53-bo5-slam")],
 "54": [G("L54-comeback-box")],
 "55": [G("L55-2-2-unit-grid")],
 "56": [WORD("MOSTLY A FEELING", bg=FT + "/47_lck2024s_final_g5_hle_vs_geng.mp4")],
 "57": [PAGE("Gilovich, Vallone & Tversky (1985)", "Cognitive Psychology, the hot hand: the sentence ay reads"), PAGE("Newer hot-hand papers", "a collage of the newer papers")],
 "58": [REC("Our match history with a red run of losses")],
 "59": [REC("The loss run, held"), REC("The sixth game's loading screen")],
 "60": [CHECK(0)],
 "61": [CHECK(1), PAGE("Rupprecht et al. (2021)", "Review of pre-performance routines, 15 sports, about 800 athletes")],
 "62": [RF("45:50", stand="DRX at their desks")],
 "63": [CHECK(2), REC("Champ select, a hand on the chest (optional)")],
 "64": [G("L64-65-excited-banner")],
 "65": [G("L64-65-excited-banner", off="cont")],
 "66": [CHECK(3), WORD("PARALYSIS BY ANALYSIS", bg=CHOVY_LANE), REC("A minimap view")],
 "67": [CHECK(4), RF("28:36")],
 "68": [CHECK(5), RF("48:01")],
 "69": [CHECK(6), PAGE("Beres et al.", "the same study page again, a different sentence lit")],
 "70": [KS(1)],
 "71": [KS(0), F(CHOVY_LANE, inp=5, over="7.7 CS/MIN", **ST("Chovy in the final"))],
 "72": [F("48_chovy_closeup_mvp_film.mp4", slow=2.0, over="AUTOPILOT", overfade=True)],
 "73": [REC("Our promo screen, the third time (callback)")],
 "74": [RF("50:24", stand="Deft in his interview chair")],
 "75": [CHECK(6, lit=(1, 2, 5))],
 "76": [dict(t="OUTRO")],
}

def ts(s):
    p = [float(x) for x in s.split(":")]
    return p[0] * 60 + p[1] if len(p) == 2 else p[0] * 3600 + p[1] * 60 + p[2]

# clips: what plays, from where (audio + picture)
RISE_A = PV + "/refs/drx-the-rise/audio.mp3"
K1_A, K2_A, K3_A = PV + "/refs/knight-teach-chovy/audio.mp3", PV + "/refs/knight-solo-stream/audio.mp3", PV + "/refs/xian-stream-eng/audio.mp3"
CLIPS = {
 "CLIP 0b": dict(kind="K", a=K1_A, s=72, e=90.9, pieces=[(72, 75.8), (82, 87.6), (88, 90.9)], subsrc="K1", still=dict(t="F", file=FT + "/03_blg_trophy_lift.mp4", inp=39, slow=1.0), name=None, translated=True, voiceonly=True),
 "CLIP 1a": dict(kind="K", a=K2_A, s=212, e=225, subsrc="K2", still=KS(1), name=("knight", "solo stream, after the final"), translated=True),
 "CLIP 1b": dict(kind="Q", dur=12.75, q=QUOTE(["\"It's fine to fall a bit behind in CS if you can leverage your team composition's strengths.\""], "Chovy · Inven Global, 23 Apr 2026 (translated)", bg=CHOVY_LANE)),
 "CLIP 1c": dict(kind="Q", dur=11.0, q=QUOTE(["\"I tend to get anxious when we lack late-game value", "or when the game is not going our way.", "This anxiety gets to me, I think, and I start making misplays.\""], "Chovy · Worlds 2025, interview with Chaofun (source clip still to find)", bg=FT + "/48_chovy_closeup_mvp_film.mp4", build=True)),
 "CLIP 1d": dict(kind="S", dur=14, shot=SLATE("Game 1 Hextech drake: Chovy TPs mid early while knight shoves an extra top wave, then TPs in (with casters)", "V, F26 game 1 [CHECK on the VOD]")),
 "CLIP 1e": dict(kind="K", a=K1_A, s=104, e=114, subsrc="K1", still=KS(0), name=("knight", "BLG mid"), translated=True),
 "CLIP 1f": dict(kind="K", a=K3_A, s=9, e=23, subsrc="K3", still=F("10_broll_blg_on_stage_crowd.mp4", inp=2), name=("BLG", "Xia An's stream, right after the final"), translated=True),
 "CLIP 2b": dict(kind="R", s="04:16", e="04:29", name=("DRX: The Rise", "player interview [CHECK speaker]")),
 "CLIP 2c": dict(kind="R", s="28:34", e="28:44", name=("Deft", "DRX AD carry")),
 "CLIP 2d": dict(kind="R", s="37:35", e="37:51", hold=0.5, name=("T1", "before the 2022 final")),
 "CLIP 2e": dict(kind="R", s="46:55", e="47:15", name=("Ssong", "DRX coach, 2022")),
 "CLIP 2f": dict(kind="R", s="50:56.5", e="51:04", name=None),
 "CLIP 3a": dict(kind="K", a=K1_A, s=198, e=216, subsrc="K1", still=KS(1), name=("knight", "BLG mid"), translated=True),
 "CLIP 3b": dict(kind="K", a=K1_A, s=359.5, e=363.5, subsrc="K1", still=KS(0), name=None, translated=True),
 "CLIP 3c": dict(kind="R", s="47:57.5", e="48:06", name=("DRX coach", "game 5 draft")),
 "CLIP 4a": dict(kind="R", s="20:33", e="20:53", name=None),
 "CLIP 4b": dict(kind="R", s="22:10", e="22:21.5", name=("Analyst", "DRX: The Rise")),
 "CLIP 5a": dict(kind="R", s="45:55.5", e="45:59", name=("Pyosik", "DRX jungler")),
 "CLIP 5b": dict(kind="K", a=K2_A, s=278, e=292, subsrc="K2", still=KS(1), name=("knight", "reviewing his own games"), translated=True),
 "CLIP 5c": dict(kind="R", s="50:29", e="50:44", name=("Deft", "DRX AD carry")),
}
CHAPTER_CARDS = {"CLIP 1-card": "WHY THE BEST PLAYERS FREEZE", "CLIP 2a": "NOTHING TO LOSE",
                 "CH3": "COMFORT PICKS", "CH4": "MOMENTUM", "CH5": "YOUR TOOLKIT"}
CHECK_ITEMS = ["THE SAME ROUTINE, EVERY GAME", "SAY \"I'M EXCITED\"", "WATCH THE GAME, NOT YOUR HANDS",
               "A PROCESS GOAL", "PLAY WHAT YOU KNOW", "JUDGE YOUR PLAY, NOT YOUR NERVES"]

# ---------------------------------------------------------------- subtitles from our transcripts
def subs_k(which, s, e):
    f = {"K1": "knight-teach-chovy/subs-en-zh.txt", "K2": "knight-solo-stream/subs-en-zh.txt", "K3": "xian-stream-eng/subs-en.txt"}[which]
    ev = []
    for l in open(f"{PV}/refs/{f}", encoding="utf-8"):
        m = re.match(r"^\[(\d+(?:\.\d+)?)\]\s*(.*)$", l.strip())
        if not m: continue
        t, txt = float(m.group(1)), m.group(2)
        if "(ZH only)" in txt: continue
        txt = txt.split(" / ")[0].split(" (")[0].strip()
        ev.append((t, txt))
    out = []
    for i, (t, txt) in enumerate(ev):
        if s - 0.5 <= t < e:
            nxt = ev[i + 1][0] if i + 1 < len(ev) else t + 3
            out.append((max(0, t - s), min(e - s, nxt - s, t - s + 4), txt))
    return out

RISE_CAP = []
for l in open(PV + "/refs/drx-the-rise/captions-clean.txt", encoding="utf-8"):
    m = re.match(r"^\[(\d+):(\d+)\]\s*(.*)$", l.strip())
    if m: RISE_CAP.append((int(m.group(1)) * 60 + int(m.group(2)), m.group(3)))

def subs_r(s, e):
    out = []
    for i, (t, txt) in enumerate(RISE_CAP):
        if s - 1 <= t < e:
            nxt = RISE_CAP[i + 1][0] if i + 1 < len(RISE_CAP) else t + 3
            out.append((max(0, t - s), min(e - s, nxt - s, t - s + 4.5), re.sub(r"^\w+ ?: ", "", txt)))
    return out

RISE_T = [float(x) for x in open(PV + "/refs/drx-the-rise/scene-times-sec.txt") if x.strip()]
RISE_F = {}
for fn in os.listdir(PV + "/refs/drx-the-rise/frames-scene"):
    n = int(re.sub(r"\D", "", fn))
    if 0 < n <= len(RISE_T): RISE_F[RISE_T[n - 1]] = f"{PV}/refs/drx-the-rise/frames-scene/{fn}"
RISE_KEYS = sorted(RISE_F)
TR_T = [float(x) for x in open(PV + "/refs/ratones-trailer/scene-times-sec.txt") if x.strip()]
TR_F = {}
for fn in os.listdir(PV + "/refs/ratones-trailer/frames-scene"):
    n = int(re.sub(r"\D", "", fn))
    if 0 < n <= len(TR_T): TR_F[TR_T[n - 1]] = f"{PV}/refs/ratones-trailer/frames-scene/{fn}"

def nearest(keys, t):
    return min(keys, key=lambda k: abs(k - t))

def rise_frames(s, e):
    ks = [k for k in RISE_KEYS if s <= k < e]
    before = [k for k in RISE_KEYS if k < s]
    if before: ks = [before[-1]] + ks
    return ks or [nearest(RISE_KEYS, s)]

# ---------------------------------------------------------------- plan
def fr(x): return max(1, int(round(x * FPS)))

def build_plan():
    segs = animatic.parse(PV + "/script/DRAFT-2.1.md", WPS)
    order = []
    for sg in segs:  # chapter cards for ch 3-5 (the script has cards for 1 and 2 only)
        if sg["kind"] == "talk" and sg["n"] in ("40", "50", "61"):
            order.append(dict(kind="card", n={"40": "CH3", "50": "CH4", "61": "CH5"}[sg["n"]], chap=sg["chap"], text="", sub="", dur=3.5))
        if sg["kind"] == "talk" and sg["n"] == "71":
            order.append(dict(kind="black", n="BLACK", chap=sg["chap"], text="", sub="", dur=3.5))
        order.append(sg)
    breaths = {b["before"].strip("[]"): b["s"] for b in CUES["breaths"]}
    holds = {c["at"]: c["hold_s"] for c in CUES["chapter_cards"]}
    plan, t = [], 0.0
    for sg in order:
        n = sg["n"]; item = dict(id=n, kind=sg["kind"], chap=sg["chap"], text=sg["text"], start=t, shots=[], lead=0.0)
        if sg["kind"] == "talk":
            lead = breaths.get(n, 0.0)
            dur = sg["dur"]
            item.update(lead=lead, vstart=t + lead, vdur=dur - 0.3)
            shots = MAP.get(n) or [SLATE(sg["sub"] or "no screen cue", "see SHOT-LIST")]
            total = lead + dur
            each = dur / len(shots)
            for i, sp in enumerate(shots):
                d = each + (lead if i == 0 else 0)
                item["shots"].append(dict(spec=sp, dur=d))
            item["dur"] = total
        elif sg["kind"] == "clip":
            c = CLIPS.get(n.split(" (")[0])
            if c is None:
                item["shots"] = [dict(spec=SLATE(sg["text"], "clip"), dur=sg["dur"])]; item["dur"] = sg["dur"]
            elif c["kind"] in ("Q", "S"):
                sp = c.get("q") or c.get("shot"); item["shots"] = [dict(spec=sp, dur=c["dur"])]; item["dur"] = c["dur"]
            elif c["kind"] == "K":
                pcs = c.get("pieces") or [(c["s"], c["e"])]
                subs, auds, off = [], [], 0.0
                for (a0, b0) in pcs:
                    subs += [(x + off, y + off, z) for x, y, z in subs_k(c["subsrc"], a0, b0)]
                    auds.append(dict(file=c["a"], s=a0, e=b0, at=off)); off += b0 - a0
                d = off
                sp = dict(c["still"]); sp["subs"] = subs; sp["name"] = c["name"]; sp["translated"] = c["translated"]
                item["shots"] = [dict(spec=sp, dur=d)]; item["dur"] = d
                item["audio"] = auds
            elif c["kind"] == "R":
                s, e = ts(c["s"]), ts(c["e"]); d = e - s
                subs = subs_r(s, e)
                ks = rise_frames(s, e)
                for i, k in enumerate(ks):
                    a = max(s, k) if i else s
                    b = ks[i + 1] if i + 1 < len(ks) else e
                    sp = RF(k, exact=True)
                    sp["subs"] = [(x - (a - s), y - (a - s), z) for x, y, z in subs if y > a - s and x < b - s]
                    if i == 0 and c.get("name"): sp["name"] = c["name"]
                    if n.startswith("CLIP 2b") or n.startswith("CLIP 2c") or n.startswith("CLIP 2e") or n.startswith("CLIP 5c") or n.startswith("CLIP 5a") or n.startswith("CLIP 3c") or n.startswith("CLIP 2d"):
                        sp["translated"] = True
                    item["shots"].append(dict(spec=sp, dur=b - a))
                if c.get("hold"):
                    item["shots"][-1]["dur"] += c["hold"]; d += c["hold"]
                item["dur"] = d
                item["audio"] = [dict(file=RISE_A, s=s, e=e, at=0.0)]
        elif sg["kind"] == "card":
            key = n.split(" (")[0]
            hold = holds.get(key, holds.get({"CH3": "ch3 card (before [40])", "CH4": "ch4 card (before [50])", "CH5": "ch5 card (before [61])"}.get(key, ""), 2.5))
            if key == "CLIP 0c":
                sp = WORD("[VIDEO TITLE]", bg=FT + "/05_broll_stage_trophy_pregame4.mp4", sub="title still to pick (packaging)")
            elif key == "END CARD":
                sp = dict(t="ENDCARD"); hold = 12.0
            else:
                sp = WORD(CHAPTER_CARDS.get(key, key), bg={"CLIP 1-card": FT + "/05_broll_stage_trophy_pregame4.mp4", "CLIP 2a": ("RF", "8:21"),
                          "CH3": FT + "/31_broll_blg_hle_walkout_fans.mp4", "CH4": ("RF", "20:20"), "CH5": FT + "/11_broll_blg_desk_laughing.mp4"}.get(key), chapter=True)
            item["shots"] = [dict(spec=sp, dur=hold)]; item["dur"] = hold
        elif sg["kind"] == "black":
            item["shots"] = [dict(spec=BLACK(), dur=3.5)]; item["dur"] = 3.5
        elif sg["kind"] == "slot":
            if n == "37":
                ks = sorted(TR_F)[:40:3]
                each = sg["dur"] / len(ks)
                for i, k in enumerate(ks):
                    item["shots"].append(dict(spec=TR(k, exact=True, slot="LOS RATONES SLOT · written after the documentary on 5 Dec · trailer frames as stand-ins" if i == 0 else None), dur=each))
            else:
                item["shots"] = [dict(spec=SLOT("ay's own line", sg["sub"]), dur=sg["dur"])]
            item["dur"] = sg["dur"]
        # whole frames
        fsum = 0
        for sh in item["shots"]:
            sh["frames"] = fr(sh["dur"]); fsum += sh["frames"]
        item["dur"] = fsum / FPS
        for sh in item["shots"]:
            sp = sh["spec"]
            if sp.get("t") == "G" and sp.get("inp") == "cont":
                prev = [x for it2 in plan for x in it2["shots"] if x["spec"].get("file") == sp["file"]][-1]
                sh["spec"] = dict(sp, inp=prev["spec"]["inp"] + prev["frames"] / FPS)
        t += item["dur"]
        plan.append(item)
    return plan

# ---------------------------------------------------------------- drawing helpers
def wrap_px(text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        tst = (cur + " " + w).strip()
        if f.getlength(tst) <= maxw: cur = tst
        else:
            if cur: lines.append(cur)
            cur = w
    if cur: lines.append(cur)
    return lines

def outline_text(d, xy, txt, f, fill=BONE, anchor="la", stroke=3):
    d.text(xy, txt, font=f, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=(0, 0, 0))

def png_sub(text, path, top=False, style="ay"):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    f = font(24, "SemiBold")
    lines = wrap_px(text, f, 780)[:3]
    lh = 31; hgt = lh * len(lines)
    y0 = 20 if top else H - 34 - hgt
    if style == "ay":
        wmax = max(f.getlength(l) for l in lines)
        d.rounded_rectangle((W / 2 - wmax / 2 - 14, y0 - 8, W / 2 + wmax / 2 + 14, y0 + hgt + 6), 8, fill=(0, 0, 0, 150))
        for i, l in enumerate(lines): d.text((W / 2, y0 + i * lh), l, font=f, fill=(255, 255, 255), anchor="ma")
    else:
        for i, l in enumerate(lines): outline_text(d, (W / 2, y0 + i * lh), l, f, fill=(255, 255, 255), anchor="ma")
    im.save(path)

def png_static(path, name=None, tag=None, stand=None, translated=False, over=None, sub=None, slot=None, scribble=False, chapter_label=None):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((W - 12, 10), "DRAFT 1 · scratch voice + music", font=font(12, "Medium"), fill=(255, 255, 255, 140), anchor="ra")
    if stand:
        f = font(13, "Bold"); txt = "STAND-IN · real shot: " + stand
        wl = f.getlength(txt)
        d.rectangle((10, 10, 22 + wl, 32), fill=(255, 214, 0, 230)); d.text((16, 14), txt, font=f, fill=INK)
    if slot:
        f = font(14, "Bold"); wl = f.getlength(slot)
        d.rectangle((10, 40, 22 + wl, 64), fill=(255, 214, 0, 230)); d.text((16, 44), slot, font=f, fill=INK)
    if tag:
        f = font(20, "Black"); wl = f.getlength(tag)
        y = 44 if stand else 18
        d.rectangle((18, y, 36 + wl, y + 34), fill=BONE + (255,)); d.text((27, y + 5), tag, font=f, fill=INK)
    if name:
        f1, f2 = font(24, "Bold"), font(15, "Medium")
        wl = max(f1.getlength(name[0]), f2.getlength(name[1])) + 30
        y = H - 170
        d.rectangle((24, y, 24 + wl, y + 62), fill=(17, 17, 17, 215)); d.rectangle((24, y, 29, y + 62), fill=ACC + (255,))
        d.text((40, y + 6), name[0], font=f1, fill=BONE); d.text((40, y + 37), name[1], font=f2, fill=(200, 196, 188))
    if translated:
        f = font(12, "Bold"); d.rectangle((W - 112, H - 30, W - 14, H - 12), fill=(0, 0, 0, 160)); d.text((W - 63, H - 28), "TRANSLATED", font=f, fill=BONE, anchor="ma")
    if over:
        f = font(92 if len(over) < 10 else 64, "Black")
        outline_text(d, (W / 2, H / 2 + 70), over, f, fill=(255, 255, 255), anchor="mm", stroke=4)
    if sub:
        f = font(26, "SemiBoldItalic"); outline_text(d, (W / 2, H - 120), sub, f, fill=(255, 255, 255), anchor="ma")
    if scribble:
        f = font(26, "Bold")
        for (x, y, s) in [(80, 110, "1  last hit"), (610, 150, "2  check map"), (150, 300, "3  ward?"), (560, 330, "4  jungler??"), (380, 220, "5  combo...")]:
            d.text((x, y), s, font=f, fill=(255, 235, 120, 235))
            d.line((x, y + 34, x + f.getlength(s), y + 38), fill=(255, 235, 120, 200), width=2)
    im.save(path)

_still_cache = {}
def frame_of(file, t):
    key = (file, round(t, 2))
    if key in _still_cache: return _still_cache[key]
    p = f"{WORK}/stills/{abs(hash(key))}.png"
    if not os.path.exists(p):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", file, "-frames:v", "1", "-vf", f"scale={W}:{H}", p], check=True)
    im = Image.open(p).convert("RGB"); _still_cache[key] = im
    return im

def fit(im):
    im = im.convert("RGB"); r = max(W / im.width, H / im.height)
    im = im.resize((int(im.width * r + 1), int(im.height * r + 1)))
    x, y = (im.width - W) // 2, (im.height - H) // 2
    return im.crop((x, y, x + W, y + H))

def knight_still(i):
    sheet = Image.open(PV + "/refs/knight-candidates/all-sheet.jpg").convert("RGB")
    box = [(105, 545, 375, 725), (960, 545, 1240, 720)][i]
    fg = sheet.crop(box)
    bg = fit(fg).filter(ImageFilter.GaussianBlur(18)); bg = ImageEnhance.Brightness(bg).enhance(0.55)
    r = H / fg.height; fg2 = fg.resize((int(fg.width * r), H))
    bg.paste(fg2, ((W - fg2.width) // 2, 0)); return bg

def bg_image(bg):
    if bg is None: return Image.new("RGB", (W, H), INK)
    if isinstance(bg, tuple):
        kind, tt = bg
        if kind == "RF": return fit(Image.open(RISE_F[nearest(RISE_KEYS, ts(tt))]))
        if kind == "TR": return fit(Image.open(TR_F[nearest(sorted(TR_F), ts(tt))]))
    return frame_of(bg, 2.0)

def dark(im, k=0.38, blur=6):
    return ImageEnhance.Brightness(im.filter(ImageFilter.GaussianBlur(blur))).enhance(k)

def card_image(sp):
    t = sp["t"]
    if t == "WORD":
        im = dark(bg_image(sp.get("bg")), 0.35 if sp.get("chapter") else 0.42, 8 if sp.get("chapter") else 3); d = ImageDraw.Draw(im)
        txt = sp["text"]; size = 84 if len(txt) <= 10 else 64 if len(txt) <= 16 else 50
        f = font(size, "Black")
        lines = wrap_px(txt, f, 820)
        y = H / 2 - (len(lines) * size * 1.05) / 2
        for l in lines:
            d.text((W / 2, y), l, font=f, fill=BONE, anchor="ma"); y += size * 1.05
        if sp.get("sub"): d.text((W / 2, y + 14), sp["sub"], font=font(18, "SemiBold"), fill=GOLD, anchor="ma")
        return im
    if t == "QUOTE":
        im = dark(bg_image(sp.get("bg")), 0.33, 4); return im
    if t == "HEADLINE":
        im = Image.new("RGB", (W, H), (34, 30, 54)); d = ImageDraw.Draw(im)
        d.rectangle((150, 120, 810, 420), fill=BONE); d.rectangle((150, 120, 810, 128), fill=ACC)
        d.text((180, 150), sp["src"], font=font(16, "Bold"), fill=ACC)
        d.text((180, 190), sp["head"], font=font(40, "Black"), fill=INK)
        for i in range(3): d.rectangle((180, 260 + i * 34, 780 - i * 90, 278 + i * 34), fill=(205, 200, 190))
        d.text((480, 380), sp["note"], font=font(14, "Medium"), fill=(110, 100, 90), anchor="ma")
        return im
    if t == "PAGE":
        im = Image.new("RGB", (W, H), (58, 56, 52)); d = ImageDraw.Draw(im)
        d.rectangle((190, 30, 770, 450), fill=(250, 248, 240))
        d.text((220, 70), sp["title"], font=font(30, "Bold"), fill=INK)
        y = 120
        for l in wrap_px(sp["cite"], font(16, "Medium"), 520):
            d.text((220, y), l, font=font(16, "Medium"), fill=(90, 85, 80)); y += 22
        y += 18
        for i in range(9):
            w = 520 if i % 4 != 3 else 300
            col = (255, 226, 92) if i in (4, 5) else (214, 210, 200)
            d.rectangle((220, y, 220 + w, y + 12), fill=col); y += 26
        d.text((480, 425), "PAGE CAPTURE TO COME · the yellow lines = the sentence ay reads", font=font(13, "Bold"), fill=(150, 60, 20), anchor="ma")
        return im
    if t == "REC":
        im = Image.new("RGB", (W, H), (34, 52, 44)); d = ImageDraw.Draw(im)
        d.text((60, 60), "AY RECORDS (own account, other names blurred)", font=font(18, "Bold"), fill=GOLD)
        y = 200
        for l in wrap_px(sp["desc"], font(40, "Bold"), 840):
            d.text((60, y), l, font=font(40, "Bold"), fill=BONE); y += 50
        return im
    if t == "SLATE":
        im = Image.new("RGB", (W, H), (30, 34, 44)); d = ImageDraw.Draw(im)
        d.text((60, 60), "OFFICIAL FOOTAGE TO CUT", font=font(18, "Bold"), fill=GOLD)
        y = 170
        for l in wrap_px(sp["desc"], font(34, "Bold"), 840)[:4]:
            d.text((60, y), l, font=font(34, "Bold"), fill=BONE); y += 44
        y += 20
        for l in wrap_px(sp["src"], font(18, "Medium"), 840)[:3]:
            d.text((60, y), l, font=font(18, "Medium"), fill=(170, 176, 190)); y += 26
        return im
    if t == "SLOT":
        im = Image.new("RGB", (W, H), (70, 30, 30)); d = ImageDraw.Draw(im)
        d.text((60, 80), "AY'S OWN LINE GOES HERE", font=font(30, "Black"), fill=GOLD)
        y = 160
        for l in wrap_px(sp["body"].strip("[]"), font(24, "Medium"), 840)[:6]:
            d.text((60, y), l, font=font(24, "Medium"), fill=BONE); y += 34
        return im
    if t == "CHOICE":
        im = dark(frame_of(FT + "/05_broll_stage_trophy_pregame4.mp4", 4), 0.4, 6); d = ImageDraw.Draw(im)
        d.text((W / 2, 70), "FREEZE: THE MINIMAP AT THE DECISION (to cut, F26 game 1)", font=font(14, "Bold"), fill=GOLD, anchor="ma")
        for i, (lab, x) in enumerate(((sp["a"], 250), (sp["b"], 710))):
            d.rounded_rectangle((x - 200, 220, x + 200, 320), 10, fill=(17, 17, 17), outline=BONE, width=3)
            d.text((x - 170, 248), "AB"[i], font=font(40, "Black"), fill=ACC)
            d.text((x - 120, 252), lab, font=font(30, "Black"), fill=BONE)
        return im
    if t == "CHECK":
        im = Image.new("RGB", (W, H), (22, 22, 22)); d = ImageDraw.Draw(im)
        d.text((80, 50), "YOUR TOOLKIT", font=font(30, "Black"), fill=BONE)
        for i, it in enumerate(CHECK_ITEMS):
            y = 100 + i * 56; done = i < sp["n"]; lit = (i + 1) in sp["lit"] if sp["lit"] else (i + 1 == sp["n"])
            d.rectangle((80, y, 118, y + 38), outline=BONE if done else (90, 90, 90), width=3)
            if done: d.line((86, y + 20, 97, y + 31, 113, y + 6), fill=GOLD if lit else BONE, width=5)
            d.text((140, y + 2), f"{i + 1}  {it}", font=font(28, "Bold"), fill=(GOLD if lit else BONE) if done else (90, 90, 90))
        return im
    if t == "GRID":
        im = Image.new("RGB", (W, H), (22, 22, 22)); return im
    if t == "PAIR":
        im = Image.new("RGB", (W, H), (22, 22, 22)); d = ImageDraw.Draw(im)
        d.text((W / 2, 70), sp["title"], font=font(22, "Bold"), fill=(170, 170, 170), anchor="ma")
        for v, lab, x in ((sp["a"], sp["la"], 260), (sp["b"], sp["lb"], 700)):
            d.text((x, 200), v, font=font(110, "Black"), fill=BONE, anchor="ma")
            for j, l in enumerate(wrap_px(lab, font(18, "Bold"), 360)): d.text((x, 350 + j * 26), l, font=font(18, "Bold"), fill=GOLD, anchor="ma")
        d.text((W / 2, 470), "716 last picks, games 4-5, Worlds, MSI and major league playoffs, 2017-2026", font=font(14, "Medium"), fill=(140, 140, 140), anchor="ma")
        return im
    if t == "BLACK":
        return Image.new("RGB", (W, H), (0, 0, 0))
    if t == "OUTRO":
        im = Image.new("RGB", (W, H), (22, 22, 22)); d = ImageDraw.Draw(im)
        d.text((W / 2, 230), "ay's fixed outro card (locked 23 Nov)", font=font(30, "Bold"), fill=BONE, anchor="ma")
        d.text((W / 2, 280), "goes here as in the League video", font=font(20, "Medium"), fill=(160, 160, 160), anchor="ma")
        return im
    if t == "ENDCARD":
        im = Image.new("RGB", (W, H), (22, 22, 22)); d = ImageDraw.Draw(im)
        d.text((W / 2, 200), "END CARD", font=font(40, "Black"), fill=BONE, anchor="ma")
        d.text((W / 2, 260), "subscribe · next video", font=font(20, "Medium"), fill=(160, 160, 160), anchor="ma")
        d.text((W / 2, 470), "Not endorsed by Riot Games. League of Legends footage © Riot Games.", font=font(14, "Medium"), fill=(150, 150, 150), anchor="ma")
        return im
    raise ValueError(t)

# ---------------------------------------------------------------- render one shot
def render_shot(sh, idx, ay_subs, vt0):
    sp, nfr = sh["spec"], sh["frames"]; dur = nfr / FPS
    out = f"{WORK}/shots/{idx:04d}.mp4"
    if os.path.exists(out) and os.environ.get("REUSE") == "1": return out
    t = sp["t"]
    ov = []
    p0 = f"{WORK}/png/{idx:04d}_static.png"
    over = sp.get("over")
    png_static(p0, name=sp.get("name"), tag=sp.get("tag"), stand=sp.get("stand"), translated=sp.get("translated", False),
               over=None if sp.get("overfade") else over, sub=sp.get("osub"), slot=sp.get("slot"), scribble=False)
    ov.append((p0, 0, dur))
    if sp.get("scribble"):
        p = f"{WORK}/png/{idx:04d}_scr.png"; png_static(p, scribble=True); ov.append((p, 0.4, dur * 0.85))
    if over and sp.get("overfade"):
        p = f"{WORK}/png/{idx:04d}_over.png"; png_static(p, over=over); ov.append((p, 0, dur * 0.6))
    for j, (a, b, txt) in enumerate(sp.get("subs", [])):
        p = f"{WORK}/png/{idx:04d}_cs{j}.png"; png_sub(txt, p, style="clip"); ov.append((p, a, b))
    if t == "QUOTE":
        lines = sp["lines"]
        for j in range(len(lines)):
            im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
            f = font(30, "SemiBoldItalic"); y = 150
            for k, ln in enumerate(lines[: j + 1] if sp["build"] else lines):
                col = (GOLD if (sp["build"] and k == len(lines) - 1) else BONE)
                for l in wrap_px(ln, f, 760):
                    d.text((100, y), l, font=f, fill=col); y += 40
                y += 8
            d.text((100, y + 20), sp["who"], font=font(17, "Medium"), fill=(190, 186, 178))
            p = f"{WORK}/png/{idx:04d}_q{j}.png"; im.save(p)
            if sp["build"]:
                a = dur * j / len(lines); b = dur * (j + 1) / len(lines) if j < len(lines) - 1 else dur
                ov.append((p, a, b))
            else:
                ov.append((p, 0, dur)); break
    if t == "GRID":
        for g in range(5):
            im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
            d.text((W / 2, 40), "FEARLESS: 40 CHAMPIONS GONE BY GAME 5", font=font(22, "Black"), fill=BONE, anchor="ma")
            for i in range(40):
                x, y = 130 + (i % 10) * 72, 110 + (i // 10) * 90
                gone = i < g * 10
                d.rounded_rectangle((x, y, x + 60, y + 60), 6, fill=(70, 70, 70) if gone else (200, 160, 70), outline=(30, 30, 30))
                if gone: d.line((x + 8, y + 8, x + 52, y + 52), fill=(30, 30, 30), width=4)
            for k in range(4): d.text((80, 128 + k * 90), f"G{k + 1}", font=font(18, "Bold"), fill=(150, 150, 150))
            p = f"{WORK}/png/{idx:04d}_g{g}.png"; im.save(p)
            ov.append((p, dur * g / 5, dur * (g + 1) / 5))
    if t == "G": ay_subs = []  # the graphic already shows its line as a scratch subtitle
    for j, (a, b, txt) in enumerate(ay_subs):
        p = f"{WORK}/png/{idx:04d}_ay{j}.png"; png_sub(txt, p); ov.append((p, a, b))
    # base
    args = ["ffmpeg", "-v", "error", "-y"]
    zoom = False
    if t in ("F", "G"):
        inp = sp.get("inp", 0.0); slow = sp.get("slow", 1.0)
        args += ["-ss", str(inp), "-i", sp["file"]]
        base = f"[0:v]setpts={slow}*PTS,scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,fps={FPS},tpad=stop_mode=clone:stop_duration=60"
        if t == "F" and sp.get("darken"): base += ",eq=brightness=-0.25"
    else:
        if t == "RF":
            key = sp["ts"] if sp.get("exact") else nearest(RISE_KEYS, ts(sp["ts"]))
            im = fit(Image.open(RISE_F[key])); zoom = True
        elif t == "TR":
            key = sp["ts"] if sp.get("exact") else nearest(sorted(TR_F), ts(sp["ts"]))
            im = fit(Image.open(TR_F[key])); zoom = True
        elif t == "KS":
            im = knight_still(sp["i"]); zoom = True
        else:
            im = card_image(sp); zoom = t in ("WORD", "QUOTE", "PAGE")
        sp_p = f"{WORK}/png/{idx:04d}_base.png"
        im.resize((W * 2, H * 2)).save(sp_p) if zoom else im.save(sp_p)
        args += ["-loop", "1", "-framerate", str(FPS), "-i", sp_p]
        if zoom:
            rate = 0.0006 if not sp.get("slowzoom") else 0.0012
            base = f"[0:v]zoompan=z='min(1+{rate}*on,1.12)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS},setsar=1"
        else:
            base = f"[0:v]scale={W}:{H},setsar=1,fps={FPS}"
    fc = [base + "[v0]"]
    for k, (p, a, b) in enumerate(ov):
        args += ["-i", p]
        fc.append(f"[v{k}][{k + 1}:v]overlay=0:0:enable='between(t,{a:.3f},{b:.3f})'[v{k + 1}]")
    args += ["-filter_complex", ";".join(fc), "-map", f"[v{len(ov)}]", "-frames:v", str(nfr), "-r", str(FPS),
             "-c:v", "libx264", "-preset", "veryfast", "-crf", "22", "-pix_fmt", "yuv420p", "-an", out]
    subprocess.run(args, check=True)
    return out

# ---------------------------------------------------------------- ay's scratch captions
def chunks(text, n=11):
    w = text.split(); out = []
    while w:
        out.append(" ".join(w[:n])); w = w[n:]
    if len(out) > 1 and len(out[-1].split()) < 4:
        out[-2] = out[-2] + " " + out[-1]; out.pop()
    return out

# ---------------------------------------------------------------- audio
def load(file, s=None, e=None, sr=SR):
    a = ["ffmpeg", "-v", "error"]
    if s is not None: a += ["-ss", str(s)]
    if e is not None: a += ["-t", str(e - (s or 0))]
    a += ["-i", file, "-f", "f32le", "-ac", "2", "-ar", str(sr), "-"]
    raw = subprocess.run(a, capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).copy()

def rms(x): return float(np.sqrt(np.mean(x ** 2)) + 1e-9)
def to_db(x, db): return x * (10 ** (db / 20) / rms(x))

def voice_line(text, target, path):
    tf = path + ".txt"; open(tf, "w").write(text.replace("\"", "").replace("→", "to"))
    raw = path + ".raw.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"flite=textfile={tf}:voice=slt", raw], check=True)
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", raw], capture_output=True, text=True).stdout)
    tempo = max(0.6, min(2.0, d / max(0.5, target)))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", f"atempo={tempo:.4f}", "-ar", str(SR), "-ac", "2", path], check=True)
    return path

def word_time(item, phrase):
    txt = item["text"]; i = txt.lower().find(phrase.lower())
    if i < 0: return None
    return item["vstart"] + item["vdur"] * (i / max(1, len(txt)))

def build_audio(plan, total):
    N = int(total * SR) + SR
    mix = np.zeros((N, 2), np.float32)
    byid = {it["id"].split(" (")[0]: it for it in plan}
    voice_on = np.zeros(int(total * 100) + 100, bool)
    # voice
    for it in plan:
        if it["kind"] != "talk": continue
        p = f"{WORK}/voice/{it['id']}.wav"
        if not (os.path.exists(p) and os.environ.get("REUSE") == "1"): voice_line(it["text"], it["vdur"] - 0.15, p)
        v = to_db(load(p), -18)
        a = int((it["vstart"] + 0.12) * SR); mix[a:a + len(v)] += v[: N - a]
        voice_on[int((it["vstart"] + 0.12) * 100): int((it["vstart"] + 0.12) * 100 + len(v) / SR * 100)] = True
    # clip audio (speech at voice level, casters limited)
    for it in plan:
        for au in it.get("audio") or []:
            c = load(au["file"], au["s"], au["e"]); c = to_db(c, -18)
            c = np.tanh(c * 1.6) / 1.6
            fade = min(len(c) // 4, int(0.04 * SR)); ramp = np.linspace(0, 1, fade)[:, None]
            c[:fade] *= ramp; c[-fade:] *= ramp[::-1]
            t0 = it["start"] + au["at"]; a = int(t0 * SR); mix[a:a + len(c)] += c[: N - a]
            voice_on[int(t0 * 100): int((t0 + len(c) / SR) * 100)] = True
    # music
    tracks = {"M1": (LG + "/music/suno/Late_Night_Groove.mp3", 0), "M2": (LG + "/music/suno/Buant_Groove.mp3", 0),
              "M3": (LG + "/music/suno/Late_Night_Groove.mp3", 75), "M6": (LG + "/music/suno/Buant_Groove.mp3", 60),
              "M7": (LG + "/music/suno/Late_Night_Groove.mp3", 140), "M7-nodrums": (LG + "/music/suno/Late_Night_Groove.mp3", 140),
              "M8": (LG + "/music/suno/Buant_Groove.mp3", 30)}
    cache = {}
    def track(slot):
        f, off = tracks[slot]
        if slot not in cache:
            x = load(f)
            if slot == "M7-nodrums":
                lp = f"{WORK}/m7lp.wav"
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f, "-af", "lowpass=f=300,lowpass=f=300", lp], check=True)
                x = load(lp)
            cache[slot] = (to_db(x, -18), off)
        return cache[slot]
    ids = [it["id"].split(" (")[0] for it in plan]
    def idx_of(tag):
        tag = tag.strip("[]")
        for i, x in enumerate(ids):
            if x == tag: return i
        return None
    slot_of = [None] * len(plan)
    for m in CUES["music"]:
        if "from" not in m or m["slot"] in ("M4", "M5"):
            if m.get("slot") == "M5":
                a, b = idx_of(m["from"]), idx_of(m["to"])
                for i in range(a, b + 1): slot_of[i] = "M5"
            continue
        a = idx_of(m["from"]); b = len(plan) - 1 if m["to"] == "end" else idx_of(m["to"])
        for i in range(a, b + 1): slot_of[i] = m["slot"]
    i37 = idx_of("37")
    if i37 is not None: slot_of[i37] = "M3"  # scratch: soft bed under the empty Los Ratones slot (M5 has no track yet)
    # chapter cards play the next slot
    for i, it in enumerate(plan):
        if it["kind"] == "card" and slot_of[i] is None:
            j = i + 1
            while j < len(plan) and slot_of[j] is None: j += 1
            slot_of[i] = slot_of[j] if j < len(plan) else None
    # gain target at 100 Hz
    T = int(total * 100) + 100
    g = np.zeros(T, np.float32); hard = np.zeros(T, bool)
    lv = CUES["levels"]["remotion_volume_hint"]
    bed_out = {b.split("]")[0].strip("[") for b in CUES["bed_out"]}
    thin = {b.strip("[]") for b in CUES["bed_thin"]}
    for i, it in enumerate(plan):
        a, b = int(it["start"] * 100), int((it["start"] + it["dur"]) * 100)
        s = slot_of[i]; iid = ids[i]
        if s in (None, "M5") or it["kind"] in ("black",): continue
        if it["kind"] == "clip" and it.get("audio"):
            if iid == "CLIP 4a":  # bed under the early part, cut on the caster's "Oh no!"
                cut = int((it["start"] + 12.0) * 100); g[a:cut] = lv["bed"]; hard[cut:b] = True
            continue
        if it["kind"] == "card":
            g[a:b] = lv["card"]; continue
        if it["kind"] == "slot":
            g[a:b] = lv["gap"]; continue
        if it["kind"] == "clip":
            g[a:b] = lv["gap"]; continue
        lead = int(it["lead"] * 100)
        if lead: g[a:a + lead] = lv["breath"]
        if iid in bed_out and iid != "61":
            continue
        level = lv["thin"] if iid in thin else lv["bed"]
        seg = np.where(voice_on[a + lead:b], level, max(level, lv["gap"] if level == lv["bed"] else level))
        g[a + lead:b] = seg
        if iid == "61":
            mid = a + lead + (b - a - lead) // 2; g[mid:b] = 0
        if iid == "35":
            g[a:b] = lv["bed"] * 1.78
    # 2f: build up before, hard cut on the call, music slams back on [35] (scratch for the boss cue)
    i2f = idx_of("CLIP 2f")
    if i2f:
        it = plan[i2f]; a = int(it["start"] * 100)
        g[a - 300:a] = np.linspace(lv["bed"], lv["card"], 300); hard[a:int((it["start"] + it["dur"]) * 100)] = True
    # 2d: half a second of nothing after the 3-0 line (the hold)
    # drops
    for dp in CUES["drops"]:
        it = byid.get(dp["line"].strip("[]"))
        if not it: continue
        wt = word_time(it, dp["before_words"].split(" ")[0] if dp["line"] == "[55]" else dp["before_words"])
        if dp["line"] == "[55]": wt = word_time(it, "52 percent")
        if dp["line"] == "[64]": wt = word_time(it, "80 percent")
        if wt is None: continue
        hard[int((wt - dp["s"]) * 100): int((wt + 0.5) * 100)] = True
    # chapter ends: out over 1 s before each card / black
    for i, it in enumerate(plan):
        if it["kind"] in ("card", "black") and i > 0:
            a = int(it["start"] * 100); g[a - 100:a] *= np.linspace(1, 0, 100)
        if it["kind"] == "black": hard[int(it["start"] * 100): int((it["start"] + it["dur"]) * 100)] = True
    # smooth (attack/release) then re-apply hard cuts
    k = np.ones(30) / 30
    gs = np.convolve(g, k, mode="same"); gs[hard] = 0
    # render music runs
    music = np.zeros((N, 2), np.float32)
    i = 0
    while i < len(plan):
        s = slot_of[i]
        j = i
        while j + 1 < len(plan) and slot_of[j + 1] == s: j += 1
        if s not in (None, "M5"):
            x, off = track(s)
            a = int(plan[i]["start"] * SR); b = int((plan[j]["start"] + plan[j]["dur"]) * SR)
            n = b - a; o = int(off * SR)
            reps = int(np.ceil((o + n) / len(x))) + 1
            xx = np.concatenate([x] * reps)[o:o + n]
            music[a:a + len(xx)] = xx
        i = j + 1
    env = np.repeat(gs, SR // 100)[:N]
    env = np.pad(env, (0, max(0, N - len(env))))[:N]
    mix += music * env[:, None]
    # sfx
    sfxdir = PV + "/sound/sfx/"; sg = CUES["sfx"]["gain_db_vs_voice"]
    def put(name, t, db):
        x = load(sfxdir + CUES["sfx"][name]); pk = np.max(np.abs(x)) + 1e-9
        x = x / pk * (10 ** ((-6 + db) / 20))
        a = int(t * SR); mix[a:a + len(x)] += x[: N - a]
    for it in plan:
        if it["kind"] == "card": put("sting", it["start"], sg["sting"])
    last = -10
    for c in CUES["sfx_cues"]:
        it = byid.get(c["line"].strip("[]"))
        if not it: continue
        on = c["on"]
        wt = word_time(it, on.split(" (")[0])
        if wt is None:
            wt = it["vstart"] if "card" not in on.lower() else it["start"] + (it["shots"][0]["dur"] if "first time" not in on and len(it["shots"]) > 1 and it["id"] == "11" else 0) + 0.1
        if c["sfx"] == "tick" and c["line"] == "[49g]":
            for q in range(1, 5): put("tick", it["start"] + it["dur"] * q / 5, -20)
            continue
        if abs(wt - last) < 3 and c["sfx"] != "tick": continue
        put(c["sfx"], wt, sg[c["sfx"]])
        if c["sfx"] != "tick": last = wt
    return mix

def write_wav(x, path):
    x = np.clip(x, -1, 1)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", path], input=x.astype(np.float32).tobytes(), check=True)

# ---------------------------------------------------------------- main
def main():
    mode = sys.argv[1]
    plan = build_plan()
    total = sum(it["dur"] for it in plan)
    json.dump(plan, open(f"{WORK}/plan.json", "w"), indent=1, default=str)
    if mode == "plan":
        print(f"runtime {int(total // 60)}:{total % 60:04.1f}  items {len(plan)}  shots {sum(len(it['shots']) for it in plan)}")
        return plan, total
    # video
    lst, idx = [], 0
    for it in plan:
        t0 = it["start"]
        ay = []
        if it["kind"] == "talk":
            ch = chunks(it["text"]); nw = [len(c.split()) for c in ch]; tw = sum(nw); acc = 0
            for c, k in zip(ch, nw):
                a = it["vstart"] + it["vdur"] * acc / tw; acc += k; b = it["vstart"] + it["vdur"] * acc / tw
                ay.append((a, b, c))
        for sh in it["shots"]:
            dur = sh["frames"] / FPS
            loc = [(max(0, a - t0), min(dur, b - t0), c) for a, b, c in ay if b > t0 and a < t0 + dur]
            lst.append(render_shot(sh, idx, loc, t0)); idx += 1; t0 += dur
            if idx % 20 == 0: print("shots", idx, flush=True)
    with open(f"{WORK}/concat.txt", "w") as f:
        for p in lst: f.write(f"file '{p}'\n")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{WORK}/concat.txt", "-c", "copy", f"{WORK}/video.mp4"], check=True)
    print("audio", flush=True)
    mix = build_audio(plan, total)
    write_wav(mix, f"{WORK}/mix.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{WORK}/mix.wav", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", str(SR), f"{WORK}/mix-norm.wav"], check=True)
    os.makedirs(OUT, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{WORK}/video.mp4", "-i", f"{WORK}/mix-norm.wav", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest",
                    f"{OUT}/psych-draft1-half.mp4"], check=True)
    print("done", total)

if __name__ == "__main__":
    main()
