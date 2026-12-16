# Deflected shape y(x) of the pinned rod with one end restrained by a linear spring, in closed form
# (Eqs. 15, 16.1, 16.2, 18.2, p = k_s delta) at a given total deformation l* - 1. c = sin(beta/2) is
# found so that Eq. 15 gives l*; then for each requested x, phi0 is found from Eq. 16.1 and y from
# Eq. 16.2. x runs from 0 (the fixed pin, phi0 = pi/2) to 1 + delta (the spring end, phi0 = -pi/2).
# The input curve supplies only the x positions at which y is wanted.
import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq


def _g(c, ph):
    return 1.0 - c * c * np.sin(ph) ** 2


def _B(c, a=0.0, b=np.pi / 2):
    return quad(lambda ph: (1.0 - 2 * c * c * np.sin(ph) ** 2) / np.sqrt(_g(c, ph)), a, b, epsabs=1e-14, epsrel=1e-12)[0]


def _A(c):
    return quad(lambda ph: 1.0 / np.sqrt(_g(c, ph)), 0.0, np.pi / 2, epsabs=1e-14, epsrel=1e-12)[0]


def _p(c, ks):
    I = (2.0 * _B(c)) ** 2
    W = (8.0 + 108.0 * I / ks + 12.0 * np.sqrt(I) / ks * np.sqrt(12.0 * ks + 81.0 * I)) ** (1.0 / 3.0)
    delta = (W - 2.0) ** 2 / (6.0 * W)                                   # Eq. 18.2
    return ks * delta


def run(inputs, settings):
    ks = inputs["ks"]
    target = 1.0 + inputs["strain"]
    c = brentq(lambda c: 2.0 / np.sqrt(_p(c, ks)) * _A(c) - target, 1e-9, 0.7, xtol=1e-15)   # Eq. 15
    sp = np.sqrt(_p(c, ks))
    span = 2.0 * _B(c) / sp
    xs = list(inputs["X"]["x"])
    ys = []
    for x in xs:
        if x <= 0.0 or x >= span:
            ys.append(0.0 if abs(x) < 1e-12 or abs(x - span) < 1e-12 else float("nan"))
            continue
        ph0 = brentq(lambda f: _B(c, f, np.pi / 2) / sp - x, -np.pi / 2, np.pi / 2, xtol=1e-14)   # Eq. 16.1
        ys.append(float(2.0 * c / sp * np.cos(ph0)))                                              # Eq. 16.2
    return {"Y": {"x": xs, "y": ys}}
