# Builds sound/REF-MAPS.md from data/<slug>.json + data/<slug>_cues.json: one table of measures for every measured
# video, then per video its music cues (what kind of music, when) and its real music drops with the words around them.
# usage: python summarize.py <data_dir> <out_md>
import sys, json, glob, os
D, OUT = sys.argv[1:3]
rows, parts = [], []
for f in sorted(glob.glob(os.path.join(D, "*_cues.json"))):
    s = os.path.basename(f)[:-10]; a = json.load(open(os.path.join(D, s + ".json"))); c = json.load(open(f))["cues"]
    lv = a["levels"]; L = float(lv["length"].split(":")[0]) + float(lv["length"].split(":")[1]) / 60
    real = [d for d in a["drops"] if d["dur_s"] >= 0.6 and (d["back_vs_before_db"] is None or d["back_vs_before_db"] > -10)]
    strong = [e for e in a["sfx_like"] if e["above_db"] >= 18]
    iso = [e for e in strong if all(abs(e["t_s"] - o["t_s"]) > 3 for o in strong if o is not e)]
    changes = sum(1 for i in range(1, len(c)) if c[i]["key"] != c[i - 1]["key"] or abs(c[i]["tempo_bpm"] - c[i - 1]["tempo_bpm"]) > 15)
    keys = sum(x["dur_s"] for x in c if x["mode"] == "minor") / max(1, sum(x["dur_s"] for x in c)) * 100
    rows.append(f"| {s} | {lv['length']} | {lv['integrated_lufs']} | {lv['voice_minus_music_db']} | {lv['music_gap_rise_db']} | "
                f"{lv['music_present_pct']} | {len(real)} ({len(real)/L:.1f}/min) | {changes} ({changes/L*10:.1f}/10 min) | {keys:.0f}% | {len(iso)} ({len(iso)/L:.1f}/min) |")
    p = [f"### {s} ({lv['length']})", "", "Music cues (machine estimate: tempo and key can be off by a step; 'feel' = brightness, busyness, drums):", ""]
    p += [(f"- {x['start']} for {x['dur_s']:.0f} s: no music (level {x['level_db']} dB)" if x['level_db'] < -55 else f"- {x['start']} for {x['dur_s']:.0f} s: {x['feel']}, {x['tempo_bpm']} bpm, {x['key']}, level {x['level_db']} dB") for x in c]
    p += ["", "Music drops of 0.6 s or more (silence length, fade out / back in, level after vs before, share of the drop with someone talking, words just before):", ""]
    p += [f"- {d['start']}: {d['dur_s']} s, out {d['fade_out_s']} s / in {d['fade_in_s']} s, back {d['back_vs_before_db']} dB, talking {d['talking_during']}: \"{d['words'][-110:]}\"" for d in real]
    p += ["", "Isolated strong hits (18 dB+ over the bed, nothing else within 3 s; may be effects, crowd or game sound inside clips):", ""]
    p += [f"- {e['t']} ({e['kind']}, +{e['above_db']} dB): \"{e['words'][-80:]}\"" for e in iso] or ["- none"]
    parts.append("\n".join(p))
hdr = ["# Reference sound maps (measured)", "", "Made by `tools/summarize.py` from `data/`. Voice and music split with Demucs; levels every 20 ms; words from the captions.",
       "Columns: integrated loudness; voice above music (median dB while both play); music rise between lines (dB); music audible (% of video);",
       "real music drops (0.6 s+); music changes (key or tempo change between cues); minor-key share of the music; isolated strong hits.", "",
       "| Video | Length | LUFS | Voice over music | Gap rise | Music on | Drops | Music changes | Minor | Hits |", "|---|---|---|---|---|---|---|---|---|---|"]
open(OUT, "w").write("\n".join(hdr + rows) + "\n\n" + "\n\n".join(parts) + "\n")
print(len(rows), "videos")
