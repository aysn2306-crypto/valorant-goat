#!/usr/bin/env python3
"""Cut spans of a downloaded video into Astra-sized clips plus PROMPT.txt (references/astra-optional.md).

  python astra_clips.py <video.mp4> <job folder, e.g. %USERPROFILE%\\Documents\\astra-inbox\\xpetu-hexoptics> 2:10-3:05 6:40-7:20
         [--max 60] [--topic "League item build: Hexoptics C44 on Illaoi"]

Each span is split into clips of at most --max seconds (720p H.264 + AAC, re-encoded so every clip starts clean and
stays well under 50 MB). Writes clips.tsv (clip, source start, end) and PROMPT.txt for ay to paste. Low priority, no
windows.
"""
import argparse, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import ffmpeg, run, sec, label, low_priority

ap = argparse.ArgumentParser(); ap.add_argument("video"); ap.add_argument("job"); ap.add_argument("spans", nargs="+")
ap.add_argument("--max", type=float, default=60); ap.add_argument("--topic", default="")
a = ap.parse_args(); low_priority()
job = os.path.expandvars(os.path.expanduser(a.job)); os.makedirs(job, exist_ok=True)
rows, n = [], 0
for sp in a.spans:
    s0, s1 = [sec(x) for x in sp.split("-")]
    t = s0
    while t < s1 - 0.5:
        e = min(s1, t + a.max); n += 1
        name = f"clip{n:02d}_{label(t).replace(':', 'm')}s.mp4"
        r = run([ffmpeg(), "-nostdin", "-v", "error", "-y", "-ss", str(t), "-t", str(e - t), "-i", a.video,
                 "-vf", "scale=-2:'min(720,ih)'", "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
                 "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", os.path.join(job, name)])
        if r.returncode: sys.exit(f"ffmpeg failed on {name}")
        mb = os.path.getsize(os.path.join(job, name)) / 1e6
        rows.append((name, t, e, mb)); print(f"{name}  source {label(t)}-{label(e)}  {mb:.1f} MB" + ("  OVER 50 MB" if mb > 50 else ""))
        t = e
with open(os.path.join(job, "clips.tsv"), "w", encoding="utf-8") as f:
    f.write("clip\tsource_start_s\tsource_end_s\tMB\n")
    for c, s, e, mb in rows: f.write(f"{c}\t{s:.1f}\t{e:.1f}\t{mb:.1f}\n")
listing = "\n".join(f"- {c}: starts at {label(s)} in the original video" for c, s, e, mb in rows)
prompt = f"""Watch and listen to each attached clip{(' (' + a.topic + ')') if a.topic else ''}. For EACH clip, by file name, give
timestamped lists to the nearest 0.5 s (clip time):
1. SCREEN TEXT: every tooltip, stat panel, table, item/rune page, spec sheet or caption, copied word for word with
   every number, and when it is on screen.
2. WHAT IS SHOWN: what the picture shows while the speaker makes each point (item bought, fight, graph, test rig).
3. CLAIMS: each specific claim the speaker makes (numbers, items, products, comparisons, "this is wrong", conditions
   like "only in jungle"), in their words, with the time.
Do not guess: if you are not sure something is there or what a digit is, write "unsure".
Clips:
{listing}
"""
open(os.path.join(job, "PROMPT.txt"), "w", encoding="utf-8").write(prompt)
print(f"{len(rows)} clips + PROMPT.txt in {job}")
