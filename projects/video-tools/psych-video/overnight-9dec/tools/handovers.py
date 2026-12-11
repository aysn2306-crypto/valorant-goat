"""Clip-to-voice handover check on a rendered draft (overnight 9 Dec), against SOUND-TRANSITIONS.md (25 reference
handovers: clips within about +-5 LU of the narrator; 0.15-0.5 s from the clip's last sound to the first word).
Usage: python3 handovers.py <render.mp4> <timeline.json>
Level = RMS dB of the mix (A-weighting not applied; differences approximate LU). Clip level = loudest 70% of 100 ms
blocks inside the clip; narration level = the same over the 4 s of talk on each side."""
import json, subprocess, sys, numpy as np
mp4, tl = sys.argv[1:3]; fps = 30; SR = 16000
T = json.load(open(tl))
raw = subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-i", mp4, "-vn", "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
                     capture_output=True, check=True).stdout
x = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
blk = SR // 10; nb = len(x) // blk
db = 20 * np.log10(np.sqrt((x[:nb * blk].reshape(nb, blk) ** 2).mean(1)) + 1e-9)
def lvl(a, b):
    v = db[max(int(a * 10), 0):max(int(b * 10), 0)]
    v = v[v > -60]
    if len(v) == 0: return None
    return float(np.mean(np.sort(v)[int(len(v) * 0.3):]))
def ts(s): return f"{int(s//60)}:{s%60:04.1f}"
print("clip\tat\tclip_vs_voice_before\tclip_vs_voice_after\tverdict")
segs = T["segs"]
for i, s in enumerate(segs):
    if s["kind"] != "clip": continue
    a = s["from"] / fps; b = a + s["dur"] / fps
    c = lvl(a + 0.2, b - 0.2)
    before = lvl(a - 4, a - 0.1); after = lvl(b + 0.3, b + 4)
    d1 = None if (c is None or before is None) else c - before
    d2 = None if (c is None or after is None) else c - after
    bad = [d for d in (d1, d2) if d is not None and abs(d) > 5]
    f = lambda d: "n/a" if d is None else f"{d:+.1f}"
    print(f'{s["id"]}\t{ts(a)}\t{f(d1)}\t{f(d2)}\t' + ("CHECK: jump over 5 dB" if bad else "ok"))
