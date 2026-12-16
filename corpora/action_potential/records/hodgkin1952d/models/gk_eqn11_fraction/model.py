# Eqn. (11) of Hodgkin & Huxley (1952d) divided by its final value g_Koo: g_K/g_Koo during a
# voltage-clamp step. Conductances in m.mho/cm2 (mS/cm2), t and tau_n in msec.
import math


def run(inputs, settings):
    a = inputs["gKinf"] ** 0.25
    b = inputs["gK0"] ** 0.25
    gk = (a - (a - b) * math.exp(-inputs["t"] / inputs["tau_n"])) ** 4
    return {"gK_frac": gk / inputs["gKinf"]}


def symbolic():
    import sympy as sp
    gK0, gKinf, tau_n, t = sp.symbols("gK0 gKinf tau_n t", positive=True)
    a, b = gKinf ** sp.Rational(1, 4), gK0 ** sp.Rational(1, 4)
    return {"gK_frac": (a - (a - b) * sp.exp(-t / tau_n)) ** 4 / gKinf}
