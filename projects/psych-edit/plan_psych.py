"""Psych video draft 2: writes src/psych/timeline.json for the PsychDraft composition.

    python3 plan_psych.py <remotion video dir>

Inputs (shared folder, linked into public/_local by link_media()):
  draft-v2/vo/*.mp3 + timing.csv     scratch narrator, one file per script line (DRAFT-3)
  footage/proxy/F26/F26_<start>.mp4  the Worlds 2026 final broadcast, named by start second in the source
  lol-second-goat/footage/*.mp4       the League video's footage library
  graphics-v2/clips, graphics-v3/clips  graphs made in the League look (graphics thread)
  refs/drx-the-rise, refs/knight-*     DRX: The Rise audio + scene frames, knight/BLG stream audio + our subtitles
Rules kept (ay, 1 Dec): no shake or zoom on stills, no black beats, quote text only while it's said, real info on
every panel, music out under interviews and study numbers.
"""
import csv, json, os, re, sys

PV = "/mnt/project-files/psych-video"
LG = "/mnt/project-files/lol-second-goat"
VID = sys.argv[1]
PUB = os.path.join(VID, "public", "_local")
FPS = 30
LINKS = {"vo": PV + "/" + os.environ.get("PSYCH_VO", "draft-v5/vo"), "f26": PV + "/footage/proxy/F26", "lg": LG + "/footage", "g1": PV + "/graphics-v1/clips",
         "g2": PV + "/graphics-v2/clips", "g3": PV + "/graphics-v3/clips", "rise": PV + "/refs/drx-the-rise", "risev": PV + "/footage/proxy/RISE", "refs": PV + "/refs",
         "music": LG + "/music/suno", "champ": PV + "/assets/champions", "freeze": os.path.join(VID, "out", "freeze")}
FREEZE = os.path.join(VID, "out", "freeze")


def link_media(srcs):
    """link only the files the cut uses (the bundler copies public/, so never link whole folders)"""
    import shutil
    have = {os.path.relpath(os.path.join(r, f), os.path.join(VID, "public")) for r, _, fs in os.walk(PUB) for f in fs} if os.path.exists(PUB) else set()
    for h in have - srcs: os.remove(os.path.join(VID, "public", h))
    missing = []
    for s in sorted(srcs):
        k, rest = s[len("_local/"):].split("/", 1)
        real = os.path.join(LINKS[k], rest)
        if not os.path.exists(real): missing.append(s); continue
        dst = os.path.join(VID, "public", s)
        if os.path.islink(dst): os.remove(dst)
        if os.path.exists(dst) and os.path.getsize(dst) == os.path.getsize(real): continue
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copyfile(real, dst)  # the Remotion server 404s on symlinks
    return missing


def fr(s): return int(round(s * FPS))

_LEN = {}


def media_len(src):
    import subprocess
    if src not in _LEN:
        k, rest = src[len("_local/"):].split("/", 1)
        _LEN[src] = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", os.path.join(LINKS[k], rest)], capture_output=True, text=True).stdout)
    return _LEN[src]


def last_frame(src):
    """last frame of a graphic as a still, kept in the scratch freeze folder"""
    import subprocess
    k, rest = src[len("_local/"):].split("/", 1)
    name = re.sub(r"\W", "_", rest) + ".png"
    dst = os.path.join(FREEZE, name)
    if not os.path.exists(dst):
        os.makedirs(FREEZE, exist_ok=True)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-sseof", "-0.2", "-i", os.path.join(LINKS[k], rest), "-frames:v", "1", "-update", "1", dst], check=True)
    return "_local/freeze/" + name



VO = {r["id"]: float(r["seconds"]) for r in csv.DictReader(open(PV + "/" + os.environ.get("PSYCH_VO", "draft-v5/vo") + "/timing.csv"))}

# ------------------------------------------------------------------ shot helpers
F26 = sorted(int(f.split("_")[1].split(".")[0]) for f in os.listdir(PV + "/footage/proxy/F26") if f.endswith(".mp4"))


