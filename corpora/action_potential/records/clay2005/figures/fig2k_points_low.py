"""Fig. 2, middle panel (p. 5): the four touching filled circles between about -62 and -56 mV that fig2k_points leaves out, each found by the best fit of a disc of the size of the free circles"""
import importlib.util
from pathlib import Path

import numpy as np

_s = importlib.util.spec_from_file_location("clay2005_figlib2", Path(__file__).with_name("_lib2.py"))
H = importlib.util.module_from_spec(_s)
_s.loader.exec_module(H)
L = H.L


def read(image, at):
    m = L.ink(image)
    k = 1 / 0.45
    xa, ya = L.axes(m, [(465 * k, -80), (676 * k, -60), (891 * k, -40), (1103 * k, -20), (1521 * k, 20)],
                    [(535 * k, 1.0), (879 * k, 0.5)], (1226 * k, 1233 * k), (1298 * k, 1306 * k))
    r0 = L.tick_row(m, 1221 * k, 1150 * k, 1250 * k)
    ya = L.Axis([L.tick_row(m, 535 * k, 1298 * k, 1306 * k), L.tick_row(m, 879 * k, 1298 * k, 1306 * k), r0], [1.0, 0.5, 0.0])
    R = 22
    yy, xx = np.mgrid[-R - 8:R + 9, -R - 8:R + 9]
    d = np.hypot(yy, xx)
    inside, above = d <= R - 2, (d >= R + 3) & (d <= R + 7) & (yy < -0.5 * d)
    res = []
    for c, r in ((1461, 2692), (1506, 2682), (1561, 2668), (1602, 2649)):
        best = max(((m[r + j - R - 8:r + j + R + 9, c + i - R - 8:c + i + R + 9][inside].mean()
                     - 0.7 * m[r + j - R - 8:r + j + R + 9, c + i - R - 8:c + i + R + 9][above].mean(), -abs(i) - abs(j), i, j)
                    for i in range(-14, 15) for j in range(-14, 15)))
        res.append(L.point(c + best[2], r + best[3], xa, ya, 6, note=f"disc fit score {best[0]:.2f}"))
    return res
