import math


def run(inputs, settings):
    """n0/n_inf = 1 - exp(-t0/tau), the inverse of t0 = tau ln[n_inf/(n_inf - n0)]."""
    return {"n0_over_ninf": 1 - math.exp(-inputs["t0_over_tau"])}


def symbolic():
    import sympy as sp
    t0_over_tau = sp.symbols("t0_over_tau", positive=True)
    return {"n0_over_ninf": 1 - sp.exp(-t0_over_tau)}
