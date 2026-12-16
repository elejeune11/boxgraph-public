def run(inputs, settings):
    # mean of the union of two subgroups, weighted by their shares of the group
    f1, f2 = inputs["f1"], inputs["f2"]
    return {"m": (f1 * inputs["m1"] + f2 * inputs["m2"]) / (f1 + f2)}


def symbolic():
    import sympy as sp
    m1, m2, f1, f2 = sp.symbols("m1 m2 f1 f2", positive=True)
    return {"m": (f1 * m1 + f2 * m2) / (f1 + f2)}
