import math


# Q = Re mu pi D / (4 rho) in SI (m^3/s), then m^3/s -> mL/min (x 6e7); D mm -> m.
def run(inputs, settings):
    D = inputs["D"] * 1e-3
    Q = inputs["Re"] * inputs["mu"] * math.pi * D / (4.0 * inputs["rho"])
    return {"Q": Q * 6e7}


def symbolic():
    import sympy as sp
    Re, D, rho, mu = sp.symbols("Re D rho mu", positive=True)
    return {"Q": Re * mu * sp.pi * (D / 1000) / (4 * rho) * 60 * 10**6}
