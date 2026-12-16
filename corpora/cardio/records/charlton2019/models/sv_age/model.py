import math


def run(inputs, settings):
    age = inputs["age"]
    sv = inputs["a"] + inputs["b"] * age
    sd = inputs["c"] + inputs["d"] * age
    k = inputs["k"]
    # full factorial over three equally likely levels {-k SD, 0, +k SD}: population SD = k SD sqrt(2/3)
    return {"sv": sv, "sv_hi": sv + k * sd, "sv_lo": sv - k * sd, "sd_db": k * sd * math.sqrt(2.0 / 3.0)}


def symbolic():
    import sympy as sp
    a, b, c, d, k, age = sp.symbols("a b c d k age")
    sv = a + b * age
    sd = c + d * age
    return {"sv": sv, "sv_hi": sv + k * sd, "sv_lo": sv - k * sd, "sd_db": k * sd * sp.sqrt(sp.Rational(2, 3))}
