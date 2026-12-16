"""Fig. 8 (p. 11), rendered at 1500 dpi: membrane current A-F (left) and sodium conductance
alpha-zeta (right) of axon 31, first step -29 mV for 1.53 msec, then V2.

No axes. Calibration from marks found in the image:
  the divider: the long vertical line between the two columns (the darkest column);
  time: the time bar under each column (the row with the longest unbroken run in the lowest
        quarter of that column) and the ticks standing up from it, every 0.5 msec from 0 at its
        left end (labels 0, 1, 2, 3 msec at every second tick);
  ordinate: the one scale bar of each column, left of its t = 0 tick (the longest vertical run
        there), labelled 0.5 mA/cm2 (left) and 5 mmho/cm2 (right); its length is the distance
        between the centres of its end caps. Zero for a trace is the short flat stroke drawn
        before t = 0 (its own seed; median row). Upward is positive (inward current; the
        conductance).
"""
import importlib.util
import os

import numpy as np

_s = importlib.util.spec_from_file_location("_hh", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_hh.py"))
H = importlib.util.module_from_spec(_s)
_s.loader.exec_module(H)
C = H.C

BAR_VALUE = {"L": 0.5, "R": 5.0}


def _runs(v):
    x = np.concatenate(([0], v.astype(np.int8), [0]))
    dx = np.diff(x)
    return list(zip(np.nonzero(dx == 1)[0], np.nonzero(dx == -1)[0]))


def _longest(v):
    return max((b - a for a, b in _runs(v)), default=0)


def setup(image, side, zero_seed):
    fr = C.Frame(image)
    d = fr.dark
    Hh, W = d.shape
    cl = np.array([_longest(d[:, c]) for c in range(W // 3, 2 * W // 3)])
    div = int(np.argmax(cl)) + W // 3
    c_lo, c_hi = (0, div - 20) if side == "L" else (div + 20, W)
    lo = int(0.75 * Hh)
    rl = np.array([_longest(d[r, c_lo:c_hi]) for r in range(lo, Hh)])
    tb = int(np.argmax(rl)) + lo
    band = [r for r in range(tb - 20, tb + 21) if r < Hh and _longest(d[r, c_lo:c_hi]) > 0.5 * rl.max()]
    r0 = min(band)
    a, b = max(_runs(d[tb, c_lo:c_hi]), key=lambda q: q[1] - q[0])
    xt = [c for c in range(a, b) if d[r0 - 25:r0, c + c_lo].all()]
    xg = sorted(float(np.mean(g)) + c_lo for g in C.group(xt) if len(g) <= 40)
    if len(xg) != 7:
        raise ValueError("%d time ticks under column %s: %s" % (len(xg), side, [round(v) for v in xg]))
    ax, bx, misx = C.fit(np.array(xg), np.arange(7) * 0.5)
    # scale bar: the longest vertical run left of the t = 0 tick (above the time bar)
    t0 = int(xg[0])
    cols = range(c_lo + 5, t0 - 20)
    lens = [_longest(d[:r0 - 100, c]) for c in cols]
    bc = list(cols)[int(np.argmax(lens))]
    s, e = max(_runs(d[:r0 - 100, bc]), key=lambda q: q[1] - q[0])
    width = np.median([_longest(d[r, bc - 50:bc + 50]) for r in range((s + e) // 2 - 15, (s + e) // 2 + 15)])
    caps = [r for r in range(s - 5, e + 5) if _longest(d[r, bc - 70:bc + 70]) > 2.5 * width]
    groups = C.group(caps)
    top, bot = groups[0], groups[-1]
    r_top, r_bot = float(np.mean(top)) + 0.5, float(np.mean(bot)) + 0.5
    cap_sd = 0.25 * (len(top) + len(bot))
    zp = C.trace(d, zero_seed, max_gap=4)
    zrows = np.array([zp[k][0] for k in sorted(zp)])
    n = len(zrows)
    zrows = zrows[n // 10: n - n // 10] if n > 10 else zrows
    z = float(np.median(zrows))
    z_sd = float(np.std(zrows))
    ay = -BAR_VALUE[side] / (r_bot - r_top)
    cal = {"ax": ax, "bx": bx, "misx": misx, "ay": ay, "by": -ay * z, "misy": cap_sd + 2 * z_sd + 1.0,
           "xticks": list(zip(xg, (np.arange(7) * 0.5).tolist())), "bar": (bc, r_top, r_bot), "zero_row": z}
    return fr, cal


def read(image, at, side, zero_seed, seed, note):
    fr, cal = setup(image, side, zero_seed)
    out = H.trace_reading(cal, fr, seed, at, "%s; scale bar %.0f px, zero row %.1f" % (note, cal["bar"][2] - cal["bar"][1], cal["zero_row"]), max_gap=10)
    return H.finish(fr, out)
