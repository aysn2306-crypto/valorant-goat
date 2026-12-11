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
_VOENV = os.environ.get("PSYCH_VO", "draft-v5/vo")
VOPATH = _VOENV if _VOENV.startswith("/") else PV + "/" + _VOENV  # draft 12: an absolute voice folder is allowed
LINKS = {"vo": VOPATH, "p12": PV + "/draft-v9/clips12", "p9v14": "/home/user/work/p9d/V14", "f26": PV + "/footage/proxy/F26", "lg": LG + "/footage", "g1": PV + "/graphics-v1/clips",
         "g2": PV + "/graphics-v2/clips", "g3": PV + "/graphics-v3/clips", "rise": PV + "/refs/drx-the-rise", "risev": PV + "/footage/proxy/RISE", "ren": PV + "/footage/plan12/renekton/cuts", "refs": PV + "/refs",
         "music": LG + "/music/suno", "champ": PV + "/assets/champions", "freeze": os.path.join(VID, "out", "freeze"), "fp": PV + "/footage/proxy", "x6": PV + "/draft6-extras", "x8": PV + "/draft8-extras", "p9": PV + "/draft-v9/clips", "chess": PV + "/chess-anim", "lab": PV + "/graph-lab/clips", "p9f": PV + "/footage/plan9", "p92": PV + "/draft-v9/clips92", "c92": PV + "/draft-v9/cards92", "p93": PV + "/draft-v9/clips93", "p94": PV + "/draft-v9/clips94", "p95": PV + "/draft-v9/clips95", "p96": PV + "/draft-v9/clips96", "p97": PV + "/draft-v9/clips97", "p97f": PV + "/footage/plan97", "p98": PV + "/draft-v9/clips98", "p98f": PV + "/footage/plan98", "p99f": PV + "/footage/plan99", "p9d": "/home/user/work/p9d"}  # 9.2: new graphics and HD photos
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
        _o = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", os.path.join(LINKS[k], rest)], capture_output=True, text=True).stdout
        if not _o.strip(): raise SystemExit("no file: " + os.path.join(LINKS[k], rest))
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



VO = {r["id"]: float(r["seconds"]) for r in csv.DictReader(open(VOPATH + "/timing.csv"))}

# ------------------------------------------------------------------ shot helpers
F26 = sorted(int(f.split("_")[1].split(".")[0]) for f in os.listdir(PV + "/footage/proxy/F26") if f.endswith(".mp4")) if os.path.isdir(PV + "/footage/proxy/F26") else []  # 9.8: F26 proxies gone from the shared folder; no 9.8 shot uses them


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


def FP(key, t, rate=1.0, dim=0):
    """any footage proxy: FP("KPOV", 300) or FP("LRV", "38:10"); file = the proxy whose start is at or before t"""
    t = ts(t) if isinstance(t, str) else t
    fs = sorted((int(f.rsplit("_", 1)[1].split(".")[0]) if f.rsplit("_", 1)[1].split(".")[0].isdigit() else 0, f) for f in os.listdir(f"{PV}/footage/proxy/{key}") if f.endswith(".mp4"))
    st, f = max(x for x in fs if x[0] <= t)
    return dict(type="video", src=f"_local/fp/{key}/{f}", start=t - st, rate=rate, dim=dim)


MISSING_ASSETS = []


def PAGE(name, fallback):
    """a real source page (screenshot or scroll video) from the PC's draft6 batch; until it lands, the fallback is used and listed"""
    for ext, typ in ((".mp4", "video"), (".png", "image"), (".jpg", "image")):
        if os.path.exists(f"{PV}/draft6-extras/pages/{name}{ext}"):
            return dict(type=typ, src=f"_local/x6/pages/{name}{ext}", **({"start": 0} if typ == "video" else {}))
    MISSING_ASSETS.append("page " + name); return fallback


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


def kclip(src, pieces, bg=None, tag=None):
    """stream clip. bg=None: the stream video itself (K1-K3 proxies, the uploader's English subs are burned in, so no
    subs of ours on top); otherwise our subtitles over official footage"""
    SEQ.append(dict(kind="clip", id="clip", src=src, pieces=pieces, bg=bg, tag=tag, music=False))


def rclip(s, e, tag=None, fade=0):
    """fade: seconds of picture and sound fade-in (ay 2 Dec: no hard cut into the win)"""
    SEQ.append(dict(kind="rise", id="clip", s=ts(s), e=ts(e), tag=tag, music=False, fade=fade))


