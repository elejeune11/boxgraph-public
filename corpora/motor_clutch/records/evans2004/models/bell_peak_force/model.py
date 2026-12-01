import math


def run(inputs, settings):
    fb = inputs["fbeta"]
    return {"fstar": fb * math.log(inputs["rf"] / (fb / (1.0 / inputs["inv_toff"])))}


def symbolic():
    import sympy as sp
    inv_toff, fbeta, rf = sp.symbols("inv_toff fbeta rf", positive=True)
    return {"fstar": fbeta * sp.log(rf / (fbeta * inv_toff))}
