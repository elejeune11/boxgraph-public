"""Fig. 4 B (p. 3): ratio of tail time constants against potential. All triangles have the size of the isolated
ones; where a filled and an open triangle overlap, the filled one is placed by its top and the open one by its
base. Each is read at the centre of its bounding box.
"""
import importlib.util
import os

import numpy as np

_s = importlib.util.spec_from_file_location("_clay", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_clay.py"))
H = importlib.util.module_from_spec(_s)
_s.loader.exec_module(H)

# seeds: column, a row inside the triangle's ink, and the edge that places it
FILLED = [(523, 480, "base"), (780, 500, "base"), (1035, 435, "top"), (1291, 500, "top")]
OPEN = [(780, 585, "base"), (1035, 505, "base"), (1291, 560, "base"), (1547, 498, "base"), (1804, 538, "base"),
        (2061, 466, "base"), (2314, 582, "base")]


def calibrate(m):
    x = H.Line(list(zip(H.ticks_x(m, (1012, 1030), [521, 1031, 1547, 2061]), [-60, -100, -140, -180])))
    zero = H.ticks_y(m, (420, 440), [1048])[0]
    y = H.Line(list(zip(H.ticks_y(m, (325, 345), [292, 544, 794]) + [zero], [0.6, 0.4, 0.2, 0.0])))
    return x, y


def height(m):
    """Height of the isolated open triangles (the last four)."""
    hs = []
    for c, r, _ in OPEN[3:]:
        col = np.where(m[r - 80:r + 40, c - 30:c + 31].any(axis=1))[0]
        hs.append(col[-1] - col[0] + 1)
    return float(np.median(hs))


def points(image, seeds, label):
    m = H.ink(image)
    x, y = calibrate(m)
    h = height(m)
    out = []
    for c, r, edge in seeds:
        if edge == "base":
            # the lowest wide row of ink near the seed, and the middle of that row
            wide = [q for q in range(r - 25, r + 25) if m[q, c - 40:c + 41].sum() >= 50]
            low = wide[-1]
            # where a second triangle follows below, stop at the first gap
            for a, b in zip(wide, wide[1:]):
                if b - a > 1:
                    low = a
                    break
            row = low - h / 2 + 0.5
            cols = np.where(m[low - 4, c - 45:c + 46])[0] + c - 45
        else:
            top = r
            while m[top - 1, c - 12:c + 13].any():
                top -= 1
            row = top + h / 2 - 0.5
            cols = np.where(m[top + 2, c - 25:c + 26])[0] + c - 25
        col = (cols[0] + cols[-1]) / 2
        e = H.NATIVE + y.misfit + h / 6  # h/6: from the centre of the box to the centroid
        v = float(y.value(row))
        d = abs(y.b) * e
        out.append({"x": round(float(x.value(col)), 1), "y": v, "lo": v - d, "hi": v + d, "px": [float(col), float(row)],
                    "px_lo": float(row + e), "px_hi": float(row - e), "note": label})
    return out
