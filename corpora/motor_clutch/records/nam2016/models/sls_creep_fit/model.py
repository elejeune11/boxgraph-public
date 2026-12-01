import numpy as np
from scipy.optimize import least_squares


def _f(p, t):
    p0, p1, tau = p
    return p0 + p1 * (1.0 - np.exp(-t / tau))


def run(inputs, settings):
    t = np.asarray(inputs["eps"]["x"], float)
    y = np.asarray(inputs["eps"]["y"], float)
    best = None
    for tau0 in (10.0, 30.0, 100.0, 300.0, 1000.0, 3000.0):      # several starts: the fit is not convex in tau
        p_init = [max(y[0], 1e-3), max(y[-1] - y[0], 1e-3), tau0]
        r = least_squares(lambda p: _f(p, t) - y, p_init, bounds=([0, 0, 1e-2], [10, 10, 1e6]))
        if best is None or r.cost < best.cost:
            best = r
    p0, p1, tau = best.x
    return {"eps_fit": {"x": list(t), "y": list(_f(best.x, t))}, "tau": float(tau), "ratio": float(p1 / p0)}
