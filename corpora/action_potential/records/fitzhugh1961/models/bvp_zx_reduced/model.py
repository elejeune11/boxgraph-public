# The (z, x) characteristic of the (x) reduced BVP system (y held at its resting value y1,
# dx/dt = 0 in Eq. 1), as printed on p. 460.


def run(inputs, settings):
    x = inputs["x"]
    return {"z": -inputs["y1"] - x + x ** 3 / 3.0}


def symbolic():
    import sympy as sp
    x, y1 = sp.symbols("x y1")
    return {"z": -y1 - x + x ** 3 / 3}
