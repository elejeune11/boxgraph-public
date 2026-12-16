def run(inputs, settings):
    return {"sheath": 100.0 - inputs["ext"] - inputs["int"]}


def symbolic():
    import sympy as sp
    e, i = sp.symbols("ext int", positive=True)
    return {"sheath": 100 - e - i}
