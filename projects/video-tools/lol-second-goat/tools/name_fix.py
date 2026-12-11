"""Whisper misspells player names in every take; the audio says the right names. Fix the words in a vo-timing.json
so graphics cue on the right word. Usage: python3 name_fix.py vo-timing.json [audio path to set]"""
import json, re, sys
p = sys.argv[1]; d = json.load(open(p))
G = {"trovy": "Chovy", "trovee": "Chovy", "trove": "Chovy", "trollvie": "Chovy", "chovys": "Chovy's", "night": "Knight",
     "zeko": "Zeka", "zekker": "Zeka", "zekka": "Zeka", "dorat": "Doran", "perks": "Perkz", "benji": "Bengi", "benjis": "Bengi's",
     "genji": "Gen.G", "groom": "Guma", "goomer": "Guma", "baker": "Faker", "bakers": "Faker's", "hika": "Faker", "tears": "tiers",
     "awards": "Worlds"}
PER_LINE = {"21": {"cuts": "counts"}, "37": {"rule": "Ruler"}, "49": {"trophys": "Chovy's", "trophy": "Chovy"},
            "7": {"trophy": "Chovy"}, "43": {"fake": "Faker's"}, "68": {"world": "Worlds"}, "33": {"troy": "Chovy"}}
for l in d["lines"]:
    m = dict(G, **PER_LINE.get(l["line"], {}))
    ws = []
    for i, w in enumerate(l["words"]):
        k = re.sub(r"[^a-z0-9]", "", w["w"].lower()); tail = re.sub(r"^.*?([.,?!]*)$", r"\1", w["w"])
        if k == "yushi" and ws and re.sub(r"[^a-z]", "", ws[-1]["w"].lower()) in ("guma", "gumayusi"): ws[-1]["w"] = "Gumayusi" + tail; continue
        if l["line"] == "30b" and w["w"].strip(",.") in ("-6", "-9"): continue
        if l["line"] == "30b" and w["w"].strip(",.") == "3": w["w"] = "369"
        if k in m and not (k == "night" and l["line"] in ()):
            w["w"] = m[k] + tail
        ws.append(w)
    l["words"] = ws
if len(sys.argv) > 2: d["audio"] = sys.argv[2]
json.dump(d, open(p, "w"), indent=1)
