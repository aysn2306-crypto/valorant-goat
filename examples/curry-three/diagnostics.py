"""Measurements from the delivered scene, independent of timeline markers."""

import sys
from pathlib import Path

import bpy
import numpy as np

from marks import Ps, events, names, project, ref
from rig import configure, jk

out = Path(sys.argv[1])
bpy.ops.wm.open_mainfile(filepath=str(out / "curry_three.blend"))
sc = bpy.context.scene
ob = bpy.data.objects
rig = ob["rig"]
configure()
print(
    "Body masks", [(m.name, m.show_viewport, m.show_render) for m in ob["Body"].modifiers if m.type == "MASK"]
)
air = []
flight = []
hand = []
edges = []
for f in range(145, 445):
    sc.frame_set(f)
    p = jk.rig_points(rig)
    b = ob["ball"].matrix_world.translation
    w = rig.pose.bones
    h = p["Hip"]
    if f in [145, 267, 277, 290, 291, 299, 307, 326, 332]:
        print(f, "Hip", np.round(h, 3), "ball", np.round(b, 3))
    if f in events.values():
        i = list(events.values()).index(f)
        for j in range(2):
            pts = ref(i, j)
            diffs = np.array([project(Ps[j], p[k]) - pts[k] for k in names if k in p])
            print(
                f,
                ["A1", "A4"][j],
                len(diffs),
                "joint RMS px",
                round(np.sqrt(np.mean(np.sum(diffs**2, axis=1))), 2),
                "ball",
                np.round(project(Ps[j], b), 2),
            )
    if 291 <= f <= 326:
        air.append((h.z, f))
    if 298 <= f <= 384:
        flight.append(list(b))
    if 267 <= f <= 332:
        palm, n, y = jk.palm_frame(rig, "R")
        hand.append([f, b.z, h.z, palm.z, (p["Neck"] * 0.6 + h * 0.4).z])
        # Project all evaluated player geometry, including shoes and hair.
        dg = bpy.context.evaluated_depsgraph_get()
        cam = sc.camera
        mat = np.array(cam.calc_matrix_camera(dg, x=768, y=432) @ cam.matrix_world.inverted())
        for name in ["Body", "Jersey", "Shorts"]:
            mesh = ob[name].evaluated_get(dg)
            xyz = np.ones((len(mesh.data.vertices), 4))
            v = np.empty(3 * len(xyz), dtype="f")
            mesh.data.vertices.foreach_get("co", v)
            xyz[:, :3] = v.reshape(-1, 3)
            clip = xyz @ (mat @ np.array(mesh.matrix_world)).T
            edges.append((np.min((1 - abs(clip[:, :2] / clip[:, 3:])) * [384, 216]), f, name))
        if f in [267, 290, 295, 296, 297, 298, 299]:
            print(
                "Palm normal",
                f,
                np.round(n, 3),
                "distal bone gap mm",
                np.round(
                    [
                        ((w["DEF-f_" + s + ".03.R"].tail - b).length - 0.1194) * 1000
                        for s in ["pinky", "ring", "middle", "index"]
                    ],
                    1,
                ),
            )
print("tightest margin", min(edges), "hip apex", max(air))
print("Ball dip", min(hand[:20], key=lambda x: x[1]), "hip dip", min(hand[:20], key=lambda x: x[2]))
print("hand f, ball, hip, centre of palm, middle chest", np.round(hand[-6:], 3))
c = np.polyfit(np.arange(len(flight)) / 60, np.array(flight), 2)
print(
    "Flight acceleration",
    2 * c[0],
    "speed",
    np.linalg.norm(c[1]),
    "angle",
    np.degrees(np.arctan2(c[1, 2], np.linalg.norm(c[1, :2]))),
)
