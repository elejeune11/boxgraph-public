import math


def run(inputs, settings):
    if inputs["mean"] == 0:
        return {"cv": None}
    return {"cv": 100.0 * inputs["sd_diff"] / math.sqrt(2.0) / inputs["mean"]}


def symbolic():
    import sympy as sp
    sd_diff, mean = sp.symbols("sd_diff mean", positive=True)
    return {"cv": 100 * sd_diff / sp.sqrt(2) / mean}
