#!/usr/bin/env python3
"""scratch_vo.py: a scratch voice for first drafts. Turns a script's lines into one WAV per line plus a lines.json the
edit engine reads, so the picture can be built and timed before ay records. Free and offline: Piper TTS with a voice
model from Hugging Face (rhasspy/piper-voices), or espeak-ng when Piper is not installed.

Scratch audio is NEVER published, uploaded or sent as a final. It is only for picture work; ay records the real voice
(ay-voiceover). The voice folder gets SCRATCH-VOICE-NEVER-PUBLISH.txt, so plan.py marks the timeline and qa_gate warns.

    pip install piper-tts                     # once per container (espeak-ng is the fallback: apt-get install espeak-ng)
    python3 scratch_vo.py SCRIPT.md --out <video>/scratch-vo [--voice en_GB-alan-medium] [--speed 1.0] [--only L3,L7]

Script format: the same as qa_gate's script copy, one line per row written as **L1.** text (## chapter headings and
everything else are skipped). Plain rows "L1. text", "L1: text" or "L1 | text" also work.

Out:
  <out>/vo/<id>.wav              one per line, 48 kHz stereo (the edit engine's vo root: "roots": {"vo": "<out>/vo"})
  <out>/lines.json               [{id, line, text}] (cut.json "lines": "<out>/lines.json" fills each item's text)
  <out>/cut-items.json           a talk item per line, to paste into a cut list and then give each its shots
  <out>/vo/SCRATCH-VOICE-NEVER-PUBLISH.txt
A line is voiced again only when its text changed (the text is kept in <out>/vo/<id>.txt), so after a script edit
only the changed lines are new. Voice models are cached in ~/.cache/piper-voices (or --models).
"""
import argparse, json, os, re, shutil, subprocess, sys, urllib.request, wave

HF = "https://huggingface.co/rhasspy/piper-voices/resolve/main"
ROW_MD = re.compile(r"^\*\*\[?([A-Za-z0-9][\w.-]*?)\]?\.?\*\*\s*(?:\*\([^)]*\)\*\s*)?(.+)$")
ROW_PLAIN = re.compile(r"^([A-Z]\d+[a-z]?(?:\.\d+)?)\s*(?:[.:|]\s+)(.+)$")


def parse(path):
    rows = []
    for raw in open(path, encoding="utf-8"):
        t = raw.strip()
        if not t or t.startswith("#"): continue
        m = ROW_MD.match(t) or ROW_PLAIN.match(t)
        if not m: continue
        lid, text = m.group(1).rstrip("."), m.group(2)
        text = re.sub(r"\[(changed|new|moved)[^\]]*\]", "", text, flags=re.I)
        text = re.sub(r"[*_`]", "", text).strip()
        if text: rows.append((lid, text))
    return rows


def model_files(voice, models):
    """en_GB-alan-medium -> (onnx, json), downloaded once from Hugging Face"""
    lang, name, quality = voice.split("-", 2)
    os.makedirs(models, exist_ok=True)
    out = []
    for ext in (".onnx", ".onnx.json"):
        p = os.path.join(models, voice + ext)
        if not os.path.exists(p) or os.path.getsize(p) < 1000:
            url = f"{HF}/{lang.split('_')[0]}/{lang}/{name}/{quality}/{voice}{ext}"
            print(f"downloading {url}")
            try:
                urllib.request.urlretrieve(url, p + ".part")
            except Exception as e:  # the proxy CA may only be known to curl
                print(f"  urllib failed ({e}); trying curl")
                subprocess.run(["curl", "-sSfL", "-o", p + ".part", url], check=True)
            os.replace(p + ".part", p)
        out.append(p)
    return out


