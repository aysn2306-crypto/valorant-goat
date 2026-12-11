# Chess v8: "BLG knight" tag above the knight's head (no health bar, no level).
# python knight_tag_v8.py <in.mp4> <knight_screen.json> <out.mp4> [t0=19.5]
# Font: Constantia Bold (closest free match to League's nameplate serif, as in nameplate-v1).
import sys, json, subprocess, ctypes, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
FL = 0x08000000 | 0x00004000
BIN = os.path.join(os.environ["USERPROFILE"], r"AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.2-full_build\bin")
FF, FP = os.path.join(BIN, "ffmpeg.exe"), os.path.join(BIN, "ffprobe.exe")
FONT = r"C:\Windows\Fonts\constanb.ttf"
SS = 4
CYAN = (88, 206, 244, 255)
WHITE = (246, 242, 232, 255)


def tag(scale):
    """scale = px per 540p unit. Returns RGBA and anchor (centre x, bottom y)."""
    u = scale * SS
    fb = ImageFont.truetype(FONT, int(13 * u))
    fk = ImageFont.truetype(FONT, int(21 * u))
    tmp = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    bb1 = tmp.textbbox((0, 0), "BLG", font=fb)
    bb2 = tmp.textbbox((0, 0), "knight", font=fk)
    gap = 5 * u
    tw = (bb1[2] - bb1[0]) + gap + (bb2[2] - bb2[0])
    padx, pady = 9 * u, 5 * u
    th = (bb2[3] - bb2[1])
    W, H = int(tw + 2 * padx + 8 * u), int(th + 2 * pady + 8 * u)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    x0, y0 = 4 * u, 4 * u
    x1, y1 = W - 4 * u, H - 4 * u
    # soft drop shadow under the plate
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((x0, y0 + 1.5 * u, x1, y1 + 1.5 * u), radius=4 * u, fill=(0, 0, 0, 120))
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(2 * u)))
    d = ImageDraw.Draw(im)
    # dark translucent plate with a slight outline
    d.rounded_rectangle((x0, y0, x1, y1), radius=4 * u, fill=(8, 12, 18, 168), outline=(150, 140, 112, 150), width=max(1, int(1 * u)))
    # text on a shared baseline
    base = y0 + pady - bb2[1] + th - (th - (bb2[3] - bb2[1]))  # baseline of 'knight'
    kx = x0 + padx + (bb1[2] - bb1[0]) + gap
    ky = y0 + pady - bb2[1]
    bx = x0 + padx - bb1[0]
    by = ky + bb2[3] - bb1[3]  # align bottoms
    txt = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    td = ImageDraw.Draw(txt)
    td.text((bx + 0.6 * u, by + 0.9 * u), "BLG", font=fb, fill=(0, 0, 0, 220))
    td.text((kx + 0.6 * u, ky + 0.9 * u), "knight", font=fk, fill=(0, 0, 0, 220))
    im = Image.alpha_composite(im, txt.filter(ImageFilter.GaussianBlur(0.8 * u)))
    d = ImageDraw.Draw(im)
    d.text((bx, by), "BLG", font=fb, fill=CYAN)
    d.text((kx, ky), "knight", font=fk, fill=WHITE)
    im = im.resize((W // SS, H // SS), Image.LANCZOS)
    return im, (im.width // 2, int((y1 - 0) / SS))


def ease(t):
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3


def main():
    src, js, out = sys.argv[1], sys.argv[2], sys.argv[3]
    t0 = float(sys.argv[4]) if len(sys.argv) > 4 else 19.5
    info = subprocess.run([FP, "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate",
                           "-of", "csv=p=0", src], capture_output=True, text=True, creationflags=FL).stdout.strip().split(",")
    Wf, Hf = int(info[0]), int(info[1])
    fps = info[2]
    has_audio = bool(subprocess.run([FP, "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", src],
                                    capture_output=True, text=True, creationflags=FL).stdout.strip())
    fr = json.load(open(js))["frames"]
    scale = Hf / 540
    base, (ax, ay) = tag(scale)
    dec = subprocess.Popen([FF, "-v", "error", "-i", src, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE, creationflags=FL)
    enc_cmd = [FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{Wf}x{Hf}", "-r", fps, "-i", "-"]
    if has_audio:
        enc_cmd += ["-i", src, "-map", "0:v", "-map", "1:a", "-c:a", "copy"]
    enc_cmd += ["-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p", out]
    enc = subprocess.Popen(enc_cmd, stdin=subprocess.PIPE, creationflags=FL)
    n = Wf * Hf * 3
    i = 0
    fnum = eval(fps)
    f_start = int(round(t0 * fnum))  # 0-based video frame where the tag starts
    IN = 4
    M = int(4 * scale)
    while True:
        buf = dec.stdout.read(n)
        if len(buf) < n:
            break
        img = Image.frombytes("RGB", (Wf, Hf), buf)
        p = fr.get(str(i + 1))
        if i >= f_start and p and p["z"] > 0 and 0 <= p["x"] <= 1 and 0 <= p["y"] <= 1:
            k = (i - f_start + 1) / IN
            a = ease(k)
            s = 0.8 + 0.2 * ease(k)
            im = base
            axs, ays = ax, ay
            if s < 1:
                im = base.resize((max(1, int(base.width * s)), max(1, int(base.height * s))), Image.LANCZOS)
                axs, ays = int(ax * s), int(ay * s)
            if a < 1:
                r, g, b, al = im.split()
                im = Image.merge("RGBA", (r, g, b, al.point(lambda v: int(v * a))))
            hx, hy = p["x"] * Wf, p["y"] * Hf
            x = int(hx - axs)
            y = int(hy - 6 * scale - ays)
            x = max(M, min(Wf - M - im.width, x))
            y = max(M, min(Hf - M - im.height, y))
            img.paste(im, (x, y), im)
        enc.stdin.write(img.tobytes())
        i += 1
    enc.stdin.close()
    enc.wait()
    dec.wait()
    print("frames", i, "tag from frame", f_start, "audio", has_audio, "->", out)


if __name__ == "__main__":
    main()
