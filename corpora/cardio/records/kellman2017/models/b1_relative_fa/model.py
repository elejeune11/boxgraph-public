def run(inputs, settings):
    return {"FA_rel": 100.0 * inputs["B1"] / inputs["B1_nom"]}


def symbolic():
    import sympy as sp
    B1, B1_nom = sp.symbols("B1 B1_nom", positive=True)
    return {"FA_rel": 100 * B1 / B1_nom}
