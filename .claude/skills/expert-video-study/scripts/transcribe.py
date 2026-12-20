#!/usr/bin/env python3
"""Timestamped transcript of one video: captions first, speech-to-text from the audio when captions are missing.

  python transcribe.py <video folder from fetch.py | audio/video file> [--vocab "Shen, Sundered Sky, PAW3950"]
         [--model small|medium|large-v3] [--engine auto|captions|whisper|scribe] [--lang en] [--url URL]

Writes transcript.md next to the input: a header (title, channel, upload date, link, and WHERE the words came from)
and one line every ~20 s: "[m:ss](link at that second) words". Also transcript.json (segments with start/end s).

Engines
  captions  the creator's own captions (info.json "subtitles") beat YouTube auto captions; both beat speech-to-text.
  whisper   faster-whisper on CPU, IN THE CLOUD (free; models from huggingface.co; small: 15:53 of speech in ~6 min on
            4 cloud cores). Never run this on ay's PC unless ay asks for it in words.
            --vocab feeds the niche names (champions, items, sensors, mouse models) as a prompt, which fixes most
            misspellings of jargon. Still check every name you quote against a real source.
  scribe    ElevenLabs Speech to Text (needs ELEVENLABS_API_KEY in the environment; never written anywhere).
"""
import argparse, glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import label, low_priority

ap = argparse.ArgumentParser()
ap.add_argument("src"); ap.add_argument("--vocab", default=""); ap.add_argument("--model", default="small")
ap.add_argument("--engine", default="auto"); ap.add_argument("--lang"); ap.add_argument("--url")
ap.add_argument("--chunk", type=float, default=20.0)
a = ap.parse_args()
low_priority()

d = a.src if os.path.isdir(a.src) else os.path.dirname(os.path.abspath(a.src))
info = {}
if os.path.exists(os.path.join(d, "info.json")):
    info = json.load(open(os.path.join(d, "info.json"), encoding="utf-8"))
url = a.url or info.get("webpage_url") or (f"https://www.youtube.com/watch?v={info['id']}" if info.get("id") else "")
lang = a.lang or (info.get("language") or "en")[:2]


def ts(s):
    h, m, r = s.split(":"); return int(h) * 3600 + int(m) * 60 + float(r)


def from_vtt(path):
    """words with times. Auto captions carry per-word <time> tags; manual ones are whole cues."""
    src = open(path, encoding="utf-8").read()
    words, seen_cues = [], set()
    for b in re.split(r"\n\n+", src):
        m = re.search(r"(\d+:\d\d:\d\d\.\d+) --> (\d+:\d\d:\d\d\.\d+)", b)
        if not m: continue
        body = [l for l in b.split("\n") if "-->" not in l and l.strip()]
        tagged = [l for l in body if "<c>" in l or re.search(r"<\d\d:\d\d", l)]
        if tagged:
            line = tagged[-1]
            t = ts(m.group(1))
            for piece in re.split(r"(<\d+:\d\d:\d\d\.\d+>)", line):
                if re.fullmatch(r"<\d+:\d\d:\d\d\.\d+>", piece):
                    t = ts(piece[1:-1]); continue
                for w in re.sub(r"<[^>]+>", "", piece).split():
                    words.append((t, w))
        elif not any("<c>" in x for x in src[:5000].split("\n")):      # a manual caption file: whole cues
            text = " ".join(re.sub(r"<[^>]+>", "", l).strip() for l in body)
            key = (m.group(1), text)
            if text and key not in seen_cues:
                seen_cues.add(key)
                for w in text.split():
                    words.append((ts(m.group(1)), w))
    return words


def pick_vtt():
    vtts = sorted(glob.glob(os.path.join(d, "*.vtt")))
    if not vtts: return None, None
    manual = set((info.get("subtitles") or {}).keys())
    for v in vtts:
        code = os.path.basename(v).split(".")[-2]
        if code in manual: return v, f"creator's own captions ({code})"
    return vtts[0], f"YouTube auto captions ({os.path.basename(vtts[0]).split('.')[-2]})"


def audio_file():
    if not os.path.isdir(a.src): return a.src
    for pat in ("audio.*", "video.mp4", "*.mp4", "*.webm", "*.m4a", "*.opus", "*.mp3"):
        hit = [h for h in glob.glob(os.path.join(d, pat)) if not h.endswith((".json", ".part"))]
        if hit: return hit[0]
    sys.exit("no audio in " + d)


words, source = [], ""
if a.engine in ("auto", "captions"):
    v, source = pick_vtt()
    if v: words = from_vtt(v)
    elif a.engine == "captions": sys.exit("no captions in " + d)
