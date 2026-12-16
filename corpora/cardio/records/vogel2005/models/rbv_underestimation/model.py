"""Relative underestimation (rBV_nominal - rBV_MCE) / rBV_nominal, as a fraction."""


def run(inputs, settings):
    n = inputs["rBV_nominal"]
    return {"under": (n - inputs["rBV_MCE"]) / n}


def symbolic():
    import sympy as sp
    n, m = sp.symbols("rBV_nominal rBV_MCE", positive=True)
    return {"under": (n - m) / n}
