"""sbs.py <our_clip.mp4|our_still.png> <t_s> <ref_frame.jpg> <out.jpg> "<label>" "<what the ref shows>"

Side-by-side ours | ref, built from the ORIGINAL reference frame file, never from an older
side-by-side (draft 12's sbs.py copied the right half of the old side-by-side, so nobody looked
at the reference again and a gameplay frame went through as the P1n "reference").

Refuses: a ref path that is itself a side-by-side, or one from our own renders/drafts.
Only when ay chose one of our own older looks on purpose (e.g. R3n/R5n "old look"), run with OWN_REF_OK=1.
"<what the ref shows>" is required: write what you SAW when you opened the ref frame
("line chart, 50 seasons, 4 arrow notes"). It is printed on the image so ay can check it.
After saving, OPEN the output with the Read tool and confirm both halves show what the label says.
"""
import sys, subprocess, os, tempfile
from PIL import Image, ImageDraw, ImageFont
if len(sys.argv) < 7:
    sys.exit(__doc__)
ours, t, ref, out, lab, seen = sys.argv[1], float(sys.argv[2]), sys.argv[3], sys.argv[4], sys.argv[5], sys.argv[6]
low = ref.lower()
bad = ["sidebyside", "-vs-ref", "_vs_ref", "draft-v", "render-cache", "vfinal", "lol-second-goat/video", "psych-video/draft"]
if any(b in low for b in bad) and os.environ.get("OWN_REF_OK") != "1":
    sys.exit(f"sbs: {ref} looks like a side-by-side or our own video. Use the pro creator's frame file (video-research/...).")
if len(seen.split()) < 3:
    sys.exit("sbs: say what the reference frame shows (3+ words) after opening it.")
if ours.lower().endswith((".mp4", ".mov", ".mkv", ".webm")):
    tmp = os.path.join(tempfile.mkdtemp(), "ours.png")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", ours, "-frames:v", "1", tmp], check=True)
    ours = tmp
a = Image.open(ours).convert("RGB"); b = Image.open(ref).convert("RGB")
hw = 960; head = 44
a = a.resize((hw, int(a.height * hw / a.width))); b = b.resize((hw, int(b.height * hw / b.width)))
H = max(a.height, b.height) + head
c = Image.new("RGB", (hw * 2, H), (20, 20, 20)); c.paste(a, (0, head)); c.paste(b, (hw, head))
d = ImageDraw.Draw(c)
try:
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 15)
except Exception:
    f = None
d.text((10, 4), f"OURS: {lab} @ {t:.1f} s", fill=(255, 220, 80), font=f)
d.text((hw + 10, 4), "REF: " + os.path.relpath(ref, "/mnt/project-files") if ref.startswith("/mnt/project-files") else "REF: " + ref, fill=(255, 220, 80), font=f)
d.text((hw + 10, 22), "shows: " + seen, fill=(140, 230, 140), font=f)
c.save(out, quality=88)
print(f"saved {out}. Now OPEN it with the Read tool and check the REF half really shows: {seen}")
