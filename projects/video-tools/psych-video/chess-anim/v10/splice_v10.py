# Splice v10 hat frames into v7: stream-copy v7 up to its keyframe at 24.1 s (723 frames, byte-identical packets),
# encode frames 724-1021 from frames_v10 with v7's x264 settings (crf 18, medium, yuv420p, 30 fps), concat with copy.
import subprocess, os, ctypes
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
FL = 0x08000000 | 0x00004000
BIN = os.path.join(os.environ["USERPROFILE"], r"AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.2-full_build\bin")
FF, FP = os.path.join(BIN, "ffmpeg.exe"), os.path.join(BIN, "ffprobe.exe")
D = r"C:\Users\<user>\Documents\psych-chess-anim"
V7 = os.path.join(D, r"out\v7\chess-test-v7-half.mp4")
OUT = os.path.join(D, r"out\v10"); os.makedirs(OUT, exist_ok=True)
head, tail = os.path.join(OUT, "_head.mp4"), os.path.join(OUT, "_tail.mp4")
run = lambda c: subprocess.run(c, creationflags=FL, check=True, capture_output=True, text=True)
run([FF, "-v", "error", "-y", "-i", V7, "-map", "0:v", "-c", "copy", "-frames:v", "723", head])
run([FF, "-v", "error", "-y", "-framerate", "30", "-start_number", "724", "-i", os.path.join(D, r"frames_v10\f_%04d.png"),
     "-frames:v", "298", "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-s", "960x540", tail])
lst = os.path.join(OUT, "_list.txt")
open(lst, "w").write(f"file '{head}'\nfile '{tail}'\n".replace("\\", "/"))
fin = os.path.join(OUT, "chess-test-v10-hatfix-half.mp4")
run([FF, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", "-movflags", "+faststart", fin])
n = run([FP, "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries", "stream=nb_read_frames,width,height,r_frame_rate", "-of", "csv=p=0", fin]).stdout
print("final", n.strip())
# check: decoded frames 0-722 identical to v7
import hashlib
def md5s(f, n):
    r = run([FF, "-v", "error", "-i", f, "-frames:v", str(n), "-f", "framemd5", "-"]).stdout
    return [l.split(",")[-1].strip() for l in r.splitlines() if l and not l.startswith("#")]
a, b = md5s(V7, 723), md5s(fin, 723)
print("frames 0-722 identical:", a == b, len(a), len(b))
for f in (head, tail, lst): os.remove(f)
