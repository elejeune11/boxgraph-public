import math

from scipy.special import lambertw


def run(inputs, settings):
    W = float(lambertw(inputs["ron"] / math.e).real)  # principal branch, x = W e^W
    return {"Fmax": inputs["N"] * inputs["fstar"] * W,
            "vstar": inputs["vbeta"] * inputs["ron"] * (1 + 1 / W)}


def symbolic():
    import sympy as sp
    N, fstar, ron, vbeta = sp.symbols("N fstar ron vbeta", positive=True)
    W = sp.LambertW(ron / sp.E)
    return {"Fmax": N * fstar * W, "vstar": vbeta * ron * (1 + 1 / W)}
