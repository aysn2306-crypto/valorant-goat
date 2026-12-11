"""Rebuild a voiceover wav from pieces of the source and silences, and remap the word timings to match.
Usage: python3 vo_edit.py SRC.wav TIMING.json OUT.wav OUT.json PIECES.json
PIECES.json: list of [a, b] or [a, b, "line"] (source seconds; "line" moves those words to that line) or ["sil", seconds].
A word is kept if its start falls in a kept piece, otherwise dropped (printed)."""
import json, subprocess, sys
src, tj, out_wav, out_json, pj = sys.argv[1:6]
d = json.load(open(tj)); P = json.load(open(pj))
fc, lab, out, t = [], [], [], 0.0
for i, p in enumerate(P):
    if p[0] == "sil":
        fc.append(f"anullsrc=r=48000:cl=mono,atrim=0:{p[1]}[p{i}]"); t += p[1]
    else:
        a, b = p[0], p[1]; ln = p[2] if len(p) > 2 else None
        fc.append(f"[0]atrim={a}:{b},asetpts=N/SR/TB,afade=t=in:d=0.008,afade=t=out:st={b - a - 0.008}:d=0.008[p{i}]")
        out.append((a, b, t, ln)); t += b - a
    lab.append(f"[p{i}]")
fc.append("".join(lab) + f"concat=n={len(P)}:v=0:a=1")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-filter_complex", ";".join(fc), "-ac", "1", "-ar", "48000", "-c:a", "pcm_s16le", out_wav], check=True)
def mp(x, line=None):
    for a, b, t0, ln in out:
        if a <= x < b + 1e-6: return t0 + x - a, ln
    return None, None
L = {l["line"]: l for l in d["lines"]}
adds = {}
for l in d["lines"]:
    keep = []
    for w in l["words"]:
        s, ln = mp(w["start"])
        if s is None: print("dropped", l["line"], w["w"]); continue
        e, _ = mp(w.get("end", w["start"]))
        w2 = dict(w, start=round(s, 3), end=round(e if e is not None else s + 0.2, 3))
        (adds.setdefault(ln, []) if ln and ln != l["line"] else keep).append(w2)
    l["words"] = keep
for l in d["lines"]:
    l["words"] = sorted(l["words"] + adds.get(l["line"], []), key=lambda w: w["start"])
    if l["words"]: l["start"], l["end"] = l["words"][0]["start"], l["words"][-1]["end"]
    else:
        s, _ = mp(l["start"]); e, _ = mp(l["end"]); l["start"], l["end"] = round(s or 0, 3), round(e or s or 0, 3)
d["duration"] = round(t, 3); d.pop("master_flac", None)
json.dump(d, open(out_json, "w"), indent=1)
print("duration", round(t, 3))
