import math


def run(inputs, settings):
    k, sd = inputs["k"], inputs["sd"]
    return {"lvet_hi": inputs["lvet0"] + k * sd, "lvet_lo": inputs["lvet0"] - k * sd,
            "sd_db": k * sd * math.sqrt(2.0 / 3.0)}


def symbolic():
    import sympy as sp
    lvet0, sd, k, age = sp.symbols("lvet0 sd k age")
    return {"lvet_hi": lvet0 + k * sd, "lvet_lo": lvet0 - k * sd, "sd_db": k * sd * sp.sqrt(sp.Rational(2, 3))}
