"""Fig. 10 (p. 16): the dashed curve (sustained current of the Vandenberg-Bezanilla model), right axis, where a dash covers the potential"""
import importlib.util
from pathlib import Path

import numpy as np

_s = importlib.util.spec_from_file_location("clay2005_figlib", Path(__file__).with_name("_lib.py"))
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)


def read(image, at):
    m = L.ink(image)
    k = 1 / 0.4
    xa = L.Axis([L.tick_col(m, c * k, 154 * k, 164 * k) for c in (319, 505, 695, 884, 1074, 1263, 1454)], [-80, -60, -40, -20, 0, 20, 40])
    r0 = L.tick_row(m, 170 * k, 745 * k, 870 * k)
    ya = L.Axis([r0] + [L.tick_row(m, r * k, 1600 * k, 1610 * k) for r in (374, 577, 776)], [0, -10, -20, -30])

    pts = {-50: -4.7, -45: -8.6, -40: -13, -35: -17.2, -25: -23.8, -20: -25.6, -15: -26.2, -10: -25.4, -5: -23, 0: -19.5, 5: -16, 10: -12.4, 15: -9}
    out = []
    for v in at:                       # the nearest dash within 1.2 mV of the position asked for
        best = None
        for d in np.arange(0, 1.21, 0.1):
            for s in (1, -1):
                q = L.curve_at(m, xa, ya, [v + s * d], (174 * k, 704 * k), near=lambda u: pts[int(v)], max_run=80)[0]
                if best is None and q["y"] is not None and abs(q["y"] - pts[int(v)]) < 2.5:
                    best = (s * d, q)
        if best is None:
            out.append({"x": v, "y": None, "note": "no dash within 1.2 mV"})
            continue
        d, q = best
        e = abs(d) * 1.0               # at most 1 uA/cm2 per mV along this curve
        q.update(x=v, lo=q["lo"] - e, hi=q["hi"] + e, note=f"dash read {d:+.1f} mV away")
        out.append(q)
    return out
