# Eq. 8 (p. 5) with the printed approximations for x_ts' and the barrier width lb (p. 5).
# "ln(1 + 1/f . x_ts')" is read as ln(1 + 1/(f x_ts')).
import math


def run(inputs, settings):
    f, Eb, n = inputs["f"], inputs["Eb"], inputs["n"]
    finf = n * Eb - 1
    A = (n * Eb) ** (1 / n)
    x = A / (1 + (A - 1) * (f / finf) ** (n / (2 * (n + 1))))
    dE = f * ((n + 1) * x / n - 1) + math.log(x) + 1 / n
    lb = math.sqrt(2 * math.pi / n) * x / (f * x + n) + math.exp(-(f * x) ** 2 / (f * x + n)) * math.log(1 + 1 / (f * x))
    return {"nu_ratio": math.exp(dE) / lb}


def symbolic():
    import sympy as sp
    f, Eb, n = sp.symbols("f Eb n", positive=True)
    finf = n * Eb - 1
    A = (n * Eb) ** (1 / n)
    x = A / (1 + (A - 1) * (f / finf) ** (n / (2 * (n + 1))))
    dE = f * ((n + 1) * x / n - 1) + sp.log(x) + 1 / n
    lb = sp.sqrt(2 * sp.pi / n) * x / (f * x + n) + sp.exp(-(f * x) ** 2 / (f * x + n)) * sp.log(1 + 1 / (f * x))
    return {"nu_ratio": sp.exp(dE) / lb}
