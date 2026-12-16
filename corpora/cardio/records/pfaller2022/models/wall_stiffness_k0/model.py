# E h / r with h a fixed fraction of r (p. 13).


def run(inputs, settings):
    return {"k0": inputs["E"] * inputs["h_over_r"]}


def symbolic():
    import sympy as sp
    E, h_over_r = sp.symbols("E h_over_r", positive=True)
    return {"k0": E * h_over_r}
