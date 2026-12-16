"""Fig. 4 (p. 6), rendered at 1800 dpi: current and conductance records of axon 17 (51 mV
depolarization), left column maintained (alpha, beta, gamma, delta), right column cut short at
about 1.1 msec (A, B, C, D).

There are no axes. Everything is calibrated from marks found in the image:
  time: the two time bars at the bottom (the rows with the longest unbroken runs in the lowest
        tenth, one under each column) and the ticks standing up from each, labelled 0, 1, 2
        msec from the left;
  ordinate: each row has its own vertical scale bar in the middle strip (found as the long
        vertical runs in the column with the most ink there), labelled 1 mA/cm2 in rows 1-3
        and 10 mmho/cm2 in row 4; its length is the distance between the centres of its end
        caps. Zero for a trace is the short flat stroke drawn before t = 0 (traced from its own
        seed; its median row). Upward is positive (the inward current, as the sodium current
        in gamma, is drawn upward).
A reading supplies seeds (rough pixel positions in the crop) on the flat stroke and on the
trace, and the printed time positions to read.
"""
import importlib.util
import os

import numpy as np

_s = importlib.util.spec_from_file_location("_hh", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_hh.py"))
H = importlib.util.module_from_spec(_s)
_s.loader.exec_module(H)
C = H.C

BAR_VALUE = [1.0, 1.0, 1.0, 10.0]  # rows 1-3: 1 mA/cm2; row 4: 10 mmho/cm2 (labels on the page)


def _runs(v):
    x = np.concatenate(([0], v.astype(np.int8), [0]))
    dx = np.diff(x)
    return list(zip(np.nonzero(dx == 1)[0], np.nonzero(dx == -1)[0]))


def _longest(v):
    return max((b - a for a, b in _runs(v)), default=0)


def setup(image, row, side, zero_seed):
    fr = C.Frame(image)
    d = fr.dark
    Hh, W = d.shape
    # the column of the scale bars: most ink in the middle third
    mid0, mid1 = W // 3, 2 * W // 3
    cs = d[:int(0.9 * Hh), mid0:mid1].sum(axis=0)
    bc = int(np.argmax(cs)) + mid0
    # time bar under this column
    c_lo, c_hi = (0, bc) if side == "L" else (bc, W)
    lo = int(0.9 * Hh)
    rl = np.array([_longest(d[r, c_lo:c_hi]) for r in range(lo, Hh)])
    tb = int(np.argmax(rl)) + lo
    band = [r for r in range(tb - 20, tb + 21) if r < Hh and _longest(d[r, c_lo:c_hi]) > 0.5 * rl.max()]
    r0 = min(band)
    a, b = max(_runs(d[tb, c_lo:c_hi]), key=lambda q: q[1] - q[0])
    xt = [c for c in range(a, b) if d[r0 - 25:r0, c + c_lo].all()]
    xg = sorted(float(np.mean(g)) + c_lo for g in C.group(xt) if len(g) <= 40)
    if len(xg) != 3:
        raise ValueError("%d time ticks under column %s: %s" % (len(xg), side, xg))
    ax, bx, misx = C.fit(np.array(xg), np.array([0.0, 1.0, 2.0]))
    # scale bars: long vertical runs within a few px of the bar column, top to bottom
    best = None
    for c in range(bc - 6, bc + 7):
        rr = [(s, e) for s, e in _runs(d[:lo, c]) if e - s > 200]
        if len(rr) == 4 and (best is None or sum(e - s for s, e in rr) > best[0]):
            best = (sum(e - s for s, e in rr), c, rr)
    if best is None:
        raise ValueError("did not find four scale bars near column %d" % bc)
    _, bcol, bars = best
    s, e = bars[row]
    width = np.median([_longest(d[r, bcol - 60:bcol + 60]) for r in range((s + e) // 2 - 20, (s + e) // 2 + 20)])
    caps = [r for r in range(s - 5, e + 5) if _longest(d[r, bcol - 80:bcol + 80]) > 2.5 * width]
    groups = C.group(caps)
    top, bot = groups[0], groups[-1]
    r_top, r_bot = float(np.mean(top)) + 0.5, float(np.mean(bot)) + 0.5
    cap_sd = 0.25 * (len(top) + len(bot))
    # zero: the flat stroke before t = 0
    zp = C.trace(d, zero_seed, max_gap=4)
    zrows = np.array([zp[k][0] for k in sorted(zp)])
    n = len(zrows)
    zrows = zrows[n // 10: n - n // 10] if n > 10 else zrows
    z = float(np.median(zrows))
    z_sd = float(np.std(zrows))
    ay = -BAR_VALUE[row] / (r_bot - r_top)
    by = -ay * z
    cal = {"ax": ax, "bx": bx, "misx": misx, "ay": ay, "by": by, "misy": cap_sd + 2 * z_sd + 1.0,
           "xticks": list(zip(xg, [0.0, 1.0, 2.0])), "bar": (bcol, r_top, r_bot), "zero_row": z}
    return fr, cal


def read(image, at, row, side, zero_seed, seed, note):
    fr, cal = setup(image, row, side, zero_seed)
    out = H.trace_reading(cal, fr, seed, at, "%s; scale bar %.0f px, zero row %.1f" % (note, cal["bar"][2] - cal["bar"][1], cal["zero_row"]), max_gap=10)
    return H.finish(fr, out)