SPEECH = {}
def speech_end(key, e):
    """never cut inside speech (ay 2 Dec): if e falls inside a detected speech segment, move it to that segment's end.
    Segments come from tools/speech_times.py (Silero VAD) in transcripts/words/<key>-speech-fine.json or -speech.json."""
    if key not in SPEECH:
        import json as _j
        for nm in (f"{key}-speech-fine.json", f"{key}-speech.json"):
            fp = f"{PV}/transcripts/words/{nm}"
            if os.path.exists(fp): SPEECH[key] = _j.load(open(fp)); break
        else: SPEECH[key] = []
    for a, b in SPEECH[key]:
        if a < e < b: return b + 0.12
    return e


def pclip(v, dur, tag=None, vol=1.0):
    """a plan 9 download played with its own sound (v: a visual dict whose src carries audio)"""
    SEQ.append(dict(kind="pclip", id="clip", v=v, dur=dur, tag=tag, vol=vol, music=False))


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


SEQ_FILE = os.environ.get("PSYCH_SEQ", os.path.join(os.path.dirname(os.path.abspath(__file__)), "seq_draft6.py"))
exec(open(SEQ_FILE).read())

# ------------------------------------------------------------------ to frames
segs, music_on, t = [], [], 0
FROZEN = []  # b-roll must never freeze (ay 2 Dec): any entry here gets a second shot in the sequence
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
                if dur > avail > 0:
                    hold = dur - avail
                    if v["type"] == "video": FROZEN.append(f"{it['id']}: {v['src']} runs out {hold / FPS:.1f}s early")
            quote = v.pop("quote", None)
            tag = v.pop("tag", None)  # a name tag on a shot of someone else's video (credit, Jxmy style)
            seg = dict(from_=t, dur=dur - hold, kind="talk", id=it["id"], visual=v)
            if tag: seg["tag"] = dict(name=tag[0], detail=tag[1], **({"top": tag[2]} if len(tag) > 2 else {}))
            # quote: a player's own words as a subtitle over footage of him (ay 2 Dec: quotes the YouTube way, not article pages)
            if quote:  # one string, or a list shown one after another (two lines max each)
                qs = quote if isinstance(quote, list) else [quote]; L = (dur - hold) / FPS - 0.3
                seg["subs"] = [dict(t0=0.3 + L * k / len(qs), t1=0.3 + L * (k + 1) / len(qs), text=q) for k, q in enumerate(qs)]
            if first and it.get("newtrack"): seg["newtrack"] = True  # 9.2 (ay F3): the music changes here
            if first: seg["vo"] = f"_local/vo/{it['id']}.mp3"; seg["voDur"] = fr(d) + 15; first = False  # the voice plays over every shot of its line
            segs.append(seg); music_on.append((t, dur - hold, it["music"])); t += dur - hold
            if hold:
                segs.append(dict(from_=t, dur=hold, kind="talk", id=it["id"] + "-hold", visual=dict(type="image", src=last_frame(v["src"]))))
                music_on.append((t, hold, it["music"])); t += hold
    elif it["kind"] == "card":
        dur = fr(it["dur"]); segs.append(dict(from_=t, dur=dur, kind="card", id="card", visual=it["shots"][0][0])); music_on.append((t, dur, it.get("music", True))); t += dur
        if it.get("fadeOut"): segs[-1]["fadeOut"] = fr(it["fadeOut"])  # 9.8 P34: cinematic fade on a held frame
        if it.get("hold"): segs[-1]["hold"] = True  # 9.9 V26: a graph's 1 s hold, not a chapter card (music runs on)
    elif it["kind"] == "clip":
        for j, (a, b) in enumerate(it["pieces"]):
            b = speech_end(it["src"], b)  # never end a piece mid-word (VAD)
            dur = fr(b - a)
            if it["bg"] is None:
                v = FP(it["src"], a)
                seg = dict(from_=t, dur=dur, kind="clip", id=it["src"], visual=v, clipAudio=dict(src=v["src"], start=v["start"], vol=1.0))
            else:
                bg = dict(it["bg"]); bg["start"] = bg.get("start", 0) + sum(y - x for x, y in it["pieces"][:j])
                seg = dict(from_=t, dur=dur, kind="clip", id=it["src"], visual=bg, subs=subs_k(it["src"], a, b), clipAudio=dict(src=K_AUDIO[it["src"]], start=a, vol=1.0))
            if j == 0 and it["tag"]: seg["tag"] = dict(name=it["tag"][0], detail=it["tag"][1])
            if j == len(it["pieces"]) - 1 and it.get("fadeOut"): seg["fadeOut"] = fr(it["fadeOut"])
            if j == 0 and it.get("vol") is not None and "clipAudio" in seg: seg["clipAudio"]["vol"] = it["vol"]
            if j == len(it["pieces"]) - 1 and it.get("tail") and "clipAudio" in seg: seg["clipAudio"]["tail"] = fr(it["tail"])
            segs.append(seg); music_on.append((t, dur, bool(it.get("bed")))); t += dur
    elif it["kind"] == "pclip":
        v = it["v"]; dur = fr(it["dur"])
        seg = dict(from_=t, dur=dur, kind="clip", id="pclip", visual=v, clipAudio=dict(src=v["src"], start=v["start"], vol=it["vol"]))
        if it["tag"]: seg["tag"] = dict(name=it["tag"][0], detail=it["tag"][1])
        if it.get("subs"): seg["subs"] = it["subs"]  # 9.4: subtitles on a pclip (Chovy's Korean interview)
        if it.get("tail"): seg["clipAudio"]["tail"] = fr(it["tail"])
        if it.get("adur"): seg["clipAudio"]["aDur"] = fr(it["adur"])  # d12.1: sound ends before the picture (no next-word start in the tail)
        segs.append(seg); music_on.append((t, dur, bool(it.get("bed")))); t += dur
    elif it["kind"] == "rise":
        s, e = it["s"], it["e"]
        # never cut a speaker mid-sentence (ay 2 Dec): run on to just before the next caption, unless that's far away
        e = speech_end("RISE", e)  # end only where the speaker stops (VAD), never run into the next speaker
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
            if j == 0 and it.get("fade"): seg["fadeIn"] = fr(it["fade"])
            if j == len(ks) - 1 and it.get("fadeOut"): seg["fadeOut"] = fr(it["fadeOut"])  # 9.8 P34: cinematic fade out
            if j == len(ks) - 1 and it.get("tail"): seg["clipAudio"]["tail"] = fr(it["tail"])
            if it.get("vol") is not None: seg["clipAudio"]["vol"] = it["vol"]
            if j == len(ks) - 1 and it.get("lastvol") is not None: seg["clipAudio"]["vol"] = it["lastvol"]  # d12.1: one quiet speaker in the last piece
            segs.append(seg); music_on.append((t, dur, False)); t += dur
    elif it["kind"] == "fclip":
        for j, (a, b) in enumerate(it["pieces"]):
            dur = fr(b - a); v = F(a)
            seg = dict(from_=t, dur=dur, kind="clip", id="f26", visual=v, clipAudio=dict(src=v["src"], start=v["start"], vol=0.9))
            if j == 0 and it["tag"]: seg["tag"] = dict(name=it["tag"][0], detail=it["tag"][1])
            segs.append(seg); music_on.append((t, dur, False)); t += dur

