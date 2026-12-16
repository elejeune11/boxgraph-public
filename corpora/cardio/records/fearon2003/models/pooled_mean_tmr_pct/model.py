def run(inputs, settings):
    n1, n2 = inputs["n1"], inputs["n2"]
    return {"m": (n1 * inputs["m1"] + n2 * inputs["m2"]) / (n1 + n2)}


def symbolic():
    import sympy as sp
    m1, n1, m2, n2 = sp.symbols("m1 n1 m2 n2", positive=True)
    return {"m": (n1 * m1 + n2 * m2) / (n1 + n2)}
