"""Build the voiceover from an edit list (edl-*.json) of ay's takes.
python build_edl.py edl-1119.json
Each piece [take, start phrase, end phrase]: the LAST start-phrase occurrence with the end phrase after it.
Writes out/voiceover.wav (+FLAC parts), out/timing.json/.csv (same format as assemble.py), out/report.md,
and RECORDING-SCRIPT.md lines from the edit list's text (what ay actually says)."""
import json, os, re, sys, csv, subprocess
import numpy as np, soundfile as sf
import assemble as A
from assemble import norm_words, frames_db, squeeze, words_of, SR, CFG, OUT, CACHE

END = (".", "?", "!")

def resolve(words, sp, ep):
    flat = [(i, t) for i, w in enumerate(words) for t in w["n"]]
    toks = [t for _, t in flat]
    S, E = norm_words(sp), norm_words(ep)
    starts = [k for k in range(len(toks) - len(S) + 1) if toks[k:k + len(S)] == S]
    for k in reversed(starts):
        for j in range(k + len(S) - len(E), min(len(toks) - len(E) + 1, k + len(S) + 160)):
            if j >= k and toks[j:j + len(E)] == E:
                return flat[k][0], flat[j + len(E) - 1][0]
    return None

def piece_audio(audio, words, w0, w1):
    # numbers/symbols right after the end phrase belong to it, then run on to the sentence end (max 2 words)
    while w1 + 1 < len(words) and not words[w1 + 1]["n"] and words[w1 + 1]["s"] - words[w1]["e"] < 0.4:
        w1 += 1
    # numbers right before the start phrase too ("One world title", "5 players")
    while w0 > 0 and not words[w0 - 1]["n"] and words[w0]["s"] - words[w0 - 1]["e"] < 0.3 and not words[w0 - 1]["w"].endswith(END):
        w0 -= 1
    s = words[w0]["s"] - 0.3
    if w0 > 0: s = max(s, (words[w0 - 1]["e"] + words[w0]["s"]) / 2)
    e = words[w1]["e"] + 0.5
    if w1 + 1 < len(words): e = min(e, (words[w1]["e"] + words[w1 + 1]["s"]) / 2 + 0.05)
    seg = audio[int(max(0, s) * SR):int(e * SR)].copy()
    hop = int(0.01 * SR); db = frames_db(seg, hop); loud = np.where(db > CFG["voice_db"])[0]
    if len(loud):
        seg = seg[max(0, loud[0] * hop - int(CFG["head_pad"] * SR)):min(len(seg), (loud[-1] + 1) * hop + int(CFG["tail_pad"] * SR))]
    seg = squeeze(seg); f = int(0.008 * SR)
    seg[:f] *= np.linspace(0, 1, f); seg[-f:] *= np.linspace(1, 0, f)
    return seg, s, e, w0, w1

def blocks_of(seg, gap=0.25, db_on=-42):
    """Speech blocks separated by >= gap s of quiet, as (start, end) sample indices."""
    hop = int(0.01 * SR); db = frames_db(seg, hop); on = db > db_on
    out, st, q = [], None, 0
    for i, v in enumerate(on):
        if v:
            if st is None: st = i
            q = 0
        else:
            q += 1
            if st is not None and q >= int(gap / 0.01):
                out.append((st * hop, (i - q + 1) * hop)); st = None
    if st is not None: out.append((st * hop, len(seg)))
    return out

def dedupe(seg, log):
    """Drop ay's restarts inside a piece. Whisper hides repeats when it hears them together, so each speech block
    is transcribed ON ITS OWN; if a later block starts with the same words as an earlier block (or as a point
    inside it), everything from that earlier point up to the later block is cut. The last take always wins."""
    bl = blocks_of(seg)
    if len(bl) < 2: return seg
    toks = []
    for b0, b1 in bl:
        ws = words_of(seg[max(0, b0 - int(0.05 * SR)):min(len(seg), b1 + int(0.1 * SR))])
        toks.append([(t, b0 - int(0.05 * SR) + int(s * SR)) for w, s, e in ws for t in norm_words(w)])
    keep = np.ones(len(seg), bool)
    # restarts with no pause in between: a 3-word run said again within the next 12 words of the same block
    for tk in toks:
        p = 0
        while p < len(tk) - 4:   # 4 words, so "a little bit more ... a little bit less" is not a restart
            for q in range(p + 4, min(len(tk) - 3, p + 15)):
                if [t for t, _ in tk[p:p + 4]] == [t for t, _ in tk[q:q + 4]]:
                    keep[max(0, tk[p][1] - int(0.04 * SR)):max(0, tk[q][1] - int(0.04 * SR))] = False
                    log.append(f"cut quick restart: '{' '.join(t for t, _ in tk[p:q])}'")
                    p = q; break
            else:
                p += 1
    j = len(bl) - 1
    while j > 0:
        head = [t for t, _ in toks[j][:3]]
        cut_from = None
        if len(head) >= 2:
            for i in range(j - 1, -1, -1):
                ti = [t for t, _ in toks[i]]
                for p in range(0, max(0, len(ti) - len(head)) + 1):
                    if ti[p:p + len(head)] == head:
                        cut_from = (i, p)
                if cut_from and cut_from[0] == i: break
        if cut_from:
            i, p = cut_from
            a = bl[i][0] if p == 0 else max(bl[i][0], toks[i][p][1] - int(0.04 * SR))
            keep[a:bl[j][0]] = False
            log.append(f"cut restart: '{' '.join(t for t, _ in toks[i][p:p + 6])}...' before '{' '.join(head)}'")
            j = i
        else:
            j -= 1
    return seg[keep] if not keep.all() else seg

