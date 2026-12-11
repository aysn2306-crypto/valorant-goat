"""Assemble ay's one-take full re-record into a clean voiceover, line by line, with mid-line restarts fixed.

python assemble_take.py <take.mkv> <SCRIPT.md>

1. Split the take into speech blocks at 0.15 s pauses; transcribe EACH block on its own (Whisper hides repeats
   when it hears them together), with word times.
2. Walk the blocks in order and place each one on a script line and a word position in that line
   (ay reads in order; restarts go back a few words, never to an earlier line).
3. For each line, cover it from its first word to its last: at every point take the LATEST block that covers that
   point, trimmed to start at that word. So "first half once, then the second half said three times" keeps the
   first half once and the last go at the second half.
4. Join lines with the script's pauses, loudness-normalise, write out/voiceover.wav + FLAC parts + timing.json
   (same format as before), a cut list and a word-by-word check of the final audio against the script."""
import json, os, re, sys, subprocess, difflib
import numpy as np, soundfile as sf
import assemble as A
from assemble import words_of, squeeze, frames_db, SR, CFG, OUT, CACHE
from build_edl import blocks_of

def toks(s):
    s = s.lower().replace("-", " ").replace(",", "")
    s = re.sub(r"(\d)\s+(\d{3})", r"\1\2", s)
    return re.findall(r"[a-z0-9']+", s)

NUM = {"one": "1", "two": "2", "three": "3", "four": "4", "five": "5", "six": "6", "seven": "7", "eight": "8", "nine": "9",
       "ten": "10", "eleven": "11", "twelve": "12", "thirteen": "13", "fourteen": "14", "fifteen": "15", "twenty": "20",
       "first": "1st", "second": "2nd", "third": "3rd", "fourth": "4th", "fifth": "5th"}
def canon(t):
    t = NUM.get(t, t)
    return t.rstrip("s") if len(t) > 3 else t

# 21 Nov take: slips heard in review (start second in the take): "Here we go", "He's brilliant, let's hope",
# "Might be submitted", the two false starts before "Faker has 1509", "named often", "Hux Bjorgsen"
DROP_AT = [741.8, 1111.4, 1336.0, 838.8, 839.5, 873.4, 938.5, 1327.4]

STOP = set("the a an and of to is in it i he his him they them that this so but was be for on at you your just".split())
def content(tk):
    return [t for t in tk if t not in STOP]

def parse_script(path):
    lines, sec = [], ""
    for raw in open(path, encoding="utf-8"):
        raw = raw.rstrip("\n")
        if raw.startswith("## "): sec = raw[3:].strip(); continue
        m = re.match(r"^(\d+[a-z]?)\.\s+(.*)$", raw)
        if not m: continue
        lid, text = m.groups()
        silent = text.startswith("[silent")
        pause = 3.0 if "*(pause)*" in text else (1.5 if "*(short pause)*" in text else 0.0)
        clean = re.sub(r"\*\(.*?\)\*", "", text).strip()
        lines.append(dict(id=lid, section=sec, text=clean, silent=silent, pause=pause, tok=[canon(t) for t in toks(clean)]))
    return lines

def place(btok, line_tok):
    """Where does this block sit in the line? Returns (match_ratio, first_line_idx, last_line_idx+1, map block idx -> line idx)."""
    if not btok or not line_tok: return 0, 0, 0, {}
    sm = difflib.SequenceMatcher(None, btok, line_tok, autojunk=False)
    mp = {}
    for a, b, n in sm.get_matching_blocks():
        for k in range(n): mp[a + k] = b + k
    if not mp: return 0, 0, 0, {}
    hit = len(mp) / len(btok)
    lo, hi = min(mp.values()), max(mp.values()) + 1
    # compactness: matched words should sit together in the line
    if hi - lo > 2.2 * len(btok) + 3: return 0, 0, 0, {}
    return hit, lo, hi, mp

