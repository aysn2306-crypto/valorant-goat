# Chess v9: "BLG knight" tag, in-game style (no plate, no bar), smoothed + sub-pixel so it doesn't shake.
# python knight_tag_v9.py <in.mp4> <knight_screen_v8.json> <out.mp4> [t0=19.5]
import sys, json, subprocess, ctypes, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
FL = 0x08000000 | 0x00004000
BIN = os.path.join(os.environ["USERPROFILE"], r"AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.2-full_build\bin")
FF, FP = os.path.join(BIN, "ffmpeg.exe"), os.path.join(BIN, "ffprobe.exe")
FONT = r"C:\Windows\Fonts\constanb.ttf"
SS = 4
TEXT = "BLG knight"
FILL = (236, 230, 214, 255)


def tag_hi(scale):
    """Tag at SS x size: one string, one size, soft black shadow, no plate. Returns RGBA (hi-res) and pad."""
    u = scale * SS
    f = ImageFont.truetype(FONT, int(round(20 * u)))
    bb = ImageDraw.Draw(Image.new("RGBA", (8, 8))).textbbox((0, 0), TEXT, font=f)
    pad = int(6 * u)
    W, H = bb[2] - bb[0] + 2 * pad, bb[3] - bb[1] + 2 * pad
    tx, ty = pad - bb[0], pad - bb[1]
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((tx + 0.7 * u, ty + 1.0 * u), TEXT, font=f, fill=(0, 0, 0, 235))
    im = sh.filter(ImageFilter.GaussianBlur(1.3 * u))
    ImageDraw.Draw(im).text((tx, ty), TEXT, font=f, fill=FILL)
    return im


def smooth(track, cut=0.06, r=7):
    """track: list of (x,y) or None. Centred moving average +-r inside each shot."""
    n = len(track)
    seg = [0] * n
    s = 0
    for i in range(1, n):
        a, b = track[i - 1], track[i]
        if a is None or b is None or abs(a[0] - b[0]) > cut or abs(a[1] - b[1]) > cut:
            s += 1
        seg[i] = s
    out = [None] * n
    for i in range(n):
        if track[i] is None:
            continue
        pts = [track[j] for j in range(max(0, i - r), min(n, i + r + 1)) if track[j] is not None and seg[j] == seg[i]]
        out[i] = (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))
    return out


def ease(t):
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3


def main():
    src, js, out = sys.argv[1], sys.argv[2], sys.argv[3]
    t0 = float(sys.argv[4]) if len(sys.argv) > 4 else 19.5
    info = subprocess.run([FP, "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate,nb_frames",
                           "-of", "csv=p=0", src], capture_output=True, text=True, creationflags=FL).stdout.strip().split(",")
    Wf, Hf, fps, nfr = int(info[0]), int(info[1]), info[2], int(info[3])
    has_audio = bool(subprocess.run([FP, "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", src],
                                    capture_output=True, text=True, creationflags=FL).stdout.strip())
    fr = json.load(open(js))["frames"]
    raw = []
    for i in range(nfr):
        p = fr.get(str(i + 1))
        ok = p and p["z"] > 0 and -0.5 <= p["x"] <= 1.5 and -0.5 <= p["y"] <= 1.5
        raw.append((p["x"], p["y"]) if ok else None)
    sm = smooth(raw)
    scale = Hf / 540
    hi = tag_hi(scale)
    tw, th = hi.width / SS, hi.height / SS
    gap = 4 * scale
    M = 4 * scale
    dec = subprocess.Popen([FF, "-v", "error", "-i", src, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE, creationflags=FL)
    cmd = [FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{Wf}x{Hf}", "-r", fps, "-i", "-"]
    if has_audio:
        cmd += ["-i", src, "-map", "0:v", "-map", "1:a", "-c:a", "copy"]
    cmd += ["-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p", out]
    enc = subprocess.Popen(cmd, stdin=subprocess.PIPE, creationflags=FL)
    n = Wf * Hf * 3
    f0 = int(round(t0 * eval(fps)))
    i = 0
    jit, last = [], None
    while True:
        buf = dec.stdout.read(n)
        if len(buf) < n:
            break
        img = Image.frombytes("RGB", (Wf, Hf), buf).convert("RGBA")
        p = sm[i] if i < len(sm) else None
        if i >= f0 and p:
            k = (i - f0 + 1) / 4
            a, s = ease(k), 0.85 + 0.15 * ease(k)
            w, h = tw * s, th * s
            x = p[0] * Wf - w / 2
            y = p[1] * Hf - gap - h
            x = max(M, min(Wf - M - w, x))
            y = max(M, min(Hf - M - h, y))
            if last is not None:
                jit.append(((x - last[0]) ** 2 + (y - last[1]) ** 2) ** 0.5)
            last = (x, y)
            ix, iy = int(x // 1), int(y // 1)
            fx, fy = x - ix, y - iy
            W4, H4 = int(round(w * SS)), int(round(h * SS))
            t = hi if s == 1 else hi.resize((W4, H4), Image.LANCZOS)
            canvas = Image.new("RGBA", ((int(w) + 2) * SS, (int(h) + 2) * SS), (0, 0, 0, 0))
            canvas.paste(t, (int(round(fx * SS)), int(round(fy * SS))), t)
            small = canvas.resize((int(w) + 2, int(h) + 2), Image.LANCZOS)
            if a < 1:
                r, g, b, al = small.split()
                small = Image.merge("RGBA", (r, g, b, al.point(lambda v: int(v * a))))
            layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
            layer.paste(small, (ix, iy))
            img = Image.alpha_composite(img, layer)
        else:
            last = None
        enc.stdin.write(img.convert("RGB").tobytes())
        i += 1
    enc.stdin.close(); enc.wait(); dec.wait()
    jit.sort()
    p95 = jit[int(len(jit) * 0.95)] if jit else 0
    print("frames", i, "tag from", f0, "audio", has_audio, "jitter p95 px (incl. cuts)", round(p95, 2), "->", out)


if __name__ == "__main__":
    main()
