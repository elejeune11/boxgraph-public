# Variant of the Fig. 5 caption off-rate with fb in the slow rate, k2rup exp(f/fb):
# k(f) = [exp(fbeta/f12) k1rup + exp(f/f12) k2rup exp(f/fb)] / [exp(fbeta/f12) + exp(f/f12)].
import math


def run(inputs, settings):
    w = 1.0 / (1.0 + math.exp(min((inputs["f"] - inputs["fbeta"]) / inputs["f12"], 700.0)))
    k2 = inputs["k2rup"] * math.exp(min(inputs["f"] / inputs["fb"], 700.0))
    return {"k": w * inputs["k1rup"] + (1.0 - w) * k2}


def symbolic():
    import sympy as sp
    f, k1rup, k2rup, fb, f12, fbeta = sp.symbols("f k1rup k2rup fb f12 fbeta", positive=True)
    a, b = sp.exp(fbeta / f12), sp.exp(f / f12)
    return {"k": (a * k1rup + b * k2rup * sp.exp(f / fb)) / (a + b)}
