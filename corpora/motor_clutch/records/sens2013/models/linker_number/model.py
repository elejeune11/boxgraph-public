def run(inputs, settings):
    return {"N": inputs["L"] / inputs["spacing"]}


def symbolic():
    import sympy as sp
    L, spacing = sp.symbols("L spacing", positive=True)
    return {"N": L / spacing}
