# Scribe JSON -> readable transcript with [mm:ss] per line; the narrator is the most frequent speaker, others get ">>".
# usage: python3 scribe_to_txt.py scribe.json transcript.txt   (header line says "Video B": edit for your pack)
import json, sys, collections
r = json.load(open(sys.argv[1])); out = sys.argv[2]
ws = [w for w in r["words"] if w["type"] == "word"]
cnt = collections.Counter(w.get("speaker_id") for w in ws)
nar = cnt.most_common(1)[0][0]
print(cnt.most_common(6))
lines, cur = [], []
def flush():
    if cur:
        sp = cur[0].get("speaker_id"); t = cur[0]["start"]
        txt = " ".join(w["text"] for w in cur).replace(" ,", ",")
        lines.append(f"[{int(t//60):02d}:{int(t%60):02d}] " + ("" if sp == nar else ">> ") + txt)
for i, w in enumerate(ws):
    if cur and (w.get("speaker_id") != cur[-1].get("speaker_id") or w["start"] - cur[-1]["end"] > 0.7 or
                (len(cur) >= 10 and cur[-1]["text"].endswith((".", "?", "!"))) or len(cur) >= 22):
        flush(); cur = []
    cur.append(w)
flush()
open(out, "w").write("Video B transcript: speech-to-text of the finished video (ElevenLabs Scribe, speaker-separated). Lines starting >> are other voices (casters, players, interview clips), not the narrator.\n" + "\n".join(lines) + "\n")
print(len(lines))
