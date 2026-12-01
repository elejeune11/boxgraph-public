import math

from scipy.special import lambertw


def run(inputs, settings):
    return {"Fmax": float(lambertw(inputs["ron"] / math.e).real)}


def symbolic():
    import sympy as sp
    ron = sp.symbols("ron", positive=True)
    return {"Fmax": sp.LambertW(ron / sp.E)}
