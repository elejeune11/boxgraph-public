import math


def run(inputs, settings):
    Ai, b, A0, N = inputs["Ainf"], inputs["b"], inputs["A0"], inputs["Nin"]
    u = N - A0 * b
    return {"A": (math.sqrt(4 * Ai * b * N + u * u) - u) / (2 * b)}


def symbolic():
    import sympy as sp
    Ai, b, N = sp.symbols("Ainf b Nin", positive=True)
    A0 = sp.Symbol("A0", real=True)
    u = N - A0 * b
    return {"A": (sp.sqrt(4 * Ai * b * N + u**2) - u) / (2 * b)}
