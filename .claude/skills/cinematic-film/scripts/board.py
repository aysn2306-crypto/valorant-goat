"""board.py: the storyboard a person can judge in one minute: their words, the reference, our picture, side by side.
python3 board.py rows.json OUT.jpg
rows.json: [{"words": "what they asked, in their words", "ref": "refs/still.jpg", "ours": "stills/0450.jpg", "note": "optional"}, ...]
A missing picture shows as a grey field, so nothing can be forgotten quietly."""
import json
import os
import sys
import textwrap

import cv2
import numpy as np

W, H, TEXT, GAP = 640, 300, 420, 10


def fit(file):
    x = cv2.imread(file) if file and os.path.exists(file) else None
    field = np.full((H, W, 3), 24, np.uint8)
    if x is None:
        cv2.putText(field, "MISSING", (W // 2 - 60, H // 2), 0, 0.8, (120, 120, 120), 2, cv2.LINE_AA)
        return field
    k = min(W / x.shape[1], H / x.shape[0])
    x = cv2.resize(x, (int(x.shape[1] * k), int(x.shape[0] * k)), interpolation=cv2.INTER_AREA)
    a, b = (H - x.shape[0]) // 2, (W - x.shape[1]) // 2
    field[a : a + x.shape[0], b : b + x.shape[1]] = x
    return field


def text(n, row):
    x = np.full((H, TEXT, 3), 24, np.uint8)
    y = 30
    cv2.putText(x, str(n), (10, y), 0, 0.9, (80, 190, 255), 2, cv2.LINE_AA)
    for line in textwrap.wrap(row["words"], 40)[:8]:
        y += 26
        cv2.putText(x, line, (10, y), 0, 0.55, (240, 240, 240), 1, cv2.LINE_AA)
    for line in textwrap.wrap(row.get("note", ""), 46)[:3]:
        y += 22
        cv2.putText(x, line, (10, y), 0, 0.45, (150, 150, 150), 1, cv2.LINE_AA)
    return x


rows = json.load(open(sys.argv[1]))
gap = np.full((H, GAP, 3), 0, np.uint8)
lines = []
for n, r in enumerate(rows, 1):
    lines += [np.hstack([text(n, r), gap, fit(r.get("ref")), gap, fit(r.get("ours"))]), np.zeros((GAP, TEXT + 2 * W + 2 * GAP, 3), np.uint8)]
head = np.zeros((40, lines[0].shape[1], 3), np.uint8)
for x, s in ((10, "Asked"), (TEXT + GAP, "Reference"), (TEXT + W + 2 * GAP, "Ours")):
    cv2.putText(head, s, (x, 28), 0, 0.7, (255, 255, 255), 1, cv2.LINE_AA)
cv2.imwrite(sys.argv[2], np.vstack([head, *lines]), [1, 90])
print(sys.argv[2], len(rows), "rows, missing pictures:", sum(not os.path.exists(r.get(k) or "") for r in rows for k in ("ref", "ours")))
