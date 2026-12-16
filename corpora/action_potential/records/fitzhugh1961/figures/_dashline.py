"""A straight broken (dashed) line, read dash by dash, for FitzHugh (1961), Fig. 1 (BVP).

Everything comes from the image. The axes are calibrated by _plane.calibrate. In every column,
the ink not on the axes is split into vertical runs. Starting at the run nearest to the seed
point, the line is followed outwards with a straight-line model fitted only to the runs already
accepted: first within 40 px of the seed column (each run within 15 px of the previous one),
then in windows widened by 100 px on each side, refitting after each widening. A run is
accepted when its centre lies within 6 px plus its half height of the fitted line and its height
is at most 2.5 times the median height of the runs accepted near the seed (a taller run is a
crossing curve or a merged label). Because the model is a straight line, gaps between dashes of
any length are bridged.

Each value is read locally, not from the fitted line: the centre of the accepted run in the
column of the asked x. Its interval is the run's half height, plus half a pixel, plus the line's
slope (px per px) times the x misfit, plus the y misfit. An x in a gap between dashes, or where
the line meets another curve, is not read.
"""
import importlib.util
import os

import numpy as np

_spec = importlib.util.spec_from_file_location("_plane", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_plane.py"))
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)


def _runs(col):
    return [((a + b - 1) / 2.0, (b - a) / 2.0) for a, b in P.A.runs(col)]


def read(image, at, seed_x, seed_y, cal=None):
    cal = cal or P.calibrate(image)
    curve = cal["curve"]
    H, W = curve.shape
    sc, sr = int(round(P.col_of(cal, seed_x))), P.row_of(cal, seed_y)
    acc = {}
    prev = sr
    for step in (1, -1):
        prev = sr
        for c in range(sc, sc + step * 40, step):
            rr = [r for r in _runs(curve[:, c]) if abs(r[0] - prev) <= 15]
            if rr:
                best = min(rr, key=lambda r: abs(r[0] - prev))
                acc[c] = best
                prev = best[0]
    if len(acc) < 10:
        raise RuntimeError("no dash at the seed")
    hmax = 2.5 * float(np.median([2 * v[1] for v in acc.values()]))
    lo_c, hi_c = min(acc), max(acc)
    while lo_c > 0 or hi_c < W - 1:
        cols = np.array(sorted(acc), float)
        b, a = np.polyfit(cols, [acc[int(c)][0] for c in cols], 1)
        lo_c, hi_c = max(lo_c - 100, 0), min(hi_c + 100, W - 1)
        new = {}
        for c in range(lo_c, hi_c + 1):
            pred = a + b * c
            rr = [r for r in _runs(curve[:, c]) if abs(r[0] - pred) <= 6 + r[1] and 2 * r[1] <= hmax]
            if rr:
                new[c] = min(rr, key=lambda r: abs(r[0] - pred))
        acc = new
    cols = np.array(sorted(acc), float)
    b, a = np.polyfit(cols, [acc[int(c)][0] for c in cols], 1)
    slope = abs(b)
    xa, xb, xmis = cal["x"]
    ya, yb, ymis = cal["y"]
    out = []
    for xv in at:
        xv = float(xv)
        pc = (xv - xa) / xb
        col = int(np.floor(pc))
        if col not in acc:
            out.append({"x": xv, "y": None, "note": "falls in a gap between dashes or where the line meets another curve"})
            continue
        centre, half = acc[col]
        h = half + 0.5 + slope * xmis + ymis
        y = ya + yb * centre
        lo, hi = ya + yb * (centre + h), ya + yb * (centre - h)
        out.append({"x": xv, "y": y, "lo": min(lo, hi), "hi": max(lo, hi), "px": [pc, centre],
                    "px_lo": centre - h, "px_hi": centre + h,
                    "note": f"run half-height {half:.1f} px, line slope {slope:.2f}, off the fitted line {centre - (a + b * col):+.1f} px; misfit x {xmis:.1f}, y {ymis:.1f} px"})
    return out
