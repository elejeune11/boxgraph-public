def run(inputs, settings):
    return {"n_new": inputs["N"] * (1.0 - inputs["alpha"])}


def symbolic():
    import sympy as sp
    N, alpha = sp.symbols("N alpha", positive=True)
    return {"n_new": N * (1 - alpha)}
