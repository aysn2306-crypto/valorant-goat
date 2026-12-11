"""Small Leaguepedia cargo client with a polite delay and a file cache.
    python3 lp_cargo.py  (imported by the draft scripts)"""
import json, os, time, hashlib, urllib.parse, urllib.request
CACHE = "/tmp/claude-0/-home-user/d7d031d8-8664-5345-819f-cde06b3b1fdf/scratchpad/lpcache"
os.makedirs(CACHE, exist_ok=True)
def q(tables, fields, where="", join_on="", order_by="", limit=500, offset=0, group_by=""):
    p = dict(action="cargoquery", format="json", tables=tables, fields=fields, where=where,
             join_on=join_on, order_by=order_by, limit=limit, offset=offset, group_by=group_by)
    url = "https://lol.fandom.com/api.php?" + urllib.parse.urlencode(p)
    h = os.path.join(CACHE, hashlib.md5(url.encode()).hexdigest() + ".json")
    if os.path.exists(h): return json.load(open(h))
    for attempt in range(6):
        try:
            r = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "research-script"}), timeout=60)
            d = json.load(r)
            if "error" in d:
                time.sleep(10 * (attempt + 1)); continue
            rows = [x["title"] for x in d.get("cargoquery", [])]
            json.dump(rows, open(h, "w")); time.sleep(1.5); return rows
        except Exception as e:
            time.sleep(10 * (attempt + 1))
    raise RuntimeError("cargo failed: " + url[:200])
def qall(tables, fields, where="", join_on="", order_by=""):
    out, off = [], 0
    while True:
        rows = q(tables, fields, where, join_on, order_by, 500, off); out += rows
        if len(rows) < 500: return out
        off += 500
