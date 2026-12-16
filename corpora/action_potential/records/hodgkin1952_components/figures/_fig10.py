"""Fig. 10 B and D (p. 13), rendered at 1800 dpi: sodium conductance of axon 17 from tail
currents (circles) and from the sodium-substitution method (continuous curve).

There are no axes; each panel (B the left half of the crop, D the right half) is calibrated
from its own marks, all found in the image:
  time: the time bar under the panel (the row with the longest unbroken dark run in the lower
        third of that half) and the ticks standing up from it, labelled 0, 1, 2, 3 msec from the
        left (the bar's left end is the 0 tick);
  conductance: zero is the dashed baseline (the row, above the time bar, with the most ink
        spread across the panel), and the vertical scale bar labelled 10 mmho/cm2 (the column
        with the longest unbroken vertical run) gives the scale: the distance between the
        centres of its two end caps is 10 mmho/cm2.
The interval of each value adds the uncertainty of the bar length (the cap thickness) to the
position uncertainty.
"""
import importlib.util
import os

import numpy as np

_s = importlib.util.spec_from_file_location("_hh", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_hh.py"))
H = importlib.util.module_from_spec(_s)
_s.loader.exec_module(H)
C = H.C


def _runs(v):
    x = np.concatenate(([0], v.astype(np.int8), [0]))
    dx = np.diff(x)
    return list(zip(np.nonzero(dx == 1)[0], np.nonzero(dx == -1)[0]))  # [start, stop)


def _longest(v):
    r = _runs(v)
    return max((b - a for a, b in r), default=0)


def setup(image, panel):
    fr = C.Frame(image)
    d = fr.dark
    Hh, W = d.shape
    c_lo, c_hi = (0, W // 2) if panel == "B" else (W // 2, W)
    sub = d[:, c_lo:c_hi]
    # time bar
    lo = int(Hh * 2 / 3)
    rl = np.array([_longest(sub[r]) for r in range(lo, Hh)])
    tb = int(np.argmax(rl)) + lo
    band = [r for r in range(tb - 20, tb + 21) if r < Hh and _longest(sub[r]) > 0.5 * rl.max()]
    r0 = min(band)
    a, b = max(_runs(sub[tb]), key=lambda q: q[1] - q[0])
    xt = [c for c in range(a, b) if sub[r0 - 25:r0, c].all()]
    xg = sorted(float(np.mean(g)) + c_lo for g in C.group(xt) if len(g) <= 40)
    if len(xg) != 4:
        raise ValueError("panel %s: %d time ticks %s" % (panel, len(xg), xg))
    ax, bx, misx = C.fit(np.array(xg), np.arange(4) * 1.0)
    # scale bar: the longest vertical run above the time bar
    cl = np.array([_longest(sub[:r0 - 100, c]) for c in range(sub.shape[1])])
    bc = int(np.argmax(cl))
    s, e = max(_runs(sub[:r0 - 100, bc]), key=lambda q: q[1] - q[0])
    # caps: rows near the ends where the ink spreads well beyond the bar's own width
    width = np.median([_longest(sub[r, max(0, bc - 60):bc + 60]) for r in range((s + e) // 2 - 20, (s + e) // 2 + 20)])
    caps = [r for r in range(s - 5, e + 5) if _longest(sub[r, max(0, bc - 80):bc + 80]) > 2.5 * width]
    groups = C.group(caps)
    top, bot = groups[0], groups[-1]
    r_top, r_bot = float(np.mean(top)) + 0.5, float(np.mean(bot)) + 0.5
    cap_sd = 0.5 * (len(top) + len(bot)) / 2.0
    # dashed baseline: above the time bar, the row with the most ink across the panel
    rs = np.array([sub[r].sum() for r in range(int(r_bot), r0 - 100)])
    zr = int(np.argmax(rs)) + int(r_bot)
    zb = [r for r in range(zr - 25, zr + 26) if sub[r].sum() > 0.5 * rs.max()]
    z = 0.5 * (min(zb) + max(zb) + 1)
    ay = -10.0 / (r_bot - r_top)
    by = -ay * z
    cal = {"ax": ax, "bx": bx, "misx": misx, "ay": ay, "by": by, "misy": cap_sd,
           "xticks": list(zip(xg, [0.0, 1.0, 2.0, 3.0])), "bar": (bc + c_lo, r_top, r_bot), "zero_row": z,
           "cols": (c_lo, c_hi), "time_bar_row": r0}
    return fr, cal


def read_circles(image, panel, letter_box):
    """letter_box: (c0, r0, c1, r1), crop pixels around the panel letter, whose holes are not markers."""
    fr, cal = setup(image, panel)
    c_lo, c_hi = cal["cols"]
    bc = cal["bar"][0]
    box = (c_lo, 0, c_hi, cal["time_bar_row"] - 200)
    pts = C.open_circles(fr, 40, 90, box=box, merge=15)  # the markers' holes are 44-48 px
    lb = letter_box
    # leave out the letters of the bar's label (right of the bar, above its lower cap) and
    # the panel letter
    pts = [p for p in pts if not (p[0] > bc and p[1] < cal["bar"][2] + 30)
           and not (lb[0] <= p[0] <= lb[2] and lb[1] <= p[1] <= lb[3])]
    out = [H.point(cal, c, r, 4.0, "open circle, %.0f px across" % dia) for c, r, dia in sorted(pts)]
    return H.finish(fr, out)


def read_curve(image, at, panel, seeds):
    """The curve is broken by the circles drawn on it, so it is traced from several seeds (crop
    pixels, between circles); each position is read on the first trace that reaches it."""
    fr, cal = setup(image, panel)
    paths = [C.trace(fr.dark, s, max_gap=12) for s in seeds]
    out = []
    for x in at:
        ci = int(round((x - cal["bx"]) / cal["ax"]))
        k = next((i for i, p in enumerate(paths) if ci in p), 0)
        out += H.trace_reading(cal, fr, seeds[k], [x], "continuous curve %s (trace %d)" % (panel, k), max_gap=12)
    return H.finish(fr, out)
