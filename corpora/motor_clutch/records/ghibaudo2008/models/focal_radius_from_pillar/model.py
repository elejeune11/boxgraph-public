def run(inputs, settings):
    return {"a": inputs["r"]}


def symbolic():
    import sympy as sp
    r = sp.symbols("r", positive=True)
    return {"a": r}
