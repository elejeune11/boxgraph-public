def run(inputs, settings):
    return {"ta": inputs["ua"] / inputs["V"]}


def symbolic():
    import sympy as sp
    ua, V = sp.symbols("ua V", positive=True)
    return {"ta": ua / V}
