# Run Blender headless at below-normal priority with no window (never takes focus).
# usage: python run_blender.py script.py [args after --]
import subprocess, sys
BL = r"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
flags = 0x00004000 | 0x08000000  # BELOW_NORMAL_PRIORITY_CLASS | CREATE_NO_WINDOW
cmd = [BL, "-b", "--factory-startup", "-P", sys.argv[1], "--"] + sys.argv[2:]
p = subprocess.run(cmd, creationflags=flags, capture_output=True, text=True, encoding="utf-8", errors="ignore")
out = p.stdout + p.stderr
lines = [l for l in out.splitlines() if not l.startswith("Fra:")]
print("\n".join(lines[-60:]))
sys.exit(p.returncode)