def main(path):
    edl = json.load(open(path, encoding="utf-8"))
    takes = {k: A.load_take(v) + (v,) for k, v in edl["takes"].items()}
    P = {"short": CFG["pause_short"], "long": CFG["pause_long"]}
    pieces = [np.zeros(int(CFG["lead_in"] * SR), np.float32)]; t = CFG["lead_in"]
    timing, report, prev_sec, prev_pause = [], [], None, 0.0
    for ln in edl["lines"]:
        la, used, said, bad, dlog = [], [], [], False, []
        for pc in ln["pieces"]:
            if pc[0] == "silence":
                la.append(np.zeros(int(pc[1] * SR), np.float32)); used.append(f"silence {pc[1]}s"); continue
            audio, words, name = takes[pc[0]]
            if isinstance(pc[1], (int, float)):   # hand-timed piece [take, in, out] (Whisper skips repeats, so some need it)
                seg = squeeze(audio[int(pc[1] * SR):int(pc[2] * SR)].copy()); f = int(0.008 * SR)
                seg[:f] *= np.linspace(0, 1, f); seg[-f:] *= np.linspace(1, 0, f)
                if la and la[-1].any(): la.append(np.zeros(int(CFG["gap_sentence"] * SR), np.float32))
                seg = dedupe(seg, dlog)
                la.append(seg); used.append(f"{name} {pc[1]:.1f}-{pc[2]:.1f}s (hand)"); continue
            r = resolve(words, pc[1], pc[2])
            if not r: bad = True; used.append(f"NOT FOUND: {pc[1]} .. {pc[2]}"); continue
            seg, s, e, w0, w1 = piece_audio(audio, words, *r)
            seg = dedupe(seg, dlog)
            if la and not (len(la[-1]) and not la[-1].any()):
                la.append(np.zeros(int(CFG["gap_sentence"] * SR), np.float32))
            la.append(seg); used.append(f"{name} {s:.1f}-{e:.1f}s")
            said.append(" ".join(w["w"] for w in words[w0:w1 + 1]))
        if not la: report.append(f"| {ln['id']} | MISSING | {'; '.join(used)} | |"); continue
        if prev_sec is not None:
            gap = max(CFG["gap_section"] if ln["section"] != prev_sec else CFG["gap_line"], prev_pause)
            pieces.append(np.zeros(int(gap * SR), np.float32)); t += gap
        seg = np.concatenate(la)
        wl = [dict(w=w, start=round(t + a, 3), end=round(t + b, 3)) for w, a, b in words_of(seg)] if seg.any() else []
        heard = " ".join(x["w"] for x in wl)
        timing.append(dict(line=ln["id"], section=ln["section"], start=round(t, 3), end=round(t + len(seg) / SR, 3),
                           text=ln["text"], said=heard, takes=used, match=1.0,
                           pause_after=P.get(ln.get("pause"), 0.0), words=wl))
        pieces.append(seg); t += len(seg) / SR; prev_sec = ln["section"]; prev_pause = P.get(ln.get("pause"), 0.0)
        report.append(f"| {ln['id']} | {'CHECK' if bad else 'ok'} | {'; '.join(used + dlog)} | {heard} |")
    pieces.append(np.zeros(int(CFG["tail_out"] * SR), np.float32))
    raw = os.path.join(CACHE, "assembled_raw.wav"); sf.write(raw, np.concatenate(pieces), SR, subtype="FLOAT")
    A.finish(raw, timing, report, t)

if __name__ == "__main__":
    main(sys.argv[1])
