# The electrical distances of the single-vacancy model span the channel, 2 d1 + 2 d2 = 1 (p. 67): the d1 that goes with d2.
def run(inputs, settings):
    return {"d1": 0.5 * inputs["total"] - inputs["d2"]}


def symbolic():
    import sympy as sp
    t, d2 = sp.symbols("total d2", positive=True)
    return {"d1": t / 2 - d2}
