def run(inputs, settings):
    n, d = inputs["n"], inputs["d"]
    return {"F": d * n ** (d - 1)}


def symbolic():
    import sympy as sp
    n, d = sp.symbols("n d", positive=True)
    return {"F": d * n ** (d - 1)}