# 9.9 (sound thread, SOUND-TRANSITIONS.md rule 3): every clip's sound ends on a 0.15 s fade at the cut into ay's voice,
# audio only (the picture cut stays); a clip item can ask for a longer tail ("tail" seconds)
for k, sg in enumerate(segs):
    if sg.get("clipAudio") and (k + 1 == len(segs) or segs[k + 1]["kind"] != "clip"): sg["clipAudio"].setdefault("tail", fr(0.15))
# music: ay's own Suno tracks as scratch, one bed per stretch where music is on, the track keeps its place across gaps
TRACKS = ["_local/music/Late_Night_Groove.mp3", "_local/music/Buant_Groove.mp3"]
music, run, pos, tr = [], None, 0.0, 0
XFADE = os.environ.get("PSYCH_XFADE") == "1"  # draft 10 (ay 9 Dec AA12/AA14): music only changes on a real song switch (newtrack), as a 1.5 s crossfade
chap_starts = [s["from_"] for s in segs if (not XFADE and s["kind"] == "card" and not s.get("hold")) or s.get("newtrack")]
for (a, d, on) in music_on + [(t, 0, False)]:
    if a in chap_starts and run:  # new chapter: close the bed, switch track
        _xm = dict(from_=run[0], dur=a - run[0], src=TRACKS[tr % 2], vol=0.10, start=run[1])
        if XFADE: _xm["dur"] += 45; _xm["fadeOut"] = 45; _xm["xf"] = True
        music.append(_xm); pos = 0.0; tr += 1; run = None
        if XFADE and on: run = (a, 0.0); _xin = True
    if a in chap_starts: pos = 0.0
    if on and run is None: run = (a, pos)
    if not on and run:
        music.append(dict(from_=run[0], dur=a - run[0], src=TRACKS[tr % 2], vol=0.10, start=run[1])); pos = run[1] + (a - run[0]) / FPS; run = None
