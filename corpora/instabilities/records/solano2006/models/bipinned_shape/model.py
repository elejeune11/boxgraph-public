# Deflected shape y(x) of the bi-pinned rod in closed form (Eqs. 15, 16.1, 16.2, 18.1) at a given
# total deformation l* - 1. c = sin(beta/2) is found so that Eq. 15 gives l*; then for each requested
# x, phi0 is found from Eq. 16.1 and y from Eq. 16.2. x runs from 0 (phi0 = pi/2) to the far end
# (phi0 = -pi/2). The input curve supplies only the x positions at which y is wanted.
import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq


def _g(c, ph):
    return 1.0 - c * c * np.sin(ph) ** 2


def _B(c, a=0.0, b=np.pi / 2):
    return quad(lambda ph: (1.0 - 2 * c * c * np.sin(ph) ** 2) / np.sqrt(_g(c, ph)), a, b, epsabs=1e-14, epsrel=1e-12)[0]


def _A(c):
    return quad(lambda ph: 1.0 / np.sqrt(_g(c, ph)), 0.0, np.pi / 2, epsabs=1e-14, epsrel=1e-12)[0]


def shape(c, p, xs):
    sp = np.sqrt(p)
    ys = []
    for x in xs:
        span = 2.0 * _B(c) / sp
        if x <= 0.0 or x >= span:
            ys.append(0.0 if abs(x) < 1e-12 or abs(x - span) < 1e-12 else float("nan"))
            continue
        ph0 = brentq(lambda f: _B(c, f, np.pi / 2) / sp - x, -np.pi / 2, np.pi / 2, xtol=1e-14)   # Eq. 16.1
        ys.append(float(2.0 * c / sp * np.cos(ph0)))                                              # Eq. 16.2
    return ys


def run(inputs, settings):
    target = 1.0 + inputs["strain"]
    pcs = lambda c: (2.0 * _B(c)) ** 2                                  # Eq. 18.1
    c = brentq(lambda c: 2.0 / np.sqrt(pcs(c)) * _A(c) - target, 1e-9, 0.7, xtol=1e-15)   # Eq. 15
    xs = list(inputs["X"]["x"])
    return {"Y": {"x": xs, "y": shape(c, pcs(c), xs)}}
