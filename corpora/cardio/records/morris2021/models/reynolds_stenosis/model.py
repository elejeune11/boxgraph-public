import math


# V = Q / (pi D^2 / 4) at the minimum diameter; SI inside: Q mL/min -> m^3/s, D mm -> m.
def run(inputs, settings):
    Q = inputs["Q"] * 1e-6 / 60.0
    D = inputs["D"] * 1e-3
    V = Q / (math.pi * D * D / 4.0)
    return {"Re": inputs["rho"] * V * D / inputs["mu"]}


def symbolic():
    import sympy as sp
    Q, D, rho, mu = sp.symbols("Q D rho mu", positive=True)
    return {"Re": rho * (Q * sp.Rational(1, 60) * 10**-6) / (sp.pi * (D / 1000) ** 2 / 4) * (D / 1000) / mu}
