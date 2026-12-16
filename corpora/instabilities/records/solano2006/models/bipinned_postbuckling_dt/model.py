# Bi-pinned rod, closed-form post-buckling (Eqs. 15, 16.2, 17, 18.1, 19), at a given temperature
# parameter Delta t (the abscissa of Figs. 5a-d). The paper's procedure takes the end slope beta
# (c = sin(beta/2)) as the parameter and computes Delta t from Eq. 19; here c is found so that
# Eq. 19 gives the requested Delta t.
import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq


def _ints(c):
    m = c * c
    g = lambda ph: 1.0 - m * np.sin(ph) ** 2
    A = quad(lambda ph: 1.0 / np.sqrt(g(ph)), 0.0, np.pi / 2, epsabs=1e-14, epsrel=1e-13)[0]
    B = quad(lambda ph: (1.0 - 2 * m * np.sin(ph) ** 2) / np.sqrt(g(ph)), 0.0, np.pi / 2, epsabs=1e-14, epsrel=1e-13)[0]
    C = quad(lambda ph: (1.0 - 2 * m * np.sin(ph) ** 2) ** 2 / np.sqrt(g(ph)), 0.0, np.pi / 2, epsabs=1e-14, epsrel=1e-13)[0]
    return A, B, C


def _dt(c, lam):
    A, B, C = _ints(c)
    p = (2.0 * B) ** 2                      # Eq. 18.1
    ls = 2.0 / np.sqrt(p) * A               # Eq. 15
    return lam**2 * (ls - 1.0) + 2.0 * np.sqrt(p) * C, p   # Eq. 19


def run(inputs, settings):
    lam, dt = inputs["lam"], inputs["dt"]
    if dt <= _dt(1e-9, lam)[0]:
        raise ValueError("Delta t below the critical value: the rod is straight")
    c = brentq(lambda c: _dt(c, lam)[0] - dt, 1e-9, 0.9, xtol=1e-15, rtol=1e-14)
    _, p = _dt(c, lam)
    return {"p": float(p),
            "ymax": float(2.0 * c / np.sqrt(p)),          # Eq. 16.2 at phi0 = 0
            "theta_max": float(2.0 * np.arcsin(c)),       # beta, at the ends
            "kappa_max": float(-2.0 * c * np.sqrt(p))}    # Eq. 17 at phi0 = 0
