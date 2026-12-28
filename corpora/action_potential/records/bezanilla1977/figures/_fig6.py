"""Fig. 6 (p. 10): sodium currents at four potentials, measured (a) and calculated (b).

One crop holds both panels, as the only scale bars (0.25 mA/cm2, 1 ms) stand between them. Bars are measured from the
free end to the middle of the other bar (half a stroke of doubt, 3%). Zero current is a straight line through each
panel's drawn zero line, which tilts a little. Time zero is not marked: it is the middle of the short downward notch
with which each sweep begins, +-12 px (0.05 ms); a comparison may shift the curve (align_x).
"""
import importlib.util
import os

import numpy as np

_s = importlib.util.spec_from_file_location("bezanilla_lib", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_lib.py"))
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)

PANEL = {"a": ((900, 518), (500, 1700), (40, 95), (540, 556), 1740), "b": ((3054, 541), (2450, 3780), (2080, 2150), (556, 574), 3790)}
CURVE = {"fig6a_p80": ("a", (1000, 378), "trace at +80 mV"), "fig6a_m40": ("a", (1000, 640), "trace at -40 mV"),
         "fig6a_m30": ("a", (1000, 1010), "trace at -30 mV"), "fig6a_m20": ("a", (900, 1222), "trace at -20 mV"),
         "fig6b_p80": ("b", (3054, 402), "curve for +80 mV"), "fig6b_m40": ("b", (3054, 668), "curve for -40 mV"),
         "fig6b_m30": ("b", (3054, 1003), "curve for -30 mV"), "fig6b_m20": ("b", (3003, 1214), "curve for -20 mV")}


def bars(d):
    cols = [c for c in range(1335, 1385) if d[1130:1290, c].mean() > 0.9]
    rows = [r for r in range(1295, 1345) if d[r, 1375:1570].mean() > 0.9]
    top = np.median([1085 + L.runs(d[1085:1320, c])[0][0] for c in cols])
    right = np.median([1360 + L.runs(d[r, 1360:1640])[0][1] for r in rows])
    return np.mean(rows) - top, right - np.mean(cols)


def read(rid, image, at):
    d = L.dark(image)
    panel, seed, what = CURVE[rid]
    s, cc, nc, nr, end = PANEL[panel]
    per_y, per_x = bars(d)
    zc, zr = L.follow(d, s, *cc)[:2]
    a, b = np.polyfit(zc, zr, 1)
    origin = nc[0] + np.median([(q[0] + q[1]) / 2.0 for q in (L.runs(d[r, nc[0]:nc[1]])[0] for r in range(*nr))])
    tr = L.follow(d, seed, int(origin) + 40, end)
    out = []
    for x in at:
        zero = a * (origin + x * per_x) + b
        cal = {"col": lambda t: origin + t * per_x, "fx": lambda q: (q - origin) / per_x, "fy": lambda r: -(r - zero) * 0.25 / per_y}
        p = L.read_curve(tr, cal, [x], what, dx=float(np.hypot(12, 0.03 * x * per_x)), stroke=20.0)[0]
        if p["y"] is not None:
            e = 0.03 * abs(p["y"])
            p["lo"], p["hi"] = p["lo"] - e, p["hi"] + e
        out.append(p)
    return out
