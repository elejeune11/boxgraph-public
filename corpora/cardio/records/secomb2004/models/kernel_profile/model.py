# Eqs. 13-14 in the normalised variable x = s/r0: r0 F is a function of x alone.
import math

from scipy.special import ellipe, ellipk


def run(inputs, settings):
    x = inputs["x"]
    m = 1.0 / (1.0 + x * x / 4.0)  # k^2; scipy's ellipk/ellipe take the parameter m = k^2
    k = math.sqrt(m)
    return {
        "r0F_centerline": 0.5 * (x * x + 1.0) ** -1.5,
        "r0F_ring": float(k * (ellipk(m) - ellipe(m)) / (4.0 * math.pi)),
    }
