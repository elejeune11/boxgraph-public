import math


def run(inputs, settings):
    k, sd = inputs["k"], inputs["sd"]
    return {"hr_hi": inputs["hr0"] + k * sd, "hr_lo": inputs["hr0"] - k * sd,
            "sd_db": k * sd * math.sqrt(2.0 / 3.0)}


def symbolic():
    import sympy as sp
    hr0, sd, k, age = sp.symbols("hr0 sd k age")
    return {"hr_hi": hr0 + k * sd, "hr_lo": hr0 - k * sd, "sd_db": k * sd * sp.sqrt(sp.Rational(2, 3))}
