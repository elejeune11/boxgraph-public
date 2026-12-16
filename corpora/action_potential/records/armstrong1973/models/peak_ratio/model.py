# Na current amplitude over gating current peak, both in the same unit.
def run(inputs, settings):
    return {"r": inputs["A"] / inputs["G"]}


def symbolic():
    import sympy as sp
    A, G = sp.symbols("A G", positive=True)
    return {"r": A / G}
