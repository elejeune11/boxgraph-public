"""Fig. 1, inset (p. 4): the first K+ current of each record after the second step, about 0.2 ms into it, against the level of that step (levels in the order of the drawn protocol; -30 mV is the record that goes on)"""
import importlib.util
from pathlib import Path

import numpy as np

_s = importlib.util.spec_from_file_location("clay2005_figlib2", Path(__file__).with_name("_lib2.py"))
H = importlib.util.module_from_spec(_s)
_s.loader.exec_module(H)
L = H.L


def read(image, at):
    m = L.ink(image)
    xa = L.Axis([L.tick_col(m, c, 1256, 1268) for c in (468, 860, 1252)], [10, 20, 30])
    ya = L.Axis([L.tick_row(m, 692, 86, 100), L.tick_row(m, 1114, 100, 144)], [2, 0])
    # the zero line of the inset ends where the first step begins; the second step begins where the tails begin
    zero_end = max(np.nonzero(m[1106:1122, 80:160].sum(axis=0) >= 5)[0]) + 80

    rows = {10: 712, -10: 847, -30: 968, -50: 1060, -70: 1125, -90: 1172, -110: 1200}
    res = []
    for v in at:
        q = next((q for q in (H.run_at(m, c, rows[int(v)], 16, 45) for c in (1335, 1336, 1337, 1338, 1334, 1339)) if q), None)
        if q is None:
            res.append({"x": v, "y": None, "note": "no single line"})
            continue
        res.append(L.point(1335, q[0], xa, ya, q[1] + 2 + (10 if abs(v) in (10, 90, 110) else 2), x_as=v))
    return res
