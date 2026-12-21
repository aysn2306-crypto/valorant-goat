"""Round-trip the manual picks using Pose2Sim's calibration reader and DLT."""

import os
import subprocess
import sys
from pathlib import Path

import numpy as np

from marks import events, names, pose, ref

os.environ["MPLBACKEND"] = "Agg"
from Pose2Sim.common import computeP, weighted_triangulation

out = Path(sys.argv[1])
kit = Path(sys.argv[2])
# No pose estimation or learned model is required for these hand labels.
(out / "Config.toml").write_text('[pose]\ndisplay_detection = true\nsave_video = "none"\n')
subprocess.run([sys.executable, str(kit / "pose2sim_headless.py"), str(out)], check=True)
cams = computeP(out / "calibration" / "Calib.toml")
delta = []
for i, phase in enumerate(events):
    a, b = ref(i, 0), ref(i, 1)
    pair = pose(i)
    for k in names:
        xy = np.array([a[k], b[k]])
        q = weighted_triangulation(cams, *xy.T, [1, 1])[:3]
        delta.append(np.linalg.norm(q - pair[k]))
print("Paired points", len(delta), "max DLT implementation difference (m)", max(delta))
