def run(inputs, settings):
    return {"ratio": inputs["B1"] / inputs["B2"]}


def symbolic():
    import sympy as sp
    B1, B2 = sp.symbols("B1 B2", positive=True)
    return {"ratio": B1 / B2}
