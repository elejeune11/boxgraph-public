"""Fig. 2 (p. 6): currents of the pronase experiment (a) and the curves of two models (b, c).

One crop holds the three panels, as only panel a has the scale bars (0.2 mA/cm2, 1 ms). A bar is measured from its free
end to the middle of the other bar; half a stroke of doubt (2% of the length) goes into every interval. Zero current is
a straight line through each panel's drawn zero line. Time zero is not marked: it is the foot of the outward gating
current (the near-vertical stroke just above the zero line), +-10 px (0.03 ms). Traces are followed column by column.
Where curves are drawn over each other the interval covers the whole joint stroke.
"""
import importlib.util
import os

import numpy as np

_s = importlib.util.spec_from_file_location("bezanilla_lib", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_lib.py"))
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)

# panel: left column; zero line of the upper and of the lower traces (seed, columns)
PANEL = {"a": (0, (1200, 297), (320, 2000), (1400, 2600), (500, 2030)),
         "b": (2220, (3692, 306), (2780, 4220), (3692, 2581), (2720, 4220)),
         "c": (4440, (5897, 302), (4790, 6420), (5897, 2601), (4870, 6420))}
CURVE = {"fig2a_A": ("a", 0, (1738, 494), "trace A"), "fig2a_B": ("a", 0, (1489, 1126), "trace B (x1.3)"),
         "fig2a_AB": ("a", 1, (1489, 1983), "trace A-B"),
         "fig2b_x1": ("b", 0, (3692, 530), "curve x1, drawn over trace A"), "fig2b_x1k0": ("b", 0, (3692, 1188), "curve x1 (kappa = 0)"),
         "fig2b_diff": ("b", 1, (3692, 1917), "curve x1 - x1 (kappa = 0)"),
         "fig2c_m3h": ("c", 0, (5897, 529), "curve m3h, drawn over trace A"), "fig2c_m3": ("c", 0, (5897, 1433), "curve m3 (h = 1)"),
         "fig2c_diff": ("c", 1, (5897, 1691), "curve m3h - m3")}


def bars(d):
    v = max((L.runs(d[1380:1900, c]) and max(L.runs(d[1380:1900, c]), key=lambda q: q[1] - q[0]) or (0, 0)) + (c,) for c in range(15, 55))
    cols = [c for c in range(10, 60) if d[1450:1750, c].mean() > 0.9]
    rows = [r for r in range(1800, 1890) if d[r, 80:350].mean() > 0.8]
    top = min(1380 + L.runs(d[1380:1900, c])[0][0] for c in cols)
    right = max(L.runs(d[r, 60:500])[0][1] + 60 for r in rows)
    return np.mean(rows) - top, right - np.mean(cols)


def read(rid, image, at):
    d = L.dark(image)
    panel, low, seed, what = CURVE[rid]
    left, s0, c0, s1, c1 = PANEL[panel]
    per_y, per_x = bars(d)
    s, cc = (s1, c1) if low else (s0, c0)
    zc, zr = L.follow(d, s, *cc)[:2]
    a, b = np.polyfit(zc, zr, 1)
    zt = L.follow(d, s0, *c0)
    z0 = np.polyval(np.polyfit(zt[0], zt[1], 1), left + 210)
    foot = [L.runs(d[r, left + 170:left + 330])[0] for r in range(int(z0) - 90, int(z0) - 50)]
    origin = left + 170 + np.median([(p + q) / 2.0 for p, q in foot])
    tr = L.follow(d, seed, int(origin) + 30, min(left + 2040, d.shape[1] - 1))
    out = []
    for x in at:
        c = origin + x * per_x
        zero = a * c + b
        cal = {"col": lambda t: origin + t * per_x, "fx": lambda q: (q - origin) / per_x, "fy": lambda r: -(r - zero) * 0.2 / per_y}
        p = L.read_curve(tr, cal, [x], what, dx=float(np.hypot(10, 0.02 * x * per_x)), inside="over trace A" in what)[0]
        if p["y"] is not None:
            e = 0.02 * abs(p["y"])
            p["lo"], p["hi"] = p["lo"] - e, p["hi"] + e
        out.append(p)
    return out
