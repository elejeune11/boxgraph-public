def run(inputs, settings):
    return {"MBF": inputs["K1"]}


def symbolic():
    import sympy as sp

    K1 = sp.symbols("K1", positive=True)
    return {"MBF": K1}
