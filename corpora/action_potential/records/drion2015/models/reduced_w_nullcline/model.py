# The w nullcline of the reduced Connor-Stevens model (Fig. 7B, green): w = w_oo(V) = m_Kd,oo(V), with the
# printed exponential fit m_Kd,oo(V) = 1/(1.05 + exp(-0.065 (41.6 + V))) (Methods, p. 8). Units: mV.
import math


def run(inputs, settings):
    return {"w": 1.0 / (1.05 + math.exp(-0.065 * (41.6 + inputs["V"])))}


def symbolic():
    import sympy as sp
    V = sp.symbols("V")
    return {"w": 1 / (sp.Rational(105, 100) + sp.exp(-sp.Rational(65, 1000) * (sp.Rational(416, 10) + V)))}
