"""Mean and SD of the union of two groups from each group's n, mean and SD (exact for sample SDs)."""
import math


def run(inputs, settings):
    m1, s1, n1 = inputs["m1"], inputs["s1"], inputs["n1"]
    m2, s2, n2 = inputs["m2"], inputs["s2"], inputs["n2"]
    n = n1 + n2
    m = (n1 * m1 + n2 * m2) / n
    ss = (n1 - 1) * s1 ** 2 + (n2 - 1) * s2 ** 2 + n1 * n2 / n * (m1 - m2) ** 2
    return {"m": m, "s": math.sqrt(ss / (n - 1))}


def symbolic():
    import sympy as sp
    m1, s1, n1, m2, s2, n2 = sp.symbols("m1 s1 n1 m2 s2 n2", positive=True)
    n = n1 + n2
    return {"m": (n1 * m1 + n2 * m2) / n,
            "s": sp.sqrt(((n1 - 1) * s1 ** 2 + (n2 - 1) * s2 ** 2 + n1 * n2 / n * (m1 - m2) ** 2) / (n - 1))}
