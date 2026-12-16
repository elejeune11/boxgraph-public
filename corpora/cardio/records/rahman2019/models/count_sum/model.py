def run(inputs, settings):
    return {"n": inputs["a"] + inputs["b"] + inputs["c"] + inputs["d"]}


def symbolic():
    import sympy as sp
    a, b, c, d = sp.symbols("a b c d", nonnegative=True)
    return {"n": a + b + c + d}
