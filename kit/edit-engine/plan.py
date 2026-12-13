#!/usr/bin/env python3
"""plan.py: turn a cut list (cut.json) into src/timeline.json for the Edit composition, and copy the media it uses
into public/_local/.

    python3 plan.py cut.json [--engine DIR]

The cut list is the edit: a row of items in order. The planner times them (voice-over length drives a talk or graphic
item, source in/out points drive a clip), lays music beds, and writes one timeline that Remotion plays and
tools/scene_render.mjs renders a scene at a time. Change the cut list, run this again, then a dry run of
scene_render.mjs says which scenes changed.

cut.json
  roots   {"vo": "media/vo", "clips": "/mnt/project-files/<video>/footage", ...}  name -> folder (relative to cut.json
          or absolute). A media path in the cut list is "<root>/<file>", e.g. "clips/play1.mp4".
  breath  seconds of air after each voice line (default 0.25)
  music   {"tracks": ["music/bed_a.mp3", ...], "vol": 0.10, "duck": 0.35, "fadeAfterClip": 1.5}
  items   in order, each one of:
    {"kind": "talk", "id": "L1", "vo": "vo/L1.wav", "text": "the line as written", "shots": [{"visual": {...}, "weight": 2}, ...], "music": true}
        the voice plays over one or more shots, the line's length split by weight. Visual: video (b-roll), image, ...
    {"kind": "graphic", "id": "L2", "vo": "vo/L2.wav", "visual": {"type": "bars", ...}}
        a graphic drawn in Remotion (src/graphics), timed to the voice. Without "vo", give "dur" in seconds.
    {"kind": "clip", "id": "C1", "src": "clips/play1.mp4", "in": 12.0, "out": 18.5, "talking": false, "vol": 1.0,
     "tag": ["Name", "detail"], "subs": [{"t0": 0.2, "t1": 2.0, "text": "..."}], "tail": 0.15, "fadeOut": 0}
        footage with its own sound. talking=false (gameplay, casters): no music under it. talking=true (an
        interview, a stream): the bed stays and dips to "duck" (about -9 dB at 0.35).
    {"kind": "card", "id": "card1", "text": "CHAPTER\\nTWO", "dur": 2.5, "hold": false}
        a chapter card; the music runs alone and the next chapter starts the next track. hold=true is a graph's
        held last beat instead (music lifts, no track change).
  Optional per item: "music": false (no bed under it), "fadeIn"/"fadeOut" (seconds, picture and clip sound).
  "text" on a talk or graphic item: the line's words. plan.py writes them to lines.json ([{id, text}], one entry per
  scene of the line) for tools/script-screen-check (--lines lines.json --vo public/_local/vo) and line_sheets.py.
  lines   optional path to a lines.json from tools/scratch-vo (relative to cut.json): an item with no "text" takes the
          text of its id from it. A voice folder that holds SCRATCH-VOICE-NEVER-PUBLISH.txt marks the draft as a
          scratch-voice draft: the timeline gets "scratchVoice": true and qa_gate warns (never publish it).

Timeline format (kept from the psych planner so voice_gaps.py, footage_freeze.py and music_map.py read it):
  {fps, total, segs: [{from, dur, kind, id, vo, voDur, visual, subs, tag, clipAudio, fadeIn, fadeOut}],
   music: [{from, dur, src, vol, start, fadeIn, fadeOut}], ducks: [[from, dur]], swells: [[from, dur]], duckLevel}
Rules kept from earlier videos: footage never runs past its file end (the last frame is held as a still and
listed, because b-roll must not freeze); a clip's sound ends on a 0.15 s fade at the cut into the voice; a bed that
starts right after a clip comes back over 1.5 s; when a track runs out the bed carries on with the next track.
"""
import argparse, json, os, re, shutil, subprocess, sys

ap = argparse.ArgumentParser()
ap.add_argument("cut")
ap.add_argument("--engine", default=os.path.dirname(os.path.abspath(__file__)), help="the Remotion project (default: this folder)")
A = ap.parse_args()

