"""Shared helpers: find ffmpeg, run quietly at low priority (Windows: BelowNormal, no console window), time labels."""
import os, sys, glob, shutil, subprocess

WIN = os.name == "nt"
NO_WINDOW = 0x08000000          # CREATE_NO_WINDOW: never flash a console on ay's PC
BELOW_NORMAL = 0x00004000       # BELOW_NORMAL_PRIORITY_CLASS


def low_priority():
    """Drop this process (and every child it starts) to low priority, so games on the PC keep their frames."""
    try:
        if WIN:
            import ctypes
            k = ctypes.windll.kernel32
            k.SetPriorityClass(k.GetCurrentProcess(), BELOW_NORMAL)
        else:
            os.nice(10)
    except Exception:
        pass


def run(cmd, **kw):
    if WIN:
        kw.setdefault("creationflags", NO_WINDOW | BELOW_NORMAL)
    return subprocess.run(cmd, **kw)


def ffmpeg(name="ffmpeg"):
    """ffmpeg/ffprobe from FFMPEG_DIR, PATH, or ay's WinGet install."""
    exe = name + (".exe" if WIN else "")
    d = os.environ.get("FFMPEG_DIR")
    if d and os.path.exists(os.path.join(d, exe)):
        return os.path.join(d, exe)
    p = shutil.which(name)
    if p:
        return p
    if WIN:
        pat = os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg*\ffmpeg-*\bin\\" + exe)
        hits = sorted(glob.glob(pat))
        if hits:
            return hits[-1]
    sys.exit(f"{name} not found: install ffmpeg or set FFMPEG_DIR")


def label(t):
    t = max(0.0, float(t))
    h, rem = divmod(int(t), 3600)
    m, s = divmod(rem, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def sec(x):
    x = str(x)
    if ":" in x:
        parts = [float(p) for p in x.split(":")]
        v = 0.0
        for p in parts:
            v = v * 60 + p
        return v
    return float(x)


def font(size):
    from PIL import ImageFont
    for f in ([r"C:\Windows\Fonts\arialbd.ttf", r"C:\Windows\Fonts\arial.ttf"] if WIN else []) + [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"]:
        if os.path.exists(f):
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()
