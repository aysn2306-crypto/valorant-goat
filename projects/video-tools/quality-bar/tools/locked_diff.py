#!/usr/bin/env python3
"""Locked-scene check (ay 4 Dec 11:48-11:54: nothing ay didn't flag may change between drafts).

For every scene of the new timeline:
  * same line id + same visual/tag/subs/length as in the last draft  -> LOCKED: its frames must match the last render
  * anything else                                                   -> CHANGED: its line id must be in --allowed
A locked scene whose frames differ, or a changed scene that is not allowed, is a FAIL (exit 1).

usage: locked_diff.py --new-timeline T93.json --new-render R93.mp4 --old-timeline T92.json --old-render R92.mp4
                      --allowed 20b,17a,... --out report.md
Frames are compared at 3 points per scene (start+3, middle, end-3) on 320 px greyscale; a mean absolute difference over
6 (of 255), at the best of 5 neighbouring old frames, counts as different (half-size h264 re-encodes of the same picture measure about 0-2)."""
import argparse, json, subprocess, sys
import numpy as np

FPS = 30


def segs(path):
    out, seen = [], {}
    for s in json.load(open(path))["segs"]:
        k = s["id"]; n = seen.get(k, 0); seen[k] = n + 1
        sig = json.dumps({"v": s.get("visual"), "tag": s.get("tag"), "subs": s.get("subs"), "dur": s["dur"],
                          "fi": s.get("fadeIn"), "fo": s.get("fadeOut")}, sort_keys=True)
        out.append(dict(id=k, n=n, start=s["from"], dur=s["dur"], kind=s["kind"], sig=sig))
    return out


def frame(video, f):
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{f / FPS:.4f}", "-i", video, "-frames:v", "1", "-vf", "scale=320:180,format=gray",
           "-f", "rawvideo", "-"]
    b = subprocess.run(cmd, capture_output=True).stdout
    return np.frombuffer(b, np.uint8).astype(np.int16) if len(b) == 320 * 180 else None


def main():
    ap = argparse.ArgumentParser()
    for a in ["new-timeline", "new-render", "old-timeline", "old-render", "out"]: ap.add_argument("--" + a, required=True)
    ap.add_argument("--allowed", default="")
    ap.add_argument("--thresh", type=float, default=6.0)
    a = ap.parse_args()
    allowed = {x.strip() for x in a.allowed.split(",") if x.strip()}
    old = {(s["id"], s["n"]): s for s in segs(a.old_timeline)}
    rows, fails = [], 0
    for s in segs(a.new_timeline):
        o = old.get((s["id"], s["n"]))
        if o and o["sig"] == s["sig"]:
            diffs = []
            for off in (min(3, s["dur"] - 1), s["dur"] // 2, max(0, s["dur"] - 4)):
                x = frame(a.new_render, s["start"] + off)  # best match within +-2 frames: seeking a long h264 can land a frame off
                ys = [frame(a.old_render, o["start"] + off + d) for d in (0, -1, 1, -2, 2)]
                diffs.append(999.0 if x is None else min([float(np.abs(x - y).mean()) for y in ys if y is not None] or [999.0]))
            ok = max(diffs) <= a.thresh
            fails += not ok
            rows.append((s["id"], "LOCKED", "ok" if ok else "FAIL: frames differ", f"{s['start'] / FPS:.1f}", " ".join(f"{d:.1f}" for d in diffs)))
        else:
            ok = s["id"] in allowed
            fails += not ok
            rows.append((s["id"], "CHANGED", "allowed" if ok else "FAIL: not on the fix list", f"{s['start'] / FPS:.1f}", ""))
    with open(a.out, "w") as fh:
        fh.write(f"# Locked-scene check\n\nnew: {a.new_render}\nold: {a.old_render}\n\n**{fails} FAIL** of {len(rows)} scenes\n\n")
        fh.write("| line | scene | result | at (s) | frame diff |\n|---|---|---|---|---|\n")
        for r in rows: fh.write("| " + " | ".join(r) + " |\n")
    print(f"{fails} FAIL of {len(rows)} scenes -> {a.out}")
    for r in rows:
        if "FAIL" in r[2]: print("  ", r)
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
