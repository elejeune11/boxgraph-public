"""Fig. 7 (p. 8): the smooth curve 1 - 0.63 exp(-t/12 msec), at intervals clear of the circles.

Calibration in _fig7.py. At each requested t the pixel column is found from the sheared x calibration
(iterated, since x depends slightly on the row); the curve is the single dark run in that column between
the dashed 1.0 line and the abscissa (runs that reach the dashed line's band or the abscissa are left
out). The reading is the run's middle; the interval is 2 px plus a sixth of the run length plus the
y-scale misfit plus the local slope times the x-scale misfit.
"""
import importlib.util
import os

import numpy as np

_s = importlib.util.spec_from_file_location("_fig7", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig7.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def _runs(dark, c, top, bot):
    col = dark[top:bot, c - 1:c + 2].any(axis=1)
    return [(top + q[0], top + q[-1]) for q in _f.group(list(np.nonzero(col)[0])) if q[-1] - q[0] >= 6]


def read(image, at):
    cal = _f.calibrate(image)
    dark = cal["dark"]
    top = int(cal["yticks"][-1]) + 20  # below the dashed 1.0 line
    out = []
    for x in at:
        r = cal["rowax"](cal["origin"][0]) - 300
        for _ in range(4):
            c = int(round((x - cal["d"]) / cal["g"] + cal["t"] * r))
            runs = _runs(dark, c, top, int(cal["rowax"](c)) - 25)
            if len(runs) != 1:
                break
            r = 0.5 * (runs[0][0] + runs[0][1])
        if len(runs) != 1:
            out.append({"x": x, "y": None, "note": "no single curve run in the column"})
            continue
        a, b = runs[0]
        mids = []
        for cc in (c - 12, c + 12):
            rr = [q for q in _runs(dark, cc, top, int(cal["rowax"](cc)) - 25) if abs(0.5 * (q[0] + q[1]) - r) < 60]
            mids.append(0.5 * (rr[0][0] + rr[-1][1]) if rr else r)
        slope = abs(mids[1] - mids[0]) / 24.0
        dpx = 2.0 + (b - a) / 6.0 + cal["misy"] + slope * cal["misx"]
        _, y = _f.to_xy(cal, c, r)
        dy = dpx * abs(cal["a"])
        out.append({"x": x, "y": float(y), "lo": float(y - dy), "hi": float(y + dy), "px": [float(c), float(r)],
                    "px_lo": float(r + dpx), "px_hi": float(r - dpx), "note": "middle of a %d px run" % (b - a + 1)})
    return out
