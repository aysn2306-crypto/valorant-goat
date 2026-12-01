"""Scratch narrator for the psychology video draft (not ay's voice; ay records the final).
Run on ay's PC:  python make_vo.py lines-draft3.json OUTDIR
Needs:  python -m pip install edge-tts
One MP3 per line, named by line id, plus timing.csv (id, seconds)."""
import asyncio, csv, json, os, subprocess, sys
import edge_tts
VOICE, RATE = "en-GB-RyanNeural", "+4%"
async def main(src, out):
    os.makedirs(out, exist_ok=True)
    rows = []
    for line in json.load(open(src, encoding="utf-8")):
        path = os.path.join(out, f"{line['id']}.mp3")
        if not os.path.exists(path):
            await edge_tts.Communicate(line["text"], VOICE, rate=RATE).save(path)
        dur = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                             capture_output=True, text=True).stdout.strip()
        rows.append((line["id"], dur)); print(line["id"], dur, flush=True)
    with open(os.path.join(out, "timing.csv"), "w", newline="") as f:
        csv.writer(f).writerows([("id", "seconds")] + rows)
asyncio.run(main(sys.argv[1], sys.argv[2]))
