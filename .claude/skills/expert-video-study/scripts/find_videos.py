#!/usr/bin/env python3
"""List a creator's latest or most relevant videos (runs where YouTube is reachable: ay's PC, not the cloud).

  python find_videos.py --channel @xPetu --limit 40 --out list.tsv
  python find_videos.py --channel @xPetu --match "shen|jungle" --days 120 --full --out list.tsv
  python find_videos.py --search "best lightweight gaming mouse 2026" --limit 25 --out search.tsv

--channel takes @handle, a channel URL or a playlist URL. It lists uploads newest first (flat, one request).
--match keeps titles matching a regex (case-insensitive). --full fetches each kept video's page for exact upload
date, duration, views and chapters (one request each, spaced --sleep seconds apart; needed for --days).
Output TSV: id, upload_date, duration_s, views, title, url, channel, chapters (count). Never opens a browser.
A flat channel listing is already newest first (row 1 = newest) but has NO dates, channel or chapters: add --full
(one request per video) when you need them, e.g. to skip videos older than the current patch.
"""
import argparse, csv, datetime as dt, json, os, re, subprocess, sys, time, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import low_priority, run

ap = argparse.ArgumentParser()
g = ap.add_mutually_exclusive_group(required=True)
g.add_argument("--channel"); g.add_argument("--search")
ap.add_argument("--limit", type=int, default=40)
ap.add_argument("--match"); ap.add_argument("--days", type=int)
ap.add_argument("--shorts", action="store_true", help="list the channel's Shorts tab instead of Videos")
ap.add_argument("--full", action="store_true"); ap.add_argument("--sleep", type=float, default=6)
ap.add_argument("--out", required=True)
a = ap.parse_args()
low_priority()
YT = [sys.executable, "-m", "yt_dlp", "--ignore-config", "--no-warnings"]

def yt_blocked_hint(err):
    if "403" in err and ("proxy" in err.lower() or "Tunnel" in err):
        return "\nYouTube is blocked from cloud containers: run this on ay's PC through Remote Control (references/pc-runbook.md)."
    return ""

if a.channel:
    c = a.channel
    if c.startswith("@"):
        c = "https://www.youtube.com/" + c
    if "playlist?list=" not in c and not c.rstrip("/").endswith(("/videos", "/shorts", "/streams")):
        c = c.rstrip("/") + ("/shorts" if a.shorts else "/videos")
    src = c
else:
    src = f"ytsearch{a.limit}:{a.search}"

p = run(YT + ["--flat-playlist", "-J", "--playlist-end", str(a.limit), src], capture_output=True, text=True, encoding="utf-8")
if p.returncode:
    sys.exit("yt-dlp failed:\n" + p.stderr[-2000:] + yt_blocked_hint(p.stderr))
entries = json.loads(p.stdout).get("entries") or []
rows = []
for e in entries:
    title = e.get("title") or ""
    if a.match and not re.search(a.match, title, re.I):
        continue
    rows.append({"id": e.get("id"), "upload_date": e.get("upload_date") or "", "duration_s": e.get("duration") or "",
                 "views": e.get("view_count") or "", "title": title,
                 "url": e.get("url") if (e.get("url") or "").startswith("http") else f"https://www.youtube.com/watch?v={e.get('id')}",
                 "channel": e.get("channel") or e.get("uploader") or "", "chapters": ""})

if a.full or a.days:
    for i, r in enumerate(rows):
        q = run(YT + ["--skip-download", "-J", r["url"]], capture_output=True, text=True, encoding="utf-8")
        if q.returncode == 0:
            j = json.loads(q.stdout)
            r.update(upload_date=j.get("upload_date") or "", duration_s=j.get("duration") or "",
                     views=j.get("view_count") or "", channel=j.get("channel") or r["channel"],
                     chapters=len(j.get("chapters") or []))
        else:
            r["chapters"] = "ERR " + q.stderr.strip().splitlines()[-1][:80] if q.stderr.strip() else "ERR"
        if i < len(rows) - 1:
            time.sleep(a.sleep + random.uniform(0, a.sleep / 2))
    if a.days:
        cut = (dt.date.today() - dt.timedelta(days=a.days)).strftime("%Y%m%d")
        rows = [r for r in rows if r["upload_date"] and r["upload_date"] >= cut]

os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
with open(a.out, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()) if rows else ["id"], delimiter="\t")
    w.writeheader(); w.writerows(rows)
print(f"{len(rows)} videos -> {a.out}")
for n, r in enumerate(rows[:60], 1):
    print(f"{n:>3}  {r['upload_date'] or '(date: use --full)':>18}  {r['id']}  {r['duration_s']}s  {r['title'][:90]}")
