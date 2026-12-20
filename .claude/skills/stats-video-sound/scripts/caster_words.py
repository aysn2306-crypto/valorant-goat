#!/usr/bin/env python3
"""What the casters (or any speaker) say in a clip, word by word, and where the clip can end.

    python3 caster_words.py <video or audio> <start s or m:ss> <end s or m:ss> [--lang en] [--out words.json]

Why (ay 11 Dec on psych 12.5, T527/T536): "you don't have to play that Deft clip for so long ... 8:39 maybe, when the caster
says no way. I know you can understand sound now". A gameplay clip with casters ends on a caster beat (the call that
lands the play), about 0.5 s after the last word of that phrase, never mid-sentence, never minutes of extra shouting.
Cuts the span with ffmpeg, sends it to ElevenLabs Speech to Text (Scribe, word timestamps; key from the
ELEVENLABS_API_KEY environment variable, never printed or saved), and prints:
  - every word with its time in the SOURCE (start + offset),
  - phrase ends (a pause of 0.35 s or more, or a sentence mark ! ? . after a word) as candidate clip ends = last word end + 0.5 s.
Pick the end on the phrase that pays off the play (the shout, "no way", "are you kidding me"), then check the frame there
(and that the source camera doesn't cut inside the 0.5 s). Cost: Scribe is billed per audio hour (~0.2 $/h on the
free credits pool), so a 20 s clip is a tiny share of the free month.
"""
import json, os, subprocess, sys, tempfile, urllib.request, uuid, argparse
ap = argparse.ArgumentParser(); ap.add_argument("src"); ap.add_argument("start"); ap.add_argument("end")
ap.add_argument("--lang", default=None); ap.add_argument("--out"); ap.add_argument("--gap", type=float, default=0.35)
a = ap.parse_args()
def sec(x):
    if ":" in x: m, s = x.split(":"); return int(m) * 60 + float(s)
    return float(x)
t0, t1 = sec(a.start), sec(a.end)
key = os.environ.get("ELEVENLABS_API_KEY") or sys.exit("ELEVENLABS_API_KEY is not set (cloud environment variable; never put it in a file)")
wav = tempfile.mktemp(suffix=".mp3")
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", str(t0), "-t", str(t1 - t0), "-i", a.src, "-vn", "-ac", "1",
                "-ar", "22050", "-b:a", "64k", wav], check=True)
b = uuid.uuid4().hex
parts = [("model_id", "scribe_v1"), ("timestamps_granularity", "word"), ("tag_audio_events", "true")]
if a.lang: parts.append(("language_code", a.lang))
body = b"".join(f"--{b}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n\r\n{v}\r\n".encode() for k, v in parts)
body += f"--{b}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"clip.mp3\"\r\nContent-Type: audio/mpeg\r\n\r\n".encode()
body += open(wav, "rb").read() + f"\r\n--{b}--\r\n".encode()
os.remove(wav)
req = urllib.request.Request("https://api.elevenlabs.io/v1/speech-to-text", data=body, method="POST",
                             headers={"xi-api-key": key, "Content-Type": f"multipart/form-data; boundary={b}"})
r = json.load(urllib.request.urlopen(req, timeout=300))
words = [w for w in r.get("words", []) if w.get("type") in ("word", "audio_event")]
def mmss(x): return f"{int(x//60)}:{x%60:05.2f}"
print(f"language {r.get('language_code')}, {len(words)} words in {mmss(t0)}-{mmss(t1)} (times are source times)")
line, ends = [], []
for k, w in enumerate(words):
    s, e = t0 + w["start"], t0 + w["end"]
    line.append(w["text"] if w["type"] == "word" else f"[{w['text']}]")
    nxt = words[k + 1]["start"] + t0 if k + 1 < len(words) else None
    stop = w["type"] == "word" and w["text"].rstrip().endswith(("!", "?", "."))
    if nxt is None or nxt - e >= a.gap or stop:
        print(f"  {mmss(t0 + words[k - len(line) + 1]['start'])}-{mmss(e)}  {' '.join(line)}")
        cut = e + 0.5 if nxt is None or nxt >= e + 0.55 else nxt - 0.05
        note = "end of span" if nxt is None else (f"pause {nxt - e:.2f} s" if cut == e + 0.5 else f"next word at {mmss(nxt)}: cut before it, fade the tail 0.1 s")
        print(f"      -> candidate end {mmss(cut)} ({note})")
        ends.append(cut); line = []
if a.out:
    json.dump([dict(w, start=w["start"] + t0, end=w["end"] + t0) for w in words], open(a.out, "w"), indent=1)