def F(src_s, rate=1.0, dim=0):
    """the final's broadcast at source second src_s"""
    st = max(s for s in F26 if s <= src_s)
    return dict(type="video", src=f"_local/f26/F26_{st}.mp4", start=src_s - st, rate=rate, dim=dim)


def L(name, start=0.0, rate=1.0, dim=0):
    return dict(type="video", src=f"_local/lg/{name}.mp4", start=start, rate=rate, dim=dim)


def G(name, start=0.0, v=3):
    if os.path.exists(f"{PV}/graphics-v{v}/clips/{name}-clean.mp4"): name += "-clean"  # no burned caption
    return dict(type="graphic", src=f"_local/g{v}/{name}.mp4", start=start)


def have_g(name, v=3): return os.path.exists(f"{PV}/graphics-v{v}/clips/{name}.mp4")


RISE_T = [float(x) for x in open(PV + "/refs/drx-the-rise/scene-times-sec.txt") if x.strip()]
RISE_F = {}
for fn in os.listdir(PV + "/refs/drx-the-rise/frames-scene"):
    n = int(re.sub(r"\D", "", fn))
    if 0 < n <= len(RISE_T): RISE_F[RISE_T[n - 1]] = fn
RISE_K = sorted(RISE_F)
TR_T = [float(x) for x in open(PV + "/refs/ratones-trailer/scene-times-sec.txt") if x.strip()]
TR_F = {}
for fn in os.listdir(PV + "/refs/ratones-trailer/frames-scene"):
    n = int(re.sub(r"\D", "", fn))
    if 0 < n <= len(TR_T): TR_F[TR_T[n - 1]] = fn


def ts(s):
    p = [float(x) for x in s.split(":")]
    return p[0] * 60 + p[1] if len(p) == 2 else p[0] * 3600 + p[1] * 60 + p[2]


RISE_V = os.path.exists(PV + "/footage/proxy/RISE/RISE_full.mp4")


def RF(t):
    """DRX: The Rise at time t: the film itself once the proxy is here, else its nearest scene frame"""
    if RISE_V: return dict(type="video", src="_local/risev/RISE_full.mp4", start=ts(t))
    k = min(RISE_K, key=lambda x: abs(x - ts(t)))
    return dict(type="image", src=f"_local/rise/frames-scene/{RISE_F[k]}")


def TR(t):
    k = min(TR_F, key=lambda x: abs(x - ts(t)))
    return dict(type="image", src=f"_local/refs/ratones-trailer/frames-scene/{TR_F[k]}")


def NUM(text, sub="", bg=None, at=0.2):
    d = dict(type="number", text=text, sub=sub, at=at)
    if bg: d["bg"] = bg
    return d


def ART(title, kicker, before, mark, after="", markAt=1.2):
    return dict(type="article", title=title, kicker=kicker, before=before, mark=mark, after=after, markAt=markAt)


def CH(text, bg): return dict(type="chapter", text=text, bg=bg)


def WORDS(lines, bg=None, size=64):
    """lines: [(t0, t1, text)] in seconds inside the shot"""
    d = dict(type="words", lines=[dict(t0=a, t1=b, text=c) for a, b, c in lines], size=size)
    if bg: d["bg"] = bg
    return d


# ------------------------------------------------------------------ subtitles from our transcripts
def subs_k(which, s, e):
    f = {"K1": "knight-teach-chovy/subs-en-zh.txt", "K2": "knight-solo-stream/subs-en-zh.txt", "K3": "xian-stream-eng/subs-en.txt"}[which]
    ev = []
    for l in open(f"{PV}/refs/{f}", encoding="utf-8"):
        m = re.match(r"^\[(\d+(?:\.\d+)?)\]\s*(.*)$", l.strip())
        if not m or "(ZH only)" in m.group(2): continue
        ev.append((float(m.group(1)), m.group(2).split(" / ")[0].split(" (")[0].strip()))
    out = []
    for i, (t, txt) in enumerate(ev):
        if s - 0.5 <= t < e:
            nxt = ev[i + 1][0] if i + 1 < len(ev) else t + 3
            out.append(dict(t0=max(0, t - s), t1=min(e - s, nxt - s, t - s + 4), text=txt))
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
            out.append(dict(t0=max(0, t - s), t1=min(e - s, nxt - s, t - s + 4.5), text=re.sub(r"^\w+ ?: ", "", txt)))
    return out