# overnight 7-8 Dec: a chapter's beds run on past the end of the Suno file (9.9/9.9R had ~9 min of silent bed: Buant_Groove
# is 165 s). When a track runs out, the bed carries on with the other track from its start, with a 1.5 s fade in.
import subprocess as _sp
_TL = {tk: float(_sp.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", os.path.join(LINKS["music"], tk.split("/")[-1])], capture_output=True, text=True).stdout) - 0.5 for tk in TRACKS}
# d12.1 (overnight 11 Dec): the Suno files end on a quiet fade (Buant falls from -12 to -50 dB over 160-163.5 s, Late Night
# from -16 to -47 dB over 189-193.5 s; 0.5 s RMS), so a bed that ran to the file end dipped for 3-5 s (draft 12: 6:05-6:10,
# 11:45-11:52, 16:28-16:32, 3:09-3:16; ay flagged music cut-outs at 6:14 and 8:29 on 9 Dec). With s12 a bed rolls at the
# song's musical end, as a 1.5 s crossfade (old track runs 1.5 s on, fading, while the next fades in): no dip, no gap.
# Buant rolls at 159.0, not 160.0, so Late Night's own quiet beat at 6.0 s doesn't land in the 0.7 s hold at 16:33.6.
_MEND = "s12" in set(os.environ.get("PSYCH_VAR", "").split(","))
if _MEND:
    _TL.update({tk: {"Buant_Groove.mp3": 159.0, "Late_Night_Groove.mp3": 189.0}[tk.split("/")[-1]] for tk in TRACKS})
_m2, _first = [], None
for m in music:
    if m["start"] == 0.0:  # a chapter (re)starts its first track at 0, on the other track than the last chapter's
        _first = m["src"] if _first is None else TRACKS[1 - TRACKS.index(_first)]
    P0, P1 = m["start"], m["start"] + m["dur"] / FPS
    cyc, k, base = [_first, TRACKS[1 - TRACKS.index(_first)]], 0, 0.0
    f0 = m["from_"]
    while base < P1:
        tk = cyc[k % 2]; ln = _TL[tk]; a, b = max(P0, base), min(P1, base + ln)
        if b > a:
            fr0 = f0 + fr(a - P0); fr1 = f0 + fr(b - P0)
            nm = dict(m, from_=fr0, dur=fr1 - fr0, src=tk, start=a - base)
            if a > P0: nm["fadeIn"] = 45
            if b < P1: nm["fadeOut"] = 30
            if b < P1 and _MEND: nm["dur"] += 45; nm["fadeOut"] = 45; nm["xr"] = True
            _m2.append(nm)
        base += ln; k += 1
music = [x for x in _m2 if x["dur"] > 0 and not (x.get("fadeIn") == 45 and x["dur"] < 60)]  # no 1-2 s scraps of the next track before a chapter change
# 9.9 (ay 6 Dec 16:17, sound transitions): a bed that starts straight after a clip (knight, casters, footage with its own
# sound) fades in slowly under the voice instead of jumping to full level; SOUND_FI frames (default 45 = 1.5 s)
_FI = int(os.environ.get("SOUND_FI", "45"))
_clip_ends = {s["from_"] + s["dur"] for s in segs if s["kind"] not in ("talk", "card")}
for m in music:
    if _FI != 15 and m["from_"] in _clip_ends: m["fadeIn"] = _FI
if XFADE:
    for m in music:
        if m["from_"] in chap_starts and m["start"] == 0.0: m["fadeIn"] = 45
        if m["from_"] + m["dur"] > t: m["dur"] = t - m["from_"]
for m in music:  # chapter cards carry the music alone, louder
    for s in segs:
        if s["kind"] == "card" and m["from_"] == s["from_"]:
            pass
out = dict(total=t, segs=[dict({("from" if k == "from_" else k): v for k, v in s.items()}) for s in segs],
           music=[dict({("from" if k == "from_" else k): v for k, v in m.items()}) for m in music if m["dur"] > 0])
# final (ay 7 Dec, W5): music under a talking clip (player, casters) is ducked about 9 dB with 0.5 s ramps (PsychDraft duck())
assert len(segs) == len(music_on)
out["ducks"] = [[s["from_"], s["dur"]] for s, (_, _, on) in zip(segs, music_on) if on and s["kind"] == "clip" and s.get("clipAudio")]
# overnight 7-8 Dec: in a 1 s graph hold (no voice, the graph finishing) the music lifts about 5 dB, so it isn't dead air
out["swells"] = [[s["from_"], s["dur"]] for s, (_, _, on) in zip(segs, music_on) if on and s["kind"] == "card" and s.get("hold") and s["visual"].get("type") != "outro"]
json.dump(out, open(os.path.join(VID, "src/psych/timeline.json"), "w"), indent=0)
srcs = set(re.findall(r'"(?:src|vo)": "(_local/[^"]+)"', json.dumps(out)))
missing = link_media(srcs)
print("MISSING:", missing)
print("STILL TO COME:", MISSING_ASSETS)
print("B-ROLL THAT WOULD FREEZE:", FROZEN)
print(f"{len(segs)} shots, {t / FPS / 60:.2f} min, music beds {len(out['music'])}")
