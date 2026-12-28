"""Fig. 5 (p. 9): time constant of inactivation against potential. Axes from the ticks (2 to 10 ms; -40 to 40 mV).
Circles by template; where two overlap, only the half that shows is used. At +30 and +40 mV one half-filled circle stands
for both axons. A triangle is read at its centroid (hole filled), which puts the filled and open triangles at the values
of Table II; at -20 mV the open triangle is hidden but for its base, and its centroid is placed above the base by the
offset seen in the other open triangles.
"""
import importlib.util
import os

import numpy as np

_s = importlib.util.spec_from_file_location("bezanilla_lib", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_lib.py"))
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)

from scipy import ndimage as ndi

K = 1.179
OPEN = [(490, 646, "lower"), (637, 967, "lower"), (792, 1102), (939, 1221, "upper"), (1084, 1333, "lower"), (1237, 1357, "upper"),
        (1384, 1405, "rim"), (1532, 1423, "rim"), (1681, 1414, "upper"), (1826, 1416)]
FILLED = [(490, 611, "upper"), (636, 896), (791, 1057), (941, 1256, "lower"), (1083, 1302, "upper"), (1238, 1387, "lower"),
          (1384, 1405, "rim"), (1532, 1423, "rim"), (1688, 1435, "lower")]
TRI = {"fig5_opentri": [(264, 262), (337, 560), (414, 808), (492, 825)], "fig5_filledtri": [(268, 367), (338, 635), (416, 873)]}


def triangle(d, s):
    c, r = int(s[0] * K), int(s[1] * K)
    w = ndi.binary_fill_holes(d[r - 50:r + 51, c - 50:c + 51])
    lab, _ = ndi.label(w)
    yy, xx = np.nonzero(lab == lab[50, 50])
    return c - 50 + xx.mean(), r - 50 + yy.mean(), r - 50 + yy.max()


def read(rid, image, at):
    d = L.dark(image)
    cal = L.axes(d, ((240, 262), [130, 481, 831, 1174, 1530], [10, 8, 6, 4, 2]), ((1842, 1862), [410, 759, 1109, 1464, 1816], [-40, -20, 0, 20, 40]))
    if rid in ("fig5_open", "fig5_filled"):
        seeds = [(s[0] * K, s[1] * K) + tuple(s[2:]) for s in (OPEN if rid == "fig5_open" else FILLED)]
        return L.markers(d, cal, seeds, "open" if rid == "fig5_open" else "filled", 25 if rid == "fig5_open" else 28,
                         "open circle" if rid == "fig5_open" else "filled circle", reach=12, stroke=6)
    t = [triangle(d, s) for s in TRI[rid]]
    out = [L.point(cal, c, r, 7 + cal["my"], "triangle, centroid; +-7 px, axis misfit %.1f px" % cal["my"]) for c, r, _ in t]
    if rid == "fig5_opentri":
        up = np.mean([b - r for _, r, b in t])
        c = int(637 * K)
        rows = [r for r in range(1095, 1140) if d[r, c - 20:c + 21].mean() > 0.95]
        out.append(L.point(cal, c, max(rows) - up, 12 + cal["my"], "triangle hidden but for its base; centroid from the base; +-12 px"))
    return out
