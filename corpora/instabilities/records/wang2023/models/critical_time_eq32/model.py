import math

from scipy.special import lambertw


def run(inputs, settings):
    h, nu, eta, V, w0 = (inputs[k] for k in ("h", "nu", "eta", "V", "w0"))
    B = h ** 3 / (12.0 * (1.0 - nu ** 2))
    # the argument of W0 in logs (it is of order 1e20 and more)
    ln_arg = (29.0 / 4.0) * math.log(2.0) + 0.75 * math.log(math.pi) + 2.0 * math.log(B) \
        - 0.5 * math.log(3.0) - 0.25 * math.log(V) - 0.25 * math.log(eta) - 1.75 * math.log(h) - 3.0 * math.log(w0)
    W = float(lambertw(math.exp(ln_arg)).real) if ln_arg < 700 else _w_large(ln_arg)
    return {"tc": W ** (1.0 / 3.0) * (16.0 * eta * B / (3.0 * h ** 2 * V ** 2)) ** (1.0 / 3.0)}


def _w_large(ln_x):
    w = ln_x - math.log(ln_x)
    for _ in range(50):
        w = w - (w + math.log(w) - ln_x) / (1.0 + 1.0 / w)
    return w
