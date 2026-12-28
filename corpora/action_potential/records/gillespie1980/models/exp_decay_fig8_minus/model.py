# The equations of the Fig. 8 legend with a minus sign in the bracket: I = (I0 - Iinf) exp(-dt/tau) + Iinf.
import math


def run(inputs, settings):
    p = inputs
    return {"I": (p["I0"] - p["Iinf"]) * math.exp(-p["dt"] / p["tau"]) + p["Iinf"]}


def symbolic():
    import sympy as sp
    I0, Iinf, tau, dt = sp.symbols("I0 Iinf tau dt", positive=True)
    return {"I": (I0 - Iinf) * sp.exp(-dt / tau) + Iinf}
