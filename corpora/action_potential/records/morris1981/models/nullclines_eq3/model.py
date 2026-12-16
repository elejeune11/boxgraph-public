# Nullclines of the all-K+ system (Eq. 3 with mu = N, gCa = 0) in the V,N plane, as Fig. 5a draws them:
#   V-dot = 0:  I - gL (V - VL) - gK N (V - VK) = 0  ->  N = [I - gL (V - VL)] / [gK (V - VK)]
#   N-dot = 0:  N = N_inf(V) = 1/2 {1 + tanh[(V - V3)/V4]}   (Eq. 2)
# I in uA/cm2, g in mmho/cm2, V in mV: the currents balance in uA/cm2, N is dimensionless.
import math


def run(inputs, settings):
    V = inputs["V"]
    n_v = (inputs["I"] - inputs["gL"] * (V - inputs["VL"])) / (inputs["gK"] * (V - inputs["VK"]))
    n_inf = 0.5 * (1.0 + math.tanh((V - inputs["V3"]) / inputs["V4"]))
    return {"N_vnull": n_v, "N_inf": n_inf}


def symbolic():
    import sympy as sp
    I, gK, gL, VK, VL, V3, V4, V = sp.symbols("I gK gL VK VL V3 V4 V")
    return {"N_vnull": (I - gL * (V - VL)) / (gK * (V - VK)),
            "N_inf": sp.Rational(1, 2) * (1 + sp.tanh((V - V3) / V4))}
