def run(inputs, settings):
    h2 = inputs["h"] ** 2
    return {"CI": inputs["Iin"] * (inputs["A1"] + (h2 - inputs["A1"]) / inputs["E"]) / h2}


def symbolic():
    import sympy as sp
    Iin, A1, h, E = sp.symbols("Iin A1 h E", positive=True)
    return {"CI": Iin * (A1 + (h**2 - A1) / E) / h**2}
