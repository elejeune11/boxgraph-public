# The five size classes of Fig. S4 C partition the FA of a cell, so per cell the fractions sum to
# 100%, and so do their means over cells. Units: percent.


def run(inputs, settings):
    return {"c5": 100.0 - inputs["c1"] - inputs["c2"] - inputs["c3"] - inputs["c4"]}


def symbolic():
    import sympy as sp
    c1, c2, c3, c4 = sp.symbols("c1 c2 c3 c4", real=True)
    return {"c5": 100 - c1 - c2 - c3 - c4}
