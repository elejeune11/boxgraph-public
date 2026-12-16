# pct = 100 n / N, output in percent.
def run(inputs, settings):
    return {"pct": 100.0 * inputs["n"] / inputs["N"]}


def symbolic():
    import sympy as sp
    n, N = sp.symbols("n N", positive=True)
    return {"pct": 100 * n / N}
