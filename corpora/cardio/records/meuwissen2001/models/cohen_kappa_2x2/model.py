def run(inputs, settings):
    # rows: FFR below / above its cut-off; columns: CFR below / above its cut-off
    a, b, c, d = inputs["a"], inputs["b"], inputs["c"], inputs["d"]
    N = a + b + c + d
    po = (a + d) / N
    pe = ((a + b) * (a + c) + (c + d) * (b + d)) / N**2
    return {"kappa": (po - pe) / (1 - pe)}


def symbolic():
    import sympy as sp
    a, b, c, d = sp.symbols("a b c d", positive=True)
    N = a + b + c + d
    po = (a + d) / N
    pe = ((a + b) * (a + c) + (c + d) * (b + d)) / N**2
    return {"kappa": (po - pe) / (1 - pe)}
