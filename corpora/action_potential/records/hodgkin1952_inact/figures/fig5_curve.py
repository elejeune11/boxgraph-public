"""Fig. 5 (p. 5): the smooth curve (Eq. 1 with V_h = -2.5 mV), on the h scale.

Calibration in _fig5.py. At each requested V the column is scanned for dark runs between the top of the
frame and the abscissa; runs touching the two long horizontal dashed lines (rows whose dark fraction
across the frame exceeds 0.3) are not the curve. The curve is the remaining run; its middle is the
reading. Where the curve merges with a dashed line or the abscissa, or no single run remains, nothing
is read. The interval is 2 px plus a sixth of the run's length (the line is drawn thick and, where
steep, long in a column) plus the h-scale misfit plus the local slope times the x-scale misfit.
"""
import importlib.util
import os

import numpy as np

_s = importlib.util.spec_from_file_location("_fig5", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig5.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    cal = _f.calibrate(image)
    dark = cal["dark"]
    L, R = cal["left"], cal["right"]
    ab = cal["ab"][0]
    frac = dark[:, L + 5:R - 5].mean(axis=1)
    hlines = [r for r in range(0, ab - 15) if frac[r] > 0.3]
    out = []
    for x in at:
        c = int(round((x - cal["bx"]) / cal["ax"]))
        col = dark[:ab - 3, c - 1:c + 2].any(axis=1)
        runs = [(g[0], g[-1]) for g in _f.group(list(np.nonzero(col)[0]))]
        runs = [(a, b) for a, b in runs if not any(a - 3 <= h <= b + 3 for h in hlines)]
        runs = [(a, b) for a, b in runs if b - a >= 6 and b < ab - 20]  # not the tick marks on the abscissa
        if len(runs) != 1:
            out.append({"x": x, "y": None, "note": "curve merged with a dashed line or the abscissa, or not single"})
            continue
        a, b = runs[0]
        r = 0.5 * (a + b)
        # local slope (rows per column) from the run middles 12 columns either side
        mids = []
        for cc in (c - 12, c + 12):
            cl = dark[:ab - 3, cc]
            rr = [(g[0], g[-1]) for g in _f.group(list(np.nonzero(cl)[0]))]
            rr = [q for q in rr if q[1] >= a - 60 and q[0] <= b + 60 and not any(q[0] - 3 <= h <= q[1] + 3 for h in hlines)]
            mids.append(0.5 * (rr[0][0] + rr[-1][1]) if rr else r)
        slope = abs(mids[1] - mids[0]) / 24.0
        dpx = 2.0 + (b - a) / 6.0 + cal["misy"] + slope * cal["misx"]
        y = cal["ay"] * r + cal["by"]
        dy = dpx * abs(cal["ay"])
        out.append({"x": x, "y": float(y), "lo": float(y - dy), "hi": float(y + dy), "px": [float(c), float(r)],
                    "px_lo": float(r + dpx), "px_hi": float(r - dpx),
                    "note": "middle of a %d px run in the column" % (b - a + 1)})
    return out
