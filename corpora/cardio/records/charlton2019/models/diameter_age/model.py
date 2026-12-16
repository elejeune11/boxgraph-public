import math


def run(inputs, settings):
    base, age = inputs["base"], inputs["age"]
    dia = base * (inputs["a"] + inputs["b"] * age) / 100.0
    sd = base * (inputs["c"] + inputs["d"] * age) / 100.0
    return {"dia": dia, "sd_db": inputs["k"] * sd * math.sqrt(2.0 / 3.0)}


def symbolic():
    import sympy as sp
    a, b, c, d, k, base, age = sp.symbols("a b c d k base age")
    return {"dia": base * (a + b * age) / 100,
            "sd_db": k * base * (c + d * age) / 100 * sp.sqrt(sp.Rational(2, 3))}
