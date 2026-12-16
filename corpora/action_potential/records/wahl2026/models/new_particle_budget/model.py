def run(inputs, settings):
    return {"B": inputs["K"] * (1.0 - inputs["alpha"]) * inputs["N"]}


def symbolic():
    import sympy as sp
    K, alpha, N = sp.symbols("K alpha N", positive=True)
    return {"B": K * (1 - alpha) * N}
