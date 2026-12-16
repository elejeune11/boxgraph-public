# Saddle fixed point of Eqs. (1)-(2): the upper root of 0.04 v^2 + (5 - b) v + 140 + I = 0. v in mV.
import math


def run(inputs, settings):
    b, current = inputs["b"], inputs["I"]
    p = 5.0 - b
    disc = p * p - 4 * 0.04 * (140.0 + current)
    if disc < 0:
        return {"v_thr": None}
    return {"v_thr": (-p + math.sqrt(disc)) / (2 * 0.04)}


def symbolic():
    import sympy as sp
    b, current = sp.symbols("b I", real=True)
    p = 5 - b
    return {"v_thr": (-p + sp.sqrt(p**2 - 4 * sp.Rational(1, 25) * (140 + current))) / (2 * sp.Rational(1, 25))}
