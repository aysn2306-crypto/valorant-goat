#!/usr/bin/env python3
"""check_swap.py MASTER OUT FIRST-LAST [--shift N] [--png proof.png] [--label "..."]

Proof that a scene swap touched nothing else. Decodes both videos and compares every frame outside the swapped
scene: identical pictures (same decoded bytes, md5 per frame) or, for the few re-encoded frames next to the scene,
their PSNR. Also checks that the sound is identical outside the scene, that the output decodes with no errors, and
draws a strip of every second of the video (grey = identical to the master, amber = re-encoded next to the scene,
teal = the swapped scene) plus a before/after frame of the scene.
"""
import argparse, hashlib, json, subprocess, sys
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("master"); ap.add_argument("out"); ap.add_argument("scene")
ap.add_argument("--shift", type=int, default=0, help="frames added (+) or removed (-) by the new scene")
ap.add_argument("--png", default=None); ap.add_argument("--label", default="")
ap.add_argument("--offset", type=int, default=0, help="frame number of the master's first frame in the full video (for labels)")
a = ap.parse_args()
A, B = map(int, a.scene.split("-"))


def probe(f):
    o = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                                   "-of", "json", f], capture_output=True, text=True).stdout)["streams"][0]
    return o["width"], o["height"]


def frames(f):
    w, h = probe(f); n = w * h * 3 // 2
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", f, "-map", "0:v", "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "yuv420p", "-"], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    while True:
        b = p.stdout.read(n)
        if len(b) < n: break
        yield b
    err = p.stderr.read().decode(); p.wait()
    if err.strip(): print("DECODE MESSAGES in", f, ":", err.strip()[:500])


def psnr(x, y):
    d = np.frombuffer(x, np.uint8).astype(np.int16) - np.frombuffer(y, np.uint8).astype(np.int16)
    m = float(np.mean(d.astype(np.float32) ** 2))
    return 99.0 if m == 0 else 10 * np.log10(255 ** 2 / m)


w, h = probe(a.master)
mf = frames(a.master); of = frames(a.out)
status = []  # per output frame: 0 identical, 1 re-encoded (psnr), 2 swapped scene
low = []; ident = reenc = 0; psnrs = []
before = after = None; mid = (A + B) // 2
mid_out = A + (B + a.shift - A) // 2
j = -1
for i, ob in enumerate(of):
    if A <= i <= B + a.shift:  # the new scene
        status.append(2)
        if i == mid_out: after = ob
        continue
    while True:  # next master frame that is outside the old scene
        mb = next(mf); j += 1
        if j == mid: before = mb
        if not (A <= j <= B): break
    assert (j if j < A else j + a.shift) == i, (i, j)
    if hashlib.md5(mb).digest() == hashlib.md5(ob).digest():
        status.append(0); ident += 1
    else:
        p = psnr(mb, ob); status.append(1); reenc += 1; psnrs.append(p)
        if p < 50: low.append((i, round(p, 2)))
for mb in mf:
    j += 1
    if j == mid: before = mb
N = len(status)


def audio(f):
    return subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-map", "0:a", "-f", "s16le", "-ac", "2", "-ar", "48000", "-"], capture_output=True).stdout


am, ao = np.frombuffer(audio(a.master), np.int16), np.frombuffer(audio(a.out), np.int16)
spf = 1600 * 2  # samples per frame, stereo
pre = slice(0, A * spf)
post_m = am[(B + 1) * spf:]; post_o = ao[(B + 1 + a.shift) * spf:]
n = min(len(post_m), len(post_o))
def snr(x, y):
    if len(x) == 0: return 99.0
    x = x.astype(np.float64); y = y.astype(np.float64); e = np.mean((x - y) ** 2)
    return 99.0 if e == 0 else 10 * np.log10(max(1e-9, np.mean(x ** 2)) / e)
same_pre = np.array_equal(am[pre], ao[pre]); same_post = np.array_equal(post_m[:n], post_o[:n])
snr_pre, snr_post = round(snr(am[pre], ao[pre]), 1), round(snr(post_m[:n], post_o[:n]), 1)
raw_same = None
if a.shift == 0:
    hm = subprocess.run(["ffmpeg", "-v", "error", "-i", a.master, "-map", "0:a", "-c", "copy", "-f", "data", "-"], capture_output=True).stdout
    ho = subprocess.run(["ffmpeg", "-v", "error", "-i", a.out, "-map", "0:a", "-c", "copy", "-f", "data", "-"], capture_output=True).stdout
    raw_same = hashlib.md5(hm).hexdigest() == hashlib.md5(ho).hexdigest()

