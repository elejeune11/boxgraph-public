# Saddle fixed point of Eqs. (1)-(2): the upper root of 0.04 v^2 + (k1 - b) v + k0 + I = 0, with the
# printed k1 = 5 and k0 = 140 of Eq. (1) as inputs. v in mV.
import math


def run(inputs, settings):
    b, current = inputs["b"], inputs["I"]
    p = inputs["k1"] - b
    disc = p * p - 4 * 0.04 * (inputs["k0"] + current)
    if disc < 0:
        return {"v_thr": None}
    return {"v_thr": (-p + math.sqrt(disc)) / (2 * 0.04)}


def symbolic():
    import sympy as sp
    b, current, k1, k0 = sp.symbols("b I k1 k0", real=True)
    p = k1 - b
    return {"v_thr": (-p + sp.sqrt(p**2 - 4 * sp.Rational(1, 25) * (k0 + current))) / (2 * sp.Rational(1, 25))}
