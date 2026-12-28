# A straight line on a logarithmic ordinate. The legends print tau_h and not the intercept: the factor before the
# exponential is 1 here and is marked unknown in model.yaml.
import math


def run(inputs, settings):
    return {"D": math.exp(-inputs["dt"] / inputs["tau"])}


def symbolic():
    import sympy as sp
    tau, dt = sp.symbols("tau dt", positive=True)
    return {"D": sp.exp(-dt / tau)}
