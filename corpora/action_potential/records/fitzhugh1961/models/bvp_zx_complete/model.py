# The (z, x) characteristic of the complete BVP system (dx/dt = dy/dt = 0 in Eqs. 1 and 2,
# y eliminated), as printed on p. 460.


def run(inputs, settings):
    x, a, b = inputs["x"], inputs["a"], inputs["b"]
    return {"z": (x - a) / b - x + x ** 3 / 3.0}


def symbolic():
    import sympy as sp
    x, a, b = sp.symbols("x a b")
    return {"z": (x - a) / b - x + x ** 3 / 3}
