import math

from scipy.optimize import brentq


def run(inputs, settings):
    h, nu, eta, V, w0 = (inputs[k] for k in ("h", "nu", "eta", "V", "w0"))
    B = h ** 3 / (12.0 * (1.0 - nu ** 2))

    def g(t):  # log of the left side minus log of the right side; increasing in t
        return (math.log(3.0 * math.sqrt(2.0) * w0 ** 2) + 2.5 * math.log(h * V) + 2.0 * math.log(t)
                - math.log(256.0 * B ** 2) - 0.5 * math.log(math.pi * eta)
                + h ** 2 * V ** 2 * t ** 3 / (8.0 * eta * B) - math.log(V))

    ts = (8.0 * eta * B / (h ** 2 * V ** 2)) ** (1.0 / 3.0)
    lo, hi = ts * 1e-3, ts
    while g(hi) < 0:
        hi *= 2.0
    while g(lo) > 0:
        lo /= 2.0
    return {"tc": brentq(g, lo, hi, xtol=1e-12 * ts, rtol=1e-13)}
