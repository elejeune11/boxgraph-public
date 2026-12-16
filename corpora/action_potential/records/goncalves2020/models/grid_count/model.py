def run(inputs, settings):
    return {"n": inputs["v"] ** inputs["D"]}


def symbolic():
    import sympy as sp
    v, D = sp.symbols("v D", positive=True)
    return {"n": v ** D}