K_AUDIO = {"K1": "_local/refs/knight-teach-chovy/audio.mp3", "K2": "_local/refs/knight-solo-stream/audio.mp3", "K3": "_local/refs/xian-stream-eng/audio.mp3"}

# ------------------------------------------------------------------ the cut, in order
SEQ = []  # dicts: kind talk|clip|card, plus fields


def talk(i, *shots, music=True):
    """shots: visual dicts, or (visual, weight) pairs; the line's VO length is split by weight"""
    SEQ.append(dict(kind="talk", id=i, shots=[s if isinstance(s, tuple) else (s, 1.0) for s in shots], music=music))


def card(text, bg, dur=3.5): SEQ.append(dict(kind="card", id="card", shots=[(CH(text, bg), 1.0)], dur=dur, music=True))


def kclip(src, pieces, bg, tag=None):
    """stream clip: our subtitles over official footage of the player (no stream video in the cloud yet)"""
    SEQ.append(dict(kind="clip", id="clip", src=src, pieces=pieces, bg=bg, tag=tag, music=False))


def rclip(s, e, tag=None):
    SEQ.append(dict(kind="rise", id="clip", s=ts(s), e=ts(e), tag=tag, music=False))


def fclip(pieces, tag=None):
    """the final's broadcast with its own audio (casters)"""
    SEQ.append(dict(kind="fclip", id="clip", pieces=pieces, tag=tag, music=False))


VO_DIR = os.environ.get("PSYCH_VO", "draft-v5/vo")


def GG(name, ids, music=False):
    """one graphic across several lines: each line plays its share, offsets in proportion to the voice lengths"""
    if not have_g(name) and not have_g(name + "-clean"): raise SystemExit("missing graphic " + name)
    import subprocess
    f = f"{PV}/graphics-v3/clips/{name}-clean.mp4" if have_g(name + "-clean") else f"{PV}/graphics-v3/clips/{name}.mp4"
    total = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)
    # draft-5 clips are timed to the voice: line k starts at the sum of earlier lines + 0.25 s each (graphics-v3/TIMING-DRAFT5.md)
    vs = [VO[i] for i in ids]; cum = 0
    for i, v in zip(ids, vs):
        talk(i, dict(G(name, cum), span=v + 0.25), music=music); cum += v + 0.25


# 0. cold open (DRAFT-5)
talk("1", (L("03_blg_trophy_lift", 0, 0.6), 1))
kclip("K1", [(72, 75.8), (82, 87.6), (88, 90.9)], L("03_blg_trophy_lift", 39), tag=("knight", "on stream after the final, 14 Nov"))
talk("2", G("L02-chovy-cs-compare"))
talk("2b", L("09_broll_knight_with_fans"), F(3160), F(214))
talk("3", G("L03-games-counter"))
talk("4", G("L04-five-reasons"))
card("IS CHOVY ACTUALLY A CHOKER?", L("05_broll_stage_trophy_pregame4"))

# 1. the player
GG("L06-07-geng-blg-table", ["6", "7"])
talk("8", NUM("7.65", "CHOVY'S CS PER MINUTE IN THE SEMI-FINAL VS IG · GEN.G WON 3-0"))
talk("9", L("09_broll_knight_with_fans", 3))
kclip("K2", [(212, 225)], L("08_broll_knight_viper_walk_worlds_sign"), tag=("knight", "solo stream after the final"))
talk("8b", L("51_spare_geng_msi2024_trophy_lift"), L("43_geng_msi2025_trophy_lift"))
talk("8c", G("L08c-chovy-75-series"), music=False)
talk("8d", G("L08d-above-expected"), music=False)
talk("8e", G("L08e-chovy-25-losses"), music=False)
talk("8f", G("L08f-favourite-losses"), music=False)
talk("8gh", G("L08g-h-choking-trait"), music=False)
talk("8i", F(12520, 0.7))
card("DOES PRESSURE MAKE PROS WORSE?", F(10100))

