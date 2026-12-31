#!/usr/bin/env python3
"""Hear a finished video or sound file: words with times, sounds with times, music, levels, cuts. First: bash setup.sh

  /tmp/hear-venv/bin/python -I hear.py FILE [--out DIR] [--from S --to S] [--vocab "Name, Name"] [--no-words]
      [--expect expect.json]   what should be heard where: [{"at": 6.0, "sound": "a whoosh"}, ...]
      [--cues cues.json]       what should land on which word: [{"name": "graph drops", "at": 12.4, "word": "dropped", "nth": 1}, ...]

Writes REPORT.md, words.json, data.json and sheet.png (picture, spectrogram and events on one time line) into DIR.
Times, levels and cuts are measured. What a sound IS, is a guess by two open models. It can't judge taste.
"""
import argparse
import json
import os
import re
import subprocess
import sys

os.environ.setdefault("EARSHOT_HOME", "/tmp/hear-models")
os.environ.setdefault("TRANSFORMERS_VERBOSITY", "error")
os.environ.setdefault("HF_HUB_DISABLE_PROGRESS_BARS", "1")
os.environ.setdefault("TQDM_DISABLE", "1")

ALIGNER = os.path.join(os.environ["EARSHOT_HOME"], "word-times")
WHISPER = os.path.join(os.environ["EARSHOT_HOME"], "whisper-small")
BED_GAP = 13      # voice should sit at least this far over what plays under it (stats-video-sound: 13 to 21 dB)
UNSURE = 0.35  # a line with a word below this gets a (?)
CUE_LIMIT = 0.25  # seconds a movement may miss its word by


def clock(t):
    return f"{int(t // 60)}:{t % 60:05.2f}"


def plain(word):
    return re.sub(r"[^\w]", "", word.lower())


def hear_words(path, start, end, vocab):
    from earshot import audio
    from faster_whisper import WhisperModel
    model = WhisperModel(WHISPER, device="cpu", compute_type="int8", cpu_threads=4)
    sound = audio.load(path, sr=16000, mono=True, start=start, end=end, cache=False)
    segments, _ = model.transcribe(sound, word_timestamps=True, vad_filter=True, initial_prompt=vocab or None)
    shift = start or 0
    # over music without a voice Whisper invents a line ("Thanks for watching!"): it then says itself that this is no speech and that it is unsure
    segments = [s for s in segments if not (s.no_speech_prob > 0.5 and s.avg_logprob < -0.8)]
    return [{"line": i, "word": w.word.strip(), "t0": round(shift + float(w.start), 2), "t1": round(shift + float(w.end), 2), "p": round(float(w.probability), 2)}
            for i, s in enumerate(segments) for w in s.words]


