"""Fig. 7 (p. 8): the open circles (sodium current in the second pulse against the pulse interval).

Calibration in _fig7.py (sheared axes; y ticks 0.1 ... 1.0, x ticks 0 ... 30 msec). Each circle is found
as the small white hole its ring encloses (halves split by a crossing line are merged); its centre is
the middle of the merged holes' bounding box. Only holes right of the ordinate and above the abscissa
count. The circle on the dashed 1.0 line at the right end is the unconditioned pulse (record A of
Fig. 6), placed at an arbitrary abscissa: it is left out, since its x is not an interval.
"""
import importlib.util
import os

import numpy as np
from scipy import ndimage as ndi

_s = importlib.util.spec_from_file_location("_fig7", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig7.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    cal = _f.calibrate(image)
    dark = cal["dark"]
    holes = ndi.binary_fill_holes(dark) & ~dark
    lab, n = ndi.label(holes)
    comps = []
    for i in range(1, n + 1):
        rr, cc = np.nonzero(lab == i)
        if not (20 <= rr.size <= 1500) or np.ptp(cc) > 45 or np.ptp(rr) > 45:
            continue
        c, r = cc.mean(), rr.mean()
        if c < cal["colax"](r) + 12 or r > cal["rowax"](c) - 12:
            continue
        comps.append([rr.min(), rr.max(), cc.min(), cc.max()])
    merged = []
    for q in sorted(comps, key=lambda z: z[2]):
        for m in merged:
            if abs((m[2] + m[3]) / 2 - (q[2] + q[3]) / 2) < 30 and abs((m[0] + m[1]) / 2 - (q[0] + q[1]) / 2) < 30:
                m[:] = [min(m[0], q[0]), max(m[1], q[1]), min(m[2], q[2]), max(m[3], q[3])]
                break
        else:
            merged.append(list(q))
    out = []
    for r0, r1, c0, c1 in merged:
        r, c = (r0 + r1) / 2.0, (c0 + c1) / 2.0
        x, y = _f.to_xy(cal, c, r)
        if y > 0.97:
            continue  # the reference circle on the dashed 1.0 line
        dpx = 3.0 + cal["misy"]
        dy = dpx * abs(cal["a"])
        out.append({"x": round(float(x), 2), "y": float(y), "lo": float(y - dy), "hi": float(y + dy),
                    "px": [float(c), float(r)], "px_lo": float(r + dpx), "px_hi": float(r - dpx),
                    "note": "open circle; interval: 3 px of centring plus %.1f px y-scale misfit" % cal["misy"]})
    out.sort(key=lambda z: z["x"])
    return out
