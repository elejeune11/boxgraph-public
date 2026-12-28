"""Fig. 8(D) (p. 14): the times of the three peaks of the simulated action potentials from the foot of the pulse, in order; the bar of the panel has no label and is taken as the 5 ms of panel A"""
import importlib.util
from pathlib import Path

import numpy as np

_s = importlib.util.spec_from_file_location("clay2005_figlib2", Path(__file__).with_name("_lib2.py"))
H = importlib.util.module_from_spec(_s)
_s.loader.exec_module(H)
L = H.L


def read(image, at):
    m = L.ink(image)
    k = 3927 / 2451
    b0, b1 = L.hbar(m, 1459 * k, 1518 * k, 1840 * k, w=16)
    rest = np.median([H.run_at(m, c, 1303 * k, 14, 50)[0] for c in range(int(1460 * k), int(1512 * k), 6)])
    def up(c):
        q = H.run_at(m, c, rest, 90, 60)
        return q is not None and q[0] < rest - 5
    on = next(c for c in range(int(1512 * k), int(1512 * k) + 120) if all(up(c + i) for i in range(6)))
    res = []
    for i, (c, r) in enumerate(((1719, 832), (1798, 840), (1873, 850)), 1):
        a, b = H.tip(m, c * k - 14, c * k + 14, r * k - 25, r * k + 25)
        res.append(H.value(i, 5 * (a - on) / (b1 - b0), 8 * 5 / (b1 - b0), (a, b)))
    return res
