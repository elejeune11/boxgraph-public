# Single-site saturation binding, the standard form the Fig. 3 legend names. Units: uM for A and Kd,
# percent for Bmax and B.


def run(inputs, settings):
    a = inputs["A"]
    return {"B": inputs["Bmax"] * a / (inputs["Kd"] + a)}


def symbolic():
    import sympy as sp
    A, Bmax, Kd = sp.symbols("A Bmax Kd", positive=True)
    return {"B": Bmax * A / (Kd + A)}
