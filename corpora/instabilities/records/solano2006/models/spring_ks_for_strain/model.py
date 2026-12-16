# The spring stiffness k_s at which the critical end displacement of Eq. 8 equals a given delta_c
# (the paper's 'the rod strain has been limited to 2%, which gives k_s = 474.32', p. 4).
# Eq. 8 is solved for k_s by bracketing; delta_c decreases monotonically with k_s.
import math

from scipy.optimize import brentq


def _delta_c(ks):
    pi = math.pi
    w = (8.0 + 108.0 * pi**2 / ks + 12.0 * pi / ks * math.sqrt(12.0 * ks + 81.0 * pi**2)) ** (1.0 / 3.0)
    return (w - 2.0) ** 2 / (6.0 * w)


def run(inputs, settings):
    d = inputs["delta_c"]
    ks = brentq(lambda k: _delta_c(k) - d, 1e-3, 1e9, xtol=1e-12, rtol=1e-14)
    return {"ks": ks}
