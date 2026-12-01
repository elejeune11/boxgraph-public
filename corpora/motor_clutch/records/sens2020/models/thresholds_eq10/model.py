import math

from scipy.optimize import brentq


def run(inputs, settings):
    ron, a1, vpbar = inputs["ron"], inputs["a1bar"], inputs["vpbar"]
    rp = brentq(lambda r: r * math.log(r) - vpbar, 1.0, max(3.0, vpbar + 3.0), xtol=1e-14, rtol=1e-14)
    lr = math.log(rp)
    a_star = rp * (rp + ron) ** 2 * (lr + 1.0) / (ron * (rp * lr - rp - ron))
    x = a1 / a_star - 1.0
    return {"kinf": (ron + rp) / 2.0 * x, "zinf": 2.0 * x, "a1star": a_star}
