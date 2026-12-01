import numpy as np
from scipy.optimize import least_squares


def _f(p, t):
    p0, p1, tau, p2 = p
    return p0 + p1 * (1.0 - np.exp(-t / tau)) + p2 * t


def run(inputs, settings):
    t = np.asarray(inputs["eps"]["x"], float)
    y = np.asarray(inputs["eps"]["y"], float)
    slope0 = max((y[-1] - y[len(y) // 2]) / (t[-1] - t[len(t) // 2]), 1e-6)
    best = None
    for tau0 in (10.0, 30.0, 100.0, 300.0, 1000.0):              # several starts: the fit is not convex in tau
        p_init = [max(y[0], 1e-3), 0.1, tau0, slope0]
        r = least_squares(lambda p: _f(p, t) - y, p_init, bounds=([0, 0, 1e-2, 0], [10, 10, 1e6, 1]))
        if best is None or r.cost < best.cost:
            best = r
    p0, p1, tau, p2 = best.x
    return {"eps_fit": {"x": list(t), "y": list(_f(best.x, t))}, "tau": float(tau),
            "ratio": float(p1 / p0) if p0 > 0 else float("inf")}