CUT = json.load(open(A.cut))
BASE = os.path.dirname(os.path.abspath(A.cut))
ENG = A.engine
PUB = os.path.join(ENG, "public")
LOCAL = os.path.join(PUB, "_local")
FPS = int(CUT.get("fps", 30))
BREATH = float(CUT.get("breath", 0.25))
ROOTS = {k: (v if os.path.isabs(v) else os.path.join(BASE, v)) for k, v in CUT.get("roots", {}).items()}
MUS = CUT.get("music", {})
LTEXT = {}
if CUT.get("lines"):
    lp = CUT["lines"] if os.path.isabs(CUT["lines"]) else os.path.join(BASE, CUT["lines"])
    for e in json.load(open(lp)): LTEXT.setdefault(str(e.get("line") or e["id"]), e.get("text", ""))
    for it in CUT["items"]:
        if it.get("kind") in ("talk", "graphic") and not it.get("text") and LTEXT.get(str(it.get("id"))): it["text"] = LTEXT[str(it["id"])]


def fr(s): return int(round(s * FPS))


def real(p):
    """'clips/a.mp4' -> the file on disk"""
    k, rest = p.split("/", 1)
    if k not in ROOTS: sys.exit(f"no root named '{k}' for {p} (add it to roots in the cut list)")
    return os.path.join(ROOTS[k], rest)


def loc(p): return "_local/" + p


_LEN = {}


def media_len(p):
    if p not in _LEN:
        f = real(p)
        if not os.path.exists(f): sys.exit("missing media: " + f)
        o = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout.strip()
        if not o: sys.exit("ffprobe could not read " + f)
        _LEN[p] = float(o)
    return _LEN[p]


def vo_path(it):
    if it.get("vo"): return it["vo"]
    for ext in (".wav", ".mp3", ".flac", ".m4a"):
        p = f"vo/{it['id']}{ext}"
        if "vo" in ROOTS and os.path.exists(real(p)): return p
    return None


FROZEN, USED = [], set()


def last_frame(p):
    """the last frame of a file as a still in public/_local/freeze (made once; delete it to refresh)"""
    name = re.sub(r"\W", "_", p) + ".png"
    dst = os.path.join(LOCAL, "freeze", name)
    if not os.path.exists(dst):
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-sseof", "-0.2", "-i", real(p), "-frames:v", "1", "-update", "1", dst], check=True)
    return "_local/freeze/" + name


def place_visual(v):
    """media paths in a visual (and its bg) -> _local paths; returns a copy"""
    v = dict(v)
    if "src" in v: USED.add(v["src"]); v["src"] = loc(v["src"])
    if isinstance(v.get("bg"), dict): v["bg"] = place_visual(v["bg"])
    return v