if not words and a.engine in ("auto", "whisper"):
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        sys.exit("faster-whisper is not installed. In the CLOUD (never on ay's PC): python3 -m venv /tmp/evs && "
                 "/tmp/evs/bin/pip install -q faster-whisper pillow, then run this with /tmp/evs/bin/python -I")
    mdl = a.model
    if mdl == "small" and os.path.isfile("/tmp/whisper-small/model.bin"):
        mdl = "/tmp/whisper-small"   # the copy from ay's PC (cloud_whisper_check.py --join), loaded offline
    m = WhisperModel(mdl, device="cpu", compute_type="int8", cpu_threads=max(1, (os.cpu_count() or 2) - 1))
    kw = dict(language=lang, vad_filter=True, word_timestamps=True, beam_size=5)
    if a.vocab:
        kw["initial_prompt"] = "Glossary: " + a.vocab + "."
        kw["hotwords"] = a.vocab
    # decode with ffmpeg ourselves (16 kHz mono float), so a PyAV version clash can't break it
    import numpy as np, subprocess
    from _common import ffmpeg
    pcm = subprocess.run([ffmpeg(), "-nostdin", "-v", "error", "-i", audio_file(), "-vn", "-ac", "1", "-ar", "16000",
                          "-f", "f32le", "-"], capture_output=True, check=True).stdout
    audio = np.frombuffer(pcm, dtype=np.float32)
    try:
        segs, _ = m.transcribe(audio, **kw)
    except TypeError:
        kw.pop("hotwords", None); segs, _ = m.transcribe(audio, **kw)
    for s in segs:
        for w in (s.words or []):
            words.append((w.start, w.word.strip()))
    source = f"speech-to-text: faster-whisper {a.model}" + (f", vocab: {a.vocab}" if a.vocab else "")
if not words and a.engine == "scribe":
    import subprocess, tempfile, urllib.request, uuid
    key = os.environ.get("ELEVENLABS_API_KEY") or sys.exit("ELEVENLABS_API_KEY not set")
    mp3 = tempfile.mktemp(suffix=".mp3")
    from _common import ffmpeg
    subprocess.run([ffmpeg(), "-nostdin", "-v", "error", "-i", audio_file(), "-vn", "-ac", "1", "-b:a", "48k", mp3], check=True)
    b = uuid.uuid4().hex
    body = b"".join([f"--{b}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n\r\n{v}\r\n".encode() for k, v in
                     [("model_id", "scribe_v1"), ("timestamps_granularity", "word")]])
    body += f"--{b}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"a.mp3\"\r\nContent-Type: audio/mpeg\r\n\r\n".encode()
    body += open(mp3, "rb").read() + f"\r\n--{b}--\r\n".encode()
    r = urllib.request.Request("https://api.elevenlabs.io/v1/speech-to-text", data=body, method="POST",
                               headers={"xi-api-key": key, "Content-Type": f"multipart/form-data; boundary={b}"})
    j = json.load(urllib.request.urlopen(r, timeout=600)); os.remove(mp3)
    words = [(w["start"], w["text"].strip()) for w in j.get("words", []) if w.get("type") == "word"]
    source = "speech-to-text: ElevenLabs Scribe"
if not words:
    sys.exit("no words (no captions and no engine ran)")

# group into ~chunk-second lines, breaking after sentence ends when possible
lines, cur, t0 = [], [], words[0][0]
for t, w in words:
    if cur and t - t0 >= a.chunk and re.search(r"[.!?]$", cur[-1]) or (cur and t - t0 >= a.chunk * 1.6):
        lines.append((t0, " ".join(cur))); cur, t0 = [], t
    cur.append(w)
if cur: lines.append((t0, " ".join(cur)))


def link(t):
    if not url: return label(t)
    sep = "&" if "?" in url else "?"
    return f"[{label(t)}]({url}{sep}t={int(t)}s)"


head = [f"# {info.get('title', os.path.basename(a.src))}", "",
        f"- Creator: {info.get('channel') or info.get('uploader') or '?'}",
        f"- Uploaded: {info.get('upload_date', '?')}  |  length {label(info.get('duration') or words[-1][0])}  |  views {info.get('view_count', '?')}",
        f"- Link: {url or '?'}", f"- Words from: {source}", f"- Words: {len(words)}", ""]
with open(os.path.join(d, "transcript.md"), "w", encoding="utf-8") as f:
    f.write("\n".join(head) + "\n" + "\n".join(f"{link(t)} {s}" for t, s in lines) + "\n")
json.dump({"source": source, "url": url, "words": words}, open(os.path.join(d, "transcript.json"), "w", encoding="utf-8"))
print(f"{len(words)} words, {len(lines)} lines, from {source} -> {os.path.join(d, 'transcript.md')}")
