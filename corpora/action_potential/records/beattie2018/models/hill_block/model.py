"""Fractional block by a drug at concentration C with half-block concentration IC50 and Hill coefficient n."""


def run(inputs, settings):
    c, ic, n = inputs["C"], inputs["IC50"], inputs["n"]
    return {"block": 100.0 * c ** n / (c ** n + ic ** n)}


def symbolic():
    import sympy as sp
    c, ic, n = sp.symbols("C IC50 n", positive=True)
    return {"block": 100 * c ** n / (c ** n + ic ** n)}