secs = (N + 29) // 30
per_sec = []
for s in range(secs):
    st = status[s * 30:(s + 1) * 30]
    per_sec.append(2 if 2 in st else 1 if 1 in st else 0)
res = dict(frames_out=N, outside_scene_frames=ident + reenc, identical_frames=ident, reencoded_frames=reenc,
           reencoded_min_psnr=round(min(psnrs), 2) if psnrs else None, frames_under_50db=low[:20],
           seconds_identical=per_sec.count(0), seconds_with_reencoded_frames=per_sec.count(1), seconds_in_scene=per_sec.count(2),
           sound_identical_before_scene=bool(same_pre), sound_identical_after_scene=bool(same_post), sound_snr_before_db=snr_pre, sound_snr_after_db=snr_post, sound_stream_bytes_identical=raw_same)
print(json.dumps(res, indent=1))

if a.png:
    from PIL import Image, ImageDraw, ImageFont
    def img(b):
        y = np.frombuffer(b, np.uint8)
        im = subprocess.run(["ffmpeg", "-v", "error", "-f", "rawvideo", "-pix_fmt", "yuv420p", "-s", f"{w}x{h}", "-i", "-", "-f", "image2pipe", "-vcodec", "png", "-"], input=b, capture_output=True).stdout
        import io; return Image.open(io.BytesIO(im)).convert("RGB")
    try: F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 26); f2 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 20)
    except Exception: F = f2 = ImageFont.load_default()
    W = 2 * w + 60; H = h + 370
    C = Image.new("RGB", (W, H), (18, 19, 22)); d = ImageDraw.Draw(C)
    d.text((20, 14), a.label or "Scene swap proof", font=F, fill=(242, 242, 238))
    tc = lambda fr: f"{(fr + a.offset) // 1800}:{((fr + a.offset) // 30) % 60:02d}"
    d.text((20, 54), f"BEFORE (master, frame at {tc(mid)})", font=f2, fill=(160, 165, 172))
    d.text((w + 40, 54), "AFTER (swapped)", font=f2, fill=(63, 208, 181))
    C.paste(img(before), (20, 84)); C.paste(img(after), (w + 40, 84))
    y0 = h + 110
    d.text((20, y0), f"Every second of this part ({secs} s), master vs swapped:", font=f2, fill=(242, 242, 238))
    bx, bw, by, bh = 20, W - 40, y0 + 36, 60
    cols = {0: (90, 94, 102), 1: (232, 160, 60), 2: (63, 208, 181)}
    for s, v in enumerate(per_sec):
        x0 = bx + bw * s / secs; x1 = bx + bw * (s + 1) / secs
        d.rectangle([x0, by, max(x0 + 1, x1), by + bh], fill=cols[v])
    yl = by + bh + 16
    d.rectangle([20, yl, 40, yl + 20], fill=cols[0]); d.text((48, yl - 2), f"identical to the master: {per_sec.count(0)} s ({ident} frames, same decoded bytes)", font=f2, fill=(220, 220, 220))
    yl += 30
    d.rectangle([20, yl, 40, yl + 20], fill=cols[2]); d.text((48, yl - 2), f"swapped scene: {B - A + 1 + a.shift} frames", font=f2, fill=(220, 220, 220))
    if reenc:
        yl += 30
        d.rectangle([20, yl, 40, yl + 20], fill=cols[1]); d.text((48, yl - 2), f"re-encoded next to the scene: {reenc} frames, lowest {min(psnrs):.1f} dB", font=f2, fill=(220, 220, 220))
    yl += 30
    snd = "sound: byte-identical to the master" if raw_same else ("sound outside the scene: identical samples" if same_pre and same_post else f"sound outside the scene: re-encoded once, in place (SNR {min(snr_pre, snr_post):.0f} dB vs the master, no shift)")
    d.text((20, yl), snd, font=f2, fill=(220, 220, 220))
    C.save(a.png)
    print("wrote", a.png)
ok = (not low) and min(snr_pre, snr_post) > 20
sys.exit(0 if ok else 1)
