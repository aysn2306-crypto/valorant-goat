# Transcribe ay's 25 Nov takes block by block (each speech block heard on its own, so restarts stay visible).
# Run from Documents\lol-second-goat-voiceover with its venv:  & $py blocks_1125.py
# Writes cache-1125\<take>.blocks.json (block start/end in seconds + words with times).
import json, os, subprocess, time, ctypes
import numpy as np
from faster_whisper import WhisperModel
try:  # below-normal priority so ay's games are not affected
    ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
except Exception:
    pass
SR = 16000
VID = os.path.join(os.environ["USERPROFILE"], "Videos")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cache-1125")
os.makedirs(OUT, exist_ok=True)
NAMES = ["2026-11-25 16-39-57", "2026-11-25 16-40-44", "2026-11-25 16-42-19", "2026-11-25 18-05-10", "2026-11-25 18-17-54",
         "2026-11-25 18-25-41", "2026-11-25 18-38-42", "2026-11-25 18-51-25", "2026-11-25 18-55-00"]
HOT = ("Faker Knight Chovy Keria BLG Gen.G Hanwha DK T1 Gumayusi Zeka Creme JackeyLove Doran 369 Rookie TheShy Baolan Ning "
       "Canyon Ruler Shanks Leaguepedia Elixir Elo LPL LCK LEC LCS MSI DRX DAMWON IG Bin Jax Zeus Deft Rekkles CoreJJ Apollo "
       "Smoothie Perkz Bjergsen Caps Uzi Bengi Guma Summoner's Monte Carlo Monaco")
M = WhisperModel("medium.en", device="cpu", compute_type="int8", cpu_threads=4)

def load(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()

def blocks_of(x, gap=0.15, db_on=-42.0):
    hop = int(0.01 * SR); n = len(x) // hop
    db = 20 * np.log10(np.sqrt(np.mean(x[:n * hop].reshape(n, hop) ** 2, axis=1)) + 1e-12)
    out, st, q = [], None, 0
    for i, v in enumerate(db > db_on):
        if v:
            if st is None: st = i
            q = 0
        else:
            q += 1
            if st is not None and q >= int(gap / 0.01):
                out.append((st * hop, (i - q + 1) * hop)); st = None
    if st is not None: out.append((st * hop, len(x)))
    return out

for name in NAMES:
    bj = os.path.join(OUT, name.replace(" ", "_") + ".blocks.json")
    if os.path.exists(bj): continue
    x = load(os.path.join(VID, name + ".mkv")); t0 = time.time(); blocks = []
    for b0, b1 in blocks_of(x):
        if b1 - b0 < int(0.12 * SR): continue
        s0 = max(0, b0 - int(0.04 * SR)); seg = x[s0:min(len(x), b1 + int(0.08 * SR))]
        segs, _ = M.transcribe(seg, language="en", word_timestamps=True, condition_on_previous_text=False, hotwords=HOT)
        words = [dict(w=w.word.strip(), s=round(s0 / SR + w.start, 3), e=round(s0 / SR + w.end, 3)) for s in segs for w in s.words]
        blocks.append(dict(b0=round(b0 / SR, 3), b1=round(b1 / SR, 3), words=words, text=" ".join(w["w"] for w in words)))
    json.dump(blocks, open(bj, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(f"DONE {name}: {len(x) / SR:.0f} s of audio, {len(blocks)} blocks, {time.time() - t0:.0f} s", flush=True)
print("ALL DONE")
