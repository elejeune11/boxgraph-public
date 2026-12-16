# The y nullcline of the BVP model, Eq. 5: dy/dt = 0 in Eq. 2.


def run(inputs, settings):
    return {"y": (inputs["a"] - inputs["x"]) / inputs["b"]}


def symbolic():
    import sympy as sp
    x, a, b = sp.symbols("x a b")
    return {"y": (a - x) / b}
