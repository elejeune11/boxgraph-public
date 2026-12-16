def run(inputs, settings):
    return {"factor": 1.0 / inputs["E"]}


def symbolic():
    import sympy as sp

    E = sp.symbols("E", positive=True)
    return {"factor": 1 / E}
