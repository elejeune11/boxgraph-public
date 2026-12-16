# Pinned rod with one end restrained by a linear spring, closed-form post-buckling
# (Eqs. 15, 16.2, 17, 18.2, 19, with p = k_s delta). As in the paper, the parameter is
# c = sin(beta/2): I and then delta (Eq. 18.2) follow, p = k_s delta, and l* from Eq. 15.
# Here c is found so that l* = 1 + strain, the "total deformation" at which Fig. 7 is drawn.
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


def _state(c, ks):
    A, B, C = _ints(c)
    I = (2.0 * B) ** 2
    W = (8.0 + 108.0 * I / ks + 12.0 * np.sqrt(I) / ks * np.sqrt(12.0 * ks + 81.0 * I)) ** (1.0 / 3.0)
    delta = (W - 2.0) ** 2 / (6.0 * W)      # Eq. 18.2
    p = ks * delta
    ls = 2.0 / np.sqrt(p) * A               # Eq. 15
    return p, delta, ls, C


def run(inputs, settings):
    lam, ks = inputs["lam"], inputs["ks"]
    target = 1.0 + inputs["strain"]
    c = brentq(lambda c: _state(c, ks)[2] - target, 1e-9, 0.7, xtol=1e-15, rtol=1e-14)
    p, delta, ls, C = _state(c, ks)
    dt = lam**2 * (ls - 1.0) + 2.0 * np.sqrt(p) * C      # Eq. 19
    return {"dt": float(dt), "p": float(p), "delta": float(delta),
            "ymax": float(2.0 * c / np.sqrt(p)),
            "theta_max": float(2.0 * np.arcsin(c)),
            "kappa_max": float(-2.0 * c * np.sqrt(p))}
