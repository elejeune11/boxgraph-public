# Inverse of the Boltzmann p = 1/(1 + exp(-(V - V1/2)/ka)): (V - V1/2)/ka = ln(p/(1 - p)).
import math


def _logit(p):
    return math.log(p / (1.0 - p))


def run(inputs, settings):
    lo = inputs["p_lo"] / 100.0
    hi = inputs["p_hi"] / 100.0
    return {"n": _logit(hi) - _logit(lo)}


def symbolic():
    import sympy as sp
    p_lo, p_hi = sp.symbols("p_lo p_hi", positive=True)
    lo, hi = p_lo / 100, p_hi / 100
    return {"n": sp.log(hi / (1 - hi)) - sp.log(lo / (1 - lo))}
