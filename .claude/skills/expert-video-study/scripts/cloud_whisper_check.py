"""Day-one transcription test, run IN THE CLOUD container (never on ay's PC).

usage: /tmp/evs/bin/python -I cloud_whisper_check.py [--join DIR] [--model-dir DIR]

It transcribes the bundled 6 s clip (check-speech.mp3, our own scratch read) and prints one line:
  PASS route=huggingface   the Whisper model downloads from huggingface.co in this container
  PASS route=pc-copy       Hugging Face is blocked here, the model copy from ay's PC works offline
  FAIL <reason> NEXT: <step>

Routes, in order:
  1. /tmp/whisper-small already holds a model (or --model-dir): load it offline, no network.
  2. faster-whisper "small" from huggingface.co.
  3. Hugging Face blocked: the copy on ay's PC, Documents\\expert-study\\whisper-model-small\\ (config.json,
     tokenizer.json, vocabulary.txt, model.bin.part00-02, about 484 MB). Stage those 6 files with
     device_stage_files (Documents is approved; no new folder request), then run this with
     --join <staged folder>: it joins the parts into /tmp/whisper-small, checks the md5 and tests it.
     transcribe.py then uses /tmp/whisper-small by itself.
Never install or run Whisper on ay's PC as a fallback. If faster-whisper won't even install (pypi blocked),
use transcribe.py --engine scribe when ELEVENLABS_API_KEY is set, and tell the coordinator which hosts are blocked.
"""
import argparse, os, shutil, subprocess, sys, hashlib

HERE = os.path.dirname(os.path.abspath(__file__))
CLIP = os.path.join(HERE, "check-speech.mp3")
if not os.path.exists(CLIP):  # public repo copy: the clip lives in the shared folder
    CLIP = "/mnt/project-files/skills-private/expert-video-study/scripts/check-speech.mp3"
LOCAL = "/tmp/whisper-small"
MODEL_MD5 = "4c1a36b9f6798403fedd8314e8bd074a"   # model.bin joined from the PC parts (checked 14 Dec 2026)
WANT = ("mid", "laner")
PARTS = ["model.bin.part00", "model.bin.part01", "model.bin.part02"]
SMALL = ["config.json", "tokenizer.json", "vocabulary.txt"]


def fail(why, nxt):
    print(f"FAIL {why} NEXT: {nxt}")
    sys.exit(1)


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def join(src):
    missing = [f for f in PARTS + SMALL if not os.path.isfile(os.path.join(src, f))]
    if missing:
        fail("staged folder is missing " + ", ".join(missing),
             "stage all 6 files of Documents\\expert-study\\whisper-model-small\\ (wait for each to finish arriving)")
    os.makedirs(LOCAL, exist_ok=True)
    with open(os.path.join(LOCAL, "model.bin"), "wb") as out:
        for p in PARTS:
            with open(os.path.join(src, p), "rb") as f:
                shutil.copyfileobj(f, out, 1 << 22)
    for f in SMALL:
        shutil.copy(os.path.join(src, f), LOCAL)
    got = md5(os.path.join(LOCAL, "model.bin"))
    if got != MODEL_MD5:
        fail(f"joined model.bin md5 {got} is not {MODEL_MD5}", "a part was still arriving: re-stage the parts and join again")


def test(model):
    from faster_whisper import WhisperModel
    pcm = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", CLIP, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    import numpy as np
    m = WhisperModel(model, device="cpu", compute_type="int8")
    segs, _ = m.transcribe(np.frombuffer(pcm, dtype=np.float32), language="en")
    text = " ".join(s.text.strip() for s in segs).lower()
    return all(w in text for w in WANT), text


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--join", help="folder holding the 6 staged files from ay's PC")
    ap.add_argument("--model-dir", help="a faster-whisper model folder to test instead of /tmp/whisper-small")
    a = ap.parse_args()
    try:
        import faster_whisper  # noqa: F401
    except ImportError:
        fail("faster-whisper is not installed",
             "python3 -m venv /tmp/evs && /tmp/evs/bin/pip install -q faster-whisper pillow (needs pypi.org and "
             "files.pythonhosted.org); if pip is refused, use transcribe.py --engine scribe with ELEVENLABS_API_KEY "
             "and tell the coordinator the hosts")
    if a.join:
        join(a.join)
    local = a.model_dir or LOCAL
    if os.path.isfile(os.path.join(local, "model.bin")):
        os.environ["HF_HUB_OFFLINE"] = "1"
        ok, text = test(local)
        if ok:
            print(f"PASS route=pc-copy model={local} (offline) heard: {text[:80]}")
            return
        fail(f"local model gave a wrong transcript: {text[:80]}", "re-stage and --join again")
    os.environ.setdefault("HF_HUB_ETAG_TIMEOUT", "15")
    os.environ.setdefault("HF_HUB_DOWNLOAD_TIMEOUT", "60")
    try:
        ok, text = test("small")
    except Exception as e:  # blocked host, throttling, partial download
        fail(f"Hugging Face download failed here ({type(e).__name__}: {str(e)[:120]})",
             "stage Documents\\expert-study\\whisper-model-small\\ (6 files) from ay's PC with device_stage_files, "
             "then rerun with --join /mnt/user-data/uploads/Documents/expert-study/whisper-model-small. "
             "Never run Whisper on ay's PC.")
    if ok:
        print(f"PASS route=huggingface heard: {text[:80]}")
    else:
        fail(f"wrong transcript: {text[:80]}", "check ffmpeg and the clip")


if __name__ == "__main__":
    main()
