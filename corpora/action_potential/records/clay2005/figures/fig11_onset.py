"""Fig. 11, middle panel (p. 18): the filled circles between 2 ms and 50 s: peak I_Na at 0 mV relative to no prepulse, against the duration of the prepulse to -55 mV (the points at 0 and infinity left out)"""
import importlib.util
from pathlib import Path

import numpy as np

_s = importlib.util.spec_from_file_location("clay2005_figlib", Path(__file__).with_name("_lib.py"))
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)


def read(image, at):
    m = L.ink(image)
    k = 1 / 0.35
    xa = L.Axis([L.tick_col(m, c, r0, r1) for c, r0, r1 in ((918, 3155, 3161), (1382, 3164, 3172), (1844, 3168, 3176), (2304, 3178, 3185))], [-2, -1, 0, 1])
    ya = L.Axis([L.tick_row(m, r * k, 79 * k, 84 * k, w=22) for r in (437, 570, 703, 836, 967, 1098)], [1.0, 0.8, 0.6, 0.4, 0.2, 0.0])
    ya.tilt(m, (600, 3147), (2600, 3171), 240)
    bl, _ = L.blobs(m, 14, box=(190 * k, 460 * k, 950 * k, 800 * k), min_area=700)
    d = float(np.median([b[2] for b in bl]))
    pts = []
    for c, r, w, h, a in bl:
        if w > 1.4 * d:                # two circles that touch
            pts += [(c - w / 2 + d / 2, r), (c + w / 2 - d / 2, r)]
        else:
            pts.append((c, r))
    return [L.point(c, r, xa, ya, 5, x_as=float(10 ** xa.val(c))) for c, r in pts]
