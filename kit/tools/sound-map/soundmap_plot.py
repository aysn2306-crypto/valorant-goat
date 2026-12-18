#!/usr/bin/env python3
"""Strip plot of soundmap .npz files: bed (music stem) and voice level over time, one row per video, same minute scale.
usage: soundmap_plot.py out.png label1=a.npz label2=b.npz ..."""
import sys, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
out = sys.argv[1]; items = [a.split("=", 1) for a in sys.argv[2:]]
fig, axs = plt.subplots(len(items), 1, figsize=(18, 2.6 * len(items)), squeeze=False)
def sm(x, k=10): return np.convolve(x, np.ones(k) / k, mode="same")
tmax = max(len(np.load(p)["t"]) * 0.1 / 60 for _, p in items)
for ax, (lab, p) in zip(axs[:, 0], items):
    d = np.load(p); t = d["t"] / 60
    ref = np.percentile(d["mix"], 95)
    ax.plot(t, sm(d["voice"]) - ref, color="#1f77b4", lw=0.6, label="voice stem")
    ax.plot(t, sm(d["bed"]) - ref, color="#d62728", lw=0.8, label="music/bed stem")
    ax.set_xlim(0, tmax); ax.set_ylim(-60, 6); ax.set_ylabel("dB vs loud mix"); ax.set_title(lab, loc="left", fontsize=11)
    ax.grid(alpha=0.25); ax.set_xticks(np.arange(0, tmax + 1, 1))
axs[0, 0].legend(loc="lower right", fontsize=9); axs[-1, 0].set_xlabel("minutes")
plt.tight_layout(); plt.savefig(out, dpi=90)