def to_48k_stereo(src, dst):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-ar", "48000", "-ac", "2", dst], check=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("script")
    ap.add_argument("--out", required=True)
    ap.add_argument("--voice", default="en_GB-alan-medium", help="a Piper voice name (rhasspy/piper-voices); en_US-lessac-medium is the other clear one")
    ap.add_argument("--models", default=os.path.expanduser("~/.cache/piper-voices"))
    ap.add_argument("--speed", type=float, default=1.0, help="1.0 = the model's pace; 1.1 = 10%% faster (ay reads at about 2.6 words a second)")
    ap.add_argument("--engine", choices=("auto", "piper", "espeak"), default="auto")
    ap.add_argument("--only", default="", help="comma list of line ids to voice again")
    a = ap.parse_args()

    rows = parse(a.script)
    if not rows: sys.exit(f"0 lines parsed from {a.script}: write each line as **L1.** text")
    vo = os.path.join(a.out, "vo"); os.makedirs(vo, exist_ok=True)
    open(os.path.join(vo, "SCRATCH-VOICE-NEVER-PUBLISH.txt"), "w").write(
        "Scratch voice made by tools/scratch-vo for picture work. Never publish, upload or send as a final. ay records the real voice.\n")

    engine, voice = a.engine, None
    if engine in ("auto", "piper"):
        try:
            try: from piper_tts import PiperVoice, SynthesisConfig
            except ImportError: from piper import PiperVoice, SynthesisConfig
            onnx, cfg = model_files(a.voice, a.models)
            voice = PiperVoice.load(onnx, config_path=cfg); engine = "piper"
        except Exception as e:
            if engine == "piper": sys.exit(f"Piper failed: {e}")
            print(f"Piper not available ({e}); falling back to espeak-ng")
            engine = "espeak"
    if engine == "espeak" and not shutil.which("espeak-ng"):
        sys.exit("neither Piper (pip install piper-tts) nor espeak-ng (apt-get install espeak-ng) is installed")

    only = {x.strip() for x in a.only.split(",") if x.strip()}
    made = kept = 0
    lines, items = [], []
    for lid, text in rows:
        wav, txt = os.path.join(vo, f"{lid}.wav"), os.path.join(vo, f"{lid}.txt")
        same = os.path.exists(wav) and os.path.exists(txt) and open(txt, encoding="utf-8").read() == text
        if same and lid not in only:
            kept += 1
        else:
            tmp = wav + ".raw.wav"
            if engine == "piper":
                with wave.open(tmp, "wb") as wf:
                    voice.synthesize_wav(text, wf, syn_config=SynthesisConfig(length_scale=1.0 / a.speed))
            else:
                subprocess.run(["espeak-ng", "-v", "en-gb", "-s", str(int(165 * a.speed)), "-w", tmp, text], check=True)
            to_48k_stereo(tmp, wav); os.remove(tmp)
            open(txt, "w", encoding="utf-8").write(text); made += 1
        lines.append(dict(id=lid, line=lid, text=text))
        items.append(dict(kind="talk", id=lid, vo=f"vo/{lid}.wav", text=text, shots=[{"visual": {"type": "words", "lines": [{"t0": 0, "t1": 99, "text": "PLACEHOLDER " + lid}]}, "weight": 1}]))
    json.dump(lines, open(os.path.join(a.out, "lines.json"), "w"), indent=1)
    json.dump(items, open(os.path.join(a.out, "cut-items.json"), "w"), indent=1)
    secs = 0.0
    for lid, _ in rows:
        with wave.open(os.path.join(vo, f"{lid}.wav")) as w: secs += w.getnframes() / w.getframerate()
    words = sum(len(t.split()) for _, t in rows)
    print(f"engine: {engine}{' (' + a.voice + ')' if engine == 'piper' else ''}; {len(rows)} lines, {made} voiced, {kept} unchanged; "
          f"{secs:.1f} s of scratch voice, {words / max(secs, 0.1):.2f} words a second")
    print(f"-> {vo}/<id>.wav, {a.out}/lines.json, {a.out}/cut-items.json. SCRATCH ONLY: never publish.")


if __name__ == "__main__":
    main()
