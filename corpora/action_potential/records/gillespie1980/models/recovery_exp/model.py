# I_dt/I_oo = 1 - (1 - r0) exp(-dt/tau) (Fig. 14 legend).
import math


def run(inputs, settings):
    p = inputs
    return {"r": 1 - (1 - p["r0"]) * math.exp(-p["dt"] / p["tau"])}


def symbolic():
    import sympy as sp
    r0, tau, dt = sp.symbols("r0 tau dt", positive=True)
    return {"r": 1 - (1 - r0) * sp.exp(-dt / tau)}
