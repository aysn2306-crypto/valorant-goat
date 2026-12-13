"""Sound part of the script-vs-screen checker, measured on the RENDER's audio (not the plan), using Earshot's
model-free loudness code (BS.1770 K-weighted curves, github.com/Leonxlnx/earshot, base install).

  python sound_check.py RENDER.mp4 TIMELINE.json WORDS.json OUT_DIR

Flags (added to OUT_DIR/sound_flags.json, and listed in SOUND.md):
  MUSIC_OUT   the bed is gone (< -45 LUFS) in the pauses between words while the voice carries on
  BED_JUMP    the bed level jumps 8 LU or more between two nearby pauses of the same talk run (a hard restart, a song
              ending, a duck that snaps)
  CLIP_LEVEL  a clip's own sound is more than 4 LU louder or quieter than the narrator around it (KNOW-HOW sound row:
              talking clips within -4..+4 LU of the voice, casters about +2)
Why not the full Earshot listen (tags, sections)? It needs two models (~1.1 GB) from Hugging Face, which the cloud
can't download; on ay's PC it can run (README).
"""
import sys, os, json
import numpy as np

FPS = 30

def fmt(t): return f"{int(t // 60)}:{t % 60:04.1f}"

def main(render, timeline, words_json, out):
    from earshot import audio, features
    SR = audio.SR
    x = audio.load(render, mono=True, cache=False)
    T = json.load(open(timeline)); segs = T["segs"]; W = json.load(open(words_json))
    tF, F = features.loudness_curve(x, 0.1, 0.05); F = np.maximum(F, -70)
    tM, M = features.loudness_curve(x, 0.4, 0.1); M = np.maximum(M, -70)
    def fast(a, b):
        v = F[(tF >= a) & (tF <= b)]
        return float(np.median(v)) if len(v) else None
    def mom(a, b):
        v = M[(tM >= a) & (tM <= b)]
        return v
    music = T.get("music", [])
    def planned(t):
        f = t * FPS
        return any(m["from"] <= f < m["from"] + m["dur"] for m in music)
    def seg_at(t):
        f = t * FPS
        for s in segs:
            if s["from"] <= f < s["from"] + s["dur"]: return s
        return None

    flags = []
    # ---- pauses between words ----
    W = sorted(W, key=lambda w: w["t0"])
    gaps = []
    for a, b in zip(W, W[1:]):
        g0, g1 = a["t1"] + 0.08, b["t0"] - 0.08
        if g1 - g0 >= 0.2 and b["t0"] - a["t1"] < 1.5:  # a breath inside narration, not a clip or a hold
            sg = seg_at((g0 + g1) / 2)
            if sg and sg["kind"] == "talk":
                gaps.append((g0, g1, fast(g0, g1), planned((g0 + g1) / 2), sg["id"]))
    # a pause louder than voice - 8 LU still holds the voice's tail (alignment edges): not a clean read of the bed
    vmed = float(np.median([float(M[np.argmin(np.abs(tM - (w["t0"] + w["t1"]) / 2))]) for w in W]))
    gaps = [g for g in gaps if g[2] is not None and g[2] <= vmed - 8]
    run = []
    def close_run():
        if len(run) >= 1 and run[-1][0] - run[0][0] + (run[-1][1] - run[-1][0]) >= 0.0:
            a0, a1 = run[0][0], run[-1][1]
            flags.append(dict(kind="MUSIC_OUT", sev=1 if any(r[3] for r in run) else 2, t0=round(a0, 2), t1=round(a1, 2), id=run[0][4],
                              said="", screen=f"bed at {min(r[2] for r in run):.0f} LUFS in {len(run)} pause(s)",
                              evidence="earshot loudness", note="plan has music here" if any(r[3] for r in run) else "plan has no music here either (music_map sees this one)"))
        run.clear()
    for g in gaps:
        if g[2] is not None and g[2] < -45:
            if run and g[0] - run[-1][1] > 3: close_run()
            run.append(g)
        elif run: close_run()
    if run: close_run()
    for p, q in zip(gaps, gaps[1:]):
        if p[2] is None or q[2] is None or q[0] - p[1] > 3 or p[4] != q[4]: continue
        if p[2] < -45 or q[2] < -45: continue
        if abs(q[2] - p[2]) >= 8:
            flags.append(dict(kind="BED_JUMP", sev=2, t0=round(p[0], 2), t1=round(q[1], 2), id=q[4], said="",
                              screen=f"bed {p[2]:.0f} -> {q[2]:.0f} LUFS between two pauses {q[0] - p[1]:.1f} s apart",
                              evidence="earshot loudness", note=""))
    # ---- clip levels ----
    rows = []
    for s in segs:
        if s["kind"] != "clip": continue
        a = s["from"] / FPS; b = a + s["dur"] / FPS
        v = mom(a + 0.2, b - 0.2); v = v[v > -50]
        if len(v) < 3: continue
        clip = float(np.percentile(v, 70))
        def voice(lo, hi):
            c = [(w["t0"] + w["t1"]) / 2 for w in W if lo <= w["t0"] <= hi]
            vals = [float(M[np.argmin(np.abs(tM - t))]) for t in c]
            return float(np.median(vals)) if len(vals) >= 3 else None
        vb, va = voice(a - 6, a - 0.1), voice(b + 0.1, b + 6)
        d = [clip - v for v in (vb, va) if v is not None]
        rows.append((s["id"], a, clip, vb, va))
        if d and max(abs(x) for x in d) > 4:
            flags.append(dict(kind="CLIP_LEVEL", sev=2, t0=round(a, 2), t1=round(b, 2), id=s["id"], said="",
                              screen=f"clip {clip:.1f} LUFS vs voice " + " / ".join(f"{v:.1f}" for v in (vb, va) if v is not None) +
                              " (" + " / ".join(f"{x:+.1f}" for x in d) + " LU)", evidence="earshot loudness", note=""))
    json.dump(flags, open(os.path.join(out, "sound_flags.json"), "w"), indent=1)
    L = ["# Sound check (measured on the render with Earshot's loudness code)", "",
         f"Pauses measured: {len(gaps)}. Clips measured: {len(rows)}. Flags: {len(flags)}.", "",
         "| Time | Kind | Line | What | Note |", "|---|---|---|---|---|"]
    for f in flags: L.append(f"| {fmt(f['t0'])} | {f['kind']} | {f['id']} | {f['screen']} | {f['note']} |")
    L += ["", "## Every clip vs the voice around it (momentary LUFS, 70th percentile of the clip, median at the words)", "",
          "| Clip | At | Clip | Voice before | Voice after |", "|---|---|---|---|---|"]
    for i, a, c, vb, va in rows:
        L.append(f"| {i} | {fmt(a)} | {c:.1f} | {'' if vb is None else f'{vb:.1f}'} | {'' if va is None else f'{va:.1f}'} |")
    open(os.path.join(out, "SOUND.md"), "w").write("\n".join(L) + "\n")
    print(len(flags), "sound flags ->", os.path.join(out, "SOUND.md"))

if __name__ == "__main__":
    main(*sys.argv[1:5])
