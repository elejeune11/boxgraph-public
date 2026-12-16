import math


def run(inputs, settings):
    sd = inputs["c"] + inputs["d"] * inputs["age"]
    return {"sd": sd, "sd_db": inputs["k"] * sd * math.sqrt(2.0 / 3.0)}


def symbolic():
    import sympy as sp
    c, d, k, age = sp.symbols("c d k age")
    sd = c + d * age
    return {"sd": sd, "sd_db": k * sd * sp.sqrt(sp.Rational(2, 3))}
