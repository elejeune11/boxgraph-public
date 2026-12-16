"""Fig. 5 (p. 5): the circles (steady-state relative sodium current, axon 38), on the h scale.

Calibration in _fig5.py (x ticks -50 ... 50 mV; h ticks 0.1 ... 0.9 on the right-hand scale, 0 on the
abscissa). The circles are open: each is found as the small white holes that the dark ring encloses
(holes that a line crosses are split; halves closer than a circle's diameter are merged), and its
centre is the middle of the merged holes' bounding box. Only holes inside the plot frame count.
"""
import importlib.util
import os

import numpy as np
from scipy import ndimage as ndi

_s = importlib.util.spec_from_file_location("_fig5", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig5.py"))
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
        if not (20 <= rr.size <= 1500):
            continue
        c, r = cc.mean(), rr.mean()
        if not (cal["left"] + 5 < c < cal["right"] - 5 and r < cal["ab"][0]):
            continue
        if np.ptp(cc) > 45 or np.ptp(rr) > 45:
            continue
        comps.append([rr.min(), rr.max(), cc.min(), cc.max()])
    # merge halves of one circle
    merged = []
    for b in sorted(comps, key=lambda q: q[2]):
        for m in merged:
            if abs((m[2] + m[3]) / 2 - (b[2] + b[3]) / 2) < 30 and abs((m[0] + m[1]) / 2 - (b[0] + b[1]) / 2) < 30:
                m[:] = [min(m[0], b[0]), max(m[1], b[1]), min(m[2], b[2]), max(m[3], b[3])]
                break
        else:
            merged.append(list(b))
    out = []
    for r0, r1, c0, c1 in merged:
        r, c = (r0 + r1) / 2.0, (c0 + c1) / 2.0
        x = cal["ax"] * c + cal["bx"]
        y = cal["ay"] * r + cal["by"]
        dpx = 3.0 + cal["misy"]  # centring of a partly hidden hole plus the calibration misfit
        dy = dpx * abs(cal["ay"])
        out.append({"x": round(float(x), 1), "y": float(y), "lo": float(y - dy), "hi": float(y + dy),
                    "px": [float(c), float(r)], "px_lo": float(r + dpx), "px_hi": float(r - dpx),
                    "note": "open circle; interval: 3 px of centring plus %.1f px h-scale misfit" % cal["misy"]})
    out.sort(key=lambda d: d["x"])
    return out
