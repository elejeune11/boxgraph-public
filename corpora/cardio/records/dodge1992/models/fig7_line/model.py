# y = a + b Age, with a in mm2/m2, b in mm2/m2 per year, Age in years.


def run(inputs, settings):
    return {"y": inputs["a"] + inputs["b"] * inputs["Age"]}


def symbolic():
    import sympy as sp
    a, b, Age = sp.symbols("a b Age")
    return {"y": a + b * Age}