# 2. the pressure
GG("L08j-k-favourites-pressure", ["8j", "8k"])
talk("10", ART("Chovy interview", "INVEN GLOBAL · 23 APR 2026 · TRANSLATED", "",
               "\u201cIt's fine to fall a bit behind in CS if you can leverage your team composition's strengths.\u201d", "", 1.0), music=False)
talk("11", ART("When paying attention becomes counterproductive", "BEILOCK, CARR, MACMAHON & STARKES · 2002",
               "Experienced soccer players dribbled through a slalom of cones, either while listening for a tone or ", "while attending to which side of the foot touched the ball", "."), music=False)
talk("13", (NUM("AUTOPILOT", "YOUR HANDS RUN IT · YOUR EYES ARE ON THE MAP", bg=dict(type="video", src="_local/lg/clips-2009/chovy2_lane-spacing-zoomed.mp4", start=3)), 0.55),
     (NUM("CHECKING", "WATCHING YOUR OWN HANDS", bg=dict(type="video", src="_local/lg/clips-2009/chovy2_lane-spacing-zoomed.mp4", start=8)), 0.45))
talk("15", F(3480))
talk("16", G("L16-push-or-walk", 0, 2))
fclip([(1497, 1507), (1528, 1542)], tag=("GAME 1", "the Hextech drake"))
talk("17", F(1536))
talk("18", F(7230))
kclip("K1", [(104, 114)], F(7250), tag=("knight", "on laning against Chovy"))
talk("19", L("10_broll_blg_on_stage_crowd"))
kclip("K3", [(74, 78.5), (190, 194.5)], L("11_broll_blg_desk_laughing"), tag=("BLG", "Xia An's stream, the night of the final"))
talk("20", WORDS([(0.3, 6.0, "THREAT: all you can think about is what you could lose"), (6.1, 11.5, "CHALLENGE: you've got what it takes for what's in front of you")], bg=F(10255)), music=False)
talk("22", ART("Choking in competitive gaming", "BERES ET AL. · 210 COMPETITIVE GAMERS",
               "The players who choked most were the ones who ", "turned inward and worried about how others saw them", "."), music=False)
talk("23", WORDS([(0.3, 4.5, "One win from Diamond"), (4.6, 9.0, "Your duo's watching")], bg=F(240)))
talk("60", RF("45:40"))
talk("61", RF("45:50"))
rclip("45:55.5", "45:59", tag=("Pyosik", "DRX jungler"))
talk("23b", F(10100, 0.7))
card("NOTHING TO LOSE", RF("8:21"))

# 3. the expectations
talk("25", (RF("1:43"), 0.5), (NUM("4TH SEED", "DRX · KOREA'S LAST SPOT AT WORLDS 2022", bg=RF("2:10")), 0.5))
rclip("04:16", "04:29", tag=("DRX: The Rise", "2022"))
talk("26", RF("28:34"))
rclip("28:34", "28:44", tag=("Deft", "DRX AD carry"))
talk("28", RF("37:30"))
rclip("37:35", "37:51", tag=("T1", "before the 2022 final"))
talk("28b", G("L28b-drx-odds"), music=False)
talk("29", ART("Avoidance motivation and choking under pressure in soccer penalty shootouts", "JORDET & HARTMAN · JOURNAL OF SPORT & EXERCISE PSYCHOLOGY · 2008",
               "Shots were split by what was riding on them: ", "score and your team wins, or miss and your team loses", "."), music=False)
talk("30", (NUM("92%", "SCORED WHEN A GOAL WOULD WIN THE SHOOTOUT"), 0.5), (NUM("62%", "SCORED WHEN A MISS WOULD LOSE IT"), 0.5), music=False)
talk("32", RF("46:50"))
rclip("46:55", "47:15", tag=("Ssong", "DRX coach, 2022"))
rclip("50:56.5", "51:04")
talk("34", TR("0:09"), TR("0:25"))
GG("L35-40-los-ratones", ["35", "36", "37", "38", "39", "40"])
talk("41b", TR("1:10"))
card("MOMENTUM IS MOSTLY A FEELING", L("46_worlds2025_final_g5_t1_vs_kt"))

