def run(inputs, settings):
    return {"Q10": inputs["factor"] ** (10.0 / inputs["dT"])}


def symbolic():
    import sympy as sp
    f, dT = sp.symbols("factor dT", positive=True)
    return {"Q10": f ** (10 / dT)}
