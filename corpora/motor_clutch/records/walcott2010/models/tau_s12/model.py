# Eq. S12: tau = 2 c L b0Lin / (-(F0 + v0 b) + sqrt((F0 + v0 b)^2 + 4 b v0 F0 c)).
# nm * pN s/nm = pN s; the denominator is in pN; tau in s.
import math


def run(inputs, settings):
    c, L, b0, F0, v0, b = (inputs[k] for k in ("c", "L", "b0Lin", "F0", "v0", "b"))
    B = F0 + v0 * b
    return {"tau": 2.0 * c * L * b0 / (-B + math.sqrt(B * B + 4.0 * b * v0 * F0 * c))}


def symbolic():
    import sympy as sp
    c, L, b0, F0, v0, b = sp.symbols("c L b0Lin F0 v0 b", positive=True)
    B = F0 + v0 * b
    return {"tau": 2 * c * L * b0 / (-B + sp.sqrt(B**2 + 4 * b * v0 * F0 * c))}
