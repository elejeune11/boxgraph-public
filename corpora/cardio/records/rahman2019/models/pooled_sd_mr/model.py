import math


def run(inputs, settings):
    # sample SD (n - 1) of the union of two groups, each summarised by mean, sample SD and size
    m1, s1, n1 = inputs["m1"], inputs["s1"], inputs["n1"]
    m2, s2, n2 = inputs["m2"], inputs["s2"], inputs["n2"]
    m = (n1 * m1 + n2 * m2) / (n1 + n2)
    ss = (n1 - 1) * s1**2 + (n2 - 1) * s2**2 + n1 * (m1 - m) ** 2 + n2 * (m2 - m) ** 2
    return {"s": math.sqrt(ss / (n1 + n2 - 1))}


def symbolic():
    import sympy as sp
    m1, s1, n1, m2, s2, n2 = sp.symbols("m1 s1 n1 m2 s2 n2", positive=True)
    m = (n1 * m1 + n2 * m2) / (n1 + n2)
    ss = (n1 - 1) * s1**2 + (n2 - 1) * s2**2 + n1 * (m1 - m) ** 2 + n2 * (m2 - m) ** 2
    return {"s": sp.sqrt(ss / (n1 + n2 - 1))}
