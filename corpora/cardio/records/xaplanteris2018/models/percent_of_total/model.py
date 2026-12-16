def run(inputs, settings):
    if inputs["N"] == 0:
        return {"pct": None}
    return {"pct": 100.0 * inputs["n"] / inputs["N"]}


def symbolic():
    import sympy as sp
    n, N = sp.symbols("n N", positive=True)
    return {"pct": 100 * n / N}
