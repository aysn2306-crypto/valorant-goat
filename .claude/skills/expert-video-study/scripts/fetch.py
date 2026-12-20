#!/usr/bin/env python3
"""Batch download for a study, on ay's PC, in the background (BelowNormal priority, no windows, no browser).
The PC only downloads and zips: transcription runs in the cloud (transcribe.py), never here.

  python fetch.py --out "%USERPROFILE%\\Documents\\expert-study\\league-builds" --list list.tsv
  python fetch.py --out D:\\study\\mice --ids dQw4w9WgXcQ https://youtu.be/xxxx
  python fetch.py --out ... --ids ID --video                    # also 720p picture (when visuals matter)
  python fetch.py --out ... --ids ID --sections "3:10-4:05,7:40-8:00"   # picture for those spans only

Per video it makes <out>/<upload_date>_<id>/ with:
  audio.<ext>        speech only, small opus (~0.4 MB a minute): the input for transcribe.py when captions fail
  info.json, description.txt, chapters.txt   title, date, channel, views, the creator's own chapters and links
  <lang>.vtt         captions (creator's own first, else YouTube auto), fetched in a SECOND, slow pass
  video.mp4 / span_*.mp4   only with --video / --sections
and <out>/status.tsv (one row per video: audio, captions, video, error).

DEFAULT = audio + page info only, then transcribe the audio in the cloud (lesson from the 8-video Zane batch, 12 Dec:
caption requests hit HTTP 429 after 2 videos and stalled the whole batch). --captions adds a slow caption pass
(waits --cap-gap s between videos, stops after two 429s in a row); worth it only for 1-3 videos or a non-English
creator whose own captions you need. --zip packs every light file (audio, info, description, chapters, vtt, frame
sheets; never video) into ONE zip, so the cloud pulls it in one transfer. Re-running skips what is already there.
"""
import argparse, csv, glob, json, os, random, re, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import low_priority, run, ffmpeg

ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True)
ap.add_argument("--list", help="TSV from find_videos.py (column id or url)")
ap.add_argument("--ids", nargs="*", default=[])
ap.add_argument("--video", action="store_true"); ap.add_argument("--sections")
ap.add_argument("--lang", default="en", help="caption language of the creator (en, ko, fr...)")
ap.add_argument("--captions", action="store_true", help="also try YouTube captions (slow pass; off by default)")
ap.add_argument("--zip", action="store_true", help="pack every light output into <out>/<name>-light.zip for ONE transfer")
ap.add_argument("--cap-gap", type=float, default=45); ap.add_argument("--gap", type=float, default=8)
a = ap.parse_args()
low_priority()
out = os.path.expandvars(os.path.expanduser(a.out)); os.makedirs(out, exist_ok=True)
log = open(os.path.join(out, "fetch.log"), "a", encoding="utf-8")
YT = [sys.executable, "-m", "yt_dlp", "--ignore-config", "--no-warnings", "--no-progress", "--no-playlist"]
try:
    YT += ["--ffmpeg-location", os.path.dirname(ffmpeg())]
except SystemExit:
    pass


def say(*x):
    s = time.strftime("%H:%M:%S ") + " ".join(str(i) for i in x)
    print(s); log.write(s + "\n"); log.flush()


def vid_id(u):
    m = re.search(r"(?:v=|youtu\.be/|shorts/|live/)([\w-]{11})", u)
    return m.group(1) if m else (u if re.fullmatch(r"[\w-]{11}", u) else None)


ids = [vid_id(x) for x in a.ids]
if a.list:
    for r in csv.DictReader(open(a.list, encoding="utf-8"), delimiter="\t"):
        ids.append(vid_id(r.get("id") or r.get("url") or ""))
ids = [i for i in dict.fromkeys(ids) if i]
if not ids:
    sys.exit("no video ids")
say(f"batch of {len(ids)} -> {out}")
status = {}


