import math

import numpy as np
from scipy.optimize import brentq


def _rhs(N, Phi, Nt, gamma, phi_c, phi_s):
    # right-hand side of Eq. 6 (dimensionless time), exponents clipped against overflow
    x = Phi / N
    a = min(-(x - phi_c), 700.0)
    b = min(x - phi_s, 700.0)
    return -N * (math.exp(a) + math.exp(b)) + gamma * (Nt - N)


def roots(Phi, Nt, gamma, phi_c, phi_s, grid=4000):
    """(Nu, Ns): the two roots of Eq. 6 in (0, Nt], or (0, 0) if there are none."""
    lo = max(1e-9 * Nt, Phi / 650.0) if Phi > 0 else 1e-9 * Nt
    xs = np.geomspace(lo, Nt, grid)
    v = np.array([_rhs(x, Phi, Nt, gamma, phi_c, phi_s) for x in xs])
    i = int(np.argmax(v))
    if v[i] <= 0:
        return 0.0, 0.0
    f = lambda N: _rhs(N, Phi, Nt, gamma, phi_c, phi_s)
    Ns = brentq(f, xs[i], Nt, xtol=1e-12 * Nt) if v[-1] < 0 else float(Nt)
    if v[0] < 0:
        Nu = brentq(f, xs[0], xs[i], xtol=1e-12 * Nt)
    else:   # no lower root at this force (Phi = 0): the flow is positive down to N = 0
        Nu = 0.0
    return Nu, Ns


def run(inputs, settings):
    Nu, Ns = roots(inputs["Phi"], inputs["Nt"], inputs["gamma"], inputs["phi_c"], inputs["phi_s"],
                   int(settings.get("grid", 4000)))
    return {"Ns": Ns, "Nu": Nu}
