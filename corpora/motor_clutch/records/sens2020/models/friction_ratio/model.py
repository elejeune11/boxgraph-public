def run(inputs, settings):
    return {"a1bar": inputs["a1"] / inputs["a0"]}


def symbolic():
    import sympy as sp
    a1, a0 = sp.symbols("a1 a0", positive=True)
    return {"a1bar": a1 / a0}
