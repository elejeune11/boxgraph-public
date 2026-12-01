import numpy as np
from scipy.optimize import least_squares


def _f(p, s):
    scale, logb, n = p
    return scale / (1.0 + 10.0 ** logb * s ** (1.0 - n))


def run(inputs, settings):
    s = np.asarray(inputs["D_obs"]["x"], float)
    y = np.asarray(inputs["D_obs"]["y"], float)
    g = np.asarray(inputs["D_grid"]["x"], float)
    best = None
    for n0 in (1.5, 2.0, 3.0, 5.0):                    # several starts
        for lb0 in (-3.0, 0.0, 3.0):
            r = least_squares(lambda p: _f(p, s) - y, [max(y), lb0, n0],
                              bounds=([0.0, -12.0, 1.0], [100.0, 12.0, 20.0]))
            if best is None or r.cost < best.cost:
                best = r
    scale, logb, n = best.x
    return {"D_fit": {"x": list(g), "y": list(_f(best.x, g))}, "N": float(n), "B": float(10.0 ** logb)}
