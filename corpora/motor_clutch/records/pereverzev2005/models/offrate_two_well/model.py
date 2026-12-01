# Fig. 5 caption off-rate, as printed (fb is listed among the parameters but does not appear in it):
# k(f) = [exp(fbeta/f12) k1rup + exp(f/f12) k2rup] / [exp(fbeta/f12) + exp(f/f12)].
import math


def run(inputs, settings):
    w = 1.0 / (1.0 + math.exp(min((inputs["f"] - inputs["fbeta"]) / inputs["f12"], 700.0)))
    return {"k": w * inputs["k1rup"] + (1.0 - w) * inputs["k2rup"]}


def symbolic():
    import sympy as sp
    f, k1rup, k2rup, f12, fbeta = sp.symbols("f k1rup k2rup f12 fbeta", positive=True)
    a, b = sp.exp(fbeta / f12), sp.exp(f / f12)
    return {"k": (a * k1rup + b * k2rup) / (a + b)}
