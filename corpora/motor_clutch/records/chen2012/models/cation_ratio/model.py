def run(inputs, settings):
    return {"ratio": inputs["K_camg"] / inputs["K_mn"]}


def symbolic():
    import sympy as sp
    a, b = sp.symbols("K_camg K_mn", positive=True)
    return {"ratio": a / b}