# 4. momentum
talk("m50", RF("20:20"))
talk("m51", RF("21:30"))
talk("m53", NUM("1,312", "BEST-OF-FIVES · MAJOR LEAGUES, WORLDS AND MSI SINCE 2014", bg=L("47_lck2024s_final_g5_hle_vs_geng")))
GG("Lm54-55-momentum-elo", ["m54", "m55"])
talk("m58", NUM("81%", "CHANCE OF A 5-GAME LOSING STREAK IN 100 GAMES AT A 50% WIN RATE"))
card("SHOULD YOU EVER FIRST-TIME?", F(3260))

# 5. the pick
talk("42", F(3200))
talk("43", F(3300))
talk("44", G("L44-last-pick-table"), music=False)
GG("L45-46-elo-gap", ["45", "46"])
talk("47", G("L47-lane-curve"), music=False)
talk("48", G("L48-big-games"), music=False)
talk("49", NUM("MEL", "KNIGHT'S FIRST PRO MEL · LPL 2025 FINAL, GAME 5 · BLG WON THE TITLE", bg=L("08_broll_knight_viper_walk_worlds_sign")))
talk("51", (NUM("CASSIOPEIA", "CHOVY'S LAST PICK INTO FAKER'S TF · LCK 2025 PLAYOFFS, GAME 4"), 0.55), (NUM("+1,040", "GOLD UP ON FAKER AT 15 MINUTES"), 0.45))
talk("53", L("09_broll_knight_with_fans", 3), F(3340))
talk("54", WORDS([(0.3, 3.8, "AP Irelia"), (3.9, 7.6, "\"We don't want you getting banned\"")], bg=F(10400)))
card("THE TRUTH", L("13_broll_trophy_closeup_night"))

# 6. the truth
GG("LV1-3-verdict-ranking", ["V1", "V2", "V3"])
talk("V4", WORDS([(0.3, 5, "Most lost promos are just the odds")], bg=F(240)))
talk("67", G("L67-first-time-picks"))
talk("68", RF("50:24"))
rclip("50:29", "50:44", tag=("Deft", "DRX AD carry"))
talk("69", dict(type="outro", lines=["HAVE A BLESSED DAY", "Not endorsed by Riot Games. League of Legends footage \u00a9 Riot Games."]))

