import math


def run(inputs, settings):
    """n0/n_inf = 1 - exp(-t0/tau), the inverse of t0 = tau ln[n_inf/(n_inf - n0)], point by point."""
    c = inputs["t0_over_tau"]
    return {"n0_over_ninf": {"x": list(c["x"]), "y": [1 - math.exp(-v) for v in c["y"]]}}
