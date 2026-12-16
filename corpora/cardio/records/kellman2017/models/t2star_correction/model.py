# The two echoes give T2* from S1/S2 = exp((TE2 - TE1)/T2*); the amplitude without T2* loss is then
# S0 = S1 exp(TE1/T2*). The gain over the echo-1 signal depends only on TE1 and T2*.
import math


def run(inputs, settings):
    return {"gain": 100.0 * (math.exp(inputs["TE1"] / inputs["T2s"]) - 1.0)}


def symbolic():
    import sympy as sp
    TE1, T2s = sp.symbols("TE1 T2s", positive=True)
    return {"gain": 100 * (sp.exp(TE1 / T2s) - 1)}
