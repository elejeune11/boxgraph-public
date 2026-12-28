# m rising exponentially from 0 towards 1.
import math


def run(inputs, settings):
    return {"m": 1 - math.exp(-inputs["t"] / inputs["tau_m"])}


def symbolic():
    import sympy as sp
    t, tau_m = sp.symbols("t tau_m", positive=True)
    return {"m": 1 - sp.exp(-t / tau_m)}
