"""Drop whisper's prompt echoes (runs of the prompt's names with no real duration) from each block."""
import json, sys
V = {"niall4big","faker","knight","chovy","keria","blg","gen",".g","gen.g","theshy","baolan"}
def norm(w): return w.lower().strip(",.!?;:") if w.lower() != ".g" else ".g"
for src, dst in zip(sys.argv[1::2], sys.argv[2::2]):
    bl = json.load(open(src)); out = []; dropped = 0
    for b in bl:
        ws = b["words"]; keep = [True]*len(ws); i = 0
        while i < len(ws):
            j = i
            while j < len(ws) and norm(ws[j]["w"]) in V: j += 1
            if j - i >= 2:
                durs = [w["e"]-w["s"] for w in ws[i:j]]
                if sum(durs)/len(durs) < 0.07 or all(norm(w["w"]) in {"theshy","baolan","niall4big"} for w in ws[i:j]) and sum(durs)/len(durs) < 0.15:
                    for k in range(i, j): keep[k] = False
            i = max(j, i+1)
        nw = [w for w, k in zip(ws, keep) if k]; dropped += len(ws)-len(nw)
        if not nw: nw = []
        b = dict(b, words=nw, text=" ".join(w["w"] for w in nw))
        if nw: b["b1"] = min(b["b1"], nw[-1]["e"] + 0.05) if nw[-1]["e"] < b["b1"] else b["b1"]
        out.append(b)
    json.dump(out, open(dst, "w"), ensure_ascii=False); print(src, "dropped words", dropped)
