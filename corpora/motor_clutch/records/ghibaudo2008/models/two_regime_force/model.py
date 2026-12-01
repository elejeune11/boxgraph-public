# linear regime k*dx (nN/um * nm = 1e-3 nN), capped by the plateau force


def run(inputs, settings):
    return {"F": min(inputs["k"] * inputs["dx"] * 1e-3, inputs["Fsat"])}


def symbolic():
    import sympy as sp
    k, dx, Fsat = sp.symbols("k dx Fsat", positive=True)
    return {"F": sp.Min(k * dx / 1000, Fsat)}
