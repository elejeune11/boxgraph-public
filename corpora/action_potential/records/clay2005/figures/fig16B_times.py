"""Fig. 16(B) (p. 23): the times of the HH model's action potential peaks after the first, in the 105 Hz train; the time scale is the pulse marks below panel A, 1/105 s apart"""
import importlib.util
from pathlib import Path

import numpy as np

_s = importlib.util.spec_from_file_location("clay2005_figlib", Path(__file__).with_name("_lib.py"))
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)


def read(image, at):
    m = L.ink(image)
    k = 1 / 0.38
    rows = m[int(420 * k):int(440 * k), int(85 * k):int(1420 * k)].any(axis=0)
    d = [85 * k + (a + b) / 2 for a, b in L.runs(np.nonzero(rows)[0], gap=6) if 8 < b - a < 40]
    xa = L.Axis(d, [i * 1000 / 105 for i in range(len(d))])
    top, bot = L.vbar(m, 1549 * k, 675 * k, 865 * k)
    s = m[int(535 * k):int(620 * k), int(80 * k):int(1470 * k)]
    tips = []
    for a, b in L.runs(np.nonzero(s[60 * 1:].any(axis=0))[0], gap=60):
        q = s[:, a:b + 1]
        r = np.nonzero(q.any(axis=1))[0][0]
        c = 80 * k + a + float(np.nonzero(q[r + 3])[0].mean())
        if r < 60:
            tips.append((c, 535 * k + r))
    out = []
    for i, (c, r) in enumerate(tips[1:], 2):
        y = (c - tips[0][0]) * xa.k
        e = (5 + xa.mis) * xa.k
        out.append({"x": float(i), "y": y, "lo": y - e, "hi": y + e, "px": [float(c), float(r)], "note": f"{len(d)} pulse marks"})
    return out
