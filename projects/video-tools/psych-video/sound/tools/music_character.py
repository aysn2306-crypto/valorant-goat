# What kind of music plays when (no tagging model needed): splits the music track into "cues" (a cue starts after a
# drop or when the timbre/key changes sharply) and describes each cue by tempo, energy, brightness, busyness and
# major/minor. Writes data/<slug>_cues.json.
# usage: python music_character.py <stems_dir> <slug> <analyse_json> <out_dir>
import sys, json, numpy as np, soundfile as sf, librosa

SR = 16000
MAJ = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])  # Krumhansl profiles
MIN = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])
NOTES = "C C# D D# E F F# G G# A A# B".split()
def ts(s): return f"{int(s // 60)}:{s % 60:05.2f}"

def key_of(chroma):
    c = chroma.mean(1); best = (-9, None)
    for i in range(12):
        for prof, name in ((MAJ, "major"), (MIN, "minor")):
            r = np.corrcoef(c, np.roll(prof, i))[0, 1]
            if r > best[0]: best = (r, f"{NOTES[i]} {name}")
    return best[1], round(float(best[0]), 2)

def describe(y):
    if len(y) < SR * 3 or np.sqrt(np.mean(y ** 2)) < 1e-4: return None
    rms = 20 * np.log10(np.sqrt(np.mean(y ** 2)) + 1e-9)
    tempo = float(librosa.feature.tempo(y=y, sr=SR)[0])
    cen = float(librosa.feature.spectral_centroid(y=y, sr=SR).mean())
    on = librosa.onset.onset_detect(y=y, sr=SR); dens = len(on) / (len(y) / SR)
    chroma = librosa.feature.chroma_cqt(y=y, sr=SR); key, conf = key_of(chroma)
    perc = librosa.effects.percussive(y); pr = float(np.sqrt(np.mean(perc ** 2)) / (np.sqrt(np.mean(y ** 2)) + 1e-9))
    words = []
    words.append("dark" if cen < 1200 else "warm" if cen < 2200 else "bright")
    words.append("sparse" if dens < 3 else "steady" if dens < 6 else "busy")
    words.append("beat-driven" if pr > 0.45 else "pad/ambient" if pr < 0.25 else "light beat")
    return dict(level_db=round(rms, 1), tempo_bpm=round(tempo), brightness_hz=int(cen), onsets_per_s=round(dens, 1),
                drum_share=round(pr, 2), key=key, key_conf=conf, mode=key.split()[1], feel=" ".join(words))

def run(stems, b, ajson, out):
    m, _ = sf.read(f"{stems}/{b}_music.wav"); L = len(m) / SR
    a = json.load(open(ajson)); drops = [(d["start_s"], d["start_s"] + d["dur_s"]) for d in a["drops"] if d["dur_s"] >= 0.6]
    # timbre change points every 2 s window
    hop = 2.0; n = int(L // hop); feats = []
    for i in range(n):
        seg = m[int(i * hop * SR):int((i + 1) * hop * SR)]
        mel = librosa.feature.melspectrogram(y=seg, sr=SR, n_mels=32); feats.append(np.log(mel.mean(1) + 1e-9))
    feats = np.array(feats); bounds = {0.0}
    for s, e in drops: bounds.add(round(e, 1))
    for i in range(3, n - 3):
        A, B = feats[i - 3:i].mean(0), feats[i:i + 3].mean(0)
        if np.corrcoef(A, B)[0, 1] < 0.80: bounds.add(i * hop)
    bounds = sorted(bounds); merged = []
    for t in bounds:
        if not merged or t - merged[-1] >= 8: merged.append(t)
    merged.append(L); cues = []
    for s, e in zip(merged[:-1], merged[1:]):
        d = describe(m[int(s * SR):int(e * SR)])
        if d: cues.append(dict(start=ts(s), start_s=round(s, 1), end=ts(e), dur_s=round(e - s, 1), **d))
    json.dump(dict(video=b, cues=cues), open(f"{out}/{b}_cues.json", "w"), indent=1)
    print(b, len(cues), "cues")

if __name__ == "__main__":
    run(*sys.argv[1:5])
