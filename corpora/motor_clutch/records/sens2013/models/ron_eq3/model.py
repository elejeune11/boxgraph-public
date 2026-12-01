def run(inputs, settings):
    return {"ron": inputs["kon"] / inputs["koff0"]}


def symbolic():
    import sympy as sp
    kon, koff0 = sp.symbols("kon koff0", positive=True)
    return {"ron": kon / koff0}
