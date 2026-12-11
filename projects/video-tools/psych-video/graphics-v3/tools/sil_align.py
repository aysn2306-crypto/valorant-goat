# Word start times for each scratch-voice line: pauses from ffmpeg silencedetect are matched to the text's punctuation
# breaks, and words inside each spoken chunk are spread by syllable count. Writes src/data/vo_d8.json.
import json, re, subprocess, csv, sys
D = "/mnt/project-files/psych-video/draft-v8"
lines = json.load(open(f"{D}/lines-draft8-1.json"))
secs = {r["id"]: float(r["seconds"]) for r in csv.DictReader(open(f"{D}/vo/timing.csv"))}
def syl(w):
    w = re.sub(r"[^a-z0-9]", "", w.lower())
    if not w: return 1
    if w.isdigit(): return 2 * len(w)
    n = len(re.findall(r"[aeiouy]+", w)); n -= 1 if w.endswith("e") and n > 1 else 0
    return max(1, n)
def silences(p, dur):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", p, "-af", "silencedetect=noise=-38dB:d=0.11", "-f", "null", "-"], capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", r)]
    en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r)]
    S = list(zip(st, en + [dur] * (len(st) - len(en))))
    lead = S[0][1] if S and S[0][0] < 0.05 else 0.0
    tail = S[-1][0] if S and S[-1][1] >= dur - 0.05 else dur
    inner = [(a, b) for a, b in S if a > lead + 0.05 and b < tail - 0.05]
    return lead, tail, inner
out = {}; rep = []
for L in lines:
    i, t = L["id"], L["text"]
    p = f"{D}/vo/{i}.mp3"; dur = secs.get(i)
    if dur is None: rep.append(f"{i}: no mp3"); continue
    W = t.split()
    lead, tail, inner = silences(p, dur)
    brk = [k for k, w in enumerate(W[:-1]) if re.search(r"[,.;:?!]$", w)]
    sy = [syl(w) for w in W]; tot = sum(sy)
    # expected time of each break by syllables, then pick the inner silence nearest to it (in order, each used once)
    exp = [lead + (tail - lead) * sum(sy[:k + 1]) / tot for k in brk]
    used = []; mapping = []
    for k, e in zip(brk, exp):
        cands = [(abs((a + b) / 2 - e), j) for j, (a, b) in enumerate(inner) if j not in used and (not used or j > max(used))]
        if cands and min(cands)[0] < 1.2:
            j = min(cands)[1]; used.append(j); mapping.append((k, inner[j]))
    # chunks: [start_word, end_word] with [t0, t1]
    bounds = [(-1, (lead, lead))] + mapping + [(len(W) - 1, (tail, tail))]
    starts = [0.0] * len(W)
    um = [inner[j] for j in range(len(inner)) if j not in used]
    for (k0, (_, t0)), (k1, (t1, _)) in zip(bounds[:-1], bounds[1:]):
        ws = list(range(k0 + 1, k1 + 1)); s = sum(sy[w] for w in ws) or 1; acc = 0
        gaps = [(max(a, t0), min(b, t1)) for a, b in um if b > t0 and a < t1]
        speech = (t1 - t0) - sum(b - a for a, b in gaps)
        def at(frac):  # speech-time fraction -> clock time, skipping pauses
            tgt = frac * speech; t = t0
            for a, b in sorted(gaps):
                if tgt <= a - t: return t + tgt
                tgt -= a - t; t = b
            return t + tgt
        for w in ws:
            starts[w] = round(at(acc / s), 2); acc += sy[w]
    out[i] = {"text": t, "sec": round(dur, 2), "w": starts, "est": False, "src": "draft-v8/vo scratch voice"}
    rep.append(f"{i}: {len(brk)} breaks, {len(inner)} pauses, {len(mapping)} matched")
json.dump(out, open(sys.argv[1], "w"), indent=1)
print("\n".join(rep))