def folder(i):
    hit = glob.glob(os.path.join(out, f"*_{i}"))
    return hit[0] if hit else None


# pass 1: audio + page info (one request each)
for n, i in enumerate(ids):
    url = f"https://www.youtube.com/watch?v={i}"
    d = folder(i)
    st = status.setdefault(i, {"id": i, "audio": "", "captions": "", "video": "", "error": ""})
    if d and glob.glob(os.path.join(d, "audio.*")):
        st["audio"] = "have"; continue
    tmp = os.path.join(out, f"_new_{i}"); os.makedirs(tmp, exist_ok=True)
    p = run(YT + ["-f", "249/250/ba[acodec=opus]/ba/b", "-o", os.path.join(tmp, "audio.%(ext)s"),
                  "--write-info-json", "--write-description", "-o", "infojson:" + os.path.join(tmp, "info"),
                  "-o", "description:" + os.path.join(tmp, "description"), url],
            capture_output=True, text=True, encoding="utf-8", errors="replace")
    if p.returncode:
        st["error"] = (p.stderr.strip().splitlines() or ["?"])[-1][:200]; say("FAIL audio", i, st["error"])
        if "403" in p.stderr and ("proxy" in p.stderr.lower() or "Tunnel" in p.stderr):
            sys.exit("YouTube is blocked from cloud containers: run fetch.py on ay's PC through Remote Control (references/pc-runbook.md)")
        if re.search(r"n challenge|signature|JavaScript runtime|js runtime", p.stderr, re.I):
            say('hint: python -m pip install -U "yt-dlp[default]" (and Deno if it still fails), inside ay\'s typed OK')
        continue
    ij = glob.glob(os.path.join(tmp, "info*.json"))
    if not ij:
        st["error"] = "no info.json"; say("FAIL info", i); continue
    j = json.load(open(ij[0], encoding="utf-8")); os.remove(ij[0])
    for k in ("formats", "thumbnails", "automatic_captions", "requested_formats", "heatmap", "http_headers", "_format_sort_fields"):
        j.pop(k, None)
    j["subtitles"] = {k: [] for k in (j.get("subtitles") or {})}       # keep only which caption languages exist
    json.dump(j, open(os.path.join(tmp, "info.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    # speech needs little: re-encode to 32 kbps mono opus (~0.25 MB a minute) so the transfer stays small
    try:
        src = [x for x in glob.glob(os.path.join(tmp, "audio.*")) if not x.endswith(".part")][0]
        dst = os.path.join(tmp, "speech.opus")
        r = run([ffmpeg(), "-nostdin", "-v", "error", "-y", "-i", src, "-vn", "-ac", "1", "-c:a", "libopus", "-b:a", "32k", dst])
        if r.returncode == 0 and os.path.getsize(dst) > 10000:
            os.remove(src); os.replace(dst, os.path.join(tmp, "audio.opus"))
    except Exception as e:
        say("audio shrink skipped", e)
    for ds in glob.glob(os.path.join(tmp, "description*")):
        if not ds.endswith(".txt"):
            os.replace(ds, os.path.join(tmp, "description.txt"))
    with open(os.path.join(tmp, "chapters.txt"), "w", encoding="utf-8") as f:
        for c in j.get("chapters") or []:
            t = int(c["start_time"]); f.write(f"{t//60}:{t%60:02d}\t{c['title']}\n")
    d = os.path.join(out, f"{j.get('upload_date', '00000000')}_{i}")
    if os.path.exists(d):
        for x in os.listdir(tmp): os.replace(os.path.join(tmp, x), os.path.join(d, x))
        os.rmdir(tmp)
    else:
        os.replace(tmp, d)
    st["audio"] = "ok"; say("audio ok", i, j.get("channel"), "|", j.get("title"), "|", j.get("duration"), "s")
    if n < len(ids) - 1: time.sleep(a.gap + random.uniform(0, a.gap))

# pass 2: picture, only when asked
if a.video or a.sections:
    for i in ids:
        d = folder(i); st = status[i]
        if not d: continue
        if a.video and not os.path.exists(os.path.join(d, "video.mp4")):
            p = run(YT + ["-f", "bv*[height<=720][ext=mp4]/bv*[height<=720]/b[height<=720]", "-o", os.path.join(d, "video.%(ext)s"),
                          f"https://www.youtube.com/watch?v={i}"], capture_output=True, text=True, encoding="utf-8", errors="replace")
            st["video"] = "ok" if p.returncode == 0 else "FAIL"
        if a.sections:
            for k, span in enumerate(a.sections.split(",")):
                p = run(YT + ["-f", "bv*[height<=1080][ext=mp4]/bv*[height<=1080]", "--download-sections", "*" + span.strip(),
                              "--force-keyframes-at-cuts", "-o", os.path.join(d, f"span_{k+1:02d}_{span.strip().replace(':', '.')}.%(ext)s"),
                              f"https://www.youtube.com/watch?v={i}"], capture_output=True, text=True, encoding="utf-8", errors="replace")
                st["video"] += f" span{k+1}:" + ("ok" if p.returncode == 0 else "FAIL")
        say("video", i, st["video"]); time.sleep(a.gap)

# pass 3: captions, slow, stop after two 429s in a row
blocked = 0
if a.captions:
    for n, i in enumerate(ids):
        d = folder(i); st = status[i]
        if not d: continue
        if glob.glob(os.path.join(d, "*.vtt")):
            st["captions"] = "have"; continue
        if blocked >= 2:
            st["captions"] = "blocked (transcribe audio)"; continue
        langs = f"{a.lang},{a.lang}-orig,{a.lang}-US,{a.lang}-GB"
        p = run(YT + ["--skip-download", "--write-subs", "--write-auto-subs", "--sub-langs", langs, "--sub-format", "vtt",
                      "--sleep-subtitles", "5", "-o", os.path.join(d, "cap"), f"https://www.youtube.com/watch?v={i}"],
                capture_output=True, text=True, encoding="utf-8", errors="replace")
        got = glob.glob(os.path.join(d, "cap*.vtt"))
        if got:
            # prefer the creator's own captions over auto ones: yt-dlp writes both under the same lang if present
            blocked = 0; st["captions"] = ",".join(os.path.basename(g) for g in got)
        elif "429" in p.stderr:
            blocked += 1; st["captions"] = "429 (transcribe audio)"
        else:
            st["captions"] = "none (transcribe audio)"
        say("captions", i, st["captions"])
        if n < len(ids) - 1: time.sleep(a.cap_gap + random.uniform(0, a.cap_gap / 2))

sp = os.path.join(out, "status.tsv"); prev = {}
if os.path.exists(sp):
    prev = {r["id"]: r for r in csv.DictReader(open(sp, encoding="utf-8"), delimiter="\t")}
for i, st in status.items():
    old = prev.get(i, {})
    prev[i] = {k: (st.get(k) if st.get(k) not in ("", "have") or not old.get(k) else old.get(k)) for k in ["id", "audio", "captions", "video", "error"]}
with open(sp, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["id", "audio", "captions", "video", "error"], delimiter="\t")
    w.writeheader(); w.writerows(prev.values())
if a.zip:
    import zipfile
    zp = os.path.join(out, os.path.basename(out.rstrip("\\/")) + "-light.zip")
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_STORED) as z:
        for root, _, files in os.walk(out):
            for fn in files:
                full = os.path.join(root, fn)
                if full == zp or fn.endswith((".mp4", ".mkv", ".part", ".zip")) or "_new_" in root: continue
                z.write(full, os.path.relpath(full, out))
    say("zip", zp, round(os.path.getsize(zp) / 1e6, 1), "MB")
say("DONE", sum(1 for s in status.values() if s["audio"] in ("ok", "have")), "of", len(ids), "have audio")
