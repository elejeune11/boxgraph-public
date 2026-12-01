import math


def run(inputs, settings):
    vc, tp, t = inputs["vc"], inputs["tau_p"], inputs["t"]
    return {"msd": 2.0 * vc**2 * tp**2 * (t / tp + math.exp(-t / tp) - 1.0)}


def symbolic():
    import sympy as sp
    vc, tau_p, t = sp.symbols("vc tau_p t", positive=True)
    return {"msd": 2 * vc**2 * tau_p**2 * (t / tau_p + sp.exp(-t / tau_p) - 1)}
