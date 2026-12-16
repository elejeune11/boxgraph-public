# Eqs. 12-14 in the normalised variable x = s/r0: r0 F is then a function of x alone,
# and the integral of F ds equals the integral of r0 F dx.
import math

from scipy.integrate import quad
from scipy.special import ellipe, ellipk


def _centerline(x):
    return 0.5 * (x * x + 1.0) ** -1.5


def _ring_distributed(x):
    m = 1.0 / (1.0 + x * x / 4.0)  # k^2; scipy's ellipk/ellipe take the parameter m = k^2
    k = math.sqrt(m)
    return k * (ellipk(m) - ellipe(m)) / (4.0 * math.pi)


def _integral(f):
    # even in x; the ring term has a log singularity at x = 0, so split there
    a = quad(f, 0.0, 1.0, limit=200)[0] + quad(f, 1.0, math.inf, limit=200)[0]
    return 2.0 * a


def run(inputs, settings):
    return {
        "frac_centerline": _integral(_centerline),
        "frac_ring_distributed": _integral(_ring_distributed),
    }
