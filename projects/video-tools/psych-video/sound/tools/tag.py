# Label what is playing, window by window, with AST (AudioSet tags) and CLAP (our own mood words).
# Runs where the models are (ay's PC: D:\claude-downloads\models\). Low priority, CPU only.
# usage: python tag.py <models_dir> <refs_dir> <out_dir> [slug ...]
#   models_dir holds ast-finetuned-audioset-10-10-0.4593/ and clap-htsat-unfused/ (whole HF repo folders)
#   refs_dir holds <slug>/audio.mp3 ; writes <out_dir>/<slug>_tags.json
# needs: pip install transformers torch librosa soundfile
import sys, os, json, numpy as np, librosa, torch
from transformers import pipeline
torch.set_num_threads(2)
md, refs, out = sys.argv[1:4]; slugs = sys.argv[4:] or sorted(os.listdir(refs))
ast = pipeline("audio-classification", model=os.path.join(md, "ast-finetuned-audioset-10-10-0.4593"), device=-1)
clap = pipeline("zero-shot-audio-classification", model=os.path.join(md, "clap-htsat-unfused"), device=-1)
MOODS = ["calm lo-fi hip hop beat", "warm hopeful acoustic music", "sad emotional piano", "tense suspenseful music",
         "dark ambient drone", "epic orchestral music", "triumphant uplifting music", "upbeat energetic electronic music",
         "nervous ticking clock tension", "dreamy reflective synth pad", "aggressive trap beat", "no music, only speech"]
KEEP = ("music", "Music", "Whoosh", "swoosh", "Thump", "Boom", "Bang", "Crowd", "Cheering", "Applause", "Clapping",
        "Silence", "Heartbeat", "Tick", "Clock", "Bell", "Chime", "Ding", "Beep", "Sound effect", "Typing", "Camera",
        "Gunshot", "Explosion", "Laughter", "Glass", "Wind", "Rumble", "Drum", "Piano", "Synthesizer", "String",
        "Orchestra", "Choir", "Guitar", "Bass", "Speech", "Narration")
os.makedirs(out, exist_ok=True)
for s in slugs:
    f = os.path.join(refs, s, "audio.mp3")
    if not os.path.exists(f) or os.path.exists(os.path.join(out, f"{s}_tags.json")): continue
    y16, _ = librosa.load(f, sr=16000); y48, _ = librosa.load(f, sr=48000); L = len(y16) / 16000; rows = []
    for t in np.arange(0, L - 2, 5.0):
        a = ast(y16[int(t * 16000):int((t + 5) * 16000)], top_k=12)
        tags = [(r["label"], round(r["score"], 3)) for r in a if any(k in r["label"] for k in KEEP) and r["score"] > 0.05]
        row = dict(t=round(float(t), 1), ast=tags)
        if int(t) % 10 == 0:
            c = clap(y48[int(t * 48000):int((t + 10) * 48000)], candidate_labels=MOODS)
            row["mood"] = [(r["label"], round(r["score"], 3)) for r in c[:3]]
        rows.append(row)
    json.dump(dict(video=s, window_s=5, rows=rows), open(os.path.join(out, f"{s}_tags.json"), "w"), indent=0)
    print(s, len(rows), "windows", flush=True)
