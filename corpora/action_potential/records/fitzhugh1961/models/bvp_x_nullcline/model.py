# The x nullcline of the BVP model, Eq. 4: dx/dt = 0 in Eq. 1.


def run(inputs, settings):
    x = inputs["x"]
    return {"y": -x + x ** 3 / 3.0 - inputs["z"]}


def symbolic():
    import sympy as sp
    x, z = sp.symbols("x z")
    return {"y": -x + x ** 3 / 3 - z}
