def run(inputs, settings):
    return {"u": inputs["v"] / inputs["E"]}


def symbolic():
    import sympy as sp
    v, E = sp.symbols("v E", positive=True)
    return {"u": v / E}
