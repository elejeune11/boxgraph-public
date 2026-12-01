# L = n s (pixels times spatial sampling).


def run(inputs, settings):
    return {"L": inputs["n"] * inputs["s"]}


def symbolic():
    import sympy as sp
    n, s = sp.symbols("n s", positive=True)
    return {"L": n * s}
