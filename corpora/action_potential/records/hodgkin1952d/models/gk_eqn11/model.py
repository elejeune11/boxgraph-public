# Eqn. (11) of Hodgkin & Huxley (1952d): g_K during a voltage-clamp step, in m.mho/cm2, t in msec.
import math


def run(inputs, settings):
    a = inputs["gKinf"] ** 0.25
    b = inputs["gK0"] ** 0.25
    return {"gK": (a - (a - b) * math.exp(-inputs["t"] / inputs["tau_n"])) ** 4}


def symbolic():
    import sympy as sp
    gK0, gKinf, tau_n, t = sp.symbols("gK0 gKinf tau_n t", positive=True)
    a, b = gKinf ** sp.Rational(1, 4), gK0 ** sp.Rational(1, 4)
    return {"gK": (a - (a - b) * sp.exp(-t / tau_n)) ** 4}
