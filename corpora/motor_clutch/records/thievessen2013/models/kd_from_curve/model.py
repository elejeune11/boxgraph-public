# Least-squares fit of the single-site saturation law B = Bmax A / (Kd + A) to a curve or
# a set of points (A in uM, B in percent). Unweighted: the paper does not say how its fits
# were weighted. Deterministic: a grid in log Kd, then the closed-form Bmax for each Kd,
# then a bounded scalar refinement.
import math

import numpy as np
from scipy.optimize import minimize_scalar


def _bmax(kd, A, B):
    f = A / (kd + A)
    return float(np.dot(f, B) / np.dot(f, f))


def _sse(logkd, A, B):
    kd = math.exp(logkd)
    f = A / (kd + A)
    return float(np.sum((B - _bmax(kd, A, B) * f) ** 2))


def run(inputs, settings):
    A = np.asarray(inputs["B"]["x"], dtype=float)
    B = np.asarray(inputs["B"]["y"], dtype=float)
    grid = np.linspace(math.log(0.01), math.log(1000.0), 400)
    k0 = int(np.argmin([_sse(g, A, B) for g in grid]))
    lo, hi = grid[max(0, k0 - 1)], grid[min(len(grid) - 1, k0 + 1)]
    res = minimize_scalar(_sse, bounds=(lo, hi), args=(A, B), method="bounded", options={"xatol": 1e-9})
    kd = math.exp(res.x)
    return {"Kd": kd, "Bmax": _bmax(kd, A, B)}
