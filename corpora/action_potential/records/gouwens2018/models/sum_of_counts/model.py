def run(inputs, settings):
    return {"N": inputs["a"] + inputs["b"]}


def symbolic():
    import sympy as sp
    a, b = sp.symbols("a b", positive=True)
    return {"N": a + b}
