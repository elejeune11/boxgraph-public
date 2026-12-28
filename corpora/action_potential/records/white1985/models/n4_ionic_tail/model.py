# The ionic tail p. 10 describes for the n^4 scheme: one exponential whose time constant is that of the
# gating tail divided by the number of particles. Conductance in mS/cm2, times in ms.
import math


def run(inputs, settings):
    tau_K = inputs["tau_g"] / inputs["p"]
    return {"gK": inputs["g0"] * math.exp(-inputs["t"] / tau_K)}


def symbolic():
    import sympy as sp
    g0, p, tau_g, t = sp.symbols("g0 p tau_g t", positive=True)
    return {"gK": g0 * sp.exp(-p * t / tau_g)}