segs, music_on, t = [], [], 0
LINES, NOTEXT = [], []
for it in CUT["items"]:
    k = it["kind"]
    if k in ("talk", "graphic"):
        vp = vo_path(it)
        vlen = media_len(vp) if vp else None
        d = (vlen + BREATH) if vlen is not None else float(it["dur"])
        if "dur" in it and vlen is not None: d = max(d, float(it["dur"]))
        shots = it.get("shots") or [{"visual": it["visual"], "weight": 1}]
        wsum = sum(s.get("weight", 1) for s in shots)
        total_f, done, first = fr(d), 0, True
        for j, sh in enumerate(shots):
            dur = total_f - done if j == len(shots) - 1 else fr(d * sh.get("weight", 1) / wsum)
            done += dur
            v = dict(sh["visual"])
            hold = 0
            if v["type"] in ("video", "graphic"):  # never run past the end of a file: hold its last frame instead
                avail = fr((media_len(v["src"]) - v.get("start", 0)) / v.get("rate", 1)) - 2
                if dur > avail > 0:
                    hold = dur - avail
                    if v["type"] == "video": FROZEN.append(f"{it['id']}: {v['src']} runs out {hold / FPS:.1f} s early")
            seg = dict(from_=t, dur=dur - hold, kind=k, id=it["id"] if len(shots) == 1 else f"{it['id']}.{j + 1}", visual=place_visual(v))
            if sh.get("tag") or (first and it.get("tag")):
                tg = sh.get("tag") or it["tag"]; seg["tag"] = dict(name=tg[0], detail=tg[1], **({"top": tg[2]} if len(tg) > 2 else {}))
            if sh.get("subs"): seg["subs"] = sh["subs"]
            if first and vp:
                USED.add(vp); seg["vo"] = loc(vp); seg["voDur"] = int(-(-vlen * FPS // 1)) + 2
            if first and it.get("fadeIn"): seg["fadeIn"] = fr(it["fadeIn"])
            first = False
            segs.append(seg); music_on.append((t, dur - hold, it.get("music", True))); t += dur - hold
            if hold:
                segs.append(dict(from_=t, dur=hold, kind=k, id=seg["id"] + "-hold", visual=dict(type="image", src=last_frame(v["src"]))))
                music_on.append((t, hold, it.get("music", True))); t += hold
        if it.get("fadeOut"): segs[-1]["fadeOut"] = fr(it["fadeOut"])
        if vp:
            if not it.get("text"): NOTEXT.append(it["id"])
            LINES.extend(dict(id=x["id"], line=it["id"], text=it.get("text", "")) for x in segs if x["id"] == it["id"] or x["id"].startswith(it["id"] + "."))
    elif k == "clip":
        a, b = float(it["in"]), float(it["out"])
        if b > media_len(it["src"]) + 0.01: sys.exit(f"clip {it['id']}: out {b} is past the end of {it['src']} ({media_len(it['src']):.2f} s)")
        dur = fr(b - a)
        v = place_visual(dict(type="video", src=it["src"], start=a, **({"rate": it["rate"]} if it.get("rate") else {})))
        seg = dict(from_=t, dur=dur, kind="clip", id=it["id"], visual=v, clipAudio=dict(src=v["src"], start=a, vol=float(it.get("vol", 1.0))))
        if it.get("tag"): seg["tag"] = dict(name=it["tag"][0], detail=it["tag"][1])
        if it.get("subs"): seg["subs"] = it["subs"]
        if it.get("fadeIn"): seg["fadeIn"] = fr(it["fadeIn"])
        if it.get("fadeOut"): seg["fadeOut"] = fr(it["fadeOut"])
        if it.get("tail"): seg["clipAudio"]["tail"] = fr(it["tail"])
        if it.get("adur"): seg["clipAudio"]["aDur"] = fr(it["adur"])  # sound ends before the picture (no next word in the tail)
        talking = bool(it.get("talking", False))
        segs.append(seg); music_on.append((t, dur, talking and it.get("music", True))); t += dur
    elif k == "card":
        dur = fr(float(it.get("dur", 2.5)))
        vis = dict(type="chapter", text=it["text"]) if "text" in it else place_visual(it["visual"])
        if isinstance(it.get("bg"), dict): vis["bg"] = place_visual(it["bg"])
        seg = dict(from_=t, dur=dur, kind="card", id=it.get("id", "card"), visual=vis)
        if it.get("fadeOut"): seg["fadeOut"] = fr(it["fadeOut"])
        if it.get("hold"): seg["hold"] = True
        segs.append(seg); music_on.append((t, dur, it.get("music", True))); t += dur
    else:
        sys.exit("unknown kind " + k)

# a clip's sound ends on a 0.15 s fade at the cut into anything that is not another clip
for i, s in enumerate(segs):
    if s.get("clipAudio") and (i + 1 == len(segs) or segs[i + 1]["kind"] != "clip"): s["clipAudio"].setdefault("tail", fr(0.15))

# ---- music beds: one bed per run of music-on segments; a chapter card starts the next track from its top;
# within a chapter the track keeps its place across clips (it picks up where it stopped)
tracks = MUS.get("tracks", [])
VOL = float(MUS.get("vol", 0.10))
FI_CLIP = fr(float(MUS.get("fadeAfterClip", 1.5)))
music = []
if tracks:
    for tk in tracks: USED.add(tk)
    TLEN = {tk: media_len(tk) - 0.5 for tk in tracks}
    chap = {s["from_"] for s in segs if s["kind"] == "card" and not s.get("hold")}
    clip_ends = {s["from_"] + s["dur"] for s in segs if s["kind"] == "clip"}
    tr, pos, run = 0, 0.0, None
    beds = []
    for a, d, on in music_on + [(t, 0, False)]:
        if a in chap:
            if run: beds.append((run[0], a - run[0], tr, run[1])); run = None
            if beds or a > 0: tr += 1
            pos = 0.0
        if on and run is None: run = (a, pos)
        if (not on) and run:
            beds.append((run[0], a - run[0], tr, run[1])); pos = run[1] + (a - run[0]) / FPS; run = None
    # a bed that runs past its track's end carries on with the next track from its top: 1.5 s crossfade
    for f0, dur, ti, start in beds:
        P0, P1, base, k = start, start + dur / FPS, 0.0, 0
        while base < P1:
            tk = tracks[(ti + k) % len(tracks)]; ln = TLEN[tk]
            a, b = max(P0, base), min(P1, base + ln)
            if b > a:
                m = dict(from_=f0 + fr(a - P0), dur=fr(b - a), src=loc(tk), vol=VOL, start=round(a - base, 3))
                if a > P0: m["fadeIn"] = 45
                if b < P1: m["dur"] += 45; m["fadeOut"] = 45
                if m["from_"] in clip_ends and m.get("fadeIn", 15) < FI_CLIP: m["fadeIn"] = FI_CLIP
                music.append(m)
            base += ln; k += 1
            if k > 50: break
    music = [m for m in music if m["dur"] > 0]
    for m in music: m["dur"] = min(m["dur"], t - m["from_"])

SCRATCH = sorted({os.path.dirname(real(p)) for p in USED if p.startswith("vo/") and os.path.exists(os.path.join(os.path.dirname(real(p)), "SCRATCH-VOICE-NEVER-PUBLISH.txt"))})
out = dict(fps=FPS, total=t, segs=[{("from" if k == "from_" else k): v for k, v in s.items()} for s in segs],
           music=[{("from" if k == "from_" else k): v for k, v in m.items()} for m in music],
           ducks=[[s["from_"], s["dur"]] for s, (_, _, on) in zip(segs, music_on) if on and s["kind"] == "clip"],
           swells=[[s["from_"], s["dur"]] for s, (_, _, on) in zip(segs, music_on) if on and s["kind"] == "card" and s.get("hold")],
           duckLevel=float(MUS.get("duck", 0.35)))
if SCRATCH: out["scratchVoice"] = True
os.makedirs(os.path.join(ENG, "src"), exist_ok=True)
json.dump(out, open(os.path.join(ENG, "src", "timeline.json"), "w"), indent=1)
json.dump(LINES, open(os.path.join(ENG, "lines.json"), "w"), indent=1)  # for script-screen-check and line_sheets.py

# ---- copy the media the cut uses into public/_local (copies, not links: the Remotion server 404s on symlinks);
# files the cut no longer uses are removed, freeze stills are kept
need = {loc(p) for p in USED}
have = set()
if os.path.isdir(LOCAL):
    for r, _, fs in os.walk(LOCAL):
        for f in fs: have.add(os.path.relpath(os.path.join(r, f), PUB).replace(os.sep, "/"))
for h in have - need:
    if not h.startswith("_local/freeze/"): os.remove(os.path.join(PUB, h))
missing = []
for p in sorted(USED):
    src, dst = real(p), os.path.join(PUB, loc(p))
    if not os.path.exists(src): missing.append(src); continue
    if os.path.islink(dst): os.remove(dst)
    if os.path.exists(dst) and os.path.getsize(dst) == os.path.getsize(src) and os.path.getmtime(dst) >= os.path.getmtime(src): continue
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copyfile(src, dst)

kinds = {}
for s in segs: kinds[s["kind"]] = kinds.get(s["kind"], 0) + 1
print(f"{len(segs)} scenes ({', '.join(f'{v} {k}' for k, v in sorted(kinds.items()))}), {t} frames = {t / FPS:.2f} s, "
      f"{len(out['music'])} music bed(s), {len(out['ducks'])} duck(s)")
print(f"lines.json: {len(LINES)} entries" + (f"; NO TEXT for {', '.join(NOTEXT)} (add \"text\" to those items: script-screen-check needs it)" if NOTEXT else ""))
if SCRATCH: print("SCRATCH VOICE (Piper or espeak, from tools/scratch-vo): this draft is for picture work only, never publish it; ay records the real voice")
print("MISSING MEDIA:", missing or "none")
print("FOOTAGE THAT WOULD FREEZE (held on its last frame):", FROZEN or "none")
sys.exit(1 if missing else 0)