def exact_times(path, words, start, end):
    """Whisper stretches a line's first word into the silence before it. This finds every word again in the sound itself (wav2vec2 letters, Viterbi path)."""
    import numpy as np
    import torch
    from earshot import audio
    from num2words import num2words
    from transformers import Wav2Vec2ForCTC
    model = Wav2Vec2ForCTC.from_pretrained(ALIGNER, use_safetensors=True, local_files_only=True).eval()
    letters = json.load(open(os.path.join(ALIGNER, "vocab.json")))
    sound, shift = audio.load(path, sr=16000, mono=True, start=start, end=end, cache=False), start or 0
    for line in lines_of(words):
        spoken = [re.sub(r"\d+", lambda m: " " + num2words(int(m[0])) + " ", w["word"].replace(",", "")).upper() for w in line]
        spell = [[letters[c] for c in w if c in letters and c.isalpha() or c == "'"] for w in spoken]
        tokens = [(t, i) for i, word in enumerate(spell) for t in word]
        first, last = max(0, line[0]["t0"] - shift - 0.3), line[-1]["t1"] - shift + 0.5
        piece = np.asarray(sound[int(first * 16000):int(last * 16000)], dtype=np.float32)
        if not tokens or len(piece) < 8000:
            continue
        piece = (piece - piece.mean()) / (piece.std() + 1e-7)
        with torch.no_grad():
            p = torch.log_softmax(model(torch.from_numpy(piece)[None]).logits[0], -1).numpy()
        n, m = len(p), len(tokens)
        if n < m * 2:
            continue
        # state 2k = blank before letter k, state 2k+1 = letter k
        states = [0] + [x for t, _ in tokens for x in (t, 0)]
        best, back = np.full(len(states), -np.inf), np.zeros((n, len(states)), np.int8)
        best[0], best[1] = p[0, 0], p[0, states[1]]
        skip = np.array([k >= 3 and k % 2 == 1 and states[k] != states[k - 2] for k in range(len(states))])
        for f in range(1, n):
            one = np.concatenate([[-np.inf], best[:-1]])
            two = np.where(skip, np.concatenate([[-np.inf, -np.inf], best[:-2]]), -np.inf)
            ways = np.stack([best, one, two])
            back[f] = ways.argmax(0)
            best = ways.max(0) + p[f, states]
        k, seen = len(states) - 1 if best[-1] >= best[-2] else len(states) - 2, {}
        for f in range(n - 1, -1, -1):
            if k % 2:
                w = tokens[k // 2][1]
                # a first letter "found" more than a second before the rest of its word was noise
                if w not in seen or seen[w][0] - f <= 50:
                    seen[w] = (f, seen.get(w, (f, f))[1])
            k -= int(back[f, k])
        for i, (a, b) in seen.items():
            line[i]["t0"], line[i]["t1"] = round(shift + first + a * 0.02, 2), round(shift + first + (b + 1) * 0.02, 2)
    # Whisper also joins sentences across long pauses: a line ends where the voice rests
    number = 0
    for before, w in zip([None, *words], words):
        number += before is not None and w["t0"] - before["t1"] > 0.7
        w["line"] = number
    return words


def lines_of(words):
    lines = {}
    for w in words:
        lines.setdefault(w["line"], []).append(w)
    return list(lines.values())


def voice_over_bed(path, words):
    """Per spoken line: level on the words against the level in the little pauses. No plan or stems needed, so it is a rough reading."""
    import numpy as np
    from earshot import audio, features
    t, level = features.loudness_curve(audio.load(path, mono=True, cache=False), 0.1, 0.05)
    level = np.maximum(level, -70)
    rows = []
    for line in lines_of(words):
        said = np.concatenate([level[(t >= w["t0"]) & (t <= w["t1"])] for w in line] or [np.array([])])
        pauses = [(a["t1"] + 0.1, b["t0"] - 0.1) for a, b in zip(line, line[1:])]
        pauses += [(line[0]["t0"] - 0.6, line[0]["t0"] - 0.15), (line[-1]["t1"] + 0.2, line[-1]["t1"] + 0.7)]
        under = [level[(t >= a) & (t <= b)] for a, b in pauses if b - a >= 0.1]
        under = np.concatenate(under) if under else np.array([])
        if len(said) and len(under):
            rows.append((line[0]["t0"], float(np.percentile(said, 75) - np.median(under)), " ".join(w["word"] for w in line)))
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    ap.add_argument("--out")
    ap.add_argument("--from", dest="start", type=float)
    ap.add_argument("--to", dest="end", type=float)
    ap.add_argument("--vocab", default="")
    ap.add_argument("--no-words", action="store_true")
    ap.add_argument("--expect")
    ap.add_argument("--cues")
    a = ap.parse_args()
    if a.cues and a.no_words:
        ap.error("--cues needs the words")
    kinds = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type", "-of", "csv=p=0", a.file], capture_output=True, text=True)
    if kinds.returncode:
        sys.exit("can't open it: " + kinds.stderr.strip())
    if "audio" not in kinds.stdout:
        sys.exit("this file has no sound track: nothing was heard")
    out = a.out or os.path.splitext(os.path.abspath(a.file))[0] + "-heard"
    os.makedirs(out, exist_ok=True)

    from earshot import api
    video = a.file if "video" in kinds.stdout else None
    r = api.timeline(a.file, video=video, start=a.start, end=a.end)
    words = [] if a.no_words else exact_times(a.file, hear_words(a.file, a.start, a.end, a.vocab), a.start, a.end)
    json.dump(words, open(os.path.join(out, "words.json"), "w"), indent=0)
    json.dump({k: v for k, v in r.items() if k != "text"}, open(os.path.join(out, "data.json"), "w"), default=str)
    api.sheet(a.file, os.path.join(out, "sheet.png"), video=video, start=a.start, end=a.end)

    head, _, rest = r["text"].partition("SECTIONS")
    md = [f"# Heard: {os.path.basename(a.file)}", "", head.strip(), ""]
    if video:
        cuts, span = r["cuts"], r["end"] - r["start"]
        edges = [r["start"], *cuts, r["end"]]
        longest = max(zip(edges, edges[1:]), key=lambda s: s[1] - s[0])
        md += ["## Cuts (measured; big picture changes, so a flash counts and a slow fade doesn't)",
               f"{len(cuts)} cuts, {len(cuts) / span * 60:.1f} a minute. Longest without one: {clock(longest[0])} to {clock(longest[1])} ({longest[1] - longest[0]:.1f} s).", ""]
    if a.expect:
        md += ["## Is the planned sound there?", "| at | planned | answer | sounds most like |", "|---|---|---|---|"]
        for e in json.load(open(a.expect)):
            # a hit needs a short look and a crowd or rain a longer one: the better of two counts
            looks = [e["length"]] if "length" in e else [1, 3]
            m = max((api.match(a.file, e["sound"], start=max(0, e["at"] - 0.1), end=min(r["file_duration"], e["at"] + n)) for n in looks), key=lambda x: x["z"])
            near = [v["t"] for v in r["events"] if abs(v["t"] - e["at"]) <= 0.15]
            hit = f"onset {min(near, key=lambda t: abs(t - e['at'])) - e['at']:+.2f} s" if near else "NO onset within 0.15 s"
            md.append(f"| {clock(e['at'])} | {e['sound']} | {m['verdict']}, {hit} | {', '.join(c['term'] if isinstance(c, dict) else str(c) for c in m['closest_vocab'][:2])} |")
        md.append("")
    if a.cues:
        md += [f"## Does each movement land on its word? (more than {CUE_LIMIT} s off = MISS)", "| movement | at | word | said at | |", "|---|---|---|---|---|"]
        for c in json.load(open(a.cues)):
            said = [w["t0"] for w in words if plain(w["word"]) == plain(c["word"])]
            nth = c.get("nth")
            if not said or (nth and nth > len(said)):
                md.append(f"| {c['name']} | {clock(c['at'])} | {c['word']} | not heard | CHECK: misheard, or not said |")
                continue
            t = said[nth - 1] if nth else min(said, key=lambda s: abs(s - c["at"]))
            off = c["at"] - t
            md.append(f"| {c['name']} | {clock(c['at'])} | {c['word']} | {clock(t)} | {'MISS' if abs(off) > CUE_LIMIT else 'ok'} {off:+.2f} s |")
        md.append("")
    if words:
        md += ["## Words (Whisper: names come out wrong; times are found in the sound itself, good to about 0.05 s; '(?)' = that word is a guess)"]
        md += [f"- {clock(ln[0]['t0'])} {' '.join(w['word'] + ' (?)' * (w['p'] < UNSURE) for w in ln)}" for ln in lines_of(words)]
        low = [x for x in voice_over_bed(a.file, words) if x[1] < BED_GAP]
        md += ["", f"## Lines where something plays close to the voice (under {BED_GAP} dB apart, rough: read from the pauses, listen there)"]
        md += [f"- {clock(t)} {gap:.0f} dB: {text[:70]}" for t, gap, text in low] or ["- none"]
    elif not a.no_words:
        md += ["## Words", "No speech heard."]
    md += ["", "## Sounds and music (times and levels measured, names are guesses, '?' = weak guess)", "```", rest.strip(), "```"]
    open(os.path.join(out, "REPORT.md"), "w").write("\n".join(md) + "\n")
    print("read", os.path.join(out, "REPORT.md"), "and look at sheet.png")


if __name__ == "__main__":
    main()
