"""Eq. A8: rBV = A / A_LV, with the myocardial plateau A = a + c (Fig. 3 caption)."""


def run(inputs, settings):
    A = inputs["a"] + inputs["c"]
    return {"rBV": A / inputs["ALV"]}


def symbolic():
    import sympy as sp
    a, c, ALV = sp.symbols("a c ALV", real=True)
    return {"rBV": (a + c) / ALV}
