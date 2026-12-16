# Model 3 open-time density per histogram bin: w k exp(-k t), k = d + f; rates in 1/s, times in ms.
import math


def run(inputs, settings):
    V, kT = inputs["V"], inputs["RT_F"]
    d = inputs["A_d"] * math.exp(inputs["q_d"] * V / kT)
    f = inputs["A_f"] * math.exp(inputs["q_f"] * V / kT)
    k = (d + f) * 1e-3
    return {"P": inputs["w"] * k * math.exp(-k * inputs["t"])}


def symbolic():
    import sympy as sp
    A_d, A_f, q_d, q_f, RT_F, V, w, t = sp.symbols("A_d A_f q_d q_f RT_F V w t")
    k = (A_d * sp.exp(q_d * V / RT_F) + A_f * sp.exp(q_f * V / RT_F)) * sp.Rational(1, 1000)
    return {"P": w * k * sp.exp(-k * t)}
