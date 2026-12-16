# Bi-pinned rod, closed-form post-buckling (Eqs. 15, 16.2, 17, 18.1, 19).
# The paper's procedure takes the end slope beta (c = sin(beta/2)) as the parameter; here the
# parameter c is found so that the deformed length l* (Eq. 15) equals 1 + strain, the
# "total deformation" at which Fig. 7 is drawn.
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


def _state(c):
    A, B, C = _ints(c)
    p = (2.0 * B) ** 2                      # Eq. 18.1
    ls = 2.0 / np.sqrt(p) * A               # Eq. 15
    return p, ls, C


def run(inputs, settings):
    lam = inputs["lam"]
    target = 1.0 + inputs["strain"]
    c = brentq(lambda c: _state(c)[1] - target, 1e-9, 0.7, xtol=1e-15, rtol=1e-14)
    p, ls, C = _state(c)
    dt = lam**2 * (ls - 1.0) + 2.0 * np.sqrt(p) * C      # Eq. 19
    return {"dt": float(dt), "p": float(p),
            "ymax": float(2.0 * c / np.sqrt(p)),          # Eq. 16.2 at phi0 = 0
            "theta_max": float(2.0 * np.arcsin(c)),       # beta, at the ends
            "kappa_max": float(-2.0 * c * np.sqrt(p))}    # Eq. 17 at phi0 = 0
