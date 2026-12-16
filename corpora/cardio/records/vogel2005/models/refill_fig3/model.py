# Refill curve of a myocardial region, as printed in each Fig. 3 panel: y = a(1 - exp(-beta t)) + c.
# t in s (the panel's time axis), beta in 1/s (as the caption says the panel values are), a, c and y
# in the arbitrary video intensity units of the panel.
import math


def run(inputs, settings):
    a, c, beta, t = inputs["a"], inputs["c"], inputs["beta"], inputs["t"]
    return {"y": a * (1.0 - math.exp(-beta * t)) + c}


def symbolic():
    import sympy as sp
    a, c, beta, t = sp.symbols("a c beta t")
    return {"y": a * (1 - sp.exp(-beta * t)) + c}
