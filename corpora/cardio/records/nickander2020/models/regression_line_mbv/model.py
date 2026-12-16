"""MBV = a + b * ECV."""


def run(inputs, settings):
    return {"MBV": inputs["a"] + inputs["b"] * inputs["ECV"]}


def symbolic():
    import sympy as sp
    a, b, E = sp.symbols("a b ECV")
    return {"MBV": a + b * E}
