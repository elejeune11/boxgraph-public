def run(inputs, settings):
    return {"ratio": inputs["K"] / (inputs["N"] * inputs["kb"])}


def symbolic():
    import sympy as sp
    K, N, kb = sp.symbols("K N kb", positive=True)
    return {"ratio": K / (N * kb)}
