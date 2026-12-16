def run(inputs, settings):
    return {"copies": inputs["N"] / inputs["n_cand"]}


def symbolic():
    import sympy as sp
    N, n_cand = sp.symbols("N n_cand", positive=True)
    return {"copies": N / n_cand}