# ------------------------------------------------------------------ to frames
segs, music_on, t = [], [], 0
BREATH = 0.25
for it in SEQ:
    if it["kind"] == "talk":
        d = VO[it["id"]] + BREATH
        wsum = sum(w for _, w in it["shots"])
        first = True
        for v, w in it["shots"]:
            dur = fr(d * w / wsum)
            v = dict(v)
            if v.get("span"):  # a shared graphic: fit its span to this line
                v["rate"] = max(0.6, min(1.6, v.pop("span") / (dur / FPS)))
            hold = 0
            if v["type"] in ("graphic", "video"):  # never run past the end of a file: hold its last frame instead
                avail = fr((media_len(v["src"]) - v.get("start", 0)) / v.get("rate", 1)) - 2
                if dur > avail > 0: hold = dur - avail
            seg = dict(from_=t, dur=dur - hold, kind="talk", id=it["id"], visual=v)
            if first: seg["vo"] = f"_local/vo/{it['id']}.mp3"; seg["voDur"] = fr(d) + 15; first = False  # the voice plays over every shot of its line
            segs.append(seg); music_on.append((t, dur - hold, it["music"])); t += dur - hold
            if hold:
                segs.append(dict(from_=t, dur=hold, kind="talk", id=it["id"] + "-hold", visual=dict(type="image", src=last_frame(v["src"]))))
                music_on.append((t, hold, it["music"])); t += hold
    elif it["kind"] == "card":
        dur = fr(it["dur"]); segs.append(dict(from_=t, dur=dur, kind="card", id="card", visual=it["shots"][0][0])); music_on.append((t, dur, True)); t += dur
    elif it["kind"] == "clip":
        for j, (a, b) in enumerate(it["pieces"]):
            dur = fr(b - a)
            bg = dict(it["bg"]); bg["start"] = bg.get("start", 0) + sum(y - x for x, y in it["pieces"][:j])
            seg = dict(from_=t, dur=dur, kind="clip", id=it["src"], visual=bg, subs=subs_k(it["src"], a, b), clipAudio=dict(src=K_AUDIO[it["src"]], start=a, vol=1.0))
            if j == 0 and it["tag"]: seg["tag"] = dict(name=it["tag"][0], detail=it["tag"][1])
            segs.append(seg); music_on.append((t, dur, False)); t += dur
    elif it["kind"] == "rise":
        s, e = it["s"], it["e"]
        ks = [k for k in RISE_K if s <= k < e]
        before = [k for k in RISE_K if k < s]
        ks = ([before[-1]] if before else []) + ks
        subs = subs_r(s, e)
        for j, k in enumerate(ks):
            a = s if j == 0 else k
            b = ks[j + 1] if j + 1 < len(ks) else e
            dur = fr(b - a)
            if dur <= 0: continue
            seg = dict(from_=t, dur=dur, kind="clip", id="rise", visual=(dict(type="video", src="_local/risev/RISE_full.mp4", start=a) if RISE_V else dict(type="image", src=f"_local/rise/frames-scene/{RISE_F[k]}")),
                       subs=[dict(x, t0=x["t0"] - (a - s), t1=x["t1"] - (a - s)) for x in subs if x["t1"] > a - s and x["t0"] < b - s],
                       clipAudio=dict(src="_local/rise/audio.mp3", start=a, vol=1.0))
            if j == 0 and it["tag"]: seg["tag"] = dict(name=it["tag"][0], detail=it["tag"][1])
            segs.append(seg); music_on.append((t, dur, False)); t += dur
    elif it["kind"] == "fclip":
        for j, (a, b) in enumerate(it["pieces"]):
            dur = fr(b - a); v = F(a)
            seg = dict(from_=t, dur=dur, kind="clip", id="f26", visual=v, clipAudio=dict(src=v["src"], start=v["start"], vol=0.9))
            if j == 0 and it["tag"]: seg["tag"] = dict(name=it["tag"][0], detail=it["tag"][1])
            segs.append(seg); music_on.append((t, dur, False)); t += dur

# music: ay's own Suno tracks as scratch, one bed per stretch where music is on, the track keeps its place across gaps
TRACKS = ["_local/music/Late_Night_Groove.mp3", "_local/music/Buant_Groove.mp3"]
music, run, pos, tr = [], None, 0.0, 0
chap_starts = [s["from_"] for s in segs if s["kind"] == "card"]
for (a, d, on) in music_on + [(t, 0, False)]:
    if a in chap_starts and run:  # new chapter: close the bed, switch track
        music.append(dict(from_=run[0], dur=a - run[0], src=TRACKS[tr % 2], vol=0.10, start=run[1])); pos = 0.0; tr += 1; run = None
    if a in chap_starts: pos = 0.0
    if on and run is None: run = (a, pos)
    if not on and run:
        music.append(dict(from_=run[0], dur=a - run[0], src=TRACKS[tr % 2], vol=0.10, start=run[1])); pos = run[1] + (a - run[0]) / FPS; run = None
for m in music:  # chapter cards carry the music alone, louder
    for s in segs:
        if s["kind"] == "card" and m["from_"] == s["from_"]:
            pass
out = dict(total=t, segs=[dict({("from" if k == "from_" else k): v for k, v in s.items()}) for s in segs],
           music=[dict({("from" if k == "from_" else k): v for k, v in m.items()}) for m in music if m["dur"] > 0])
json.dump(out, open(os.path.join(VID, "src/psych/timeline.json"), "w"), indent=0)
srcs = set(re.findall(r'"(?:src|vo)": "(_local/[^"]+)"', json.dumps(out)))
missing = link_media(srcs)
print("MISSING:", missing)
print(f"{len(segs)} shots, {t / FPS / 60:.2f} min, music beds {len(out['music'])}")
