# Period of the pattern of Eqs. S6-S9: from y = -dg/2 - dp to y = 3 dg/2 + dp.


def run(inputs, settings):
    return {"L": 2 * inputs["dg"] + 2 * inputs["dp"]}


def symbolic():
    import sympy as sp
    dg, dp = sp.symbols("dg dp", positive=True)
    return {"L": 2 * dg + 2 * dp}
