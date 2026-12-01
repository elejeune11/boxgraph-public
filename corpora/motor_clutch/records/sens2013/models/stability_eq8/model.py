import math

from scipy.special import lambertw


def run(inputs, settings):
    v0t, ron = inputs["v0t"], inputs["ron"]
    L = float(lambertw(v0t).real)  # log r0, from v0/v_beta = r0 log r0
    r0 = math.exp(L)
    return {"kc": (r0 * (L - 1) - ron) / (r0 * (L + 1)) * ron / (ron + r0)}


def symbolic():
    import sympy as sp
    v0t, ron = sp.symbols("v0t ron", positive=True)
    L = sp.LambertW(v0t)
    r0 = sp.exp(L)
    return {"kc": (r0 * (L - 1) - ron) / (r0 * (L + 1)) * ron / (ron + r0)}
