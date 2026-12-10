"""Offline scratch narrator (Kokoro, bm_george, British male): one MP3 per script line + timing.csv. No text leaves the
machine. python make_vo_kokoro.py lines.json outdir model.onnx voices.bin"""
import json, re, subprocess, sys, soundfile as sf
from kokoro_onnx import Kokoro
lines, out, mdl, voi = sys.argv[1:5]
k = Kokoro(mdl, voi)
SAY = [(r"\bGen\.G\b", "Gen G"), (r"\bKDA\b", "K D A"), (r"\bCS\b", "C S"), (r"\bElo\b", "Ee-lo"), (r"\bLCK\b", "L C K"), (r"\bLPL\b", "L P L"),
       (r"\bLEC\b", "L E C"), (r"\bMSI\b", "M S I"), (r"\bBLG\b", "B L G"), (r"\bDRX\b", "D R X"), (r"\bEDG\b", "E D G"), (r"\bKT\b", "K T"),
       (r"\bT1\b", "T one"), (r"\bG2\b", "G two"), (r"\bAP\b", "A P"), (r"\bTF\b", "T F"), (r"\[[^\]]*\]", "")]
rows = []
for it in json.load(open(lines)):
    t = it["text"]
    for a, b in SAY: t = re.sub(a, b, t)
    audio, sr = k.create(t.strip(), voice="bm_george", speed=1.2, lang="en-gb")
    wav = f"{out}/{it['id']}.wav"; sf.write(wav, audio, sr)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", wav, "-b:a", "160k", f"{out}/{it['id']}.mp3"], check=True)
    subprocess.run(["rm", wav]); rows.append((it["id"], len(audio) / sr)); print(it["id"], round(len(audio) / sr, 2), flush=True)
open(f"{out}/timing.csv", "w").write("id,seconds\n" + "".join(f"{i},{d:.3f}\n" for i, d in rows))