def main(take, script_path):
    name = os.path.splitext(os.path.basename(take))[0]
    wav = os.path.join(CACHE, name + ".wav")
    if not os.path.exists(wav):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", take, "-vn", "-ac", "1", "-ar", str(SR), "-c:a", "pcm_f32le", wav], check=True)
    audio, _ = sf.read(wav, dtype="float32")
    lines = parse_script(script_path)
    spoken = [l for l in lines if not l["silent"]]

    # 1. blocks, each heard alone (cached)
    bj = os.path.join(CACHE, name + ".blocks.json")
    if os.path.exists(bj):
        blocks = json.load(open(bj, encoding="utf-8"))
    else:
        blocks = []
        for b0, b1 in blocks_of(audio, gap=0.15, db_on=-42):
            if b1 - b0 < int(0.12 * SR): continue
            s0 = max(0, b0 - int(0.04 * SR))
            ws = words_of(audio[s0:min(len(audio), b1 + int(0.08 * SR))])
            words = [dict(w=w, s=round(s0 / SR + a, 3), e=round(s0 / SR + b, 3)) for w, a, b in ws]
            blocks.append(dict(b0=b0 / SR, b1=b1 / SR, words=words, text=" ".join(w["w"] for w in words)))
            print(f"{b0 / SR:8.2f} {blocks[-1]['text']}", flush=True)
        json.dump(blocks, open(bj, "w", encoding="utf-8"), indent=1, ensure_ascii=False)

    # 2. place blocks on lines with a global in-order alignment (dynamic programming): the line index never goes
    #    back, skipping a script line costs a little, a block that fits no line is noise
    L = len(spoken)
    fit = []
    for b in blocks:
        wt = []   # (canon token, word index)
        for i, w in enumerate(b["words"]):
            for t in toks(w["w"]): wt.append((canon(t), i))
        b["tok"] = [t for t, _ in wt]; b["tokw"] = [i for _, i in wt]
        row = {}
        for li in range(L):
            hit, lo, hi, mp = place(b["tok"], spoken[li]["tok"])
            if hit >= 0.5 and (len(mp) >= 2 or (len(b["tok"]) == 1 and hit == 1 and len(spoken[li]["tok"]) > 0)):
                row[li] = (hit * min(len(mp), 6) / 6 + 0.2 * hit, lo, hi, mp)
        fit.append(row)
    NEG = -1e9
    dp = [[NEG] * L for _ in range(len(blocks) + 1)]; bk = [[None] * L for _ in range(len(blocks) + 1)]
    dp[0][0] = 0.0
    for k, b in enumerate(blocks):
        best_prev, arg = NEG, None   # running max over lines <= l of dp[k][j] - skip penalty
        for l in range(L):
            # stay on line l as noise
            if dp[k][l] > NEG and dp[k][l] - 0.02 > dp[k + 1][l]:
                dp[k + 1][l] = dp[k][l] - 0.02; bk[k + 1][l] = (l, None)
            if dp[k][l] > NEG:
                cand = dp[k][l] + 0.25 * l   # skip penalty 0.25 per line jumped, measured from l
                if cand > best_prev: best_prev, arg = cand, l
            if l in fit[k] and arg is not None:
                v = best_prev - 0.25 * l + fit[k][l][0]
                if v > dp[k + 1][l]:
                    dp[k + 1][l] = v; bk[k + 1][l] = (arg, l)
    # trace back from the best end state
    l = max(range(L), key=lambda j: dp[len(blocks)][j]); assign = [None] * len(blocks)
    for k in range(len(blocks), 0, -1):
        prev, used = bk[k][l]
        assign[k - 1] = used; l = prev
    JUNK = {"you", "bye", "thank you for watching", "thank you very much", "thank you", "i don't know", "okay", "ok"}
    for b, li, row in zip(blocks, assign, fit):
        b["junk"] = (b["b1"] - b["b0"] < 0.3) or not b["tok"] or b["text"].lower().strip(" .!?-") in JUNK
        if li is None: b.update(line=None); continue
        _, lo, hi, mp = row[li]
        b.update(line=li, lo=lo, hi=hi, mp={str(k): v for k, v in mp.items()})
    # Whisper mishears names and numbers ("Pika has 1509", "or proverbs"), so a block that fits no line but sits
    # right before a line's next block (<= 2 s) or right after its last one (<= 1 s) belongs to that line
    for _ in range(3):
        for k in range(len(blocks) - 1, -1, -1):
            b = blocks[k]
            if b.get("line") is not None or b["junk"]: continue
            nxt = next((x for x in blocks[k + 1:] if x.get("line") is not None), None)
            prv = next((x for x in reversed(blocks[:k]) if x.get("line") is not None), None)
            if nxt and nxt["b0"] - b["b1"] <= 2.0 and (not prv or prv["line"] == nxt["line"] or nxt["b0"] - b["b1"] < b["b0"] - prv["b1"]):
                b["line"] = nxt["line"]
            elif prv and b["b0"] - prv["b1"] <= 1.6:
                b["line"] = prv["line"]

    # 3. cover each line with the latest block at every point
    pieces, timing, cutlist = [np.zeros(int(CFG["lead_in"] * SR), np.float32)], [], []
    t = CFG["lead_in"]; prev_sec = None; prev_pause = 0.0
    for li, ln in enumerate(lines):
        if ln["silent"]:
            seg = np.zeros(int(1.2 * SR), np.float32)
            gap = max(CFG["gap_line"], prev_pause)
            pieces.append(np.zeros(int(gap * SR), np.float32)); t += gap
            timing.append(dict(line=ln["id"], section=ln["section"], start=round(t, 3), end=round(t + 1.2, 3), text=ln["text"], said="", takes=["silence 1.2s"], words=[], pause_after=0.0))
            pieces.append(seg); t += 1.2; prev_pause = 0.0; prev_sec = ln["section"]; continue
        si = spoken.index(ln)
        mine = [b for b in blocks if b.get("line") == si and not b["junk"]]
        # restart rule: a new block that says the same thing as an accepted block (same opening content word and
        # half its content words, or 70% of them whatever the opening) replaces that block and everything after it
        chosen, dropped = [], []
        def same(cb, co):
            if not cb or not co: return False
            nb = {x for x in cb if x[:1].isdigit()}; no = {x for x in co if x[:1].isdigit()}
            if nb and no and not (nb & no): return False            # "worth 95" vs "worth 114" are different lines
            n = min(len(cb), len(co))
            if cb[:n] == co[:n]: return True                         # one is the start of the other: a restart
            if n <= 2: return False
            common = sum(min(cb.count(x), co.count(x)) for x in set(cb))
            ov = common / n
            return (cb[0] in co[:3] and ov >= 0.5) or ov >= 0.7
        for b in mine:
            cb = content(b["tok"])
            hit = None
            for j in range(len(chosen) - 1, -1, -1):
                if same(cb, content(chosen[j][0]["tok"])):
                    hit = j; break
            if hit is not None:
                # the new go may re-say several earlier pieces at once: walk back while they are part of it too
                while hit > 0:
                    prev = content(chosen[hit - 1][0]["tok"])
                    if prev and sum(min(cb.count(x), prev.count(x)) for x in set(prev)) / len(prev) >= 0.6:
                        hit -= 1
                    else:
                        break
                dropped += [c for c, _ in chosen[hit:]]
                chosen = chosen[:hit]
            chosen.append((b, 0))
        # unfinished fragments (end in - or ..., or 3 content words or fewer) that the next kept block re-says
        k = 0
        while k < len(chosen) - 1:
            b = chosen[k][0]; nb = chosen[k + 1][0]
            cb = content(b["tok"]); cn = content(nb["tok"])
            frag = b["text"].rstrip().endswith(("-", "...", "…")) or len(cb) <= 3
            if frag and cb and sum(1 for x in cb if x in cn) >= max(1, round(len(cb) * 2 / 3)):
                dropped.append(b); chosen.pop(k); continue
            k += 1
        # a one-word ending ("... the second greatest player of all time. Knight.") is often a tiny block that Whisper
        # mishears ("Bye."); if the line's last script word is not in what we kept, take the short block said right
        # after the last kept piece (<= 2.5 s later, not placed on another line) and fit it into the line's pause
        tail_added = 0.0
        if chosen:
            kept = set(t for b, _ in chosen for t in content(b["tok"]))
            last_word = content(ln["tok"])[-1:] if content(ln["tok"]) else []
            if last_word and last_word[0] not in kept:
                lastb = chosen[-1][0]
                tail = next((x for x in blocks if lastb["b1"] < x["b0"] <= lastb["b1"] + 2.5 and x["b1"] - x["b0"] <= 1.0
                             and (x.get("line") in (None, si))), None)
                if tail:
                    chosen.append((tail, 0)); tail_added = (tail["b1"] - tail["b0"]) + 0.17 + 0.45
                    cutlist_tail = f"added one-word ending at {tail['b0']:.1f}s ('{tail['text']}')"
        # hand-listed slips (heard in the take), dropped by start time
        manual = set(DROP_AT)
        dropped += [b for b, _ in chosen if round(b["b0"], 1) in manual]
        chosen = [(b, w) for b, w in chosen if round(b["b0"], 1) not in manual]
        found_takes = len(mine)
        if not chosen:
            cutlist.append(dict(line=ln["id"], status="MISSING", text=ln["text"])); continue
        la = []; prev_b = None
        for b, w0 in chosen:
            st = b["b0"] - 0.12; en = b["b1"] + 0.15   # roomy edges: soft first consonants sit under the block threshold
            seg = squeeze(audio[int(max(0, st) * SR):int(en * SR)].copy()); f = int(0.01 * SR)
            seg[:f] *= np.linspace(0, 1, f); seg[-f:] *= np.linspace(1, 0, f)
            if la:   # natural pause: the real one when the blocks were said back to back, else a short breath
                real = b["b0"] - prev_b["b1"] - 0.27      # edges already carry 0.27 s of room
                la.append(np.zeros(int(max(0.0, min(0.35, real if 0 < real < 0.6 else 0.05)) * SR), np.float32))
            la.append(seg); prev_b = b
        seg = np.concatenate(la)
        gap = 0 if prev_sec is None else max(CFG["gap_section"] if ln["section"] != prev_sec else CFG["gap_line"], prev_pause)
        pieces.append(np.zeros(int(gap * SR), np.float32)); t += gap
        wl = [dict(w=w, start=round(t + a, 3), end=round(t + e, 3)) for w, a, e in words_of(seg)]
        timing.append(dict(line=ln["id"], section=ln["section"], start=round(t, 3), end=round(t + len(seg) / SR, 3), text=ln["text"],
                           said=" ".join(x["w"] for x in wl), takes=[f"{b['b0']:.1f}-{b['b1']:.1f}s from word {w0}" for b, w0 in chosen],
                           words=wl, pause_after=ln["pause"]))
        cutlist.append(dict(line=ln["id"], takes_found=found_takes, blocks_used=[f"{b['b0']:.1f}-{b['b1']:.1f}s" for b, _ in chosen],
                            kept_text=" | ".join(b["text"] for b, _ in chosen),
                            restarts_dropped=[f"{b['b0']:.1f}s '{b['text'][:60]}'" for b in dropped]))
        pieces.append(seg); t += len(seg) / SR; prev_sec = ln["section"]
        prev_pause = max(CFG["gap_line"], ln["pause"] - tail_added) if tail_added else ln["pause"]
    pieces.append(np.zeros(int(CFG["tail_out"] * SR), np.float32))
    raw = os.path.join(CACHE, "assembled_raw.wav"); sf.write(raw, np.concatenate(pieces), SR, subtype="FLOAT")
    json.dump(cutlist, open(os.path.join(OUT, "cutlist.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    json.dump([dict(b0=b["b0"], b1=b["b1"], text=b["text"], line=(spoken[b["line"]]["id"] if b.get("line") is not None else None)) for b in blocks],
              open(os.path.join(OUT, "take_blocks.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    A.finish(raw, timing, [f"| {c['line']} | {c.get('status', 'ok')} | {'; '.join(c.get('blocks_used', []))} | dropped {len(c.get('restarts_dropped', []))} |" for c in cutlist], t)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
